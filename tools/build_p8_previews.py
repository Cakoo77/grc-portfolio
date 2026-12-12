#!/usr/bin/env python3
"""Render preview images for Project 8 from the built deliverables. Pages are found by their text."""
import shutil
import sys
import tempfile
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
import doc_template as T

P8 = T.ROOT / "08-unified-control-framework"
DELIVER, PREVIEWS = P8 / "deliverables", P8 / "previews"


def save_page(pdf, marker, name, dpi):
    doc = pymupdf.open(pdf)
    hits = [page for page in doc if marker in page.get_text() and "Contents" not in page.get_text()]
    if not hits:
        raise ValueError(f"No page containing {marker!r} in {pdf}")
    hits[0].get_pixmap(dpi=dpi).save(PREVIEWS / name)


def main():
    PREVIEWS.mkdir(exist_ok=True)
    for old in PREVIEWS.glob("*.png"):
        old.unlink()
    report = DELIVER / "ORV-UCF-001-Unified-Control-Framework-Report.pdf"
    save_page(report, "Decisions needed", "report-summary.png", 110)
    save_page(report, "Coverage by framework", "report-coverage.png", 110)
    save_page(report, "Where the controls sit", "report-domains.png", 110)
    save_page(report, "Requirements with a gap", "report-gaps.png", 110)
    save_page(report, "Appendix A: control library", "control-library.png", 120)
    workbook = T.to_pdf(DELIVER / "Orvanta-Unified-Control-Framework.xlsx", Path(tempfile.mkdtemp()))
    save_page(workbook, "Testing effort avoided", "workbook-dashboard.png", 110)
    for chart in ("coverage.png", "evidence_reuse.png"):
        shutil.copy(P8 / "output" / chart, PREVIEWS / f"chart-{chart.replace('_', '-')}")
    print("Previews:", sorted(p.name for p in PREVIEWS.glob("*.png")))


if __name__ == "__main__":
    main()
