# Decoding Parameters

**Date**: 2026-02-27 15:44

## Models Used
| Model | Task | Temperature | top_p | max_output_tokens |
|---|---|---|---|---|
| gemini-2.5-pro | 75 passages | 0.0 | 1.0 | 4096 |
| gemini-2.5-flash | 75 passages + 75 full transcripts | 0.0 | 1.0 | 4096 |
| gemini-2.5-flash-lite | Full corpus (584 transcripts) | 0.0 | 1.0 | 4096 |

## Prompt
Same extraction prompt used for Llama 3B and 8B, with added "CRITICAL DISTINCTION"
sentence about discussion vs. reporting.

## Reproducibility
Temperature=0.0 ensures deterministic output. All responses cached in JSON files.
