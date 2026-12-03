#!/usr/bin/env bash
# Usage: build_docx.sh report.md report.docx
# Dollar signs in the report (costs such as $170/kVA) must NOT be read as TeX math,
# so the tex_math_dollars extension is switched off.
set -eu
in="$1"; out="$2"
command -v pandoc >/dev/null || { echo "pandoc not found; use the docx skill instead" >&2; exit 1; }
pandoc "$in" -f gfm-tex_math_dollars -t docx -o "$out" --toc --toc-depth=2 2>&1
[ -s "$out" ] && echo "wrote $out ($(wc -c <"$out") bytes)"
