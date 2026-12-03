# Examiner Rubric

Contents: Traceability · Lens A–G · Computational research checks · Severity guide · Epistemic labels

## Traceability (golden thread)

Build one row per RQ/objective. Status per link: ✔ solid / ◐ weak / ✘ broken / — not applicable.

| ID | Problem/Gap (loc) | RQ/Objective (loc) | Method (loc) | Result (loc) | Conclusion (loc) | Contribution (loc) | Verdict |
|----|----|----|----|----|----|----|----|

Then the reverse table: every claim in Abstract/Conclusion/Contributions → the result that supports it (loc) or **UNSUPPORTED**.

Specific tests:
1. **Problem-solution fit**: Is the stated problem actually what the final system/analysis solves? Would a reader who only read Chapter 1 predict the Conclusion?
2. **Gap validity**: Is the gap shown from the literature (with evidence of what exists and why it fails), or merely asserted? Is the gap the *same* gap the objectives close?
3. **RQ closure**: Each RQ has an explicit answer, including "partially" or "no".
4. **Method-question match**: Does the experiment isolate the effect the RQ asks about (ablation, baseline, control)?
5. **Number consistency**: Abstract = Results tables = Conclusion (percentages, improvements, counts, units, dataset sizes).
6. **Terminology drift**: same term, same meaning, throughout; symbols defined once and used consistently.
7. **Scope creep / scope shrink**: scope promised vs scope delivered; limitations stated in Chapter 1 vs those discovered later.
8. **Orphans**: sections that no objective needs; objectives that no section addresses.
9. **Contribution accounting**: each claimed contribution = one distinct, testable delta over the stated prior art, with the evidence location.

## Lens A — Originality and contribution
- What exactly is new: a method, a formulation, a dataset, an application, an empirical finding, a framework? Is "novel" really "combination of existing parts" (hybridisation, stacking known models)? A combination is acceptable only if the thesis shows *why the combination is non-obvious* and *what each component contributes* (ablation).
- Overlap with prior art: where do findings coincide with literature? Is the delta quantified against the strongest comparable baseline, or a weak/outdated one?
- Overstated impact: language like "significantly", "robust", "optimal", "generalizable", "state-of-the-art" without evidence.
- Doctorate-level test: could this be a Master's project plus more data? What is the intellectual advance (insight), not only the engineering?

## Lens B — Problem, motivation, gap
- Is the problem important to someone beyond the candidate, and is it quantified?
- Is the gap demonstrated by a structured critical review (taxonomy/table of prior work along the dimensions that matter), not a list of papers?
- Are the research questions answerable, falsifiable, and limited in number?

## Lens C — Literature
- Rival theories/methods acknowledged and fairly represented? Seminal works absent? Cherry-picking (only papers that support the approach)?
- Recency and coverage of the last 3–5 years; non-English or adjacent-field work that bears on the problem.
- Critical, not descriptive: does each review section end with what is *missing* and why it matters to this thesis?
- Never invent works to criticise the thesis; if unsure a work exists, say "I am not certain", describe the approach family and instruct verification.

## Lens D — Theory, formulation, assumptions
- Every assumption stated, justified, and tested for sensitivity where feasible; hidden assumptions listed by the examiner.
- Mathematical formulation: well-posed? Notation consistent? Objective/constraints complete? Convexity/feasibility/optimality claims justified? Derivations skip steps that matter?
- Model validity: does the formulation represent the real system, or a convenient abstraction? What breaks at the boundary?

## Lens E — Methodology and experimental design
- Choice justified against alternatives (why this and not X?). Selection of data/cases/sample principled, not convenient.
- Validity (internal, external, construct) and reliability: controls, triangulation, repeated runs, uncertainty quantification.
- Fair comparison: baselines of comparable tuning effort, same data and splits, same metrics; metrics appropriate to the decision the work supports.
- Reproducibility: parameters, versions, seeds, data availability, code.
- Ethics, data governance where applicable.

## Lens F — Results and discussion
- Do the results show what the text says they show? Effect sizes vs noise; statistical tests where claims of superiority are made.
- Negative or surprising results reported? Selective reporting suspected (best case only, one dataset/season/site)?
- Alternative explanations considered; boundaries of validity (where it does not apply).
- Discussion links back to literature and to RQs rather than repeating results.
- Generalisability claims proportionate to the evidence (number of sites, datasets, time periods, scenarios).

## Lens G — Structure and writing
- Chapter logic and signposting; each chapter ends by handing the reader to the next.
- Conclusion contains no new material and no claim beyond results.
- Figures/tables referenced and interpreted; captions self-contained.
- Language precision; hedging calibrated; consistent citation style.

## Computational research checks (ML / optimisation / simulation theses)
Apply when the thesis contains models, algorithms, or simulations.
- **Data**: source, period, resolution, missing-data handling, outliers; leakage (future information, normalising on full data, overlapping windows across train/test); chronological splits for time series; test set untouched during tuning.
- **Tuning fairness**: hyperparameter search budget equal across proposed and baseline methods; seeds and repeated runs with mean ± std; sensitivity of the headline gain to hyperparameters.
- **Baselines**: includes simple strong baselines (persistence/seasonal-naive, classical statistical models) and current state-of-the-art, not only weak ones.
- **Ablation**: each component of the proposed hybrid/framework removed in turn; evidence that the gain is from the claimed mechanism.
- **Metrics**: appropriate and complete (scale-free + absolute + probabilistic where decisions depend on uncertainty); aggregated over meaningful horizons; significance tests (e.g., paired tests) or confidence intervals.
- **Optimisation**: convergence evidence, run-to-run variance for metaheuristics, comparison against exact/benchmark solvers where possible, constraint handling, objective weighting justification, Pareto front interpretation.
- **Coupling of stages** (for multi-stage/two-level pipelines): how forecast error propagates into the downstream decision; is the downstream benefit shown with forecast uncertainty, not just with point forecasts or perfect foresight?
- **Practicality**: computational cost, scalability, data requirements, deployment assumptions; validity beyond the test system(s).
- **Economic/technical claims**: assumptions on costs, discount rates, prices, degradation, and constraint limits stated, sourced, and stress-tested.

## Severity guide
- **Critical**: thesis conclusion or main contribution not supported; broken thread between RQ and result; invalid experimental design (e.g., leakage, unfair comparison undermining headline claim); novelty not demonstrated.
- **Major**: significant omission (missing baseline/ablation/limitations), unjustified key assumption, unexplained inconsistency in numbers, overgeneralisation, important literature ignored.
- **Minor**: local errors, unclear derivation step, weak figure interpretation, small notation issues.
- **Presentation**: language, formatting, citation form, typos.

## Epistemic labels
Use **[Fact]** (directly verifiable in the supplied text), **[Inference]** (your reasoning from the text), **[Speculation]** (plausible, unverified). Never present speculation as fact; never invent numbers or references.
