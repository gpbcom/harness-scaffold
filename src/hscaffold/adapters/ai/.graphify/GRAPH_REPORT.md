# Graph Report - ai

## Corpus Check
- 40 files · ~12,000 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 348 nodes · 481 edges · 32 communities (4 shown, 28 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolAdapter
- ClaudeCodeAdapter
- AgentOutputReader
- CodexAdapter
- ClaudeCodeOutputReader
- CursorAdapter
- JsonEnvelopeReader
- CodexOutputReader
- AntigravityAdapter
- GeminiAdapter
- AntigravityRuleCheck
- CursorOutputReader
- templates
- templates
- templates

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 40 edges
2. `AgentOutputReader` - 17 edges
3. `ClaudeCodeAdapter` - 12 edges
4. `ClaudeCodeOutputReader` - 9 edges
5. `CodexAdapter` - 9 edges
6. `templates` - 8 edges
7. `CodexOutputReader` - 8 edges
8. `templates` - 8 edges
9. `templates` - 8 edges
10. `JsonEnvelopeReader` - 8 edges

## Surprising Connections (you probably didn't know these)
- `ClaudeCodeOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  claude_code/outputs/output.py → agent_output.py
- `CodexOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  codex/outputs/output.py → agent_output.py
- `CursorOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  cursor/outputs/output.py → agent_output.py
- `AntigravityAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  antigravity/antigravity.py → ai_tool.py
- `ClaudeCodeAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  claude_code/claude_code.py → ai_tool.py

## Import Cycles
- None detected.

## Communities (32 total, 28 thin omitted)

### Community 8 - "JsonEnvelopeReader"
Cohesion: 0.16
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
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `ai_tool.py`, `ClaudeCodeAdapter`, `.headless_command`, `CodexAdapter`, `CursorAdapter`, `AntigravityAdapter`, `GeminiAdapter`, `._lacks_of`?**
  _High betweenness centrality (0.429) - this node is a cross-community bridge._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06462585034013606 - nodes in this community are weakly interconnected._
- **Why does `AgentOutputReader` connect `AgentOutputReader` to `ai_tool.py`, `ClaudeCodeOutputReader`, `JsonEnvelopeReader`, `CodexOutputReader`, `CursorOutputReader`?**
  _High betweenness centrality (0.145) - this node is a cross-community bridge._
- **Should `ai_tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09565217391304348 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `AiToolAdapter`, `ai_tool.py`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.08374384236453201 - nodes in this community are weakly interconnected._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.11384615384615385 - nodes in this community are weakly interconnected._