# ruff: noqa: E501
"""Polite downloader for official government sources (CC-3).

Rules enforced here (docs/v2/SOURCES_V2.md, AGENT_RULES_V2.md section 4):
- at most 1 request per second, a generic identifiable user agent, no logins, no retries;
- reads each host's robots.txt once and refuses disallowed paths;
- a 401/403/418/429 response (bot protection) marks the host *manual-only* for this run: we stop
  and the human downloads by hand. We never try to get around it;
- hosts in MANUAL_ONLY are never contacted (interactive search portals, sites that block bots);
- every request is logged to `data/catalogs/fetch_log.jsonl` (tracked) with source_url, retrieved_on,
  sha256, HTTP status, final URL, content type and size.

Usage:
    python scripts/v2/fetch_official.py URL --dest legal/sources/raw [--name file.pdf]
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from urllib import robotparser
from urllib.parse import urlparse

USER_AGENT = "LexGuardResearch/0.1 (academic project; one request per second)"
MIN_INTERVAL_S = 1.0
BLOCK_STATUSES = {401, 403, 418, 429}

# Hosts we never fetch automatically: interactive search portals, or hosts that block automated
# clients (observed 403/418 on robots.txt on 2026-12-02). The human downloads from these.
MANUAL_ONLY = {
    "indiacode.nic.in", "www.indiacode.nic.in",
    "www.meity.gov.in", "meity.gov.in",
    "www.rbi.org.in", "rbi.org.in", "rbidocs.rbi.org.in",
    "egazette.gov.in", "www.egazette.gov.in",
    "e-jagriti.gov.in", "confonet.nic.in", "ncdrc.nic.in",
    "main.sci.gov.in", "api.sci.gov.in", "www.sci.gov.in", "sci.gov.in",
    "judgments.ecourts.gov.in", "ecourts.gov.in", "indiankanoon.org",
}

ROOT = Path(__file__).resolve().parent.parent.parent
FETCH_LOG = ROOT / "data" / "catalogs" / "fetch_log.jsonl"

_robots: dict[str, robotparser.RobotFileParser | None] = {}
_blocked: set[str] = set()
_last_request = 0.0


class Refused(Exception):
    """The fetch was not attempted or was stopped on purpose; the message says why."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _wait() -> None:
    global _last_request
    delta = time.monotonic() - _last_request
    if delta < MIN_INTERVAL_S:
        time.sleep(MIN_INTERVAL_S - delta)
    _last_request = time.monotonic()


def _http(url: str, timeout: float = 30.0) -> tuple[int, bytes, str, str]:
    """One GET. Returns (status, body, content_type, final_url). Never raises on HTTP errors."""
    _wait()
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 (https official hosts only)
            return r.status, r.read(), r.headers.get("Content-Type", ""), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, b"", e.headers.get("Content-Type", "") if e.headers else "", url
    except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError):
        return 0, b"", "", url  # network failure or truncated download: recorded as status 0, never retried


def check_policy(url: str) -> None:
    """Raise Refused if this URL must not be fetched automatically."""
    p = urlparse(url)
    if p.scheme != "https":
        raise Refused("only https URLs are fetched")
    host = p.netloc.lower()
    if host in MANUAL_ONLY:
        raise Refused(f"{host} is manual-only (search portal or blocks automated clients): download by hand")
    if host in _blocked:
        raise Refused(f"{host} blocked an earlier request in this run: download by hand")
    if host not in _robots:
        status, body, _, _ = _http(f"https://{host}/robots.txt", timeout=15)
        if status in BLOCK_STATUSES:
            _blocked.add(host)
            raise Refused(f"{host} refused robots.txt (HTTP {status}): treated as manual-only")
        rp = robotparser.RobotFileParser()
        if status == 200 and body:
            rp.parse(body.decode("utf-8", errors="ignore").splitlines())
            _robots[host] = rp
        else:  # 404 etc.: no robots file means no restrictions
            _robots[host] = None
    rp = _robots[host]
    if rp is not None and not rp.can_fetch(USER_AGENT, url):
        raise Refused(f"robots.txt of {host} disallows {p.path}")


def fetch(url: str, dest_dir: Path, name: str | None = None) -> dict[str, object]:
    """Download one URL politely. Returns the log record. Raises Refused when not allowed/blocked."""
    check_policy(url)
    status, body, ctype, final_url = _http(url)
    host = urlparse(url).netloc.lower()
    if status in BLOCK_STATUSES:
        _blocked.add(host)
        raise Refused(f"{host} answered HTTP {status}: stopping, download by hand")
    record: dict[str, object] = {
        "source_url": url, "final_url": final_url, "retrieved_on": date.today().isoformat(),
        "http_status": status, "content_type": ctype, "bytes": len(body),
        "sha256": sha256_bytes(body) if body else None, "file": None,
    }
    if status == 200 and body:
        dest_dir.mkdir(parents=True, exist_ok=True)
        fname = name or (Path(urlparse(final_url).path).name or "download.bin")
        (dest_dir / fname).write_bytes(body)
        record["file"] = fname
    FETCH_LOG.parent.mkdir(parents=True, exist_ok=True)
    with FETCH_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    return record


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--dest", required=True, type=Path)
    ap.add_argument("--name")
    args = ap.parse_args()
    try:
        rec = fetch(args.url, args.dest, args.name)
    except Refused as why:
        print(f"REFUSED: {why}")
        return 2
    print(json.dumps(rec, indent=2))
    return 0 if rec["http_status"] == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
