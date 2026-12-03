#!/usr/bin/env python3
"""Cross-part numeric and structural audit of a thesis text.

Usage: python numeric_audit.py <full.txt> [--find REGEX ...] [--out audit_numbers.md]

Input is full.txt from extract_thesis.py (PDF pages separated by form feed).
Everything printed is a CANDIDATE for a human or the examiner to check, not a verdict:
text extraction garbles tables, so a miss may be an extraction problem. Confirm each hit on the
rendered page (render_page.sh) before reporting it as a finding.

Checks
  A. Percentage claims ("24.7% reduction") recomputed from nearby numbers (table values included).
  B. Numbers in the Abstract and the Conclusion that occur nowhere else (possible drift/orphans).
  C. Table / Figure / Equation cross-references vs captions and labels.
  D. Duplicate section numbers with different titles.
  E. Unit-token inventory (spot a quantity reported in inconsistent units).
  F. "Total" rows vs the sum of the rows above (columns that disagree).
  G. --find REGEX: every occurrence with PDF page, to test one quantity across all chapters.
"""
import argparse, bisect, collections, re, sys

NUM = re.compile(r"(?<![\w.])-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![\w.])-?\d+(?:\.\d+)?")
CHANGE = re.compile(r"reduc|decreas|improv|increas|lower|higher|saving|gain|drop|rise|growth|decline|enhanc|boost|fewer|less|more", re.I)
UNITS = ["%", "$", "USD", "EUR", "°C", "K", "Hz", "kHz", "MHz", "V", "kV", "A", "mA", "W", "kW", "MW", "GW", "Wh", "kWh", "MWh", "J", "kJ", "Pa", "kPa", "g", "kg", "mg", "mL", "L", "m", "cm", "mm", "km", "s", "ms", "min", "h", "hours", "days", "years", "dB", "ppm", "pu", "p.u."]
# Add field-specific units with --units "mmol/L,MPa,rpm"


def tonum(s):
    return float(s.replace(",", ""))


def dec(s):
    s = s.replace(",", "")
    return len(s.split(".")[1]) if "." in s else 0


def load(path):
    text = open(path, errors="replace").read()
    lines = text.split("\n")
    pages, p = [], 1
    for l in lines:
        pages.append(p)
        p += l.count("\f")
    lines = [l.replace("\f", "") for l in lines]
    return lines, pages


def find_sections(lines):
    """Rough abstract, references and conclusion ranges (line indexes)."""
    def first(rx, start=0, end=None):
        end = end or len(lines)
        for i in range(start, end):
            if re.match(rx, lines[i].strip(), re.I) and not re.search(r"\s{3,}\d+\s*$", lines[i]):
                return i
        return None
    ab = first(r"^abstract\s*$")
    ab_end = None
    if ab is not None:
        for i in range(ab + 5, min(ab + 200, len(lines))):
            if re.match(r"^(acknowledg|dedication|table of contents|declaration)", lines[i].strip(), re.I):
                ab_end = i
                break
    refs = None
    for i in range(len(lines) - 1, 0, -1):
        if re.match(r"^\s*(references|bibliography)\s*$", lines[i], re.I) and not re.search(r"\d\s*$", lines[i]):
            refs = i
            break
    conc = None
    start = int(len(lines) * 0.55)
    for i in range(start, len(lines)):
        if re.match(r"^\s*(\d+\.?\d*\s+)?conclusions?\b.*$", lines[i].strip(), re.I) and len(lines[i].strip()) < 80 \
                and not re.search(r"\s{3,}\d+\s*$", lines[i]):
            conc = i
            break
    return ab, ab_end, conc, refs


def sig(raw):
    return len(re.sub(r"[^\d]", "", raw).lstrip("0"))


