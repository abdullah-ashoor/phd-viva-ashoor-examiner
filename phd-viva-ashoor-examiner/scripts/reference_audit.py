#!/usr/bin/env python3
"""Audit the reference list of a thesis (numbered style, e.g. IEEE [1], [2], ...).

Usage:
  python reference_audit.py <full.txt> [--refs-dir DIR] [--crossref] [--author SURNAME ...]
                            [--max-year 2026] [--out audit_refs.md]

Always (offline):
  1. Parse the reference list; parse in-text citations ([3], [3], [5], [3]-[7], [3,5]).
  2. Cited-but-not-listed, listed-but-never-cited, numbering gaps/duplicates, first-citation order.
  3. Duplicate DOIs / titles, entries with no year or no DOI, future years, recency profile,
     share of self-citation (--author), share of web-only entries.
With --refs-dir DIR (PDFs of the cited papers that the candidate supplies):
  4. Map every entry to a PDF (by DOI found in the PDF, else by title words), list entries with no file
     and files with no entry.
  5. For each in-text sentence citing a mapped paper: do the NUMBERS in the sentence occur in that paper,
     and how many of its content words do? Strong flag = the sentence quotes numbers and none of them occur
     in the cited paper. These are prompts for a human to read the paper, NOT accusations: the paper may
     state the number in a figure or table that text extraction misses, or the sentence may paraphrase.
With --crossref (needs internet, may be blocked in some sandboxes; failure is reported and skipped):
  6. Look every DOI up in Crossref; compare title, year, first author. A DOI that does not resolve, or
     resolves to a different paper, is a high-priority finding.

Author-year (Harvard/APA) lists are NOT parsed by this script: do those checks by hand using
references/reference-audit.md.
"""
import argparse, collections, difflib, glob, json, os, re, subprocess, sys, time, urllib.request, urllib.parse
from pathlib import Path

DOI = re.compile(r"10\.\d{4,9}/[^\s\"<>,;]+", re.I)
STOP = set("""the and for that with this from were was are have has had which their they been being also than then
 into over under between among within without using used use based study studies paper results result show shows
 shown proposed proposes method methods model models approach analysis system systems power energy""".split())


def load(path):
    text = open(path, errors="replace").read()
    return text.replace("\f", "\n")


def ref_start(lines):
    for i in range(len(lines) - 1, 0, -1):
        if re.match(r"^\s*(references|bibliography|reference list)\s*$", lines[i], re.I):
            nxt = " ".join(lines[i + 1: i + 6])
            if re.search(r"\[\s*1\s*\]|^\s*1\.", nxt):
                return i
    return None


def parse_refs(lines, start):
    entries, cur, num = {}, [], None
    dupes = []
    for l in lines[start + 1:]:
        if re.match(r"^\s*appendix\b", l, re.I) and cur:
            break
        m = re.match(r"^\s*\[(\d+)\]\s*(.*)$", l)
        if m:
            if num is not None:
                (dupes if num in entries else []).append(num)
                entries[num] = join(cur)
            num, cur = int(m.group(1)), [m.group(2)]
        elif num is not None and l.strip() and not re.match(r"^\s*\d{1,3}\s*$", l):
            cur.append(l.strip())
    if num is not None:
        entries[num] = join(cur)
    return entries, dupes


def join(parts):
    out = ""
    for p in parts:
        if not out:
            out = p
        elif out.endswith(("/", "-")) or (out.endswith(".") and re.search(r"10\.\d{4,9}/\S*$", out)):
            out += p
        else:
            out += " " + p
    return re.sub(r"\s+", " ", out).strip()


def expand(token):
    nums = []
    for part in re.split(r"\s*,\s*", token):
        m = re.match(r"^(\d+)\s*[–\-]\s*(\d+)$", part)
        if m and int(m.group(2)) - int(m.group(1)) < 60:
            nums.extend(range(int(m.group(1)), int(m.group(2)) + 1))
        elif part.isdigit():
            nums.append(int(part))
    return nums


def citations(text_lines):
    """Return list of (line_index, [numbers]) ; handles [3]-[7] ranges."""
    out = []
    for i, l in enumerate(text_lines):
        l2 = re.sub(r"\]\s*[–\-]\s*\[", "-", l)   # [3]-[7] -> [3-7]
        for m in re.finditer(r"\[(\d+(?:\s*[,–\-]\s*\d+)*)\]", l2):
            out.append((i, expand(m.group(1))))
    return out


def title_of(entry):
    m = re.search(r"[“\"]([^”\"]{8,300})[”\"]", entry)
    if m:
        return m.group(1).strip(" ,.")
    return None


def year_of(entry):
    e = DOI.sub("", entry)
    ys = re.findall(r"\b(19[5-9]\d|20[0-3]\d)\b", e)
    return int(ys[-1]) if ys else None


def doi_of(entry):
    m = DOI.search(entry)
    return m.group(0).rstrip(".)") if m else None


def words(s):
    return [w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in STOP]


