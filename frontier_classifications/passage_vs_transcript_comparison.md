# Passage-Level vs Transcript-Level Classification Comparison

## Llama 3.2 (3B)

| Mode | Transcript (full) | Passage (300w) | Change |
|---|---|---|---|
| death_loops | 6 (8%) | 2 (3%) | -4 |
| phantom_environment_bugs | 14 (19%) | 21 (28%) | +7 |
| silent_regressions | 17 (23%) | 5 (7%) | -12 |
| context_amnesia | 10 (13%) | 7 (9%) | -3 |
| human_bail_out | 36 (48%) | 29 (39%) | -7 |

## Llama 3.1 (8B)

| Mode | Transcript (full) | Passage (300w) | Change |
|---|---|---|---|
| death_loops | 0 (0%) | 0 (0%) | +0 |
| phantom_environment_bugs | 3 (4%) | 15 (20%) | +12 |
| silent_regressions | 14 (19%) | 7 (9%) | -7 |
| context_amnesia | 3 (4%) | 7 (9%) | +4 |
| human_bail_out | 52 (69%) | 49 (65%) | -3 |