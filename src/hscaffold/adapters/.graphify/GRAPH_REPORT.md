# Graph Report - adapters

## Corpus Check
- 46 files · ~13,250 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 442 nodes · 624 edges · 57 communities (3 shown, 54 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CodexAdapter
- AntigravityAdapter
- CursorAdapter
- GeminiAdapter
- CodexOutputReader
- AntigravityOutputReader
- GeminiOutputReader
- CursorOutputReader
- AntigravityRuleCheck
- AiToolAdapter
- templates
- ClaudeCodeAdapter
- templates
- templates

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 31 edges
2. `ClaudeCodeAdapter` - 23 edges
3. `AntigravityAdapter` - 16 edges
4. `CodexAdapter` - 16 edges
5. `CursorAdapter` - 15 edges
6. `GeminiAdapter` - 14 edges
7. `AntigravityOutputReader` - 10 edges
8. `CodexOutputReader` - 10 edges
9. `templates` - 8 edges
10. `templates` - 8 edges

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

## Communities (57 total, 54 thin omitted)

### Community 13 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 15 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 16 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **54 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `CodexAdapter`, `AntigravityAdapter`, `CursorAdapter`, `GeminiAdapter`, `.scope`, `ClaudeCodeAdapter`, `.check_available`, `ai_tool_adapter.py`, `.capability_gaps`, `.scopes`, `.files`, `.headless_command`, `.target_path`, `.__init__`, `.instruction_files`, `.read_output`?**
  _High betweenness centrality (0.447) - this node is a cross-community bridge._
- **Should `CodexAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06025641025641026 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `.lacks`, `.templates`, `claude_code_adapter.py`, `._files`, `AiToolAdapter`, `.read_output`, `._hook_commands`, `.scope_folder`, `._headless_command`, `.__init__`?**
  _High betweenness centrality (0.207) - this node is a cross-community bridge._
- **Should `AntigravityAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06306306306306306 - nodes in this community are weakly interconnected._
- **Why does `AntigravityAdapter` connect `AntigravityAdapter` to `AiToolAdapter`, `claude_code_adapter.py`, `AntigravityOutputReader`?**
  _High betweenness centrality (0.190) - this node is a cross-community bridge._
- **Should `CursorAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06006006006006006 - nodes in this community are weakly interconnected._
- **Should `GeminiAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06554621848739496 - nodes in this community are weakly interconnected._