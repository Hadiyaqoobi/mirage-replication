# Threats to Validity

## Internal Validity

**LLM Classification Accuracy.** The primary threat to internal validity is the use of an LLM (llama3.2, 3B parameters) as the sole annotator for failure mode classification. LLMs may exhibit systematic biases: over-classifying modes that match patterns in their training data, hallucinating failure modes not present in the transcript, or being influenced by the prompt's examples. We mitigate this threat through: (a) cross-model validation with an 8B model (Task 1A), (b) prompt sensitivity analysis with 3 prompt variants (Task 2), and (c) a formal codebook with inclusion/exclusion criteria.

**Prompt Design Bias.** The extraction prompt explicitly names and describes the 5 failure modes, which may prime the LLM toward positive classification. A fully blinded approach (asking "what went wrong?" without naming categories) might yield different base rates. Our prompt sensitivity analysis partially addresses this by testing a minimal variant without detailed descriptions.

**Missing Data.** 17/601 videos lacked transcripts. Analysis of the missing videos reveals 11 are test data (not study population) and 6 are AI-topic videos lost to IP rate-limiting — a random mechanism unrelated to content. The <1% effective missing rate poses negligible bias risk.

**Transcript Quality.** 95% of transcripts were generated via Whisper ASR, which introduces transcription errors (particularly for technical terms, code references, and non-English accents). These errors may cause the classification LLM to miss or misidentify failure modes. The 5% of transcripts from YouTube's caption API serve as an implicit quality check.

## External Validity

**Channel Selection Bias.** The AI Engineer channel represents a specific slice of the developer ecosystem: conference speakers discussing AI/ML tooling. Findings may not generalize to: (a) everyday developer usage of AI tools, (b) junior developers, (c) non-conference contexts, (d) enterprise/proprietary settings, or (e) non-English-speaking communities.

**Tool Coverage.** The corpus is dominated by discussions of Claude Code (n=117) and Cursor (n=99). Other tools (GitHub Copilot, Windsurf, Gemini) have insufficient representation for robust comparison. Findings should be interpreted as reflective of the Claude Code/Cursor ecosystem circa early 2026.

**Temporal Generalizability.** AI coding tools are rapidly evolving. The failure modes and rates observed in our corpus may not reflect the current state of these tools. In particular, context window expansions and improved agentic architectures may have reduced Context Amnesia rates since our data was collected.

## Construct Validity

**Failure Mode Definitions.** The 5-mode taxonomy (Death Loops, Phantom Environment Bugs, Silent Regressions, Context Amnesia, Human Bail-Out) was defined based on practitioner discourse and prior HCI literature, not derived inductively from the data. Alternative decompositions (e.g., separating "trust loss" from "efficiency judgment" within Human Bail-Out) might reveal different patterns.

**Narrative vs. Behavioral Data.** Our data captures what developers *say* about their experiences, not what they *do*. Developers may use hyperbolic language ("it broke everything") for emphasis, leading to over-classification of severe modes. Instrumented studies with actual interaction logs would provide stronger construct validity.

**Binary Classification.** We classify each failure mode as present/absent per video. In reality, modes may occur with varying severity, frequency, and impact within a single session. A graded classification scheme might capture more nuance but would require a more complex annotation protocol.
