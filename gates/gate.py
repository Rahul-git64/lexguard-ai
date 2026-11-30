"""
UnTrap phase gate runner.

Usage (from the repo root):
    python gates/gate.py --list                # show phases and their checks
    python gates/gate.py --phase 2             # run the Phase 2 gate
    python gates/gate.py --phase 2 --dry       # print what would be checked, run nothing
    python gates/gate.py --lock                # HUMAN ONLY: freeze thresholds.yaml

Verdicts:
    PASS                  every check passed
    PASS_WITH_WARNINGS    every MUST check passed, one or more SHOULD checks failed
    FAIL                  at least one MUST check failed  -> do not start the next phase

Exit code: 0 for PASS / PASS_WITH_WARNINGS, 1 for FAIL, 2 for a configuration error.

Reports are written to gates/reports/phase-<N>.md and .json, and gates/PROGRESS.md is
rebuilt from all reports. Metric files under reports/ must be regenerated during the gate
run (they are checked for freshness), so hand-edited numbers cannot pass a gate.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import glob
import hashlib
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("gate.py needs PyYAML:  pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
GATES = ROOT / "gates"
THRESHOLDS = GATES / "thresholds.yaml"
LOCK = GATES / "thresholds.lock"
GATE_REPORTS = GATES / "reports"
SIGNOFFS = GATES / "signoffs"
TMP = GATES / ".tmp"
PROGRESS = GATES / "PROGRESS.md"

OPS = {
    ">=": lambda a, b: a >= b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    "<": lambda a, b: a < b,
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    "between": lambda a, b: b[0] <= a <= b[1],
    "in": lambda a, b: a in b,
    "subset": lambda a, b: set(a) <= set(b),
}


@dataclass
class Result:
    id: str
    level: str  # must | should
    type: str
    desc: str
    ok: bool
    detail: str = ""
    seconds: float = 0.0


def phase_key(k) -> tuple:
    """Order phases like 0, 1, 1b, 2 … ; keys may be ints or strings such as '1b'."""
    m = re.fullmatch(r"(\d+)([a-z]?)", str(k))
    if not m:
        raise ValueError(f"bad phase id {k!r}")
    return (int(m.group(1)), m.group(2))


@dataclass
class Ctx:
    phase: str
    start: float
    thresholds_sha: str
    results: list = field(default_factory=list)


# ----------------------------------------------------------------------------- helpers
def sha256(path: Path) -> str:
    # Normalise line endings so Windows CRLF checkouts hash the same as LF.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def fmt_cmd(cmd: str) -> str:
    return cmd.replace("{py}", f'"{sys.executable}"')


def run_shell(cmd: str, timeout: int) -> tuple[int, str]:
    try:
        p = subprocess.run(
            fmt_cmd(cmd), shell=True, cwd=ROOT, capture_output=True, text=True, timeout=timeout, check=False
        )
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode, out
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s"


def tail(text: str, n: int = 12) -> str:
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    return "\n".join(lines[-n:])


def get_path(obj, dotted: str):
    cur = obj
    for part in dotted.split("."):
        if isinstance(cur, list):
            cur = cur[int(part)]
        elif isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            raise KeyError(f"'{dotted}' not found (stopped at '{part}')")
    return cur


def load_metric_file(rel: str, ctx: Ctx, fresh: bool):
    path = ROOT / rel
    if not path.exists():
        raise FileNotFoundError(f"{rel} does not exist (did the regenerate step run?)")
    if fresh and path.stat().st_mtime < ctx.start - 1:
        raise RuntimeError(
            f"{rel} is stale: it was not regenerated during this gate run. "
            "Metric files must be produced by the phase's eval scripts, not edited by hand."
        )
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ----------------------------------------------------------------------------- checks
def c_exists(c, ctx):
    missing = [p for p in c["paths"] if not glob.glob(str(ROOT / p), recursive=True)]
    return (not missing, "missing: " + ", ".join(missing) if missing else "all present")


def c_command(c, ctx):
    rc, out = run_shell(c["run"], int(c.get("timeout", 600)))
    want = int(c.get("expect_exit", 0))
    return (rc == want, f"exit {rc} (want {want})\n{tail(out)}")


def c_pytest(c, ctx):
    TMP.mkdir(parents=True, exist_ok=True)
    junit = TMP / f"junit-{ctx.phase}-{c['id']}.xml"
    if junit.exists():
        junit.unlink()
    cmd = f'{{py}} -m pytest {c.get("args", "")} -q -p no:cacheprovider --junitxml="{junit}"'
    rc, out = run_shell(cmd, int(c.get("timeout", 1800)))
    if not junit.exists():
        return (False, f"pytest produced no report (exit {rc})\n{tail(out)}")
    root = ET.parse(junit).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    tot = {k: sum(int(s.get(k, 0)) for s in suites) for k in ("tests", "failures", "errors", "skipped")}
    passed = tot["tests"] - tot["failures"] - tot["errors"] - tot["skipped"]
    min_passed = int(c.get("min_passed", 1))
    max_skipped = int(c.get("max_skipped", 0))
    ok = (
        tot["failures"] == 0
        and tot["errors"] == 0
        and passed >= min_passed
        and tot["skipped"] <= max_skipped
    )
    detail = (
        f"passed {passed}/{tot['tests']} (need >= {min_passed}), failures {tot['failures']}, "
        f"errors {tot['errors']}, skipped {tot['skipped']} (max {max_skipped})"
    )
    if not ok:
        detail += "\n" + tail(out)
    return ok, detail


def c_metric(c, ctx):
    data = load_metric_file(c["file"], ctx, c.get("fresh", True))
    val = get_path(data, c["path"])
    op, want = c["op"], c["value"]
    ok = OPS[op](val, want)
    return ok, f"{c['path']} = {val!r}  (need {op} {want!r})"


def c_metric_each(c, ctx):
    data = load_metric_file(c["file"], ctx, c.get("fresh", True))
    coll = get_path(data, c["path"])
    items = coll.items() if isinstance(coll, dict) else enumerate(coll)
    op, want = c["op"], c["value"]
    bad = [f"{k}={v!r}" for k, v in items if not OPS[op](v, want)]
    if not coll:
        return False, f"{c['path']} is empty"
    return (not bad, f"each {c['path']} {op} {want!r}; failing: {', '.join(bad) if bad else 'none'}")


def c_grep_absent(c, ctx):
    rx = re.compile(c["pattern"], re.IGNORECASE if c.get("ignore_case", True) else 0)
    excl = c.get("exclude", [])  # fnmatch patterns on the repo-relative path; '*' also matches '/'
    hits = []
    for pattern in c["paths"]:
        for f in glob.glob(str(ROOT / pattern), recursive=True):
            p = Path(f)
            if not p.is_file():
                continue
            rel = p.relative_to(ROOT).as_posix()
            if any(fnmatch.fnmatch(rel, e) for e in excl):
                continue
            try:
                for i, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    if rx.search(line):
                        hits.append(f"{rel}:{i}: {line.strip()[:120]}")
            except OSError:
                pass
    return (not hits, "no matches" if not hits else f"{len(hits)} match(es):\n" + "\n".join(hits[:15]))


def c_manual(c, ctx):
    path = SIGNOFFS / f"phase-{ctx.phase}.yaml"
    if not path.exists():
        return False, f"{path.relative_to(ROOT)} not found"
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    item = data.get(c["id"]) or {}
    ok = item.get("ok") is True and bool(item.get("by")) and bool(item.get("date")) and bool(item.get("evidence"))
    if ok:
        return True, f"signed by {item['by']} on {item['date']}: {item['evidence']}"
    return False, "not signed off (needs ok: true, by, date, evidence) in " + str(path.relative_to(ROOT))


def c_phase_passed(c, ctx):
    phases = [str(p) for p in (c["phases"] if "phases" in c else [c["phase"]])]
    problems = []
    for n in phases:
        p = GATE_REPORTS / f"phase-{n}.json"
        if not p.exists():
            problems.append(f"phase {n}: no gate report")
            continue
        rep = json.loads(p.read_text(encoding="utf-8"))
        if rep.get("verdict") not in ("PASS", "PASS_WITH_WARNINGS"):
            problems.append(f"phase {n}: verdict {rep.get('verdict')}")
        elif rep.get("thresholds_sha") != ctx.thresholds_sha:
            problems.append(f"phase {n}: passed under different thresholds; re-run its gate")
    return (not problems, "; ".join(problems) if problems else f"phases {phases} passed")


def c_git_frozen(c, ctx):
    tag, paths = c["tag"], " ".join(f'"{x}"' for x in c["paths"])
    rc, _ = run_shell(f"git rev-parse --verify --quiet {tag}", 30)
    if rc != 0:
        return False, f"git tag '{tag}' does not exist yet"
    rc1, changed = run_shell(f"git diff --name-only {tag} -- {paths}", 60)
    rc2, status = run_shell(f"git status --porcelain --untracked-files=all -- {paths}", 60)
    files = sorted(set(changed.split()) | {ln[3:] for ln in status.splitlines() if ln.strip()})
    if rc1 != 0 or rc2 != 0:
        return False, f"git error: {tail(changed + status)}"
    return (not files, "unchanged since " + tag if not files else "changed since " + tag + ": " + ", ".join(files[:10]))


CHECKS = {
    "git_frozen": c_git_frozen,
    "exists": c_exists,
    "command": c_command,
    "pytest": c_pytest,
    "metric": c_metric,
    "metric_each": c_metric_each,
    "grep_absent": c_grep_absent,
    "manual": c_manual,
    "phase_passed": c_phase_passed,
}


# ----------------------------------------------------------------------------- reporting
def verdict_of(results):
    if any(not r.ok and r.level == "must" for r in results):
        return "FAIL"
    if any(not r.ok for r in results):
        return "PASS_WITH_WARNINGS"
    return "PASS"


def write_reports(ctx: Ctx, phase_cfg: dict, verdict: str):
    GATE_REPORTS.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    commit = ""
    rc, out = run_shell("git rev-parse --short HEAD", 10)
    if rc == 0:
        commit = out.strip()
    payload = {
        "phase": ctx.phase,
        "name": phase_cfg.get("name", ""),
        "verdict": verdict,
        "timestamp": now,
        "commit": commit,
        "thresholds_sha": ctx.thresholds_sha,
        "results": [asdict(r) for r in ctx.results],
    }
    (GATE_REPORTS / f"phase-{ctx.phase}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    musts = [r for r in ctx.results if r.level == "must"]
    shoulds = [r for r in ctx.results if r.level == "should"]
    lines = [
        f"# Gate report: Phase {ctx.phase} — {phase_cfg.get('name', '')}",
        "",
        f"**Verdict: {verdict}**  ",
        f"Run: {now} · commit `{commit or 'n/a'}` · thresholds `{ctx.thresholds_sha[:12]}`",
        "",
        f"MUST: {sum(r.ok for r in musts)}/{len(musts)} passed · SHOULD: {sum(r.ok for r in shoulds)}/{len(shoulds)} passed",
        "",
        "| | Level | Check | Result |",
        "|---|---|---|---|",
    ]
    for r in ctx.results:
        mark = "✅" if r.ok else ("❌" if r.level == "must" else "⚠️")
        first = r.detail.splitlines()[0] if r.detail else ""
        lines.append(f"| {mark} | {r.level} | `{r.id}` {r.desc} | {first.replace('|', '/')} |")
    failing = [r for r in ctx.results if not r.ok]
    if failing:
        lines += ["", "## Details of failing checks", ""]
        for r in failing:
            lines += [f"### `{r.id}` ({r.level})", "", r.desc, "", "```", r.detail, "```", ""]
    (GATE_REPORTS / f"phase-{ctx.phase}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    rebuild_progress()


def rebuild_progress():
    cfg = yaml.safe_load(THRESHOLDS.read_text(encoding="utf-8"))
    rows = ["# UnTrap build progress", "", "Rebuilt automatically by `gates/gate.py`. Do not edit.", "",
            "| Phase | Name | Verdict | Last run | Commit |", "|---|---|---|---|---|"]
    phases = {str(k): v for k, v in cfg["phases"].items()}
    for key in sorted(phases, key=phase_key):
        p = GATE_REPORTS / f"phase-{key}.json"
        if p.exists():
            rep = json.loads(p.read_text(encoding="utf-8"))
            rows.append(f"| {key} | {phases[key]['name']} | {rep['verdict']} | {rep['timestamp']} | {rep.get('commit','')} |")
        else:
            rows.append(f"| {key} | {phases[key]['name']} | not run | | |")
    PROGRESS.write_text("\n".join(rows) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- main
def load_cfg():
    if not THRESHOLDS.exists():
        sys.exit(f"missing {THRESHOLDS}")
    return yaml.safe_load(THRESHOLDS.read_text(encoding="utf-8"))


def run_phase(n: str, dry: bool) -> int:
    cfg = load_cfg()
    phases = {str(k): v for k, v in cfg["phases"].items()}
    n = str(n)
    if n not in phases:
        print(f"Unknown phase {n}. Known: {sorted(phases, key=phase_key)}")
        return 2
    phase_cfg = phases[n]
    ctx = Ctx(phase=n, start=time.time(), thresholds_sha=sha256(THRESHOLDS))
    checks = phase_cfg.get("checks", [])

    print(f"\n=== Gate: Phase {n} — {phase_cfg.get('name','')} ({len(checks)} checks) ===\n")
    if dry:
        for c in checks:
            print(f"  [{c.get('level','must'):6}] {c['type']:12} {c['id']}: {c.get('desc','')}")
        return 0

    # Threshold lock: protects the bar from being lowered by the agent.
    if not LOCK.exists():
        ctx.results.append(Result("thresholds_locked", "should", "lock",
                                  "thresholds.yaml has been frozen by a human", False,
                                  "gates/thresholds.lock missing — run `python gates/gate.py --lock` yourself"))
    else:
        locked = LOCK.read_text(encoding="utf-8").split()[0]
        ctx.results.append(Result("thresholds_locked", "must", "lock",
                                  "thresholds.yaml unchanged since the human lock", locked == ctx.thresholds_sha,
                                  "matches lock" if locked == ctx.thresholds_sha else
                                  "thresholds.yaml was modified after locking. Revert it, or re-lock deliberately."))

    lock_r = ctx.results[0]
    print(f"  {'PASS' if lock_r.ok else ('FAIL' if lock_r.level == 'must' else 'WARN'):4}  [{lock_r.level:6}] "
          f"{lock_r.id}: {lock_r.detail}")

    for c in checks:
        level = c.get("level", "must")
        fn = CHECKS.get(c["type"])
        t0 = time.time()
        if fn is None:
            r = Result(c["id"], level, c["type"], c.get("desc", ""), False, f"unknown check type {c['type']}")
        else:
            try:
                ok, detail = fn(c, ctx)
            except Exception as e:  # noqa: BLE001 — a crashing check is a failing check
                ok, detail = False, f"{type(e).__name__}: {e}"
            r = Result(c["id"], level, c["type"], c.get("desc", ""), bool(ok), detail)
        r.seconds = round(time.time() - t0, 2)
        ctx.results.append(r)
        mark = "PASS" if r.ok else ("FAIL" if level == "must" else "WARN")
        print(f"  {mark:4}  [{level:6}] {r.id}: {r.detail.splitlines()[0] if r.detail else ''}")

    verdict = verdict_of(ctx.results)
    write_reports(ctx, phase_cfg, verdict)
    print(f"\nVerdict: {verdict}")
    print(f"Report:  gates/reports/phase-{n}.md")
    if verdict == "FAIL":
        print("Do not start the next phase until every MUST check passes.")
    return 1 if verdict == "FAIL" else 0


def main():
    ap = argparse.ArgumentParser(description="UnTrap phase gate runner")
    ap.add_argument("--phase", type=str, help="phase id, e.g. 0, 1, 1b, 2")
    ap.add_argument("--dry", action="store_true", help="list checks without running them")
    ap.add_argument("--list", action="store_true", help="list all phases")
    ap.add_argument("--lock", action="store_true", help="HUMAN ONLY: freeze current thresholds.yaml")
    a = ap.parse_args()

    if a.lock:
        LOCK.write_text(f"{sha256(THRESHOLDS)}  locked {dt.datetime.now().astimezone().isoformat(timespec='seconds')}\n",
                        encoding="utf-8")
        print("thresholds.yaml locked. Commit gates/thresholds.lock.")
        return 0
    if a.list:
        cfg = load_cfg()
        phases = {str(k): v for k, v in cfg["phases"].items()}
        for k in sorted(phases, key=phase_key):
            p = phases[k]
            m = sum(1 for c in p.get("checks", []) if c.get("level", "must") == "must")
            print(f"Phase {k}: {p['name']}  ({m} must / {len(p.get('checks', [])) - m} should)")
        return 0
    if a.phase is None:
        ap.print_help()
        return 2
    return run_phase(a.phase, a.dry)


if __name__ == "__main__":
    sys.exit(main())
