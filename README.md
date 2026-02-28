# The Mirage of Statistical Significance: Replication Package

**Paper:** *The Mirage of Statistical Significance: How LLM-as-Annotator Fabricates Empirical Findings in Software Engineering Research*  
**Author:** Mohammad Hadi Yaqoobi  
**Venue:** Submitted to Empirical Software Engineering (Springer)  
**Date:** February 2026

---

## Overview

This package contains all data, scripts, prompts, and analysis outputs needed to replicate the findings reported in the paper. The study demonstrates that a 3-billion-parameter LLM (Llama 3.2) produced a fabricated co-occurrence (OR = 28.4, p < 0.0001) between two failure modes when used as a qualitative annotator on 584 AI engineering conference transcripts.

## Repository Structure

```
mirage-replication/
├── README.md                    # This file
├── LICENSE                      # MIT License
│
├── human_annotation/            # Gold-standard human coding (Section 3.5, 4.2, 4.3)
│   ├── data/
│   │   ├── passages.json        # 75 selected passages (300-word excerpts)
│   │   ├── annotations_coder1.json      # Coder 1 labels (AI-assisted)
│   │   ├── annotations_coder2.json      # Coder 2 labels (AI-assisted)
│   │   ├── annotations_coder1_blind.json # Coder 1 blind labels (N=30)
│   │   ├── annotations_coder2_blind.json # Coder 2 blind labels (N=30)
│   │   └── blind_subset.json    # Blind subsample selection (seed=99)
│   ├── results/
│   │   ├── consensus_labels.json # Resolved gold-standard labels
│   │   ├── blind_validation.md   # Blind validation report (Table in paper)
│   │   ├── coder1_answers.md     # Coder 1 detailed answers
│   │   └── coder2_answers.md     # Coder 2 detailed answers
│   ├── coder_instructions.md    # Codebook given to both coders
│   ├── coding_spreadsheet.csv   # Full annotation spreadsheet
│   ├── compute_irr.py           # Inter-rater reliability computation
│   ├── compute_blind_validation.py # Anchoring bias analysis
│   └── *.py                     # Supporting scripts
│
├── frontier_classifications/    # LLM classification outputs (Section 3.3, 4.2)
│   ├── gemini_pro/              # Gemini 2.5 Pro classifications
│   ├── gemini_flash/            # Gemini 2.5 Flash classifications
│   ├── gemini_flash_lite/       # Gemini 2.0 Flash Lite classifications
│   ├── llama_3b/                # Llama 3.2 (3B) classifications
│   └── llama_8b/                # Llama 3.1 (8B) classifications
│
├── perturbation_test/           # Semantic-preserving perturbation (Section 4.4)
│   ├── gemini_pro_classifications/  # Pro reclassifications (orig/env/ctx)
│   ├── perturbed_classifications/   # 3B reclassifications on perturbed text
│   ├── flip_analysis.json       # Flip rate analysis
│   ├── perturbation_comparison.md   # Summary table (Table 4 in paper)
│   └── *.md                     # Additional analyses
│
├── cot_experiment/              # Chain-of-thought experiment (Section 4.8)
│   └── cot_experiment_report.md # Full CoT results (Table 6 in paper)
│
├── baselines/                   # Computational-linguistics baselines (Section 4.7)
│   ├── dictionary_results.json  # 148-term keyword dictionary
│   ├── sentiment_results.json   # VADER sentiment analysis
│   ├── bertopic_topics.json     # BERTopic topic model
│   ├── comparison_table.md      # Method comparison (LLM vs Dict vs Topic)
│   └── *.md                     # Detailed analysis reports
│
├── results/                     # Aggregate results and tables
│   ├── definitive_comparison_tables.md  # All paper tables (Tables 2-5)
│   ├── self_consistency_report.md       # Self-consistency check (Section 4.6)
│   └── self_consistency/        # Raw self-consistency data
│
├── context_length_test/         # Passage vs transcript comparison (Section 4.5)
│   ├── passage_vs_full_comparison.md
│   ├── degradation_analysis.md
│   └── length_correlation_by_model.md
│
├── final_validation/            # Extended validation analyses
│   ├── case_studies.json        # Qualitative case narratives
│   ├── grounded_cooccurrences.json  # Grounded co-occurrence analysis
│   ├── echo_audit_with_transcripts.json  # Echo/parroting audit
│   └── grounding_cache/         # Per-video grounding evidence
│
├── scripts/                     # Analysis pipeline scripts
│   ├── validation_pipeline.py   # Main validation pipeline
│   ├── comp_linguistics.py      # Computational linguistics baselines
│   ├── hci_inferential_analysis.py  # Statistical inference
│   └── *.py                     # Supporting scripts
│
└── supplementary/               # Additional materials
```

## Key Files for Replication

To replicate the core findings:

| Paper Section | Key File(s) | What It Contains |
|---|---|---|
| Table 2 (Contingency) | `results/definitive_comparison_tables.md` | 2×2 tables for Llama 3B vs Human |
| Table 3 (Accuracy) | `results/definitive_comparison_tables.md` | Precision, Recall, F1, κ for all models |
| Table 4 (Perturbation) | `perturbation_test/perturbation_comparison.md` | Flip rates for 3B vs Pro |
| Table 6 (CoT) | `cot_experiment/cot_experiment_report.md` | Zero-shot vs CoT comparison |
| Section 4.3 (Anchoring) | `human_annotation/results/blind_validation.md` | Blind vs pre-filled κ |
| Section 4.6 (Self-consistency) | `results/self_consistency_report.md` | 3-run determinism check |

## Corpus

The study corpus consists of 584 publicly available transcripts from the AI Engineer YouTube channel. Due to size constraints, the full corpus (2.49M words, 28 MB SQLite database) is archived separately at [Zenodo DOI to be added]. The YouTube video IDs are embedded in the classification JSON filenames, enabling independent re-transcription.

## Requirements

- Python 3.10+
- Dependencies: `scipy`, `scikit-learn`, `pandas`, `numpy`
- For LLM classification replication: Ollama (for Llama models), Google Cloud Vertex AI SDK (for Gemini models)

## Reproducing Results

```bash
# Install dependencies
pip install scipy scikit-learn pandas numpy

# Compute inter-rater reliability (Table 3)
cd human_annotation && python compute_irr.py

# Compute blind validation / anchoring test (Section 4.3)
cd human_annotation && python compute_blind_validation.py

# Run computational-linguistics baselines (Section 4.7)
cd scripts && python comp_linguistics.py
```

## Citation

```bibtex
@article{yaqoobi2026mirage,
  title={The Mirage of Statistical Significance: How LLM-as-Annotator 
         Fabricates Empirical Findings in Software Engineering Research},
  author={Yaqoobi, Mohammad Hadi},
  journal={Empirical Software Engineering},
  year={2026},
  note={Under review}
}
```

## License

This replication package is released under the MIT License. See `LICENSE` for details.

## Contact

Mohammad Hadi Yaqoobi — hyaqoobi@bu.edu
