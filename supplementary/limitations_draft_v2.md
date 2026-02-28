# Limitations (v2 — Post-Cleanup)

[Original limitations from v1 remain, plus:]

**LLM Annotation Artifacts.** Our systematic cleanup revealed four categories of annotation
artifacts: prompt echo (model parroting extraction prompt text as findings), discourse-experience
conflation (classifying speakers who discuss failure modes as experiencing them),
domain mismatch (applying the taxonomy to non-coding-agent content), and severity inflation
(vague statements classified as specific incidents). These artifacts inflated prevalence
estimates by 2-10x in the 3B model. While our cleanup pipeline detects and filters these
artifacts, residual contamination likely remains in both the inclusive and strict datasets.
The 8B model showed lower artifact rates, suggesting that annotator model size is a
significant moderator of classification quality.

**Prompt Sensitivity.** Our prompt sensitivity analysis (Fleiss' Kappa < 0.65 across all
modes) reveals that failure mode classifications are highly sensitive to prompt wording.
This is consistent with known limitations of LLM-based classification and underscores the
need for multi-prompt validation in future studies.
