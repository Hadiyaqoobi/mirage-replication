# Perturbation Test Results

**Date**: 2026-02-27 15:44
**N** = 30 co-occurrence transcripts tested
**Model**: Llama 3.2 (3B), temperature=0.0

## Flip Rates

| Perturbation | Mode Tested | Flipped | Total | Flip Rate |
|---|---|---|---|---|
| Remove env keywords | phantom_environment_bugs | 27 | 30 | 90.0% |
| Remove ctx keywords | context_amnesia | 30 | 30 | 100.0% |

## Interpretation

- **Phantom flip rate = 90.0%**: HIGH — classifications are keyword-dependent (SPURIOUS)
- **Amnesia flip rate = 100.0%**: HIGH — classifications are keyword-dependent (SPURIOUS)

## Per-Video Details

| # | YouTube ID | Phantom Orig | Phantom (env removed) | Phantom Flipped? | Amnesia Orig | Amnesia (ctx removed) | Amnesia Flipped? |
|---|---|---|---|---|---|---|---|
| 1 | MDxEXKkxf2Q | Y | N | **YES** | Y | N | **YES** |
| 2 | aopgVJBQC0o | Y | N | **YES** | Y | N | **YES** |
| 3 | -zzP0EUsZz4 | Y | N | **YES** | Y | N | **YES** |
| 4 | q8zoXAbmJdI | Y | N | **YES** | Y | N | **YES** |
| 5 | F_RyElT_gJk | Y | N | **YES** | Y | N | **YES** |
| 6 | E0k9Ppq6yXY | Y | N | **YES** | Y | N | **YES** |
| 7 | DId2KP8Ykz4 | Y | N | **YES** | Y | N | **YES** |
| 8 | bbq0b_FpYEY | Y | N | **YES** | Y | N | **YES** |
| 9 | ypyvj_56sBU | Y | N | **YES** | Y | N | **YES** |
| 10 | a0NwFm5NxGo | Y | N | **YES** | Y | N | **YES** |
| 11 | PAy_GHUAICw | Y | N | **YES** | Y | N | **YES** |
| 12 | utxVvGJ4bcg | Y | Y | no | Y | N | **YES** |
| 13 | Lcqat4iP_lE | Y | Y | no | Y | N | **YES** |
| 14 | 6WQYLQB0odc | Y | N | **YES** | Y | N | **YES** |
| 15 | LU9KgcZDRfY | Y | N | **YES** | Y | N | **YES** |
| 16 | IbJ40EwaNlM | Y | N | **YES** | Y | N | **YES** |
| 17 | 0ZPAvzhpGjw | Y | N | **YES** | Y | N | **YES** |
| 18 | zK9lYrLbjSg | Y | N | **YES** | Y | N | **YES** |
| 19 | ro5HkZvzfiQ | Y | N | **YES** | Y | N | **YES** |
| 20 | D6v5rlqUIc8 | Y | N | **YES** | Y | N | **YES** |
| 21 | XNneh6-eyPg | Y | N | **YES** | Y | N | **YES** |
| 22 | kQmXtrmQ5Zg | Y | N | **YES** | Y | N | **YES** |
| 23 | m0dxZ-NDKHo | Y | N | **YES** | Y | N | **YES** |
| 24 | PHBGhUKAM-w | Y | N | **YES** | Y | N | **YES** |
| 25 | LLuKshphGOE | Y | N | **YES** | Y | N | **YES** |
| 26 | CiMVKnX-CNI | Y | N | **YES** | Y | N | **YES** |
| 27 | rT2Del5pwg4 | Y | N | **YES** | Y | N | **YES** |
| 28 | I8fs4omN1no | Y | N | **YES** | Y | N | **YES** |
| 29 | nxuTVd7v7dg | Y | Y | no | Y | N | **YES** |
| 30 | Iw_3cRf3lnM | Y | N | **YES** | Y | N | **YES** |
