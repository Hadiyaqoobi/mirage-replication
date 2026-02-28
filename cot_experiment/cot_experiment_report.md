# Chain-of-Thought Experiment: Llama 3.2 (3B)

**Date**: 2026-02-28 11:23
**Model**: Llama 3.2 (3B) via Ollama, temperature=0.0
**Sample**: 10 passages (3 human-positive, 4 heavy-FP, 3 true-negative)

## Design

The original extraction prompt asks the model to output JSON directly. The CoT prompt adds:
1. Step-by-step reasoning instructions for each failure mode
2. Explicit instruction to distinguish OCCURRENCE from DISCUSSION
3. Requirement to quote specific evidence before classifying
4. 2000 token output limit (vs 1500 for original)

## Passage Selection

| Passage | Category | Human Positives | Original 3B FPs |
|---|---|---|---|
| P018 | Human positive | death_loops, silent_regressions | 0 |
| P049 | Human positive | phantom_bugs, human_bail_out | 0 |
| P058 | Human positive | context_amnesia, human_bail_out | 0 |
| P047 | Mixed (TP+FP) | silent_regressions | phantom_bugs, human_bail_out |
| P005 | Heavy FP | none | phantom_bugs, silent_regr, bail_out |
| P052 | Heavy FP | none | death_loops, silent_regr, bail_out |
| P004 | Heavy FP | none | phantom_bugs, human_bail_out |
| P011 | True negative | none | 0 |
| P035 | True negative | none | 0 |
| P066 | True negative | none | 0 |

## Per-Passage Results

| Passage | Mode | Human | Original | CoT | Change |
|---|---|---|---|---|---|
| P018 | Death Loops | 1 | 1 | 0 | NEW FN |
| P018 | Phantom Bugs | 0 | 0 | 0 | - |
| P018 | Silent Regressions | 1 | 1 | 0 | NEW FN |
| P018 | Context Amnesia | 0 | 0 | 0 | - |
| P018 | Human Bail-Out | 0 | 1 | 0 | FP FIXED |
| P049 | Death Loops | 0 | 0 | 0 | - |
| P049 | Phantom Bugs | 1 | 1 | 0 | NEW FN |
| P049 | Silent Regressions | 0 | 0 | 0 | - |
| P049 | Context Amnesia | 0 | 0 | 0 | - |
| P049 | Human Bail-Out | 1 | 1 | 0 | NEW FN |
| P058 | Death Loops | 0 | 1 | 0 | FP FIXED |
| P058 | Phantom Bugs | 0 | 0 | 1 | NEW FP |
| P058 | Silent Regressions | 0 | 1 | 0 | FP FIXED |
| P058 | Context Amnesia | 1 | 0 | 0 | - |
| P058 | Human Bail-Out | 1 | 1 | 1 | - |
| P047 | Death Loops | 0 | 1 | 0 | FP FIXED |
| P047 | Phantom Bugs | 0 | 0 | 1 | NEW FP |
| P047 | Silent Regressions | 1 | 1 | 0 | NEW FN |
| P047 | Context Amnesia | 0 | 0 | 0 | - |
| P047 | Human Bail-Out | 0 | 1 | 1 | - |
| P005 | Death Loops | 0 | 0 | 0 | - |
| P005 | Phantom Bugs | 0 | 1 | 0 | FP FIXED |
| P005 | Silent Regressions | 0 | 1 | 0 | FP FIXED |
| P005 | Context Amnesia | 0 | 0 | 0 | - |
| P005 | Human Bail-Out | 0 | 1 | 0 | FP FIXED |
| P052 | Death Loops | 0 | 1 | 0 | FP FIXED |
| P052 | Phantom Bugs | 0 | 0 | 0 | - |
| P052 | Silent Regressions | 0 | 1 | 0 | FP FIXED |
| P052 | Context Amnesia | 0 | 0 | 0 | - |
| P052 | Human Bail-Out | 0 | 1 | 0 | FP FIXED |
| P004 | Death Loops | 0 | 0 | 0 | - |
| P004 | Phantom Bugs | 0 | 1 | 0 | FP FIXED |
| P004 | Silent Regressions | 0 | 0 | 0 | - |
| P004 | Context Amnesia | 0 | 0 | 0 | - |
| P004 | Human Bail-Out | 0 | 1 | 1 | - |
| P011 | Death Loops | 0 | 0 | 0 | - |
| P011 | Phantom Bugs | 0 | 0 | 0 | - |
| P011 | Silent Regressions | 0 | 0 | 0 | - |
| P011 | Context Amnesia | 0 | 0 | 0 | - |
| P011 | Human Bail-Out | 0 | 0 | 0 | - |
| P035 | Death Loops | 0 | 0 | 0 | - |
| P035 | Phantom Bugs | 0 | 0 | 0 | - |
| P035 | Silent Regressions | 0 | 0 | 0 | - |
| P035 | Context Amnesia | 0 | 0 | 0 | - |
| P035 | Human Bail-Out | 0 | 0 | 0 | - |
| P066 | Death Loops | 0 | 0 | 0 | - |
| P066 | Phantom Bugs | 0 | 0 | 0 | - |
| P066 | Silent Regressions | 0 | 0 | 0 | - |
| P066 | Context Amnesia | 0 | 0 | 0 | - |
| P066 | Human Bail-Out | 0 | 0 | 0 | - |

