# Numeric & Cross-Part Consistency Protocol

Goal: find every place where the same quantity has different values, where a derived number does not follow from its inputs, or where a reported solution violates the thesis's own constraints. This is where most fatal examiner findings come from, and it is invisible to a read-through.

## Method (run in this order)

1. `python scripts/numeric_audit.py <out>/full.txt --skip-pages <lit-review range> --out audit_numbers.md`
   Output is a list of CANDIDATES. Text extraction garbles tables; confirm each candidate on the rendered page (`scripts/render_page.sh`) before it becomes a finding. Never report an extraction artefact as a thesis error.
2. Build a **Quantity Register** by hand for every headline quantity (use `--find REGEX` to list all occurrences with page): main outcome metrics, sample sizes, number of runs/participants/scenarios, hyperparameters or instrument settings, rates and prices, bounds, time horizons, percentages. For each: value + unit + location in Abstract / Introduction / Methods / Results tables / Discussion / Conclusion / Appendix. Any pair that disagrees is a finding unless a stated rounding or condition difference explains it.
3. **Re-derive**, do not just compare:
   - Every "X% reduction/increase": recompute (a-b)/a from the source table. Check the BASE (which case is the reference) and the SIGN.
   - Totals vs components (components sum to the total; subgroup counts sum to N; per-case values match the selected or reported result).
   - Reverse-engineer derived values: divide a reported result by the stated unit price, rate or factor to recover the implied input; compare with the Parameters/Methods table (finds a wrong rate, unit or constant).
   - Units/dimensions: e.g. rate vs amount, per-unit vs absolute, mg vs mg/L, percent vs percentage points, per-hour vs per-year, total over a period vs per period. Flag any quantity whose unit changes between definition and results.
4. **Constraint audit of reported solutions** (where the work has a model, design or optimisation): check every reported solution against the thesis's own declared bounds and constraints (limits, budgets, capacities, ranges). Also check that a constraint stated in the abstract is actually in the formulation.
5. **Data-range sanity**: input and reported data against physical, biological or logical limits (probabilities and weights sum to 1, percentages within 0-100, values inside instrument or sensor range, sample sizes consistent with degrees of freedom).
6. **Algorithm-settings consistency**: parameter settings, sample sizes, iterations or runs, seeds, tolerances in the text vs tables vs figures vs appendix code.
7. **Cross-references**: table/figure/equation numbers cited exist and say what the text claims; section numbers unique; abbreviations defined once and used consistently.

## What counts as an error vs a candidate
- Error: the thesis's own numbers contradict each other, or a derived number does not follow from its inputs, confirmed on the rendered page.
- Candidate: heuristic hit, unconfirmed. Report it under "Needs candidate's check", never as a finding.
- Rounding: differences within the printed precision are not errors. State the tolerance used.

## Report each inconsistency as
Quantity | value A (location) | value B (location) | difference | likely cause [Inference] | consequence for the conclusions | fix.
