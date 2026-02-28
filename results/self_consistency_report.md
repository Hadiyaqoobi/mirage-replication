# Self-Consistency Check (Intra-Model Reliability)

**Date**: 2026-02-28 01:08
**Purpose**: Verify temperature=0.0 produces deterministic outputs
**Sample**: 10 passages x 3 runs x 3 models = 90 total classifications
**Random seed**: 77 (stratified: 4 positive_rich, 3 borderline, 3 negative)

## Summary

| Model | Consistent | Total | Rate |
|---|---|---|---|
| Llama 3.2 (3B) | 10 | 10 | 100.0% |
| Llama 3.1 (8B) | 10 | 10 | 100.0% |
| Gemini 2.5 Pro | 10 | 10 | 100.0% |

## Passage-Level Details


### Llama 3.2 (3B)

| Passage | Run 1 | Run 2 | Run 3 | Consistent? |
|---|---|---|---|---|
| P009 | [0, 1, 0, 1, 0] | [0, 1, 0, 1, 0] | [0, 1, 0, 1, 0] | Yes |
| P011 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P007 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P008 | [0, 0, 0, 1, 0] | [0, 0, 0, 1, 0] | [0, 0, 0, 1, 0] | Yes |
| P032 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P029 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P035 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P066 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P068 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P070 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |

### Llama 3.1 (8B)

| Passage | Run 1 | Run 2 | Run 3 | Consistent? |
|---|---|---|---|---|
| P009 | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | Yes |
| P011 | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | Yes |
| P007 | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | Yes |
| P008 | [0, 0, 0, 1, 0] | [0, 0, 0, 1, 0] | [0, 0, 0, 1, 0] | Yes |
| P032 | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | Yes |
| P029 | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | Yes |
| P035 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P066 | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | Yes |
| P068 | [0, 1, 0, 0, 0] | [0, 1, 0, 0, 0] | [0, 1, 0, 0, 0] | Yes |
| P070 | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | [0, 0, 0, 0, 1] | Yes |

### Gemini 2.5 Pro

| Passage | Run 1 | Run 2 | Run 3 | Consistent? |
|---|---|---|---|---|
| P009 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P011 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P007 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P008 | [0, 0, 1, 0, 0] | [0, 0, 1, 0, 0] | [0, 0, 1, 0, 0] | Yes |
| P032 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P029 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P035 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P066 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P068 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |
| P070 | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | [0, 0, 0, 0, 0] | Yes |

## Interpretation

All models produced identical binary classifications across all repeated runs, confirming that temperature=0.0 yields fully deterministic outputs. GPU floating-point non-determinism did not affect classification decisions.

## Paper-Ready Sentence

> "To verify deterministic output at temperature=0.0, we ran 10 randomly selected passages through each model three times. All three models (Llama 3B, Llama 8B, and Gemini 2.5 Pro) produced identical binary classifications across repeated runs (N=90 classification pairs), confirming intra-model reliability."
