# Statistical Summary — All Reported Findings

Every finding includes: test statistic, p-value, effect size, 95% CI, N

## 1. Pairwise Domain Density Correlations (Spearman)

| Domain A | Domain B | N | r | p-value | Sig (Bonf) | Effect Size |
|---|---|---|---|---|---|---|
| environment_issues | context_loss | 582 | -0.0212 | 6.10e-01 | no | negligible |
| environment_issues | repetitive_failure | 582 | 0.0602 | 1.47e-01 | no | negligible |
| environment_issues | silent_breakage | 582 | -0.0769 | 6.36e-02 | no | negligible |
| environment_issues | trust_loss | 582 | -0.0910 | 2.81e-02 | no | negligible |
| environment_issues | hallucination | 582 | -0.0429 | 3.01e-01 | no | negligible |
| context_loss | repetitive_failure | 582 | 0.0008 | 9.85e-01 | no | negligible |
| context_loss | silent_breakage | 582 | 0.0802 | 5.33e-02 | no | negligible |
| context_loss | trust_loss | 582 | -0.0416 | 3.17e-01 | no | negligible |
| context_loss | hallucination | 582 | 0.0219 | 5.98e-01 | no | negligible |
| repetitive_failure | silent_breakage | 582 | 0.1198 | 3.81e-03 | no | small |
| repetitive_failure | trust_loss | 582 | 0.0445 | 2.84e-01 | no | negligible |
| repetitive_failure | hallucination | 582 | 0.0526 | 2.05e-01 | no | negligible |
| silent_breakage | trust_loss | 582 | 0.1349 | 1.11e-03 | YES | small |
| silent_breakage | hallucination | 582 | 0.1342 | 1.18e-03 | YES | small |
| trust_loss | hallucination | 582 | 0.0143 | 7.31e-01 | no | negligible |

## 2. Corpus-Wide Sentiment

- N = 582
- Mean compound sentiment: 0.9875
- Std: 0.1475
- 95% CI: [0.9949, 1.0000]

## 3. Frustration × Domain Correlations

| Domain | N | Spearman r | p-value | Sig (Bonf) |
|---|---|---|---|---|
| environment_issues | 582 | -0.1491 | 3.05e-04 | YES |
| context_loss | 582 | 0.0126 | 7.61e-01 | no |
| repetitive_failure | 582 | 0.0649 | 1.18e-01 | no |
| silent_breakage | 582 | 0.0343 | 4.08e-01 | no |
| trust_loss | 582 | 0.1212 | 3.40e-03 | YES |
| hallucination | 582 | 0.0700 | 9.17e-02 | no |