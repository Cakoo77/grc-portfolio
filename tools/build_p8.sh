#!/bin/bash
# Rebuild Project 8 from the mapping: CSV export, coverage tool, workbook.
set -euo pipefail
cd "$(dirname "$0")/.."
P=08-unified-control-framework
.venv/bin/python tools/p8_data.py
.venv/bin/python tools/ucf_coverage.py --data $P/data --out $P/output --html $P/dashboard/index.html
.venv/bin/python tools/build_p8_workbook.py
