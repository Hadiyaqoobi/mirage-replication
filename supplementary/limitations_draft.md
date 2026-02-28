# Limitations Section (Draft for Publication)

This study has several limitations that should be considered when interpreting the findings.

**Observational Design.** Our data source consists of conference talks and developer video content, not instrumented pair-programming sessions. Developers are describing their experiences retrospectively and selectively — they may over-report dramatic failures (negativity bias) and under-report routine successful interactions. We cannot make causal claims from observational co-occurrence data; the cascade chain (Phantom Bug -> Amnesia -> Death Loop -> Regression -> Bail-Out) represents statistical association, not proven causation.

**LLM-as-Annotator.** We used an automated LLM (llama3.2, 3B parameters; validated against llama3.1, 8B parameters) for qualitative classification at scale. While this enabled analysis of 584 transcripts — infeasible via manual coding within our timeline — LLM classifiers introduce systematic noise. Small models may over-classify salient failure modes mentioned in the prompt schema and under-classify subtle or indirect references. Our validation study (Task 1A) quantifies this inter-model agreement, and the codebook (Supplementary Material) provides formal inclusion/exclusion criteria, but human inter-rater reliability remains the gold standard that future work should pursue.

**Prompt Sensitivity.** The structured extraction prompt's wording influences classification rates. Our prompt sensitivity analysis (Task 2) using three prompt variants demonstrates stability across reasonable re-phrasings, but the failure mode taxonomy itself was defined a priori based on practitioner literature, not grounded inductively in the data. Alternative taxonomies might reveal different patterns.

**Source Bias.** The corpus is drawn primarily from one YouTube channel (AI Engineer, 585/601 videos), representing conference talks at a specific tier of AI engineering discourse. This over-represents experienced developers discussing cutting-edge tools and under-represents novice developers, enterprise settings, and non-English-speaking communities. The findings may not generalize to all developer-AI interactions.

**Temporal Scope.** All videos were ingested in a narrow window (February 2026). While the talks themselves cover experiences spanning months to years, we cannot model temporal trends in AI tool improvement. Context Amnesia rates, for instance, may have decreased in tools released after our data collection period.

**Missing Data.** 17 of 601 videos (2.8%) failed transcription due to YouTube IP rate-limiting. Of these, 11 were test data (Rick Astley videos) not part of the study population, yielding an effective missing rate of <1% for study-relevant content. We consider this negligible but note it for completeness.

**Statistical Multiplicity.** We conducted 10 pairwise Chi-Square tests. While we report both Bonferroni-corrected and Benjamini-Hochberg FDR-adjusted results, our exploratory analysis should be interpreted as hypothesis-generating rather than confirmatory. Key findings (particularly the Phantom Bug -> Context Amnesia association, OR=28.4x) survive all correction methods.
