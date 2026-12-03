#!/usr/bin/env python3
"""Extract a thesis (PDF/DOCX/MD/TXT) to text, per page and per chapter.

Usage: python extract_thesis.py <file> --out <dir>

Writes into <dir>:
  full.txt       whole text; PDF pages are separated by form feed (\\f) so the audit scripts
                 can report page numbers
  pages/pNNN.txt one file per PDF page (NNN = PDF page index, not the printed page number)
  NN-<slug>.txt  one file per detected chapter
  index.json     chapter title, file, first/last PDF page, word count

Chapter detection is heuristic. Table-of-contents lines (ending in a page number or dot
leaders) and sentences that merely start with the word "Appendix" are ignored.
ALWAYS read index.json and fix it by hand if it looks wrong.

LIMITS you must remember when reviewing from this output (plain-text extraction):
  * symbols such as check marks and crosses in tables can be dropped or merged
  * equations and subscripts are garbled; table columns lose alignment; figures are absent
  * Anything you want to assert about a table, an equation or a figure must be confirmed
    by rendering the page: bash scripts/render_page.sh <pdf> <page> [dpi]
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

HEAD = re.compile(
    r"^\s*(?:chapter|ch\.?|الفصل|باب)\s*(?:\d+|[ivxlc]+|one|two|three|four|five|six|seven|eight|nine|ten)\b.*$"
    r"|^\s*(?:abstract|introduction|literature review|conclusions?|references|bibliography|المقدمة|الخلاصة|المراجع)\s*$"
    r"|^\s*appendix\s+[A-Z0-9]{1,2}\b[^.]{0,70}$",
    re.IGNORECASE,
)
TOC_LINE = re.compile(r"(\.{3,}|\s{3,}[ivxlc\d]{1,5}\s*$)", re.IGNORECASE)


def read(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".pdf":
        r = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"pdftotext failed: {r.stderr[:200]}")
        return r.stdout
    if ext == ".docx":
        try:
            import docx
        except ImportError:
            sys.exit("python-docx missing: pip install python-docx --break-system-packages")
        d = docx.Document(str(path))
        out = []
        for p in d.paragraphs:
            t = p.text.strip()
            if not t:
                continue
            if p.style is not None and p.style.name.lower().startswith(("heading 1", "title")):
                t = "\n" + t
            out.append(t)
        for tb in d.tables:
            for row in tb.rows:
                out.append(" | ".join(c.text.strip() for c in row.cells))
        return "\n".join(out)
    return path.read_text(errors="replace")


def line_pages(lines):
    """PDF page (1-based) of every line, using form feeds."""
    pages, p = [], 1
    for l in lines:
        pages.append(p)
        p += l.count("\f")
    return pages


def is_heading(lines, i):
    l = lines[i].replace("\f", "")
    if not HEAD.match(l) or len(l.strip()) >= 100 or TOC_LINE.search(l):
        return False
    m = re.match(r"^\s*(?:chapter|ch\.?)\s*(?:\d+|[ivxlc]+|one|two|three|four|five|six|seven|eight|nine|ten)\b[\s:.\-\u2013\u2014]*(\S?)", l, re.I)
    if m and m.group(1) and m.group(1).islower():
        return False                     # "Chapter 2 presents ..." is a sentence, not a heading
    # a wrapped TOC entry: page number on one of the next two non-empty lines
    nxt = [x for x in lines[i + 1:i + 6] if x.strip()][:2]
    if any(re.search(r"\s{3,}\d{1,3}\s*$", x) for x in nxt):
        return False
    return True


def split(lines):
    idx = [i for i in range(len(lines)) if is_heading(lines, i)]
    keep = []
    for n, i in enumerate(idx):
        end = idx[n + 1] if n + 1 < len(idx) else len(lines)
        if sum(len(x.split()) for x in lines[i:end]) > 150:
            keep.append(i)
    if not keep:
        return [("full-text", 0, len(lines))]
    chunks = []
    if keep[0] > 0 and sum(len(x.split()) for x in lines[: keep[0]]) > 150:
        chunks.append(("front-matter", 0, keep[0]))
    for n, i in enumerate(keep):
        end = keep[n + 1] if n + 1 < len(keep) else len(lines)
        chunks.append((re.sub(r"\s+", " ", lines[i].replace("\f", "")).strip(), i, end))
    return chunks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    src, out = Path(a.file), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "pages").mkdir(exist_ok=True)
    text = read(src)
    (out / "full.txt").write_text(text)
    for n, pg in enumerate(text.split("\f"), 1):
        if pg.strip():
            (out / "pages" / f"p{n:03d}.txt").write_text(pg)
    lines = text.split("\n")
    pages = line_pages(lines)
    index = []
    for n, (title, s, e) in enumerate(split(lines), 1):
        body = "\n".join(lines[s:e])
        slug = re.sub(r"[^\w]+", "-", title.lower(), flags=re.UNICODE).strip("-")[:40] or "section"
        fn = f"{n:02d}-{slug}.txt"
        (out / fn).write_text(body)
        index.append({"n": n, "title": title, "file": fn, "first_pdf_page": pages[s],
                      "last_pdf_page": pages[min(e, len(lines)) - 1], "words": len(body.split())})
    (out / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False))
    npages = text.count("\f") + 1
    print(f"{len(text.split())} words, {npages} PDF pages, {len(index)} sections -> {out}")
    for e in index:
        print(f"  {e['n']:02d} p{e['first_pdf_page']:>3}-{e['last_pdf_page']:<3} {e['words']:>7}w  {e['title'][:70]}")
    print("Check index.json; printed page numbers differ from PDF pages by the front-matter offset.")


if __name__ == "__main__":
    main()
