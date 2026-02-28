# Definitive Comparison Tables (Passage-Level, All Methods)

**Date**: 2026-02-28 01:09
**N** = 74 passages, all methods evaluated on same 300-word excerpts
**Human consensus**: 10 positives across 366 resolved cells (4 excluded due to coder disagreement)

## Table 4.1: Prevalence by Method

| Mode | Human | Gemini Pro | Gemini Flash | Llama 3B | Llama 8B |
|---|---|---|---|---|---|
| Death Loops | 1 (1%) | 1 (1%) | 2 (3%) | 2 (3%) | 0 (0%) |
| Phantom Bugs | 1 (1%) | 1 (1%) | 1 (1%) | 20 (27%) | 15 (20%) |
| Silent Regr. | 3 (4%) | 3 (4%) | 2 (3%) | 5 (7%) | 7 (9%) |
| Ctx Amnesia | 3 (4%) | 3 (4%) | 1 (1%) | 7 (9%) | 7 (9%) |
| Human Bail-Out | 2 (3%) | 2 (3%) | 1 (1%) | 28 (38%) | 51 (69%) |
| **TOTAL** | **10** | **10** | **7** | **62** | **80** |

## Table 4.2: Classification Accuracy vs Human Consensus

| Method | Precision | Recall | F1 | Cohen's Kappa | TP | FP | FN | TN |
|---|---|---|---|---|---|---|---|---|
| Gemini 2.5 Pro | 1.000 | 1.000 | 1.000 | 1.000 | 10 | 0 | 0 | 356 |
| Gemini 2.5 Flash | 0.857 | 0.600 | 0.706 | 0.699 | 6 | 1 | 4 | 355 |
| Llama 3.2 (3B) | 0.097 | 0.600 | 0.167 | 0.126 | 6 | 56 | 4 | 300 |
| Llama 3.1 (8B) | 0.038 | 0.300 | 0.068 | 0.021 | 3 | 75 | 7 | 281 |

## Table 4.3: Per-Mode Cohen's Kappa vs Human Consensus

| Mode | Gemini Pro | Gemini Flash | Llama 3B | Llama 8B |
|---|---|---|---|---|
| Death Loops | 1.000 | 0.660 | 0.660 | 0.000 |
| Phantom Bugs | 1.000 | 1.000 | 0.071 | 0.102 |
| Silent Regr. | 1.000 | 0.793 | 0.210 | -0.060 |
| Ctx Amnesia | 1.000 | 0.490 | 0.151 | 0.363 |
| Human Bail-Out | 1.000 | 0.660 | 0.086 | -0.056 |

## Table 4.4: Pairwise Cohen's Kappa (All Methods)

| Method A | Method B | Kappa | Interpretation |
|---|---|---|---|
| Human | Gemini 2.5 Pro | **1.000** | almost perfect |
| Human | Gemini 2.5 Flash | **0.699** | substantial |
| Human | Llama 3.2 (3B) | **0.126** | slight |
| Human | Llama 3.1 (8B) | **0.021** | slight |
| Gemini 2.5 Pro | Gemini 2.5 Flash | **0.699** | substantial |
| Gemini 2.5 Pro | Llama 3.2 (3B) | **0.126** | slight |
| Gemini 2.5 Pro | Llama 3.1 (8B) | **0.020** | slight |
| Gemini 2.5 Flash | Llama 3.2 (3B) | **0.085** | slight |
| Gemini 2.5 Flash | Llama 3.1 (8B) | **-0.012** | less than chance |
| Llama 3.2 (3B) | Llama 3.1 (8B) | **0.323** | fair |

## Table 4.5: Phantom Bug x Context Amnesia Co-Occurrence

| Method | Both | Phantom Only | Amnesia Only | Neither |
|---|---|---|---|---|
| Human | 0 | 1 | 3 | 69 |
| Gemini 2.5 Pro | 0 | 1 | 3 | 70 |
| Gemini 2.5 Flash | 0 | 1 | 1 | 72 |
| Llama 3.2 (3B) | 6 | 14 | 1 | 53 |
| Llama 3.1 (8B) | 6 | 9 | 1 | 58 |

## Table 4.6: False Positive Analysis by Mode

Shows which modes each model over-detects relative to human consensus.

| Mode | Gemini Pro FP | Gemini Flash FP | Llama 3B FP | Llama 8B FP |
|---|---|---|---|---|
| Death Loops | 0 | 1 | 1 | 0 |
| Phantom Bugs | 0 | 0 | 19 | 14 |
| Silent Regr. | 0 | 0 | 4 | 7 |
| Ctx Amnesia | 0 | 0 | 6 | 5 |
| Human Bail-Out | 0 | 0 | 26 | 49 |

## Table 4.7: Perturbation Test Summary (Capability Cliff)

| Model | Phantom Flip Rate | Amnesia Flip Rate | Classification Basis |
|---|---|---|---|
| Llama 3.2 (3B) | 27/30 (90.0%) | 30/30 (100.0%) | Keyword-triggered |
| Gemini 2.5 Pro | 0/30 (0.0%) | 5/30 (16.7%) | Semantically grounded |

## Table 4.8: Self-Consistency Check

| Model | Consistent | Total | Rate |
|---|---|---|---|
| Llama 3.2 (3B) | 10 | 10 | 100.0% |
| Llama 3.1 (8B) | 10 | 10 | 100.0% |
| Gemini 2.5 Pro | 10 | 10 | 100.0% |

## Statistical Notes

1. **Low base rate**: Human consensus identified 10 true positives across 366 resolved cells (2.7% prevalence). Confidence intervals for recall are wide due to small absolute counts.

2. **Disagreements excluded**: 4 cells where human coders disagreed (value=null) are excluded from all accuracy computations.

3. **Passage-level only**: All model classifications in these tables use the same 300-word passages that human coders annotated. No transcript-level confounders.

4. **Deterministic**: All models ran at temperature=0.0. Self-consistency check confirmed 100% reproducibility across 3 repeated runs per model.
