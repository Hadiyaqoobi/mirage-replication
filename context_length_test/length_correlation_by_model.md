# Context Length × Modes Detected Correlation

**Date**: 2026-02-27 15:52

## Results

| Model | N | Spearman r | p-value | Interpretation |
|---|---|---|---|---|
| Llama 3B | 584 | -0.1818 | 0.0000 | Negative |
| Llama 8B | 582 | -0.0147 | 0.7240 | No significant correlation |
| Gemini 2.0 Flash | 584 | 0.0105 | 0.7997 | No significant correlation |

## Interpretation

If small models (3B) show a strong positive correlation (longer transcript = more modes
detected) but frontier models (Gemini) do not, this supports the context-degradation
hypothesis: small models' classifications become less reliable with longer inputs.
