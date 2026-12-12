# Graph Report - ai

## Corpus Check
- 44 files · ~12,806 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 383 nodes · 527 edges · 34 communities (4 shown, 30 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95529a80`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AiToolAdapter
- ClaudeCodeAdapter
- ToolVersionProbe
- AgentOutputReader
- CodexAdapter
- ClaudeCodeOutputReader
- CodexOutputReader
- CursorAdapter
- AntigravityAdapter
- JsonEnvelopeReader
- GeminiAdapter
- AntigravityRuleCheck
- CursorOutputReader
- templates
- templates
- templates

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 41 edges
2. `AgentOutputReader` - 17 edges
3. `ClaudeCodeAdapter` - 12 edges
4. `ToolVersionProbe` - 12 edges
5. `ClaudeCodeOutputReader` - 9 edges
6. `CodexAdapter` - 9 edges
7. `templates` - 8 edges
8. `CodexOutputReader` - 8 edges
9. `templates` - 8 edges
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

## Communities (34 total, 30 thin omitted)

### Community 11 - "JsonEnvelopeReader"
Cohesion: 0.18
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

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
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `tool.py`, `.files`, `ClaudeCodeAdapter`, `ToolVersionProbe`, `CodexAdapter`, `CursorAdapter`, `AntigravityAdapter`, `GeminiAdapter`?**
  _High betweenness centrality (0.429) - this node is a cross-community bridge._
- **Should `tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08069381598793364 - nodes in this community are weakly interconnected._
- **Why does `AgentOutputReader` connect `AgentOutputReader` to `tool.py`, `ClaudeCodeOutputReader`, `CodexOutputReader`, `JsonEnvelopeReader`, `CursorOutputReader`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05851063829787234 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `tool.py`, `AiToolAdapter`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Should `.files` be split into smaller, more focused modules?**
  _Cohesion score 0.08901515151515152 - nodes in this community are weakly interconnected._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.08374384236453201 - nodes in this community are weakly interconnected._