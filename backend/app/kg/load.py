# ruff: noqa: E501
"""Load legal/kg/v1/*.yaml into an in-memory graph, with fail-fast checks (DESIGN section 1a).

Checks at load time (no jsonschema needed at runtime; full schema + quote checks are in scripts/v2/kg_lint.py):
- every node has a unique id; every edge points to existing nodes;
- every legal node and every MAY_ENGAGE / ENFORCED_IN / CAN_ORDER / SUBJECT_TO edge has provenance with a
  source_url and a quote;
- every [NODE-ID] reference inside a clause-type template exists;
- items a reviewer rejected (provenance.rejected) are dropped, with the edges that touch them.
Cases come from data/cases/*/meta.json (only their status, clause_types and dark_patterns are used here).
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
KG_DIR = ROOT / "legal" / "kg" / "v1"
VERSION_FILE = ROOT / "legal" / "kg" / "VERSION"
CASES_DIR = ROOT / "data" / "cases"
LEGAL_TYPES = {"Statute", "Provision", "Regulator", "Forum", "Deadline", "Remedy", "DarkPattern"}
LEGAL_EDGES = {"MAY_ENGAGE", "ENFORCED_IN", "CAN_ORDER", "SUBJECT_TO"}
REF = re.compile(r"\[([A-Za-z0-9][A-Za-z0-9_.:-]+)\]")


class KGError(ValueError):
    """The knowledge graph is inconsistent; the message names the problem."""


@dataclass
class KnowledgeGraph:
    version: str
    nodes: dict[str, dict] = field(default_factory=dict)
    edges: list[dict] = field(default_factory=list)
    out: dict[tuple[str, str], list[dict]] = field(default_factory=lambda: defaultdict(list))
    inn: dict[tuple[str, str], list[dict]] = field(default_factory=lambda: defaultdict(list))
    general_templates: dict = field(default_factory=dict)
    cases: list[dict] = field(default_factory=list)
    rejected: set[str] = field(default_factory=set)

    def of_type(self, ntype: str) -> list[dict]:
        return [n for n in self.nodes.values() if n["type"] == ntype]

    def targets(self, src: str, rel: str) -> list[tuple[dict, dict]]:
        """(edge, target node) pairs for edges src -rel-> *."""
        return [(e, self.nodes[e["to"]]) for e in self.out.get((src, rel), [])]

    def sources(self, dst: str, rel: str) -> list[tuple[dict, dict]]:
        return [(e, self.nodes[e["from"]]) for e in self.inn.get((dst, rel), [])]


def _rejected(item: dict) -> bool:
    return bool((item.get("provenance") or {}).get("rejected"))


def _template_refs(ct: dict) -> list[str]:
    texts: list[str] = []
    for key in ("steps", "before_signing", "negotiation_tips"):
        texts += ct.get(key, []) or []
    sig = ct.get("if_signed") or {}
    texts += (sig.get("immediate_steps") or []) + (sig.get("evidence_to_keep") or []) + [sig.get("can_be_avoided") or ""]
    return [m for t in texts for m in REF.findall(t)] + list(sig.get("can_be_avoided_provision_ids") or [])


def load_graph(kg_dir: Path = KG_DIR, cases_dir: Path = CASES_DIR, version_file: Path = VERSION_FILE) -> KnowledgeGraph:
    version = version_file.read_text(encoding="utf-8").strip() if version_file.exists() else "unknown"
    kg = KnowledgeGraph(version=version)
    raw_edges: list[dict] = []
    for path in sorted(kg_dir.glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if doc.get("kg_version") and doc["kg_version"] != version:
            raise KGError(f"{path.name}: kg_version {doc['kg_version']} differs from VERSION {version}")
        if doc.get("general_templates"):
            kg.general_templates = doc["general_templates"]
        for n in doc.get("nodes", []):
            if n["id"] in kg.nodes:
                raise KGError(f"duplicate node id {n['id']} ({path.name})")
            if n["type"] in LEGAL_TYPES:
                prov = n.get("provenance") or {}
                if not prov.get("source_url") or not prov.get("quote"):
                    raise KGError(f"{n['id']}: legal node without source_url and quote")
            if _rejected(n):
                kg.rejected.add(n["id"])
            else:
                kg.nodes[n["id"]] = n
        raw_edges += doc.get("edges", [])
    for e in raw_edges:
        if e["rel"] in LEGAL_EDGES:
            prov = e.get("provenance") or {}
            if not prov.get("source_url") or not prov.get("quote"):
                raise KGError(f"{e['from']} -{e['rel']}-> {e['to']}: legal edge without source_url and quote")
        if _rejected(e) or (e["rel"] == "RELATED_TO" and e.get("status") == "rejected"):
            continue
        if e["from"] not in kg.nodes or e["to"] not in kg.nodes:
            # an edge touching a node a reviewer rejected is dropped; otherwise it is a real error
            if e["from"] in kg.rejected or e["to"] in kg.rejected:
                continue
            raise KGError(f"dangling edge {e['from']} -{e['rel']}-> {e['to']}")
        kg.edges.append(e)
        kg.out[(e["from"], e["rel"])].append(e)
        kg.inn[(e["to"], e["rel"])].append(e)
    for ct in kg.of_type("ClauseType"):
        missing = [r for r in _template_refs(ct) if r not in kg.nodes and r not in kg.rejected]
        if missing:
            raise KGError(f"clause type {ct['id']}: template refers to unknown node(s) {missing}")
    missing = [r for r in _template_refs(kg.general_templates) if r not in kg.nodes and r not in kg.rejected]
    if missing:
        raise KGError(f"general templates refer to unknown node(s) {missing}")
    if cases_dir.exists():
        for meta_path in sorted(cases_dir.glob("*/meta.json")):
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            kg.cases.append({"case_id": meta["case_id"], "status": meta.get("status"),
                             "clause_types": meta.get("clause_types", []), "dark_patterns": meta.get("dark_patterns", [])})
    return kg


@lru_cache(maxsize=1)
def get_graph() -> KnowledgeGraph:
    return load_graph()