def pdf_text(path, maxpages=None):
    cmd = ["pdftotext", "-q"] + (["-l", str(maxpages)] if maxpages else []) + [str(path), "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout


def norm(s):
    return re.sub(r"[\s­]+", " ", s.lower().replace(",", ""))


def crossref(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers={"User-Agent": "thesis-audit/1.0 (mailto:none@example.org)"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.load(r)["message"], None
    except Exception as e:
        return None, f"{type(e).__name__}: {str(e)[:80]}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("full")
    ap.add_argument("--refs-dir")
    ap.add_argument("--crossref", action="store_true")
    ap.add_argument("--author", action="append", default=[])
    ap.add_argument("--max-year", type=int, default=2026)
    ap.add_argument("--out")
    a = ap.parse_args()

    text = load(a.full)
    lines = text.split("\n")
    st = ref_start(lines)
    out = ["# Reference audit (candidates, not verdicts)\n"]
    if st is None:
        print("Could not find a numbered reference list (heading REFERENCES followed by [1]). Do this audit by hand.")
        sys.exit(1)
    entries, dupes = parse_refs(lines, st)
    body = lines[:st]
    cites = citations(body)
    cited = collections.defaultdict(list)
    order = []
    for i, ns in cites:
        for n in ns:
            cited[n].append(i)
            if n not in order:
                order.append(n)
    keys = sorted(entries)
    out.append(f"Entries parsed: {len(entries)} (numbers {keys[0]}-{keys[-1]}); distinct numbers cited in text: {len(cited)}.\n")

    out.append("## 1. Citation integrity\n")
    missing = sorted(n for n in cited if n not in entries)
    uncited = sorted(n for n in entries if n not in cited)
    gaps = [n for n in range(keys[0], keys[-1] + 1) if n not in entries]
    out.append(f"- Cited in text but not in the list: {missing or 'none'}")
    out.append(f"- Listed but never cited in the body text (they may be cited only inside tables; check): {uncited or 'none'}")
    out.append(f"- Numbers missing from the list sequence: {gaps or 'none'}")
    out.append(f"- Numbers that start more than one entry: {sorted(set(dupes)) or 'none'}")
    viol = []
    hi = 0
    for n in order:
        if n < hi:
            viol.append(n)
        hi = max(hi, n)
    out.append(f"- First-citation order (IEEE expects 1,2,3...): {len(viol)} citation(s) first appear out of order"
               + (f", e.g. {viol[:12]}" if viol else "") + "\n")

    out.append("## 2. Entry quality\n")
    byd, byt = collections.defaultdict(list), collections.defaultdict(list)
    noyear, nodoi, future, web = [], [], [], []
    years = []
    for n, e in entries.items():
        d, t, y = doi_of(e), title_of(e), year_of(e)
        if d:
            byd[d.lower()].append(n)
        else:
            nodoi.append(n)
        if t:
            byt[re.sub(r"\W+", " ", t.lower()).strip()].append(n)
        if y is None:
            noyear.append(n)
        else:
            years.append(y)
            if y > a.max_year:
                future.append((n, y))
        if re.search(r"https?://|accessed", e, re.I) and not d:
            web.append(n)
    out.append(f"- Same DOI under different numbers: {[v for v in byd.values() if len(v) > 1] or 'none'}")
    out.append(f"- Same title under different numbers: {[v for v in byt.values() if len(v) > 1] or 'none'}")
    out.append(f"- Entries with no year found: {noyear or 'none'}")
    out.append(f"- Year later than {a.max_year}: {future or 'none'}")
    out.append(f"- Entries with no DOI: {len(nodoi)} ({nodoi[:30]}{'...' if len(nodoi) > 30 else ''}); of which web/URL-only: {len(web)}")
    if years:
        c = collections.Counter(years)
        recent = sum(v for y, v in c.items() if y >= a.max_year - 5)
        old = sum(v for y, v in c.items() if y < a.max_year - 15)
        out.append(f"- Recency: {recent}/{len(years)} entries from the last 5 years; {old} older than 15 years; "
                   f"median year {sorted(years)[len(years) // 2]}")
    for au in a.author:
        hit = [n for n, e in entries.items() if au.lower() in e.lower()]
        out.append(f"- Entries containing '{au}': {len(hit)} of {len(entries)} ({100 * len(hit) / len(entries):.1f}%): {hit[:40]}")
    out.append("")

    if a.crossref:
        out.append("## 3. Crossref verification of DOIs\n")
        rows, fails = [], 0
        for n, e in sorted(entries.items()):
            d = doi_of(e)
            if not d:
                continue
            msg, err = crossref(d)
            time.sleep(0.05)
            if err:
                fails += 1
                rows.append(f"| [{n}] | {d} | lookup failed: {err} |")
                if fails >= 5 and len(rows) == fails:
                    out.append("Crossref unreachable from this environment (first 5 lookups failed); skipped. "
                               "Run the script on a machine with internet or check DOIs manually.\n")
                    rows = []
                    break
                continue
            ctitle = (msg.get("title") or [""])[0]
            cy = None
            for k in ("issued", "published-print", "published-online"):
                if msg.get(k, {}).get("date-parts", [[None]])[0][0]:
                    cy = msg[k]["date-parts"][0][0]
                    break
            fam = ((msg.get("author") or [{}])[0].get("family") or "").lower()
            en = norm(e)
            tw = set(words(ctitle))
            cov = len([w for w in tw if w in en]) / max(1, len(tw))
            problems = []
            if cov < 0.7:
                problems.append(f"title mismatch (Crossref: '{ctitle[:70]}')")
            ey = year_of(e)
            if cy and ey and abs(cy - ey) > 1:
                problems.append(f"year {ey} vs Crossref {cy}")
            if fam and fam not in en:
                problems.append(f"first author '{fam}' not in entry")
            if problems:
                rows.append(f"| [{n}] | {d} | " + "; ".join(problems) + " |")
        if rows:
            out.append("| ref | DOI | problem |\n|---|---|---|")
            out.extend(rows)
        elif not out[-1].startswith("Crossref unreachable"):
            out.append("All looked-up DOIs resolved and agreed on title, year and first author.")
        out.append("")

    if a.refs_dir:
        out.append("## 4. Candidate-supplied reference PDFs\n")
        files = sorted(glob.glob(os.path.join(a.refs_dir, "**", "*.pdf"), recursive=True))
        info = {}
        for f in files:
            t = pdf_text(f, 3)
            info[f] = {"head": norm(t), "dois": {d.rstrip(".").lower() for d in DOI.findall(t)}}
        mapping = {}
        for n, e in entries.items():
            d = (doi_of(e) or "").lower()
            tw = set(words(title_of(e) or ""))
            best, bs = None, 0
            for f, v in info.items():
                if d and d in v["dois"]:
                    best, bs = f, 2
                    break
                if tw:
                    sc = len([w for w in tw if w in v["head"]]) / len(tw)
                    if sc > bs:
                        best, bs = f, sc
            if best and bs >= 0.8:
                mapping[n] = best
        used = set(mapping.values())
        out.append(f"PDF files found: {len(files)}; entries matched to a file: {len(mapping)} of {len(entries)}.\n")
        nofile = [n for n in keys if n not in mapping]
        out.append(f"- Entries with no matching PDF: {nofile[:80]}{'...' if len(nofile) > 80 else ''}")
        out.append(f"- PDFs matching no entry: {[os.path.basename(f) for f in files if f not in used][:40] or 'none'}\n")

        out.append("### Claim-to-source check (sentences that cite a supplied paper)\n")
        out.append("| thesis line | cite | numbers in sentence found in paper | content-word coverage | flag |\n|---|---|---|---|---|")
        paras = []
        buf, start = [], 0
        for i, l in enumerate(body):
            if l.strip():
                if not buf:
                    start = i
                buf.append(l.strip())
            elif buf:
                paras.append((start, " ".join(buf)))
                buf = []
        if buf:
            paras.append((start, " ".join(buf)))
        cache = {}
        shown = 0
        for start_i, para in paras:
            for sent in re.split(r"(?<=[.;])\s+(?=[A-Z])", para):
                s2 = re.sub(r"\]\s*[–\-]\s*\[", "-", sent)
                cs = []
                for m in re.finditer(r"\[(\d+(?:\s*[,–\-]\s*\d+)*)\]", s2):
                    cs.extend(expand(m.group(1)))
                cs = [c for c in cs if c in mapping]
                if not cs or len(cs) > 3:
                    continue
                stripped = re.sub(r"\[[\d,\s–\-]+\]", " ", s2)
                nums = [n.replace(",", "") for n in re.findall(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?", stripped)
                        if not (re.fullmatch(r"(19|20)\d\d", n) )]
                nums = [n for n in nums if len(n.replace(".", "")) >= 2]
                cw = set(words(stripped))
                for c in cs:
                    f = mapping[c]
                    if f not in cache:
                        cache[f] = norm(pdf_text(f))
                    ref = cache[f]
                    found = [n for n in nums if re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d])", ref)]
                    cov = len([w for w in cw if w in ref]) / max(1, len(cw))
                    flag = ""
                    if nums and not found:
                        flag = "CHECK: numbers not found"
                    elif cov < 0.4:
                        flag = "CHECK: low overlap"
                    if flag:
                        out.append(f"| ~{start_i} | [{c}] | {len(found)}/{len(nums)} ({', '.join(nums[:4])}) | {cov:.0%} | {flag}: "
                                   f"{re.sub(r'[|]', '/', stripped.strip())[:80]} |")
                        shown += 1
                        if shown >= 150:
                            break
                if shown >= 150:
                    break
            if shown >= 150:
                out.append("| ... | | | | truncated at 150 |")
                break
        if shown == 0:
            out.append("| - | - | - | - | no flagged sentences |")
        out.append("\nRead each flagged paper at the cited point. A number can be in a figure/table the text extraction misses, "
                   "or the sentence can paraphrase; absence from the PDF text is a prompt, not proof of misquotation.\n")

    text_out = "\n".join(out)
    if a.out:
        open(a.out, "w").write(text_out)
        print(f"wrote {a.out}")
    else:
        print(text_out)


if __name__ == "__main__":
    main()
