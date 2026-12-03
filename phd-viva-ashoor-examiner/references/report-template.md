# Report Template

Use this structure exactly, in the user's language. Keep prose tight; tables for traceability and findings. Lead with what matters.

```markdown
# Examiner's Report — <thesis title>
Scope reviewed: <chapters/pages read> · Audits run: <structure / numeric / logic / references L1-L3> · Not reviewed: <figures/appendices/code/reference PDFs…> · Review date: <date>
Epistemic labels: [Fact] verifiable in text · [Inference] my reasoning · [Speculation] unverified

## 1. Verdict
- **Golden thread**: Intact / Partially broken / Broken — one sentence why.
- **Recommendation (opinion from supplied text only)**: Accept / Minor corrections / Major corrections / Resubmit — one-sentence reason.
- **Top 5 issues** (one line each, with severity and location).
- **What is genuinely strong** (2–3 bullets to protect).

## 2. Claims Ledger (condensed)
Problem · Gap · RQs · Objectives · Claimed contributions · Methods · Headline results · Conclusions — each with location.

## 3. Traceability matrix
Forward table (Problem→…→Contribution per RQ/objective, ✔/◐/✘ per link with locations).
Reverse table (each Abstract/Conclusion/Contribution claim → supporting result or UNSUPPORTED).
Cross-chapter consistency log: numbers, terminology, scope.

## 3b. Numeric & cross-part consistency
Audits run (scripts + manual) and evidence level. Quantity Register discrepancies: quantity | value A (loc) | value B (loc) | cause [label] | consequence. Percentages/totals recomputed: n checked, n confirmed, list of failures. Reported solutions vs declared bounds/constraints. Input-data sanity. Items needing the candidate's check (heuristic hits not confirmed).

## 3c. Results logic & academic soundness
Per results chapter: logical coherence, baselines, repeated runs, sensitivity, validation, scenario adequacy, claims stronger than evidence (claim -> supporting result or UNSUPPORTED), rival explanations.

## 3d. Reference audit
Level reached (1 list integrity / 2 DOI check / 3 claim-to-source) and what was NOT checked. List-integrity counts. Table: ref | where cited | claim | verdict (Supported / Partly / Not found / Misrepresented / Cannot assess) | evidence.

## 4. Findings by severity
### Critical
| # | Location | Finding [label] | Why an examiner cares | Fix / defence |
### Major
### Minor
### Presentation

## 5. Lens summaries
One short paragraph each, only where there are findings: Originality · Problem/gap · Literature · Theory/formulation · Methodology & experiments · Results & discussion · Structure & writing.

## 6. Viva preparation
Top 15–25 thesis-specific questions grouped by theme (Contribution, Methodology, Results, Coherence, Literature, Curveballs). For each: question → examiner's intent → points a strong answer must contain → thesis location to cite.
The 3 questions you most hope will not be asked, and why.

## 7. Revision plan
Prioritised actions: (1) must fix before submission/viva, (2) should fix, (3) rehearse a defence. Estimated effort tier (hours/days/weeks) — label as estimate.

## 8. Limits of this review
What could not be assessed; which verdicts are provisional.
```

Style rules: no padding; no summary-for-its-own-sake; every finding has a location; never invent references or numbers.