def claim_check(lines, pages, out, skip):
    out.append("## A. Percentage claims recomputed from numbers in the document\n")
    out.append("Each 'X% reduction/increase' is tested as (a-b)/a (reduction) or (b-a)/a (increase) over pairs of numbers. "
               "Tier 1 = numbers within 12 lines (same table/paragraph). Tier 2 = any numbers in the thesis that have at least "
               "3 significant digits (finds the source table even when it is chapters away; coincidences are possible, so "
               "confirm on the page). 'NOT RECOMPUTED' = no pair found: look at the source (render the page) before calling "
               "it an error. Claims quoting other authors' results (literature review) will mostly show NOT RECOMPUTED; use "
               "--skip-pages to leave them out.\n")
    out.append("| PDF page | claim | status |\n|---|---|---|")
    # global pool of table-like numbers with page
    gpool = {}
    for j, l in enumerate(lines):
        if re.search(r"^\s*\[\d+\]", l):
            continue
        ns = [n.group() for n in NUM.finditer(l)]
        if len(ns) < 2:
            continue
        for raw in ns:
            try:
                v = tonum(raw)
            except ValueError:
                continue
            if v > 0 and sig(raw) >= 3 and not (1900 <= v <= 2100 and float(v).is_integer()):
                gpool.setdefault(v, pages[j])
    gvals = sorted(gpool)

    def search(vals, p, tol, want):
        for a in vals:
            for kind in (("reduction", -1), ("increase", 1)):
                if want and kind[0] != want:
                    continue
                target = a * (1 + kind[1] * p / 100)
                k = bisect.bisect_left(vals, target * (1 - 2e-4) - 1e-9)
                while k < len(vals) and vals[k] <= target * (1 + 2e-4) + 1e-9:
                    b = vals[k]
                    if b != a and abs(abs(a - b) / a * 100 - p) <= tol:
                        return a, b, kind[0]
                    k += 1
        return None

    seen, rows = set(), 0
    for i, l in enumerate(lines):
        if skip and skip[0] <= pages[i] <= skip[1]:
            continue
        for m in re.finditer(r"(\d+(?:\.\d+)?)\s?%", l):
            ctx = " ".join(lines[max(0, i - 1): i + 2])
            if not CHANGE.search(ctx):
                continue
            ps = m.group(1)
            p = float(ps)
            if p < 0.5 or p >= 100:
                continue
            key = (ps, re.sub(r"\s+", " ", l.strip())[:60])
            if key in seen:
                continue
            seen.add(key)
            low = ctx.lower()
            want = None
            if re.search(r"increas|higher|growth|rise|more", low) and not re.search(r"reduc|decreas|lower|drop|saving", low):
                want = "increase"
            elif re.search(r"reduc|decreas|lower|drop|saving", low) and not re.search(r"increas|higher|growth|rise", low):
                want = "reduction"
            tol = 0.5 * 10 ** (-dec(ps)) + 0.01
            lo, hi = max(0, i - 12), min(len(lines), i + 13)
            loc = []
            for j in range(lo, hi):
                if re.search(r"^\s*\[\d+\]", lines[j]):
                    continue
                for n in NUM.finditer(lines[j]):
                    try:
                        v = tonum(n.group())
                    except ValueError:
                        continue
                    if v > 0 and not (1900 <= v <= 2100 and float(v).is_integer()):
                        loc.append(v)
            loc = sorted(set(loc))
            r = search(loc, p, tol, want)
            if r:
                status = f"OK (local): {r[0]:g} -> {r[1]:g} ({r[2]}, {abs(r[0] - r[1]) / r[0] * 100:.2f}%)"
            else:
                r = search(gvals, p, tol, want)
                if r:
                    status = (f"OK (distant, p{gpool[r[0]]} -> p{gpool[r[1]]}): {r[0]:g} -> {r[1]:g} "
                              f"({r[2]}, {abs(r[0] - r[1]) / r[0] * 100:.2f}%)")
                else:
                    status = "NOT RECOMPUTED"
            snippet = re.sub(r"\s+", " ", l.strip())[:90].replace("|", "/")
            out.append(f"| {pages[i]} | {ps}% in: {snippet} | {status} |")
            rows += 1
            if rows > 200:
                out.append("| ... | (truncated at 200 claims) | |")
                return
    if rows == 0:
        out.append("| - | no percentage-change claims detected | |")


def tokens(lines, a, b):
    toks = []
    for i in range(a, b):
        for m in re.finditer(r"(\d[\d,]*\.?\d*)\s?(%|\$|[A-Za-zµ°][A-Za-z/]{0,5})?", lines[i]):
            raw = m.group(1).rstrip(",.")
            if not raw or not re.search(r"\d", raw):
                continue
            try:
                v = tonum(raw)
            except ValueError:
                continue
            if 1900 <= v <= 2100 and float(v).is_integer():
                continue
            toks.append((raw, v, m.group(2) or ""))
    return toks


