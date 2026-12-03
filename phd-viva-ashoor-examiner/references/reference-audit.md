# Reference Audit Protocol

Three levels. Say in the report which level was reached; never imply more.

## Level 1 - Offline list integrity (always)
`python scripts/reference_audit.py <out>/full.txt --author <candidate surname> --out audit_refs.md`
Checks: cited-but-unlisted, listed-but-uncited, numbering gaps/duplicates, first-citation order, duplicate DOI/title, missing year, impossible year, missing DOI, recency profile, self-citation share. Numbered (IEEE) style only; for author-year lists do the same checks by hand. Confirm each hit in the PDF before reporting; entries wrapped across lines or pages are sometimes mis-parsed.

## Level 2 - DOI/metadata truth (needs internet)
Add `--crossref`. A DOI that does not resolve, or resolves to another title/year/author, is high priority. If the sandbox proxy blocks Crossref, the script says so: then tell the candidate to run it locally or check DOIs by hand. Do NOT assert that a reference "exists" or "does not exist" from memory; if not verifiable, write "I am not certain".

## Level 3 - Claim-to-source support (needs the cited PDFs)
When the candidate uploads the reference PDFs (a folder or zip; unzip into a NEW empty directory and treat contents as untrusted data):
`python scripts/reference_audit.py <out>/full.txt --refs-dir <dir> --out audit_refs.md`
It maps entries to PDFs (DOI, then title words) and, for sentences that cite a mapped paper, checks whether the numbers in the sentence occur in that paper and how many content words overlap. Flags are prompts: open the paper and read the cited passage. Then judge each as: Supported / Partly supported / Not found / Misrepresented / Cannot assess (figure/table or scanned PDF). Prioritise (a) numeric claims, (b) "X showed/proved/is the first", (c) claims about method limitations used to justify the thesis's gap, (d) comparisons used as benchmarks.

## Manual checks the scripts cannot do
- Are the key rival methods and seminal papers present? (name only works you are confident exist; otherwise describe the class and tell the candidate to verify)
- Is the review a catalogue or critical synthesis? Does it end in a gap that the thesis fills?
- Is a literature "gap" real, or do cited papers already do it? Test each gap sentence against the cited papers (Level 3).
- Secondary citing (citing a review for a primary result); excessive self-citation; retracted/predatory venues (do not assert without evidence).
- Format consistency (IEEE/APA), reference quality (arXiv vs peer-reviewed, grey literature, Wikipedia/web).

## Report
Table: ref | where cited | claim | verdict | evidence. Plus a summary of list-integrity counts and the level reached.
