# Investigation 1: Echo Re-Audit with Transcript Evidence

**Date**: 2026-02-27 12:34
**Total Phantom Bug positives (3B)**: 133
**With transcripts**: 133
**Without transcripts**: 0

## Reclassification Results

| Category | Count | % |
|---|---|---|
| TRUE ECHO (no relevant content in transcript) | 4 | 3.0% |
| COINCIDENTAL MATCH (transcript has relevant content) | 128 | 96.2% |
| AMBIGUOUS (only generic keywords) | 1 | 0.8% |

## Interpretation

- **128** of 133 Phantom Bug classifications (96.2%) have transcript evidence supporting the classification
- These were filtered out because the model's *description* matched prompt language, but the *underlying transcript* does contain relevant content
- **4** cases (3.0%) appear to be genuine fabrications with no transcript support

## Most Common Keywords Found in Transcripts

| Keyword | Count |
|---|---|
| port | 115 |
| version | 57 |
| deploy | 53 |
| environment | 53 |
| server | 42 |
| pip | 41 |
| database | 40 |
| config | 40 |
| path | 37 |
| infrastructure | 33 |
| package | 24 |
| connection | 22 |
| underlying | 15 |
| api key | 13 |
| cache | 12 |
| ssl | 11 |
| docker | 8 |
| permissions | 7 |
| proxy | 5 |
| chasing | 5 |