def abstract_trace(lines, pages, out, ab, ab_end, conc, refs):
    out.append("\n## B. Abstract / Conclusion numbers that appear nowhere else\n")
    if ab is None or ab_end is None:
        out.append("Abstract not located; skipped.\n")
        return
    body_lo, body_hi = ab_end, (refs or len(lines))
    ranges = {"Abstract": (ab, ab_end)}
    if conc:
        ranges["Conclusion"] = (conc, refs or len(lines))
    for name, (a, b) in ranges.items():
        others = [i for i in range(body_lo, body_hi) if not (conc and name == "Conclusion" and a <= i < b)
                  and not (name == "Abstract" and False)]
        pool = []
        for i in others:
            if name == "Abstract" and conc and conc <= i < (refs or len(lines)) and False:
                continue
            pool.extend(v for _, v, _ in tokens(lines, i, i + 1))
        poolset = sorted(pool)
        out.append(f"**{name}** (PDF p{pages[a]}-{pages[min(b, len(lines)) - 1]}): numbers with no equal value elsewhere "
                   "(rounded matches accepted).\n")
        miss = []
        for raw, v, u in tokens(lines, a, b):
            d = dec(raw)
            t = 0.5 * 10 ** (-d) + 1e-9
            k = bisect.bisect_left(poolset, v - t)
            found = k < len(poolset) and poolset[k] <= v + t
            if not found and v not in (0, 1, 2, 3):
                miss.append(f"{raw}{(' ' + u) if u else ''}")
        out.append(", ".join(sorted(set(miss), key=lambda s: float(re.match(r'[\d.,]+', s).group().replace(',', '')) if re.match(r'[\d.,]+', s) else 0)) or "none")
        out.append("")
    out.append("A number here is not necessarily wrong (it can be derived, e.g. a sum or a ratio), but each one needs a "
               "traceable source in the Results chapter.\n")


def body_start(lines):
    for i, l in enumerate(lines):
        if re.match(r"^\s*1\.1\s+\S", l) and not re.search(r"(\.{3,}|\s{3,}\d{1,3}\s*$)", l):
            return i
    return 0


def xref_check(lines, pages, out, refs):
    out.append("## C. Table / Figure / Equation cross-references\n")
    body_end = refs or len(lines)
    b0 = body_start(lines)
    cap = collections.defaultdict(list)
    for i in range(b0, body_end):
        m = re.match(r"^\s*(Table|Figure|Fig\.)\s+([A-Z]?\d+(?:\.\d+)*)\s{1,}\S", lines[i])
        if m and not re.search(r"(\.{3,}|\s{3,}\d{1,3}\s*$)", lines[i]):
            cap[(m.group(1).replace("Fig.", "Figure"), m.group(2))].append(pages[i])
    refd = collections.defaultdict(list)
    for i in range(b0, body_end):
        if re.match(r"^\s*(Table|Figure|Fig\.)\s+[A-Z]?\d", lines[i]) and not re.search(r"\s{3,}\d{1,3}\s*$", lines[i]):
            pass
        for m in re.finditer(r"\b(Table|Figure|Fig\.)\s+([A-Z]?\d+(?:\.\d+)*)", lines[i]):
            refd[(m.group(1).replace("Fig.", "Figure"), m.group(2))].append(pages[i])
    missing = sorted(k for k in refd if k not in cap)
    dups = sorted(k for k, v in cap.items() if len(v) > 1)
    unref = sorted(k for k in cap if len(refd.get(k, [])) < 2)
    out.append(f"Captions found: {len(cap)}; distinct items referenced: {len(refd)}.\n")
    out.append("- Referenced but no caption detected (may be extraction): " + (", ".join(f"{a} {b}" for a, b in missing[:40]) or "none"))
    out.append("- Caption text appearing more than once (duplicate numbering or TOC leak): " + (", ".join(f"{a} {b}" for a, b in dups[:40]) or "none"))
    out.append("- Captioned but never mentioned in text: " + (", ".join(f"{a} {b}" for a, b in unref[:40]) or "none"))
    defined = set()
    for i in range(b0, body_end):
        m = re.search(r"\((\d+\.\d+)\)\s*$", lines[i])
        if m:
            defined.add(m.group(1))
    used = collections.defaultdict(list)
    for i in range(b0, body_end):
        if re.search(r"\((\d+\.\d+)\)\s*$", lines[i]) and len(lines[i].strip()) < 60:
            continue
        for m in re.finditer(r"\((\d+\.\d+)\)(?:\s*[–-]\s*\((\d+\.\d+)\))?", lines[i]):
            a = m.group(1)
            used[a].append(pages[i])
            if m.group(2):
                ch, s = a.split(".")
                _, e = m.group(2).split(".")
                for x in range(int(s), int(e) + 1):
                    used[f"{ch}.{x}"].append(pages[i])
    undefined = sorted((k for k in used if k not in defined), key=lambda s: [int(x) for x in s.split(".")])
    out.append(f"- Equation numbers defined (label at line end): {len(defined)}; cited in text but label not found "
               "(equations lose labels in extraction, check the page): " + (", ".join(undefined[:40]) or "none") + "\n")


