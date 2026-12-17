# Graph Report - ai

## Corpus Check
- 53 files · ~14,849 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 454 nodes · 626 edges · 44 communities (5 shown, 39 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- tool.py
- RuleLayout
- AgentOutputReader
- ClaudeCodeAdapter
- ToolVersionProbe
- JsonEnvelopeReader
- CodexAdapter
- CodexOutputReader
- CursorAdapter
- ClaudeCodeOutputReader
- GeminiAdapter
- AiToolAdapter
- AntigravityRuleCheck
- CursorOutputReader
- templates
- templates
- templates

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 48 edges
2. `AgentOutputReader` - 17 edges
3. `RuleLayout` - 16 edges
4. `ClaudeCodeAdapter` - 14 edges
5. `ToolVersionProbe` - 12 edges
6. `CodexAdapter` - 10 edges
7. `ClaudeCodeOutputReader` - 9 edges
8. `templates` - 8 edges
9. `CodexOutputReader` - 8 edges
10. `CursorAdapter` - 8 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `ToolVersionProbeFactory`  [INFERRED]
  tool.py → version/factory/factory.py
- `AntigravityAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  antigravity/antigravity.py → tool.py
- `ClaudeCodeAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  claude/claude.py → tool.py
- `ClaudeCodeOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  claude/output/output.py → output.py
- `CodexAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  codex/codex.py → tool.py

## Import Cycles
- None detected.

## Communities (44 total, 39 thin omitted)

### Community 1 - "RuleLayout"
Cohesion: 0.06
Nodes (4): ClaudeCodeRuleLayout, CursorRuleLayout, GeminiRuleLayout, RuleLayout

### Community 6 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, JsonEnvelopeReader, GeminiOutputReader

### Community 17 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 18 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 19 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `tool.py`, `RuleLayout`, `.files`, `ClaudeCodeAdapter`, `ToolVersionProbe`, `JsonEnvelopeReader`, `CodexAdapter`, `CursorAdapter`, `GeminiAdapter`, `._derived_lack`, `.headless_command`, `.catalog`, `.check_available`, `.setting_for_reasoning`, `.instruction_files`?**
  _High betweenness centrality (0.426) - this node is a cross-community bridge._
- **Should `tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06883116883116883 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `tool.py`, `RuleLayout`, `AiToolAdapter`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Should `RuleLayout` be split into smaller, more focused modules?**
  _Cohesion score 0.062388591800356503 - nodes in this community are weakly interconnected._
- **Why does `AgentOutputReader` connect `AgentOutputReader` to `CodexOutputReader`, `CursorOutputReader`, `ClaudeCodeOutputReader`, `JsonEnvelopeReader`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Should `.files` be split into smaller, more focused modules?**
  _Cohesion score 0.08901515151515152 - nodes in this community are weakly interconnected._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.08870967741935484 - nodes in this community are weakly interconnected._