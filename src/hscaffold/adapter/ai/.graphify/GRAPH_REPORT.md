# Graph Report - ai

## Corpus Check
- 52 files · ~14,438 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 450 nodes · 610 edges · 41 communities (3 shown, 38 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolAdapter
- tool.py
- AgentOutputReader
- ClaudeCodeAdapter
- CodexOutputReader
- ToolVersionProbe
- CodexAdapter
- CursorAdapter
- ClaudeCodeOutputReader
- GeminiAdapter
- AntigravityAdapter
- JsonEnvelopeReader
- AntigravityRuleCheck
- templates
- templates
- templates
- ClaudeCodeRuleLayout
- CodexRuleLayout
- GeminiRuleLayout

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 48 edges
2. `AgentOutputReader` - 17 edges
3. `ClaudeCodeAdapter` - 14 edges
4. `ToolVersionProbe` - 12 edges
5. `CodexAdapter` - 10 edges
6. `ClaudeCodeOutputReader` - 9 edges
7. `templates` - 8 edges
8. `CodexOutputReader` - 8 edges
9. `CursorAdapter` - 8 edges
10. `templates` - 8 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `ToolVersionProbeFactory`  [INFERRED]
  tool.py → version/factory/factory.py
- `ClaudeCodeOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  claude/output/output.py → agent_output.py
- `CodexOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  codex/output/output.py → agent_output.py
- `CursorOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  cursor/output/output.py → agent_output.py
- `AntigravityAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  antigravity/antigravity.py → tool.py

## Import Cycles
- None detected.

## Communities (41 total, 38 thin omitted)

### Community 15 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 16 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 17 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `tool.py`, `ClaudeCodeAdapter`, `ToolVersionProbe`, `.headless_command`, `CodexAdapter`, `CursorAdapter`, `GeminiAdapter`, `._derived_lack`, `AntigravityAdapter`?**
  _High betweenness centrality (0.440) - this node is a cross-community bridge._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05143191116306254 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `AiToolAdapter`, `tool.py`, `ClaudeCodeRuleLayout`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Should `tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06641604010025062 - nodes in this community are weakly interconnected._
- **Why does `AgentOutputReader` connect `AgentOutputReader` to `ClaudeCodeOutputReader`, `CodexOutputReader`, `JsonEnvelopeReader`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.08870967741935484 - nodes in this community are weakly interconnected._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07459677419354839 - nodes in this community are weakly interconnected._