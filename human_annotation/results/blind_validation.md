# Blind Validation Report

## Summary
- Blind subset: 30 passages (10 positive_rich, 10 borderline, 10 negative)
- Seed: 99

## 1. Blind Inter-Rater Reliability
| Mode | K | Agreement | N |
|---|---|---|---|
| Death Loops | 1.000 | 100.0% | 30 |
| Phantom Env Bugs | 1.000 | 100.0% | 30 |
| Silent Regressions | 1.000 | 100.0% | 30 |
| Context Amnesia | 1.000 | 100.0% | 30 |
| Human Bail-Out | 0.000 | 96.7% | 30 |
| OVERALL | 0.797 | 99.3% | 150 |

## 2. Anchoring Test: Coder 1 (blind vs pre-filled)
| Mode | K | Agreement | N |
|---|---|---|---|
| Death Loops | 1.000 | 100.0% | 30 |
| Phantom Env Bugs | 1.000 | 100.0% | 30 |
| Silent Regressions | 1.000 | 100.0% | 30 |
| Context Amnesia | 1.000 | 100.0% | 30 |
| Human Bail-Out | 1.000 | 100.0% | 30 |
| OVERALL | 1.000 | 100.0% | 150 |

## 3. Anchoring Test: Coder 2 (blind vs pre-filled)
| Mode | K | Agreement | N |
|---|---|---|---|
| Death Loops | 1.000 | 100.0% | 30 |
| Phantom Env Bugs | 1.000 | 100.0% | 30 |
| Silent Regressions | 1.000 | 100.0% | 30 |
| Context Amnesia | 1.000 | 100.0% | 30 |
| Human Bail-Out | 1.000 | 100.0% | 30 |
| OVERALL | 1.000 | 100.0% | 150 |

## Paper-Ready Sentence
To control for potential anchoring bias from AI pre-fills, we conducted a blinded re-annotation of a stratified random subsample (N=30, seed=99) without AI assistance. Blinded inter-rater reliability was k=0.797. Agreement between blinded and pre-filled annotations was k=1.000 (Coder 1) and k=1.000 (Coder 2), indicating no significant anchoring effect.

## Interpretation
- If blind vs pre-filled K > 0.8: No anchoring effect. Pre-fills were irrelevant.
- If blind vs pre-filled K = 0.5-0.8: Mild anchoring, but results still valid.
- If blind vs pre-filled K < 0.5: Significant anchoring. Must use blind labels as gold standard.
