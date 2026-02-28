# Co-Occurrence Network Statistics

- Nodes: 21
- Edges: 133
- Density: 0.6333

## Top 15 Nodes by Degree Centrality

| Node | Type | Centrality | Degree |
|---|---|---|---|
| cursor | tool | 1.0000 | 20 |
| claude | tool | 0.9000 | 18 |
| continue | tool | 0.9000 | 18 |
| copilot | tool | 0.8000 | 16 |
| repetitive_failure | domain | 0.7500 | 15 |
| windsurf | tool | 0.7500 | 15 |
| hallucination | domain | 0.7000 | 14 |
| bolt | tool | 0.7000 | 14 |
| context_loss | domain | 0.6500 | 13 |
| lovable | tool | 0.6500 | 13 |
| codex | tool | 0.6500 | 13 |
| trust_loss | domain | 0.6000 | 12 |
| environment_issues | domain | 0.6000 | 12 |
| v0 | tool | 0.6000 | 12 |
| claude_code | tool | 0.6000 | 12 |

## Top 20 Strongest Edges

| Node A | Node B | Weight | Type |
|---|---|---|---|
| context_loss | continue | 65 | tool_problem |
| continue | hallucination | 62 | tool_problem |
| repetitive_failure | continue | 51 | tool_problem |
| cursor | repetitive_failure | 40 | tool_problem |
| cursor | continue | 38 | tool_tool |
| cursor | context_loss | 35 | tool_problem |
| claude | continue | 34 | tool_tool |
| claude | hallucination | 34 | tool_problem |
| claude | context_loss | 33 | tool_problem |
| claude | repetitive_failure | 33 | tool_problem |
| cursor | hallucination | 31 | tool_problem |
| silent_breakage | continue | 29 | tool_problem |
| continue | environment_issues | 29 | tool_problem |
| cursor | silent_breakage | 27 | tool_problem |
| cursor | claude | 27 | tool_tool |
| continue | trust_loss | 25 | tool_problem |
| claude | environment_issues | 18 | tool_problem |
| claude | trust_loss | 16 | tool_problem |
| continue | copilot | 16 | tool_tool |
| cursor | windsurf | 15 | tool_tool |