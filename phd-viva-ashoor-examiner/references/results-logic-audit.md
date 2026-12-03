# Results: Logic & Academic-Soundness Audit

Apply to every results chapter. For each headline result ask the questions below and record the answer with a location. Tag [Fact]/[Inference]/[Speculation].

## A. Is the result logically possible and internally coherent?
- Does the result obey the method's own constraints and the laws of the field (conservation laws, physical or biological limits, non-negativity, expected monotonic trends such as a richer model not being worse in a relaxed problem)?
- Are the trends the right direction and plausible in size? A very large gain from a minor change needs an explanation; an improvement that contradicts theory needs evidence.
- Do ablations nest correctly (each richer variant includes the simpler one)? If a richer model is worse on an objective, is a trade-off explained?
- Is each causal sentence ("because", "due to", "driven by") backed by a result that isolates that cause, or only by correlation between cases?
- Do conclusions of the type "more robust / more reliable / generalises / scales" rest on a comparison actually run?

## B. Is the evidence academically sufficient?
- Baselines: a recognised method or published benchmark on the same data, tuned equally. Comparison to only the candidate's own ablations is not benchmarking.
- Repetition: stochastic algorithms need multiple independent runs, with mean, std, best/worst, and a significance test. A single run is an anecdote.
- Sensitivity: key assumptions (prices, rates, scenario count, bounds, weights, load growth) varied one at a time; report where the conclusion flips.
- Validation: model validated against an independent tool (e.g. power-flow solver) or published results; convergence shown; optimality gap or bound reported where possible.
- Uncertainty handling: scenario generation and reduction justified (number of scenarios vs representativeness, stability of the solution as scenarios increase, out-of-sample test); is the stochastic model non-anticipative (first-stage decisions identical across scenarios)?
- Generalisation: results on one test system/year/location claimed as general.
- Multi-criteria or multi-objective work: the aggregation or ranking method is justified and the result's sensitivity to weights or criteria is shown.
- Prediction/ML component (if any): leakage, split, horizon, metrics, baselines, and whether prediction error is propagated to any downstream decision.

## C. Is the claim stronger than the evidence?
List every superlative or generalisation ("best", "robust", "reliable", "significantly", "optimal", "guarantees", "first") and give the exact result that supports it, or mark UNSUPPORTED. Check "optimal" claims for heuristics (no global-optimality guarantee). Check abstract/conclusion verbs against the results verbs.

## D. Alternative explanations
For each main result name at least one rival explanation (data artefact, parameter choice, bound-limited solution, scenario set, random seed, objective scaling) and say which evidence excludes it. Solutions sitting on a bound are constraint-driven, not optimum-driven.

## E. Literature positioning of results
Compared like with like (same system, same assumptions)? Differences in assumptions disclosed? Improvement claims versus prior work must cite numbers from the cited source; with the reference PDFs supplied, check them (see reference-audit.md).

## Output
Add a "Results logic" block to the report: finding, location, which test above fails, severity, fix or defence.
