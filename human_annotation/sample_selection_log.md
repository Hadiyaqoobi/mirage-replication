# Sample Selection Log

**Date**: 2026-02-27 15:08
**Random Seed**: 42
**Total transcripts**: 584

## Stratification

| Stratum | Pool Size | Sampled |
|---|---|---|
| Positive-rich (2+ modes) | 299 | 25 |
| Borderline (1 mode) | 125 | 25 |
| Negative (0 modes) | 160 | 25 |
| **Total** | **584** | **75** |

## Passage Extraction Method
- Window size: 300 words
- Selection: Sliding window (step=50 words) maximizing tier-1 keyword count
- Fallback: Middle third of transcript if no tier-1 keywords found

## Stratum Distribution in Sample
- Positive-rich: 25
- Borderline: 25
- Negative: 25
