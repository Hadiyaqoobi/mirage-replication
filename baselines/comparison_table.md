# Method Comparison: LLM vs Dictionary vs Topic Model

**N** = 582 transcripts

## Prevalence Comparison

| Domain | LLM 3B | LLM 3B% | LLM 8B | LLM 8B% | Dict Strict | Dict% | Dict Mod. | Dict% | Topic | Topic% |
|---|---|---|---|---|---|---|---|---|---|---|
| environment_issues | 133 | 22.9% | 28 | 4.8% | 68 | 11.7% | 314 | 54.0% | 71 | 12.2% |
| context_loss | 75 | 12.9% | 32 | 5.5% | 148 | 25.4% | 490 | 84.2% | 0 | 0.0% |
| repetitive_failure | 85 | 14.6% | 1 | 0.2% | 142 | 24.4% | 214 | 36.8% | 0 | 0.0% |
| silent_breakage | 193 | 33.2% | 106 | 18.2% | 94 | 16.2% | 118 | 20.3% | 0 | 0.0% |
| trust_loss | 325 | 55.8% | 403 | 69.2% | 59 | 10.1% | 162 | 27.8% | 351 | 60.3% |
| hallucination | 0 | 0.0% | 0 | 0.0% | 168 | 28.9% | 99 | 17.0% | 0 | 0.0% |

## Co-Occurrence Comparison: Environment × Context

- **Dictionary (density)**: Spearman r = -0.0212, p = 0.60951830
- **Dictionary (binary strict)**: OR = 1.85, p = 0.02642366
  Contingency: [25, 43; 123, 391]
- **LLM 3B**: OR = 29.29, p = 0.00000000
  Contingency: [62, 71; 13, 436]
- **LLM 8B**: OR = 36.45, p = 0.00000000
  Contingency: [15, 13; 17, 537]

## Method Properties

| Property | LLM 3B | LLM 8B | Dictionary | Topic Model |
|---|---|---|---|---|
| Approach | Subjective | Subjective | Objective | Objective |
| Reproducible | No (stochastic) | No (stochastic) | **YES** | **YES** (with seed) |
| Requires LLM | Yes | Yes | **No** | **No** |
| Inductive | No (prompted) | No (prompted) | No (deductive) | **Yes** |
| Granularity | Binary | Binary | Continuous density | Topic probability |