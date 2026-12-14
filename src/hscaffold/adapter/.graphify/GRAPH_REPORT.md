# Graph Report - adapter

## Corpus Check
- 69 files · ~18,647 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 730 nodes · 1031 edges · 82 communities (5 shown, 77 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- NoToolAdapter
- AgentOutputReader
- ClaudeCodeAdapter
- JsonEnvelopeReader
- ToolVersionProbe
- CodexAdapter
- CursorAdapter
- ClaudeCodeOutputReader
- GeminiAdapter
- GitHostAdapter
- CodexOutputReader
- AiToolAdapter
- HostResolver
- AntigravityRuleCheck
- PmToolLookup
- templates
- templates
- templates
- ProjectToolAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 46 edges
2. `AiToolAdapter` - 42 edges
3. `ProjectToolAdapter` - 30 edges
4. `NoToolAdapter` - 25 edges
5. `AgentOutputReader` - 17 edges
6. `ClaudeCodeAdapter` - 14 edges
7. `ToolVersionProbe` - 12 edges
8. `CodexAdapter` - 10 edges
9. `ClaudeCodeOutputReader` - 9 edges
10. `templates` - 8 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `ToolVersionProbeFactory`  [INFERRED]
  ai/tool.py → ai/version/factory/factory.py
- `HostResolver` --uses--> `GitHostAdapter`  [INFERRED]
  git/host_resolver.py → git/host.py
- `PmToolLookup` --uses--> `ProjectToolAdapter`  [INFERRED]
  pm/tool_lookup.py → pm/project_tool.py
- `ClaudeCodeOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/claude/output/output.py → ai/agent_output.py
- `CodexOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/codex/output/output.py → ai/agent_output.py

## Import Cycles
- None detected.

## Communities (82 total, 77 thin omitted)

### Community 0 - "typing"
Cohesion: 0.06
Nodes (3): CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 5 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 26 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 27 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 28 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **77 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `typing`, `.check_available`, `ClaudeCodeAdapter`, `JsonEnvelopeReader`, `.scopes`, `CodexAdapter`, `CursorAdapter`, `.instruction_files`, `GeminiAdapter`, `.model_for_tier`, `ToolVersionProbe`, `.files`, `.scope`, `._lacks_of`, `.headless_command`?**
  _High betweenness centrality (0.232) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05706760316066725 - nodes in this community are weakly interconnected._
- **Why does `GitHostAdapter` connect `GitHostAdapter` to `.start_workflow`, `.push_branch`, `host.py`, `.pipeline_files`, `.current_account`, `.__init__`, `.check_status`, `.check_access`, `Degradation`, `.merge_pull_request`, `HostResolver`, `.set_branch_protection`, `.delete_branch`?**
  _High betweenness centrality (0.230) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `NoToolAdapter`, `host.py`, `.assign`, `.file_issue`, `.link`, `.check_access`, `.describe`, `.ensure_project`, `._error`, `BoardItem`, `Degradation`, `.__init__`, `PmToolLookup`?**
  _High betweenness centrality (0.162) - this node is a cross-community bridge._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Should `host.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07051282051282051 - nodes in this community are weakly interconnected._