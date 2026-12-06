# Graph Report - adapters

## Corpus Check
- 39 files · ~9,823 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 338 nodes · 472 edges · 33 communities (2 shown, 31 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolAdapter
- ClaudeCodeAdapter
- CodexAdapter
- AntigravityAdapter
- CursorAdapter
- CodexOutputReader
- AntigravityOutputReader
- CursorOutputReader
- AntigravityRuleCheck
- templates
- templates

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 27 edges
2. `ClaudeCodeAdapter` - 18 edges
3. `AntigravityAdapter` - 13 edges
4. `CodexAdapter` - 13 edges
5. `CursorAdapter` - 12 edges
6. `AntigravityOutputReader` - 10 edges
7. `CodexOutputReader` - 10 edges
8. `templates` - 8 edges
9. `templates` - 8 edges
10. `CursorOutputReader` - 6 edges

## Surprising Connections (you probably didn't know these)
- `AntigravityAdapter` --uses--> `AntigravityOutputReader`  [INFERRED]
  ai/antigravity/antigravity_adapter.py → ai/antigravity/outputs/output_reader.py
- `AntigravityAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/antigravity/antigravity_adapter.py → ai/ai_tool_adapter.py
- `ClaudeCodeAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/claude_code/claude_code_adapter.py → ai/ai_tool_adapter.py
- `CodexAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/codex/codex_adapter.py → ai/ai_tool_adapter.py
- `CursorAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/cursor/cursor_adapter.py → ai/ai_tool_adapter.py

## Import Cycles
- None detected.

## Communities (33 total, 31 thin omitted)

### Community 10 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 11 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `ClaudeCodeAdapter`, `ai_tool_adapter.py`, `CodexAdapter`, `AntigravityAdapter`, `CursorAdapter`?**
  _High betweenness centrality (0.444) - this node is a cross-community bridge._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05012531328320802 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `AiToolAdapter`, `ai_tool_adapter.py`?**
  _High betweenness centrality (0.221) - this node is a cross-community bridge._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.057971014492753624 - nodes in this community are weakly interconnected._
- **Why does `AntigravityAdapter` connect `AntigravityAdapter` to `AiToolAdapter`, `ai_tool_adapter.py`, `AntigravityOutputReader`?**
  _High betweenness centrality (0.211) - this node is a cross-community bridge._
- **Should `CodexAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07196969696969698 - nodes in this community are weakly interconnected._
- **Should `AntigravityAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07586206896551724 - nodes in this community are weakly interconnected._