# ruff: noqa: E501
"""Collect official material that automated clients are allowed to fetch (CC-3).

Subcommands
  catalog                 list every CCPA order (title, date, link) -> data/catalogs/ccpa_orders_catalog.json
  orders  --sr 78,53,...  download the chosen CCPA orders into data/inbox/ and add manifest rows
  instruments             download Acts / Rules / Guidelines from consumeraffairs.gov.in into data/inbox/

Everything goes through scripts/v2/fetch_official.py (1 request/s, robots.txt, stops on blocks).
Afterwards run  python -m scripts.v2.ingest_manual  to move files to their final folders.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote

from scripts.v2.fetch_official import Refused, fetch

ROOT = Path(__file__).resolve().parent.parent.parent
CCPA_BASE = "https://ccpa.doca.gov.in/"
CATALOG = ROOT / "data" / "catalogs" / "ccpa_orders_catalog.json"
INBOX = ROOT / "data" / "inbox"
RAW_PAGES = ROOT / "data" / "catalogs" / "raw_pages"  # git-ignored copies of listing pages

# case_id slugs for the orders we collect first (serial number in the CCPA list -> slug)
ORDER_SLUGS = {
    78: "axelia-pharmeasy", 53: "physicswallah", 56: "mcafee", 73: "zepto", 3: "ola-ani-technologies",
    33: "roppen-rapido", 85: "rapido", 31: "namma-yatri", 46: "dark-pattern-2026-07", 96: "bookmyshow",
    105: "swiggy", 106: "zomato", 70: "meta-facebook-marketplace", 15: "agoda", 39: "pavitra-rishta",
    155: "unacademy", 119: "indigo-interglobe", 77: "jiomart", 76: "talk-pro", 81: "enroots-horizon",
    91: "flinto-learning", 84: "firstcry", 135: "makemytrip", 128: "google-gpay", 12: "amazon-inflated-price",
    13: "flipkart-inflated-price",
}

# (url, saved name, instrument, current_version, note) - consumeraffairs.gov.in "Acts and Rules" page
CA = "https://consumeraffairs.gov.in/public/upload/files/"
INSTRUMENTS = [
    (CA + "CP%20Act%202019_1732700731.pdf", "consumer_protection_act_2019.pdf",
     "Consumer Protection Act, 2019", "unknown", "C1"),
    (CA + "CP%20Act%202019-corrigendum_1732702741.pdf", "consumer_protection_act_2019_corrigendum.pdf",
     "Corrigendum to the Consumer Protection Act, 2019", "unknown", "C1"),
    (CA + "Act%20into%20force_1732702865.pdf", "cpa_2019_notification_coming_into_force.pdf",
     "Notification: Consumer Protection Act, 2019 coming into force", "unknown", "C1"),
    (CA + "E%20commerce%20rules_1732703966.pdf", "consumer_protection_ecommerce_rules_2020.pdf",
     "Consumer Protection (E-Commerce) Rules, 2020", "unknown", "C2"),
    (CA + "Corrigendum%20to%20e%20commerce%20rules_1732704181.pdf", "ecommerce_rules_2020_corrigendum.pdf",
     "Corrigendum to the Consumer Protection (E-Commerce) Rules, 2020", "unknown", "C2"),
    (CA + "Consumer%20Protection%20(E-Commerce)%20(Amendment)%20Rules,%202021_1732704241.pdf",
     "ecommerce_amendment_rules_2021.pdf", "Consumer Protection (E-Commerce) (Amendment) Rules, 2021",
     "unknown", "C2"),
    (CA + "E%20Commerce%20Amendment%20Rules%202026_1789127949.pdf", "ecommerce_amendment_rules_2026.pdf",
     "Consumer Protection (E-Commerce) (Amendment) Rules, 2026", "unknown", "C2"),
    (CA + "The%20Guidelines%20for%20Prevention%20and%20Regulation%20of%20Dark%20Patterns,%202023_1732707717.pdf",
     "ccpa_dark_patterns_guidelines_2023.pdf",
     "Guidelines for Prevention and Regulation of Dark Patterns, 2023", "unknown", "C3"),
    (CA + "232278_1732705029.pdf", "jurisdiction_rules_file_1.pdf",
     "Consumer Protection (Jurisdiction of the District Commission, the State Commission and the National "
     "Commission) Rules, 2021 (title read from the file text)", "unknown", "C4"),
    (CA + "Consumer%20Commission%20Rules%20&amp;%20General%20Rules_1732703661.pdf",
     "consumer_commission_rules_2020.pdf",
     "Consumer Protection (Consumer Disputes Redressal Commissions) Rules, 2020 and General Rules",
     "unknown", "C13"),
    (CA + "220667_1732707483.pdf", "consumer_commission_procedure_regulations_2020.pdf",
     "Consumer Protection (Consumer Commission Procedure) Regulations, 2020", "unknown", "C13"),
]


def _clean(s: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def cmd_catalog() -> None:
    rows: dict[str, dict[str, str]] = {}
    RAW_PAGES.mkdir(parents=True, exist_ok=True)
    for page in range(1, 31):
        url = f"{CCPA_BASE}ccpa-orders.php?page_no={page}"
        rec = fetch(url, RAW_PAGES, f"orders_p{page}.html")
        if rec["http_status"] != 200:
            break
        text = (RAW_PAGES / f"orders_p{page}.html").read_text(encoding="utf-8", errors="ignore")
        found = 0
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", text, re.S | re.I):
            cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S | re.I)
            link = re.findall(r"href=[\"']([^\"']*checkuploaddocs[^\"']*)[\"']", tr)
            if len(cells) >= 3 and link:
                rows[link[0]] = {"sr": _clean(cells[0]), "title": _clean(cells[1]), "date": _clean(cells[2]),
                                 "link": link[0], "page": str(page)}
                found += 1
        if not found:
            break
    CATALOG.parent.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(json.dumps({
        "source": CCPA_BASE + "ccpa-orders.php", "retrieved_on": date.today().isoformat(),
        "n_orders": len(rows), "orders": list(rows.values())}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"catalog: {len(rows)} orders -> {CATALOG.relative_to(ROOT)}")


def _manifest_add(row: dict[str, str]) -> None:
    INBOX.mkdir(parents=True, exist_ok=True)
    path = INBOX / "manifest.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline=""))) if path.exists() else []
    rows = [r for r in rows if r["filename"] != row["filename"]] + [row]
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["filename", "source_url", "retrieved_on", "kind", "notes"])
        w.writeheader()
        w.writerows(rows)


def cmd_orders(srs: list[int]) -> None:
    catalog = {int(o["sr"]): o for o in json.loads(CATALOG.read_text(encoding="utf-8"))["orders"]}
    for sr in srs:
        o = catalog.get(sr)
        if not o:
            print(f"sr {sr}: not in catalog")
            continue
        slug = ORDER_SLUGS.get(sr, f"sr{sr}")
        case_id = f"ccpa-{o['date'][:4]}-{slug}"
        name = f"{case_id}.pdf"
        if (ROOT / "data" / "cases" / case_id / "original.pdf").exists() or (INBOX / name).exists():
            print(f"sr {sr} {case_id}: already collected, skipped")
            continue
        # the listing gives a relative link; keep '&' and '=' as-is and encode nothing else
        url = CCPA_BASE + quote(o["link"], safe="/?&=:._-")
        try:
            rec = fetch(url, INBOX, name)
        except Refused as why:
            print(f"sr {sr}: REFUSED {why}")
            continue
        ok = (rec["http_status"] == 200 and rec["bytes"] and str(rec["content_type"]).startswith("application/pdf"))
        print(f"sr {sr} {case_id}: HTTP {rec['http_status']} {rec['content_type']} {rec['bytes']}B {'OK' if ok else 'NOT A PDF'}")
        if not ok:
            (INBOX / name).unlink(missing_ok=True)
            continue
        notes = (f"case_id={case_id}|title={o['title']}|forum=Central Consumer Protection Authority|"
                 f"forum_type=regulator_order|date={o['date']}|"
                 f"licence=Government publication on ccpa.doca.gov.in; site terms of use not yet confirmed by a human")
        _manifest_add({"filename": name, "source_url": url, "retrieved_on": str(rec["retrieved_on"]),
                       "kind": "case", "notes": notes})


def cmd_instruments() -> None:
    for url, name, instrument, current, tag in INSTRUMENTS:
        url = url.replace("&amp;", "&")
        if (INBOX / name).exists() or (ROOT / "legal" / "sources" / name).exists():
            print(f"{tag} {name}: already collected, skipped")
            continue
        try:
            rec = fetch(url, INBOX, name)
        except Refused as why:
            print(f"{name}: REFUSED {why}")
            continue
        ok = rec["http_status"] == 200 and rec["bytes"] and "pdf" in str(rec["content_type"]).lower()
        print(f"{tag} {name}: HTTP {rec['http_status']} {rec['content_type']} {rec['bytes']}B {'OK' if ok else 'FAILED'}")
        if not ok:
            (INBOX / name).unlink(missing_ok=True)
            continue
        _manifest_add({"filename": name, "source_url": url, "retrieved_on": str(rec["retrieved_on"]),
                       "kind": "statute",
                       "notes": f"instrument={instrument}|current_version={current}|"
                                "licence=Official publication on consumeraffairs.gov.in; site terms not yet confirmed"})


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("catalog")
    po = sub.add_parser("orders")
    po.add_argument("--sr", required=True, help="comma-separated serial numbers from the CCPA list")
    sub.add_parser("instruments")
    a = ap.parse_args()
    if a.cmd == "catalog":
        cmd_catalog()
    elif a.cmd == "orders":
        cmd_orders([int(x) for x in a.sr.split(",")])
    else:
        cmd_instruments()


if __name__ == "__main__":
    main()
