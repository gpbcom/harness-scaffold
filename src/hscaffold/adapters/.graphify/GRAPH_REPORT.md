# Graph Report - adapters

## Corpus Check
- 32 files · ~7,989 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 280 nodes · 392 edges · 29 communities (1 shown, 28 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ClaudeCodeAdapter
- AiToolAdapter
- CodexAdapter
- AntigravityAdapter
- CodexOutputReader
- AntigravityOutputReader
- AntigravityRuleCheck
- templates

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 26 edges
2. `ClaudeCodeAdapter` - 18 edges
3. `AntigravityAdapter` - 13 edges
4. `CodexAdapter` - 13 edges
5. `AntigravityOutputReader` - 10 edges
6. `CodexOutputReader` - 10 edges
7. `templates` - 8 edges
8. `AntigravityRuleCheck` - 5 edges
9. `Interface of an AI coding tool adapter (I-T05-01), with the logic every adapter…` - 1 edges
10. `Create the adapter. Args: executable (Optional[str]): A name or a path of the…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `AntigravityAdapter` --uses--> `AntigravityOutputReader`  [INFERRED]
  ai/antigravity/antigravity_adapter.py → ai/antigravity/outputs/output_reader.py
- `AntigravityAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/antigravity/antigravity_adapter.py → ai/ai_tool_adapter.py
- `ClaudeCodeAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/claude_code/claude_code_adapter.py → ai/ai_tool_adapter.py
- `CodexAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/codex/codex_adapter.py → ai/ai_tool_adapter.py

## Import Cycles
- None detected.

## Communities (29 total, 28 thin omitted)

### Community 9 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `ClaudeCodeAdapter`, `ai_tool_adapter.py`, `CodexAdapter`, `AntigravityAdapter`, `.files`?**
  _High betweenness centrality (0.475) - this node is a cross-community bridge._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.057971014492753624 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `AiToolAdapter`, `ai_tool_adapter.py`?**
  _High betweenness centrality (0.268) - this node is a cross-community bridge._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06685633001422475 - nodes in this community are weakly interconnected._
- **Why does `AntigravityAdapter` connect `AntigravityAdapter` to `AiToolAdapter`, `ai_tool_adapter.py`, `AntigravityOutputReader`?**
  _High betweenness centrality (0.257) - this node is a cross-community bridge._
- **Should `CodexAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07196969696969698 - nodes in this community are weakly interconnected._
- **Should `AntigravityAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07586206896551724 - nodes in this community are weakly interconnected._