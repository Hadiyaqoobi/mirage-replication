# Dictionary vs LLM Classification Comparison

## environment_issues vs LLM `phantom_environment_bugs`

### LLM 3B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 71 | 243 |
| Dict- | 62 | 206 |

- Agreement: 47.6%
- Cohen's Kappa: -0.0050
- Dict positives: 314
- LLM positives: 133

### LLM 8B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 13 | 301 |
| Dict- | 15 | 253 |

- Agreement: 45.7%
- Cohen's Kappa: -0.0135
- Dict positives: 314
- LLM positives: 28

## context_loss vs LLM `context_amnesia`

### LLM 3B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 61 | 429 |
| Dict- | 14 | 78 |

- Agreement: 23.9%
- Cohen's Kappa: -0.0098
- Dict positives: 490
- LLM positives: 75

### LLM 8B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 27 | 463 |
| Dict- | 5 | 87 |

- Agreement: 19.6%
- Cohen's Kappa: 0.0002
- Dict positives: 490
- LLM positives: 32

## repetitive_failure vs LLM `death_loops`

### LLM 3B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 29 | 185 |
| Dict- | 56 | 312 |

- Agreement: 58.6%
- Cohen's Kappa: -0.0191
- Dict positives: 214
- LLM positives: 85

### LLM 8B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 1 | 213 |
| Dict- | 0 | 368 |

- Agreement: 63.4%
- Cohen's Kappa: 0.0059
- Dict positives: 214
- LLM positives: 1

## silent_breakage vs LLM `silent_regressions`

### LLM 3B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 41 | 77 |
| Dict- | 152 | 312 |

- Agreement: 60.7%
- Cohen's Kappa: 0.0161
- Dict positives: 118
- LLM positives: 193

### LLM 8B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 21 | 97 |
| Dict- | 85 | 379 |

- Agreement: 68.7%
- Cohen's Kappa: -0.0054
- Dict positives: 118
- LLM positives: 106

## trust_loss vs LLM `human_bail_out`

### LLM 3B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 78 | 84 |
| Dict- | 247 | 173 |

- Agreement: 43.1%
- Cohen's Kappa: -0.0814
- Dict positives: 162
- LLM positives: 325

### LLM 8B

| | LLM+ | LLM- |
|---|---|---|
| Dict+ | 107 | 55 |
| Dict- | 296 | 124 |

- Agreement: 39.7%
- Cohen's Kappa: -0.0304
- Dict positives: 162
- LLM positives: 403
