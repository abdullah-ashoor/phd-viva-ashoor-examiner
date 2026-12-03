#!/usr/bin/env bash
# Render one or more PDF pages to PNG so tables, equations and figures can be checked by eye.
# Usage: render_page.sh <file.pdf> <first_page> [last_page] [dpi]
# Output: /tmp/pages/pg-<N>.png  (then view with the Read tool)
# Why: text extraction drops check/cross marks, garbles equations and merges table cells.
# Never assert a table cell, an equation or a figure feature from extracted text alone.
set -eu
pdf="$1"; first="$2"; last="${3:-$2}"; dpi="${4:-80}"
command -v pdftoppm >/dev/null || { echo "pdftoppm (poppler) not found" >&2; exit 1; }
mkdir -p /tmp/pages
pdftoppm -f "$first" -l "$last" -r "$dpi" -png "$pdf" /tmp/pages/pg
ls /tmp/pages/pg-* | tail -n $((last-first+1))
