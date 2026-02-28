# Annotation Tool — Verification Report
# Generated: 2026-02-27T17:24:00-05:00
# Status: Tool verified by 2 developers, ready for annotation

## Tool Overview
- Location: ./human_annotation/
- Framework: Flask + vanilla HTML/JS/CSS
- Data: 75 passages from passage_metadata.json
- AI Pre-fill: Gemini 2.5 Pro classifications (75/75 matched)

## Gemini 2.5 Pro Pre-fill Summary
- Total passages: 75
- AI classifications per passage: 5 failure modes
- Total classifications: 375
- AI Present: 10 (2.7%)
- AI Absent: 365 (97.3%)

### Breakdown by Failure Mode
| Failure Mode              | AI Present | AI Absent |
|---------------------------|-----------|-----------|
| Death Loops               | 1         | 74        |
| Phantom Environment Bugs  | 1         | 74        |
| Silent Regressions        | 3         | 72        |
| Context Amnesia           | 3         | 72        |
| Human Bail-Out            | 2         | 73        |

### Passages with AI Present Classifications
| Passage ID | Failure Mode              | Reasoning                                                        |
|------------|---------------------------|------------------------------------------------------------------|
| P047       | Silent Regressions        | AI-generated code passed initial tests but failed in production  |
| P008       | Context Amnesia           | AI applied context from previous conversation incorrectly        |
| P058       | Context Amnesia           | AI forgot specific constraint requirements                      |
| P058       | Human Bail-Out            | Agent failed to meet user constraints across attempts            |
| P049       | Phantom Env Bugs          | Stateful agents on stateless serverless causing timeouts         |
| P049       | Human Bail-Out            | Developer had to re-architect due to incompatible architecture   |
| P048       | Silent Regressions        | AI changed content language while enforcing markdown formatting  |
| P014       | Context Amnesia           | Quality degradation at 120k-130k tokens in 200k context window  |
| P018       | Death Loops               | Fixing one financial use case breaks another, creating a cycle   |
| P018       | Silent Regressions        | Prompt tweak for one scenario silently broke another             |

## Strata Distribution
| Stratum       | Count |
|---------------|-------|
| positive_rich | 25    |
| borderline    | 25    |
| negative      | 25    |

## Data Sources Used
- passage_metadata.json: 75 passages (3B LLM + dictionary classifications)
- reclassified_8b/*.json: 75/75 matched (8B LLM classifications)
- frontier_results/gemini_25_pro/*.json: 75/75 matched (Gemini 2.5 Pro)

## Files in Project
- app.py: Flask server
- prepare_data.py: Data enrichment script
- data/passages.json: Enriched passage data (75 passages)
- templates/login.html, annotate.html, progress.html
- static/style.css, app.js
- compute_irr.py: Cohen's Kappa calculator
- export_for_paper.py: Paper-ready table generator

## Verification Checklist
- [x] Login page renders correctly
- [x] Coder isolation (separate annotation files)
- [x] LLM 3B/8B labels hidden from frontend
- [x] Gemini prefill data served to frontend
- [x] Radio buttons pre-set from Gemini classification
- [x] AI reasoning displayed in evidence field when Present
- [x] Status badges (Confirmed/Overridden) update live
- [x] Quick Confirm All button with 10-second timer
- [x] Auto-save with prefill_was and status tracking
- [x] Progress page shows override stats
- [x] Export script generates override analysis

## Next Steps
1. Both coders run: python app.py → http://localhost:5000
2. Each coder reviews all 75 passages independently
3. After completion: python compute_irr.py
4. For paper: python export_for_paper.py
