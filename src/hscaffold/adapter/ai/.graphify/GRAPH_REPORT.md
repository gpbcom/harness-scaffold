# Graph Report - ai

## Corpus Check
- 52 files · ~13,479 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 431 nodes · 580 edges · 39 communities (4 shown, 35 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolAdapter
- tool.py
- ClaudeCodeAdapter
- AgentOutputReader
- CodexOutputReader
- ToolVersionProbe
- JsonEnvelopeReader
- CodexAdapter
- CursorAdapter
- ClaudeCodeOutputReader
- GeminiAdapter
- AntigravityRuleCheck
- templates
- templates
- templates
- CursorRuleLayout
- GeminiRuleLayout

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 42 edges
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

## Communities (39 total, 35 thin omitted)

### Community 6 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 14 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 15 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 16 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `tool.py`, `ClaudeCodeAdapter`, `ToolVersionProbe`, `JsonEnvelopeReader`, `CodexAdapter`, `CursorAdapter`, `GeminiAdapter`, `.headless_command`, `._lacks_of`?**
  _High betweenness centrality (0.408) - this node is a cross-community bridge._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05143191116306254 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `AiToolAdapter`, `tool.py`?**
  _High betweenness centrality (0.138) - this node is a cross-community bridge._
- **Should `tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07547169811320754 - nodes in this community are weakly interconnected._
- **Why does `AgentOutputReader` connect `AgentOutputReader` to `ClaudeCodeOutputReader`, `CodexOutputReader`, `JsonEnvelopeReader`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06116642958748222 - nodes in this community are weakly interconnected._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.08870967741935484 - nodes in this community are weakly interconnected._