# ruff: noqa: E501
"""Extract plain text from an original PDF/HTML into `text.txt` + `extraction.json` (CC-3).

PyMuPDF text layer first; OCR only when there is no text layer, and that is recorded.
Usage:  python scripts/v2/extract_case_text.py <original-file> <out-dir>
"""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

NO_TEXT_LAYER_CHARS = 40


class _Strip(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list) -> None:  # noqa: ARG002
        if tag in ("script", "style"):
            self._skip += 1
        if tag in ("p", "br", "div", "li", "tr", "h1", "h2", "h3", "h4"):
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.parts.append(data)


def extract(original: Path) -> tuple[str, dict[str, object]]:
    suffix = original.suffix.lower()
    if suffix == ".pdf":
        import fitz  # PyMuPDF

        doc = fitz.open(original)
        pages = [p.get_text("text") for p in doc]
        text = "\n".join(pages)
        info: dict[str, object] = {"extractor": f"PyMuPDF {fitz.VersionBind}", "pages": len(pages), "ocr_used": False}
        if len(text.strip()) < NO_TEXT_LAYER_CHARS:
            from backend.app.lexguard import _ocr

            text = "\n".join(_ocr(p.get_pixmap(dpi=200).tobytes("png")) for p in doc)
            info.update(ocr_used=True, extractor="pytesseract (no text layer)")
    elif suffix in (".html", ".htm"):
        s = _Strip()
        s.feed(original.read_text(encoding="utf-8", errors="ignore"))
        text = "".join(s.parts)
        info = {"extractor": "html.parser", "pages": 1, "ocr_used": False}
    else:
        raise SystemExit(f"unsupported file type: {suffix}")
    text = re.sub(r"[ \t]+", " ", text.replace("\r", ""))
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    info["chars"] = len(text)
    return text, info


def write_outputs(original: Path, out_dir: Path) -> dict[str, object]:
    text, info = extract(original)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "text.txt").write_text(text, encoding="utf-8", newline="\n")
    (out_dir / "extraction.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    return info


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(json.dumps(write_outputs(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))
