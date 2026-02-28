# What the LLM Found vs. What Validated Methods Found

## Finding 1: Environment × Context Co-Occurrence

**LLM claim**: Phantom Environment Bugs and Context Amnesia co-occur at OR > 28x

**Dictionary analysis**: Spearman r = -0.0212 (p = 6.10e-01)
- Binary (strict): OR = 1.85 (p = 2.64e-02)
- **Assessment**: Signal NOT confirmed by validated methods.

## Finding 2: Trust Loss as Most Prevalent Failure Mode

**LLM claim**: Human Bail-Out is the most common failure mode (56-70%)

**Dictionary**: trust_loss strict = 59 (10.1%), moderate = 162 (27.8%)
- Most prevalent (strict): hallucination (168)
- Most prevalent (moderate): context_loss (490)

## Finding 3: All-Pairs Domain Associations

**Strongest positive correlations (density)**:

- silent_breakage × trust_loss: r = 0.1349 (p = 1.11e-03)
- silent_breakage × hallucination: r = 0.1342 (p = 1.18e-03)
- repetitive_failure × silent_breakage: r = 0.1198 (p = 3.81e-03)
- context_loss × silent_breakage: r = 0.0802 (p = 5.33e-02)
- environment_issues × repetitive_failure: r = 0.0602 (p = 1.47e-01)

**Weakest/negative correlations**:

- environment_issues × hallucination: r = -0.0429 (p = 3.01e-01)
- environment_issues × silent_breakage: r = -0.0769 (p = 6.36e-02)
- environment_issues × trust_loss: r = -0.0910 (p = 2.81e-02)

## Finding 4: Tool-Specific Patterns

**LLM claim**: No significant tool differences (insufficient resolution)

See sentiment_by_tool.md and tool_problem_landscape.md for detailed tool comparisons.

## Finding 5: Hallucination as Emergent Category

**Dictionary**: hallucination strict = 168 (28.9%), moderate = 99 (17.0%)
This domain was NOT in the original LLM taxonomy — it emerges from dictionary analysis.

Hallucination × other domain correlations:
- × environment_issues: r = -0.0429 (p = 3.01e-01)
- × context_loss: r = 0.0219 (p = 5.98e-01)
- × repetitive_failure: r = 0.0526 (p = 2.05e-01)
- × silent_breakage: r = 0.1342 (p = 1.18e-03)
- × trust_loss: r = 0.0143 (p = 7.31e-01)