def section_dups(lines, pages, out, refs):
    out.append("## D. Section numbering\n")
    heads = collections.defaultdict(list)
    for i in range(refs or len(lines)):
        m = re.match(r"^\s*(\d{1,2}(?:\.\d{1,2}){1,3})\s{1,}([A-Z][^\n]{2,80})$", lines[i])
        if m and not re.search(r"(\.{3,}|\s{3,}\d{1,3}\s*$)", lines[i]):
            heads[m.group(1)].append((pages[i], re.sub(r"\s+", " ", m.group(2)).strip()))
    bad = {k: v for k, v in heads.items() if len(v) > 1 and len({t for _, t in v}) > 1}
    if not bad:
        out.append("No section number reused with different titles.\n")
    for k, v in sorted(bad.items()):
        out.append(f"- {k}: " + "; ".join(f"p{p} '{t}'" for p, t in v))
    out.append("")


def unit_inventory(lines, out, ab_end, refs):
    out.append("## E. Unit-token inventory (body)\n")
    cnt = collections.Counter()
    for i in range(ab_end or 0, refs or len(lines)):
        for u in UNITS:
            if u in ("%", "$"):
                cnt[u] += lines[i].count(u)
            else:
                cnt[u] += len(re.findall(r"(?<![A-Za-z])" + re.escape(u) + r"(?![A-Za-z])", lines[i]))
    out.append(", ".join(f"{u}: {c}" for u, c in cnt.most_common() if c) + "\n")
    out.append("Use this to ask: does the same quantity appear in different units, are rates and amounts mixed, are per-unit and absolute values mixed?\n")


def sum_check(lines, pages, out):
    out.append("## F. 'Total' rows vs sum of the rows above\n")
    out.append("Heuristic: for each row starting with Total, find k (2-25) such that the previous k rows sum to the total "
               "in at least half of the numeric columns, then list the columns that disagree.\n")
    found = 0
    for i, l in enumerate(lines):
        if not re.match(r"^\s*(total|sum)\b", l, re.I):
            continue
        tot = [tonum(n.group()) for n in NUM.finditer(l[l.lower().find("t") + 5:]) if n.group()]
        if len(tot) < 1:
            continue
        rows = []
        j = i - 1
        while j >= 0 and len(rows) < 25:
            nums = [tonum(n.group()) for n in NUM.finditer(lines[j])]
            if not nums:
                if rows:
                    break
                j -= 1
                continue
            rows.append(nums)
            j -= 1
        for k in range(2, len(rows) + 1):
            sub = rows[:k]
            ok, bad = [], []
            for c, t in enumerate(tot):
                s = sum(r[-len(tot) + c] for r in sub if len(r) >= len(tot))
                (ok if abs(s - t) <= max(1e-6, abs(t) * 5e-4) else bad).append((c, t, round(s, 4)))
            if len(ok) >= max(1, len(tot) / 2) and bad:
                out.append(f"- PDF p{pages[i]} line '{l.strip()[:70]}': previous {k} rows sum correctly in {len(ok)} column(s); "
                           "disagree: " + ", ".join(f"col{c + 1} total {t} vs sum {s}" for c, t, s in bad))
                found += 1
                break
    if not found:
        out.append("No partial mismatches found (or no parsable Total rows).")
    out.append("")


def find_terms(lines, pages, out, pats):
    out.append("## G. Occurrences of requested quantities\n")
    for p in pats:
        rx = re.compile(p, re.I)
        out.append(f"**/{p}/**\n")
        n = 0
        for i, l in enumerate(lines):
            if rx.search(l):
                out.append(f"- p{pages[i]}: {re.sub(chr(92) + 's+', ' ', l.strip())[:140]}")
                n += 1
                if n >= 60:
                    out.append("- ... (truncated)")
                    break
        if n == 0:
            out.append("- no match")
        out.append("")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("full")
    ap.add_argument("--find", action="append", default=[], help="regex for a quantity/term to list across the thesis")
    ap.add_argument("--skip-pages", default=None, help="A-B PDF page range to leave out of claim recomputation (e.g. the literature review)")
    ap.add_argument("--units", default="", help="extra comma-separated unit tokens for your field")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    UNITS.extend(u.strip() for u in a.units.split(",") if u.strip())
    skip = tuple(int(x) for x in a.skip_pages.split("-")) if a.skip_pages else None
    lines, pages = load(a.full)
    ab, ab_end, conc, refs = find_sections(lines)
    out = ["# Numeric and structural audit (candidates, not verdicts)\n",
           f"Located: abstract line {ab}, conclusion line {conc}, references line {refs}. "
           "If any is None the related checks are skipped.\n"]
    claim_check(lines, pages, out, skip)
    abstract_trace(lines, pages, out, ab, ab_end, conc, refs)
    xref_check(lines, pages, out, refs)
    section_dups(lines, pages, out, refs)
    unit_inventory(lines, out, ab_end, refs)
    sum_check(lines, pages, out)
    if a.find:
        find_terms(lines, pages, out, a.find)
    text = "\n".join(out)
    if a.out:
        open(a.out, "w").write(text)
        print(f"wrote {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
