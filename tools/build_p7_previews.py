#!/usr/bin/env python3
"""Render preview images for Project 7 from the built deliverables. Pages are found by their text."""
import sys
import tempfile
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
import doc_template as T

P7 = T.ROOT / "07-business-continuity-incident-response"
DELIVER, PREVIEWS = P7 / "deliverables", P7 / "previews"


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
    bia = DELIVER / "ORV-BCM-001-Business-Impact-Analysis.pdf"
    save_page(bia, "Impact over time", "bia-impact.png", 110)
    save_page(bia, "Recovery capability", "bia-recovery.png", 110)
    save_page(DELIVER / "ORV-IR-002-Ransomware-Playbook.pdf", "The first hour", "playbook-first-hour.png", 110)
    save_page(DELIVER / "ORV-IR-003-Cloud-Credential-Compromise-Playbook.pdf", "Think like the attacker", "playbook-attacker-view.png", 110)
    save_page(DELIVER / "ORV-IR-004-Regulatory-Notification-Matrix.pdf", "Notification matrix", "notification-matrix.png", 120)
    save_page(DELIVER / "ORV-EX-001-Tabletop-Exercise-Pack.pdf", "Timed injects", "exercise-injects.png", 110)
    save_page(DELIVER / "ORV-EX-002-After-Action-Report.pdf", "Results against objectives", "after-action-results.png", 110)
    save_page(DELIVER / "ORV-IR-001-Incident-Response-Plan.pdf", "Decision rights", "incident-plan-decisions.png", 110)
    workbook = T.to_pdf(DELIVER / "Orvanta-Continuity-and-Incident-Workbook.xlsx", Path(tempfile.mkdtemp()))
    save_page(workbook, "Recovery gaps across all scenarios", "workbook-dashboard.png", 110)
    print("Previews:", sorted(p.name for p in PREVIEWS.glob("*.png")))


if __name__ == "__main__":
    main()
