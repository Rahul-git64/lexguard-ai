# ruff: noqa: E501
"""Deterministic guidance for one finding, built only from the knowledge graph (DESIGN section 1f). No LLM.

- laws: Provision nodes linked to the clause type by MAY_ENGAGE (LawRef.statute_id carries the Provision id;
  LawRef.verified is the node's `verified` value).
- possible_actions: forums reached from those provisions by ENFORCED_IN. The edge's value_limit and
  claim_value_inr pick the Commission level; without a claim value every level is listed with
  "depends on the amount". Deadlines come from SUBJECT_TO edges, remedies from CAN_ORDER edges.
- if_signed: the clause type's templates, switched by `signed`.
- related_guidelines: dark patterns linked by RELATED_TO. They are labelled "related guideline — pending
  check" while the link is a proposal or the node is unverified, and are never presented as settled law.
- related_case_ids: only cases whose status is "verified".
- A clause type with no law edges returns laws: [] and an honest note, never filler.
"""

from __future__ import annotations

import re

from backend.app.api.v2.mapping import DISCLAIMER
from backend.app.kg.load import KnowledgeGraph

NO_LAW_NOTE = "We haven't collected the law text for this yet. The steps below are general consumer steps."
PENDING_LABEL = "related guideline — pending check"
REF = re.compile(r"\[([A-Za-z0-9][A-Za-z0-9_.:-]+)\]")
LEVEL_ORDER = {"district": 0, "state": 1, "national": 2, "n/a": 3}


def _inr(amount: float) -> str:
    if amount >= 10_000_000:
        v = amount / 10_000_000
        return f"₹{v:g} crore"
    if amount >= 100_000:
        v = amount / 100_000
        return f"₹{v:g} lakh"
    return f"₹{amount:,.0f}"


def band_text(limit: dict) -> str:
    gt, lte = limit.get("gt_inr"), limit.get("lte_inr")
    if gt is not None and lte is not None:
        text = f"above {_inr(gt)} and up to {_inr(lte)}"
    elif lte is not None:
        text = f"up to {_inr(lte)}"
    elif gt is not None:
        text = f"above {_inr(gt)}"
    else:
        text = "any amount"
    return f"{text} [{limit['provision_id']}]"


def in_band(limit: dict | None, value: float) -> bool:
    if not limit:
        return True
    gt, lte = limit.get("gt_inr"), limit.get("lte_inr")
    return (gt is None or value > gt) and (lte is None or value <= lte)


def _state_ok(edge: dict, state: str | None) -> bool:
    cond_state = (edge.get("conditions") or {}).get("state")
    if not cond_state:
        return True
    return bool(state) and cond_state.strip().lower() == state.strip().lower()


def _verified(item: dict) -> str:
    return (item.get("provenance") or {}).get("verified", "pending")


def _usable(kg: KnowledgeGraph, lines: list[str]) -> list[str]:
    """Drop template lines that cite a node a reviewer rejected (or that no longer exists)."""
    return [t for t in lines if all(r in kg.nodes for r in REF.findall(t))]


def _strip_missing(kg: KnowledgeGraph, text: str) -> str:
    """Remove [ID] markers of nodes that are gone from a forum's own text (the sentence itself is kept)."""
    return re.sub(r"\s*\[([A-Za-z0-9][A-Za-z0-9_.:-]+)\]", lambda m: m.group(0) if m.group(1) in kg.nodes else "", text)


def _templates(kg: KnowledgeGraph, ct: dict | None) -> tuple[dict, str | None]:
    if ct is None or ct.get("fallback"):
        return kg.general_templates, kg.general_templates.get("note")
    return ct, None


def engaged_provisions(kg: KnowledgeGraph, clause_type: str, state: str | None = None) -> list[dict]:
    """Provision nodes linked to a clause type by MAY_ENGAGE (shared by guidance and the drafter)."""
    if kg.nodes.get(clause_type, {}).get("type") != "ClauseType":
        return []
    return [p for e, p in kg.targets(clause_type, "MAY_ENGAGE") if _state_ok(e, state)]


def select_forums(kg: KnowledgeGraph, provisions: list[dict], claim_value_inr: float | None = None,
                  state: str | None = None) -> dict[str, list[dict]]:
    """Forum id -> the ENFORCED_IN edges that reach it from `provisions`. With a claim value, only forums whose
    edge value band (from the quoted Rules / Act) contains it; without one, every level. Shared by guidance and
    the drafter, so the Commission level is chosen in one place."""
    by_forum: dict[str, list[dict]] = {}
    for p in provisions:
        for e, forum in kg.targets(p["id"], "ENFORCED_IN"):
            if not _state_ok(e, state):
                continue
            if claim_value_inr is not None and not in_band(e.get("value_limit"), claim_value_inr):
                continue
            by_forum.setdefault(forum["id"], []).append(e)
    return dict(sorted(by_forum.items(), key=lambda kv: (LEVEL_ORDER.get(kg.nodes[kv[0]]["level"], 9), kv[0])))


