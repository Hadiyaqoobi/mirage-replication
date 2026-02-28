# Investigation 6: Adjusted Prevalence Estimates

**Date**: 2026-02-27 12:48

## Grounding Verification Rates (from 62 co-occurrence cases)

| Mode | Checked | Any Verified | First-Person | Verify Rate | FP Rate |
|---|---|---|---|---|---|
| Phantom Env Bugs | 62 | 17 | 9 | 27.4% | 14.5% |
| Context Amnesia | 62 | 56 | 22 | 90.3% | 35.5% |

## Prevalence Estimates

| Failure Mode | 3B Raw (N=584) | 8B Raw (N=583) | Strict Filter | Grounded Est. | 1st-Person Est. |
|---|---|---|---|---|---|
| Death Loops | 85 (14.6%) | 1 (0.2%) | 4 (0.7%) | 4 (0.7%) | 2 (0.3%) |
| Phantom Env Bugs | 133 (22.8%) | 28 (4.8%) | 6 (1.0%) | 36 (6.2%) | 19 (3.3%) |
| Silent Regressions | 195 (33.4%) | 107 (18.4%) | 18 (3.1%) | 18 (3.1%) | 9 (1.5%) |
| Context Amnesia | 75 (12.8%) | 32 (5.5%) | 5 (0.9%) | 68 (11.6%) | 27 (4.6%) |
| Human Bail-Out | 327 (56.0%) | 405 (69.5%) | 19 (3.3%) | 19 (3.3%) | 10 (1.6%) |

## Interpretation

The grounded estimates use verification rates from the 62 co-occurrence subsample as a proxy.
This is a **rough approximation** — true adjusted prevalence would require grounding ALL
815 positive classifications against transcript evidence.

**Key caveat**: The co-occurrence subsample may not be representative of all positives.
Videos with co-occurring modes may have different verification rates than single-mode cases.

## Recommended Reporting

For the paper, report:
1. **Raw prevalence** (with caveat about LLM over-classification)
2. **Strict-filtered prevalence** (most conservative)
3. **Best estimate** = midpoint between strict and grounded
