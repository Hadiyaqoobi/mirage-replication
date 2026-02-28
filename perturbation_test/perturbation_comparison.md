# Perturbation Test Comparison: Llama 3B vs Gemini 2.5 Pro

## Design

- 30 transcripts where Llama 3B found BOTH phantom_environment_bugs AND context_amnesia
- Environment keywords replaced with neutral synonyms (e.g., "server" -> "component")
- Context keywords replaced with neutral synonyms (e.g., "forgot" -> "processed")
- Both models re-classify the perturbed transcripts at temperature=0.0

## Results

| Metric | Llama 3.2 (3B) | Gemini 2.5 Pro |
|---|---|---|
| Phantom flip rate | 27/30 (90.0%) | 0/30 (0.0%) |
| Amnesia flip rate | 30/30 (100.0%) | 5/30 (16.7%) |

## Conclusion

The perturbation test reveals a capability cliff between small and frontier models. Llama 3B's classifications are keyword-triggered: removing domain-specific keywords causes near-total classification reversal. Gemini 2.5 Pro's classifications are semantically grounded: the same perturbations produce minimal change, confirming the underlying meaning is preserved.