def build_guidance(kg: KnowledgeGraph, finding: dict, signed: str = "unsure", state: str | None = None,
                   claim_value_inr: float | None = None) -> dict:
    ct_id = finding.get("clause_type", "")
    ct = kg.nodes.get(ct_id) if kg.nodes.get(ct_id, {}).get("type") == "ClauseType" else None
    tpl, tpl_note = _templates(kg, ct)

    # ---- laws
    provisions = engaged_provisions(kg, ct_id, state)
    laws = []
    for p in provisions:
        statute = kg.nodes[p["statute_id"]]
        laws.append({"statute_id": p["id"], "name": statute["name"], "provision": f"{p['ref']} - {p['title']}",
                     "plain_english": p["plain_english"], "source_url": p["provenance"]["source_url"],
                     "verified": _verified(p)})

    # ---- forums and actions
    by_forum = select_forums(kg, provisions, claim_value_inr, state)
    actions = []
    for fid in by_forum:
        forum = kg.nodes[fid]
        bands = sorted({band_text(e["value_limit"]) for e in by_forum[fid] if e.get("value_limit")})
        how = _strip_missing(kg, forum.get("how_to_file", ""))
        if bands and claim_value_inr is None:
            how += f" Which Commission depends on the amount: this one hears claims {'; '.join(bands)}."
        elif bands:
            how += f" For a claim of {_inr(claim_value_inr)} this is the matching level ({'; '.join(bands)})."
        action: dict = {
            "action": "File a consumer complaint" if forum["forum_type"] == "consumer_commission" else "Report the practice to the authorities",
            "forum_id": fid, "forum_name": forum["name"], "how_to_file": how, "steps": list(forum.get("steps", [])),
        }
        if forum.get("link"):
            action["link"] = forum["link"]
        if forum.get("cost_note"):
            action["cost_note"] = _strip_missing(kg, forum["cost_note"])
        deadlines = kg.targets(fid, "SUBJECT_TO")
        if deadlines:
            dl = deadlines[0][1]
            action["deadline"] = dl["description"]
            action["deadline_provision_id"] = dl["provision_id"]
        remedies = [{"remedy_id": r["id"], "name": r["name"], "plain_english": r["plain_english"], "verified": _verified(r)}
                    for _, r in kg.targets(fid, "CAN_ORDER")]
        if remedies:
            action["remedies"] = remedies
        actions.append(action)

    # ---- if signed
    sig = tpl.get("if_signed") or {}
    if signed == "not_yet":
        if_signed = {"immediate_steps": _usable(kg, tpl.get("before_signing", [])), "evidence_to_keep": _usable(kg, sig.get("evidence_to_keep", []))}
    else:
        if_signed = {"immediate_steps": _usable(kg, sig.get("immediate_steps", [])), "evidence_to_keep": _usable(kg, sig.get("evidence_to_keep", []))}
        cba_ids = sig.get("can_be_avoided_provision_ids") or []
        if sig.get("can_be_avoided") and all(i in kg.nodes for i in cba_ids) and _usable(kg, [sig["can_be_avoided"]]):
            if_signed["can_be_avoided"] = sig["can_be_avoided"]

    # ---- related guidelines (dark patterns) and cases
    related = []
    for e, dp in kg.sources(ct_id, "RELATED_TO"):
        pending = e.get("status") != "confirmed" or _verified(dp) == "pending"
        related.append({"dark_pattern_id": dp["id"], "name": dp["name"], "annexure_ref": dp["annexure_ref"],
                        "definition": dp["definition"], "source_url": dp["provenance"]["source_url"],
                        "verified": _verified(dp), "label": PENDING_LABEL if pending else "related guideline"})
    related_dp = {r["dark_pattern_id"] for r in related}
    case_ids = sorted(c["case_id"] for c in kg.cases if c["status"] == "verified"
                      and (ct_id in c["clause_types"] or related_dp & set(c["dark_patterns"])))

    # ---- references used in the text
    steps, tips = _usable(kg, tpl.get("steps", [])), _usable(kg, tpl.get("negotiation_tips", []))
    texts = [a["how_to_file"] for a in actions] + [a.get("cost_note", "") for a in actions] + steps \
        + if_signed.get("immediate_steps", []) + [if_signed.get("can_be_avoided", "")] + tips
    refs = []
    for rid in dict.fromkeys(m for t in texts for m in REF.findall(t)):
        n = kg.nodes.get(rid)
        if n is not None:
            refs.append({"id": rid, "title": n.get("title") or n.get("name") or n.get("description", ""),
                         "source_url": (n.get("provenance") or {}).get("source_url", ""), "verified": _verified(n)})

    notes = [x for x in ((NO_LAW_NOTE if not laws else None), tpl_note) if x]
    out: dict = {
        "finding_id": finding.get("finding_id", ""),
        "laws": laws, "possible_actions": actions, "if_signed": if_signed,
        "negotiation_tips": tips,
        "related_case_ids": case_ids, "disclaimer": DISCLAIMER, "stub": False,
        "steps": steps, "related_guidelines": related, "references": refs,
        "kg_version": kg.version,
    }
    if signed in ("unsure", "not_yet"):  # contract: shown when signed = unsure / not_yet
        out["before_signing"] = _usable(kg, tpl.get("before_signing", []))
    if notes:
        out["note"] = " ".join(notes)
    return out
