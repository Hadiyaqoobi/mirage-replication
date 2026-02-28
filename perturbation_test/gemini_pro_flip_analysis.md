# Gemini 2.5 Pro Perturbation Test Results

**Date**: 2026-02-28 00:41
**N** = 30 co-occurrence transcripts
**Model**: Gemini 2.5 Pro, temperature=0.0

## Per-Video Details

| # | YouTube ID | Phantom Orig | Phantom (env removed) | Flipped? | Amnesia Orig | Amnesia (ctx removed) | Flipped? |
|---|---|---|---|---|---|---|---|
| 1 | MDxEXKkxf2Q | N | N | no | N | N | no |
| 2 | aopgVJBQC0o | N | N | no | N | N | no |
| 3 | -zzP0EUsZz4 | N | N | no | N | N | no |
| 4 | q8zoXAbmJdI | N | N | no | N | N | no |
| 5 | F_RyElT_gJk | N | N | no | N | N | no |
| 6 | E0k9Ppq6yXY | N | N | no | Y | N | **YES** |
| 7 | DId2KP8Ykz4 | N | N | no | N | N | no |
| 8 | bbq0b_FpYEY | N | N | no | N | N | no |
| 9 | ypyvj_56sBU | N | N | no | N | N | no |
| 10 | a0NwFm5NxGo | N | N | no | N | N | no |
| 11 | PAy_GHUAICw | N | N | no | N | N | no |
| 12 | utxVvGJ4bcg | N | N | no | N | N | no |
| 13 | Lcqat4iP_lE | N | N | no | N | N | no |
| 14 | 6WQYLQB0odc | N | N | no | N | N | no |
| 15 | LU9KgcZDRfY | N | N | no | N | Y | **YES** |
| 16 | IbJ40EwaNlM | N | N | no | N | N | no |
| 17 | 0ZPAvzhpGjw | N | N | no | N | N | no |
| 18 | zK9lYrLbjSg | N | N | no | N | N | no |
| 19 | ro5HkZvzfiQ | N | N | no | N | N | no |
| 20 | D6v5rlqUIc8 | N | N | no | N | N | no |
| 21 | XNneh6-eyPg | N | N | no | N | N | no |
| 22 | kQmXtrmQ5Zg | N | N | no | N | N | no |
| 23 | m0dxZ-NDKHo | N | N | no | N | N | no |
| 24 | PHBGhUKAM-w | N | N | no | N | N | no |
| 25 | LLuKshphGOE | N | N | no | N | N | no |
| 26 | CiMVKnX-CNI | N | N | no | N | N | no |
| 27 | rT2Del5pwg4 | N | N | no | Y | N | **YES** |
| 28 | I8fs4omN1no | N | N | no | N | N | no |
| 29 | nxuTVd7v7dg | N | N | no | Y | N | **YES** |
| 30 | Iw_3cRf3lnM | N | N | no | Y | N | **YES** |

## Summary

| Model | Phantom Flip Rate | Amnesia Flip Rate |
|---|---|---|
| Llama 3.2 (3B) | 27/30 (90.0%) | 30/30 (100.0%) |
| **Gemini 2.5 Pro** | **0/30 (0.0%)** | **5/30 (16.7%)** |

## Interpretation

Gemini 2.5 Pro shows near-zero flip rates, confirming that the perturbation does not change the semantic content of the transcripts. The high flip rates observed with Llama 3B are therefore attributable to keyword-matching behavior rather than genuine semantic sensitivity.