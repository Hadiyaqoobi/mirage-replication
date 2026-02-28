# Dictionary-Based Co-Occurrence Analysis

**N** = 582 transcripts, **Alpha (Bonferroni)** = 0.00333

## Continuous: Spearman Correlation of Keyword Densities

| Domain A | Domain B | Spearman r | p-value | Sig? |
|---|---|---|---|---|
| silent_breakage | trust_loss | 0.1349 | 0.00110644 | YES |
| silent_breakage | hallucination | 0.1342 | 0.00117757 | YES |
| repetitive_failure | silent_breakage | 0.1198 | 0.00380609 | no |
| environment_issues | trust_loss | -0.0910 | 0.02812535 | no |
| context_loss | silent_breakage | 0.0802 | 0.05325091 | no |
| environment_issues | silent_breakage | -0.0769 | 0.06357462 | no |
| environment_issues | repetitive_failure | 0.0602 | 0.14675156 | no |
| repetitive_failure | hallucination | 0.0526 | 0.20476435 | no |
| repetitive_failure | trust_loss | 0.0445 | 0.28372366 | no |
| environment_issues | hallucination | -0.0429 | 0.30133958 | no |
| context_loss | trust_loss | -0.0416 | 0.31661541 | no |
| context_loss | hallucination | 0.0219 | 0.59786746 | no |
| environment_issues | context_loss | -0.0212 | 0.60951830 | no |
| trust_loss | hallucination | 0.0143 | 0.73105330 | no |
| context_loss | repetitive_failure | 0.0008 | 0.98470328 | no |

## Categorical: Fisher's Exact Test (Strict: tier1 >= 1)

| Domain A | Domain B | a | b | c | d | OR | p-value | Sig? |
|---|---|---|---|---|---|---|---|---|
| environment_issues | repetitive_failure | 31 | 37 | 111 | 403 | 3.04 | 0.00006356 | YES |
| repetitive_failure | silent_breakage | 36 | 106 | 58 | 382 | 2.24 | 0.00098682 | YES |
| environment_issues | hallucination | 31 | 37 | 137 | 377 | 2.31 | 0.00250226 | YES |
| context_loss | repetitive_failure | 50 | 98 | 92 | 342 | 1.90 | 0.00272614 | YES |
| repetitive_failure | hallucination | 55 | 87 | 113 | 327 | 1.83 | 0.00392097 | no |
| context_loss | hallucination | 55 | 93 | 113 | 321 | 1.68 | 0.01169109 | no |
| silent_breakage | hallucination | 37 | 57 | 131 | 357 | 1.77 | 0.01794416 | no |
| trust_loss | hallucination | 25 | 34 | 143 | 380 | 1.95 | 0.02220877 | no |
| silent_breakage | trust_loss | 16 | 78 | 43 | 445 | 2.12 | 0.02369502 | no |
| repetitive_failure | trust_loss | 22 | 120 | 37 | 403 | 2.00 | 0.02400139 | no |
| environment_issues | context_loss | 25 | 43 | 123 | 391 | 1.85 | 0.02642366 | no |
| context_loss | silent_breakage | 30 | 118 | 64 | 370 | 1.47 | 0.12162632 | no |
| environment_issues | trust_loss | 10 | 58 | 49 | 465 | 1.64 | 0.19832273 | no |
| environment_issues | silent_breakage | 14 | 54 | 80 | 434 | 1.41 | 0.29413816 | no |
| context_loss | trust_loss | 16 | 132 | 43 | 391 | 1.10 | 0.75361262 | no |

## Categorical: Fisher's Exact Test (Moderate: weighted >= 5)

| Domain A | Domain B | a | b | c | d | OR | p-value | Sig? |
|---|---|---|---|---|---|---|---|---|
| environment_issues | repetitive_failure | 143 | 171 | 71 | 197 | 2.32 | 0.00000201 | YES |
| repetitive_failure | silent_breakage | 66 | 148 | 52 | 316 | 2.71 | 0.00000214 | YES |
| silent_breakage | trust_loss | 54 | 64 | 108 | 356 | 2.78 | 0.00000312 | YES |
| repetitive_failure | trust_loss | 80 | 134 | 82 | 286 | 2.08 | 0.00011917 | YES |
| context_loss | silent_breakage | 110 | 380 | 8 | 84 | 3.04 | 0.00176212 | YES |
| environment_issues | context_loss | 278 | 36 | 212 | 56 | 2.04 | 0.00206735 | YES |
| repetitive_failure | hallucination | 50 | 164 | 49 | 319 | 1.98 | 0.00278880 | YES |
| silent_breakage | hallucination | 31 | 87 | 68 | 396 | 2.08 | 0.00388469 | no |
| trust_loss | hallucination | 39 | 123 | 60 | 360 | 1.90 | 0.00658818 | no |
| environment_issues | trust_loss | 101 | 213 | 61 | 207 | 1.61 | 0.01233291 | no |
| context_loss | repetitive_failure | 189 | 301 | 25 | 67 | 1.68 | 0.04479269 | no |
| context_loss | trust_loss | 144 | 346 | 18 | 74 | 1.71 | 0.05758688 | no |
| environment_issues | silent_breakage | 71 | 243 | 47 | 221 | 1.37 | 0.14767947 | no |
| environment_issues | hallucination | 60 | 254 | 39 | 229 | 1.39 | 0.15174111 | no |
| context_loss | hallucination | 84 | 406 | 15 | 77 | 1.06 | 1.00000000 | no |