# Investigation 4: Alternative Statistical Approaches

**Date**: 2026-02-27 12:48

## Methods Applied
1. Fisher's Exact Test (gold standard for small samples)
2. Barnard's Exact Test (more powerful than Fisher's for 2x2)
3. Bayesian posterior P(OR > 1)
4. Log-linear Poisson regression (interaction term)
5. Exact confidence intervals (statsmodels Table2x2)

---

## Dataset: original_3b (N=584)

### Phantom Env Bugs x Context Amnesia

```
              Amnesia+  Amnesia-
Phantom+         62        71
Phantom-         13       438
```

**1. Fisher's Exact Test**
- OR = 29.4215, p = 0.00000000
- Significant (p < 0.005): YES

**2. Barnard's Exact Test**
- Statistic = 13.2480, p = 0.00000000
- Significant (p < 0.005): YES

**3. Bayesian Analysis (non-informative prior)**
- P(OR > 1) = 1.000000
- Posterior median OR = 29.20
- 95% credible interval: [15.77, 57.47]
- Excludes 1.0: YES

**4. Log-Linear Poisson Regression**
- Interaction coefficient: 3.3817
- Interaction OR (exp): 29.4215
- Interaction p-value: 0.00000000
- Significant (p < 0.005): YES

**5. Exact Confidence Intervals (Table2x2)**
- OR = 29.4215
- 95% CI: [15.3850, 56.2639]
- Excludes 1.0: YES

**Agreement Summary**: 2/5 methods agree on significance at alpha=0.005
- Significant methods: Fisher's, Bayesian

---

## Dataset: original_8b (N=583)

### Phantom Env Bugs x Context Amnesia

```
              Amnesia+  Amnesia-
Phantom+         15        13
Phantom-         17       538
```

**1. Fisher's Exact Test**
- OR = 36.5158, p = 0.00000000
- Significant (p < 0.005): YES

**2. Barnard's Exact Test**
- Statistic = 11.4491, p = 0.00000000
- Significant (p < 0.005): YES

**3. Bayesian Analysis (non-informative prior)**
- P(OR > 1) = 1.000000
- Posterior median OR = 36.29
- 95% credible interval: [15.24, 90.14]
- Excludes 1.0: YES

**4. Log-Linear Poisson Regression**
- Interaction coefficient: 3.5977
- Interaction OR (exp): 36.5158
- Interaction p-value: 0.00000000
- Significant (p < 0.005): YES

**5. Exact Confidence Intervals (Table2x2)**
- OR = 36.5158
- 95% CI: [15.0580, 88.5512]
- Excludes 1.0: YES

**Agreement Summary**: 2/5 methods agree on significance at alpha=0.005
- Significant methods: Fisher's, Bayesian

---

## Dataset: inclusive_3b (N=584)

### Phantom Env Bugs x Context Amnesia

```
              Amnesia+  Amnesia-
Phantom+          4         8
Phantom-          6       566
```

**1. Fisher's Exact Test**
- OR = 47.1667, p = 0.00002027
- Significant (p < 0.005): YES

**2. Barnard's Exact Test**
- Statistic = 8.5316, p = 0.00024664
- Significant (p < 0.005): YES

**3. Bayesian Analysis (non-informative prior)**
- P(OR > 1) = 1.000000
- Posterior median OR = 47.44
- 95% credible interval: [10.89, 197.61]
- Excludes 1.0: YES

**4. Log-Linear Poisson Regression**
- Interaction coefficient: 3.8537
- Interaction OR (exp): 47.1667
- Interaction p-value: 0.00000017
- Significant (p < 0.005): YES

**5. Exact Confidence Intervals (Table2x2)**
- OR = 47.1667
- 95% CI: [11.1211, 200.0430]
- Excludes 1.0: YES

**Agreement Summary**: 2/5 methods agree on significance at alpha=0.005
- Significant methods: Fisher's, Bayesian

---

## Dataset: strict_3b (N=584)

### Phantom Env Bugs x Context Amnesia

```
              Amnesia+  Amnesia-
Phantom+          3         3
Phantom-          2       576
```

**1. Fisher's Exact Test**
- OR = 288.0000, p = 0.00000601
- Significant (p < 0.005): YES

**2. Barnard's Exact Test**
- Statistic = 13.1334, p = 0.00001628
- Significant (p < 0.005): YES

**3. Bayesian Analysis (non-informative prior)**
- P(OR > 1) = 1.000000
- Posterior median OR = 274.98
- 95% credible interval: [37.77, 2584.65]
- Excludes 1.0: YES

**4. Log-Linear Poisson Regression**
- Interaction coefficient: 5.6630
- Interaction OR (exp): 288.0000
- Interaction p-value: 0.00000016
- Significant (p < 0.005): YES

**5. Exact Confidence Intervals (Table2x2)**
- OR = 288.0000
- 95% CI: [34.6183, 2395.9572]
- Excludes 1.0: YES

**Agreement Summary**: 2/5 methods agree on significance at alpha=0.005
- Significant methods: Fisher's, Bayesian

---

## All Pairs: Fisher's Exact Test (Strict 3B)

| Mode A | Mode B | a | b | c | d | Fisher OR | Fisher p | Sig? |
|---|---|---|---|---|---|---|---|---|
| Death Loops | Phantom Env Bugs | 1 | 3 | 5 | 575 | 38.33x | 0.040570 | no |
| Death Loops | Silent Regressions | 3 | 1 | 15 | 565 | 113.00x | 0.000097 | YES |
| Death Loops | Context Amnesia | 0 | 4 | 5 | 575 | 0.00x | 1.000000 | no |
| Death Loops | Human Bail-Out | 2 | 2 | 17 | 563 | 33.12x | 0.005795 | no |
| Phantom Env Bugs | Silent Regressions | 3 | 3 | 15 | 563 | 37.53x | 0.000466 | YES |
| Phantom Env Bugs | Context Amnesia | 3 | 3 | 2 | 576 | 288.00x | 0.000006 | YES |
| Phantom Env Bugs | Human Bail-Out | 3 | 3 | 16 | 562 | 35.12x | 0.000551 | YES |
| Silent Regressions | Context Amnesia | 2 | 16 | 3 | 563 | 23.46x | 0.008503 | no |
| Silent Regressions | Human Bail-Out | 10 | 8 | 9 | 557 | 77.36x | 0.000000 | YES |
| Context Amnesia | Human Bail-Out | 3 | 2 | 16 | 563 | 52.78x | 0.000281 | YES |
