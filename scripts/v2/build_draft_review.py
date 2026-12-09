# ruff: noqa: E501
"""CC-8 evaluation 1f: docs/v2/DRAFT_REVIEW.xlsx - the 3 golden drafts, one row per section, for a human to mark.

Run: python scripts/v2/build_draft_review.py
Content comes from the drafter itself (fictional inputs in tests/drafter_v2/fixtures.py), so it matches the golden
files. The reviewer columns are left EMPTY on purpose: this script never fills a verdict.
"""

from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app.kg.load import get_graph  # noqa: E402
from backend.app.v2.drafter import build_draft  # noqa: E402
from tests.drafter_v2.fixtures import TYPES, request  # noqa: E402

OUT = ROOT / "docs" / "v2" / "DRAFT_REVIEW.xlsx"
HEAD = ["Draft type", "#", "Section heading", "Text (as generated)", "Legal ids cited",
        "Verdict (correct / unclear / wrong)", "Reviewer note"]


def main() -> None:
    kg = get_graph()
    wb = Workbook()
    ws = wb.active
    ws.title = "Review"
    ws.append(["Fictional inputs only (SAMPLE USER, Example Platform Pvt Ltd). Mark each section in column F; add a note in G. "
               "Not legal advice."])
    ws.append(HEAD)
    for c in ws[2]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDE6F0")
    for t in TYPES:
        d = build_draft(kg, request(t))
        for i, s in enumerate(d["sections"], 1):
            ws.append([t, i, s["heading"], s["body"], ", ".join(s["citation_ids"]), None, None])
    n = ws.max_row
    dv = DataValidation(type="list", formula1='"correct,unclear,wrong"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"F3:F{n}")
    for col, w in zip("ABCDEFG", (24, 5, 30, 90, 36, 22, 40), strict=True):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=3, max_row=n):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A3"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(f"{n - 2} section rows -> {OUT}")


if __name__ == "__main__":
    main()
