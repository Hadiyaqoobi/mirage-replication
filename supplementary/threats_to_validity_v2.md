# Threats to Validity (v2 — Post-Cleanup)

## Internal Validity

**Prompt Echo Artifacts.** The extraction prompt contains example phrases that the LLM
regurgitates as classification output. Our echo detection pipeline (Phase 1) uses string
similarity to identify and filter these, but the boundary between a prompt-informed
classification and a prompt-echoed classification is inherently fuzzy.

**Discourse-Experience Conflation.** Conference speakers discussing AI coding agent failures
in the abstract are classified by the LLM as experiencing those failures. Our content-type
classification (Phase 2) mitigates this by filtering to experience_report and hands_on_coding
videos, but misclassification of content types introduces its own error.

**Model Size Sensitivity.** The 3B and 8B models produce substantially different classifications
(Cohen's Kappa < 0.20 across all modes). This means our findings are model-dependent.
The 3B model over-classifies, the 8B under-classifies, and the "true" prevalence likely
lies between.

## External Validity

[Same as v1 — channel bias, temporal scope, tool coverage]

## Construct Validity

**Prompt-Defined Taxonomy.** The failure modes are defined by the extraction prompt, not
derived from the data. The prompt's examples may anchor the LLM's interpretation,
creating a self-fulfilling taxonomy rather than an empirically grounded one.