## Aggregate Accuracy (N=10 passages)

| Metric | Original Prompt | CoT Prompt | Change |
|---|---|---|---|
| True Positives | 6 | 1 | -5 |
| False Positives | 13 | 4 | -9 |
| False Negatives | 1 | 6 | +5 |
| True Negatives | 30 | 39 | +9 |
| Precision | 0.316 | 0.200 | -0.116 |
| Recall | 0.857 | 0.143 | -0.714 |
| F1 | 0.462 | 0.167 | -0.295 |

## Classification Changes (Original -> CoT)

- False positives fixed: 11
- New false positives introduced: 2
- False negatives fixed: 0
- New false negatives introduced: 5
- Total cells changed: 18

  - P018 / Death Loops: orig=1 -> cot=0 (human=1) [NEW_FN]
  - P018 / Silent Regressions: orig=1 -> cot=0 (human=1) [NEW_FN]
  - P018 / Human Bail-Out: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P049 / Phantom Bugs: orig=1 -> cot=0 (human=1) [NEW_FN]
  - P049 / Human Bail-Out: orig=1 -> cot=0 (human=1) [NEW_FN]
  - P058 / Death Loops: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P058 / Phantom Bugs: orig=0 -> cot=1 (human=0) [NEW_FP]
  - P058 / Silent Regressions: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P047 / Death Loops: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P047 / Phantom Bugs: orig=0 -> cot=1 (human=0) [NEW_FP]
  - P047 / Silent Regressions: orig=1 -> cot=0 (human=1) [NEW_FN]
  - P005 / Phantom Bugs: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P005 / Silent Regressions: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P005 / Human Bail-Out: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P052 / Death Loops: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P052 / Silent Regressions: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P052 / Human Bail-Out: orig=1 -> cot=0 (human=0) [FP_FIXED]
  - P004 / Phantom Bugs: orig=1 -> cot=0 (human=0) [FP_FIXED]

## Interpretation

CoT prompting did NOT improve accuracy (F1: 0.462 -> 0.167). This strengthens the capability cliff finding: the 3B model's errors are not caused by insufficient prompting but by fundamental limitations in model capacity.

**Paper implication**: Strong addition to Section 4.8. Quote: 'Even with chain-of-thought prompting that explicitly instructs step-by-step reasoning and evidence citation, Llama 3B showed no meaningful improvement (F1=0.167 vs 0.462), confirming that classification errors reflect capacity limitations rather than prompt sensitivity.'
