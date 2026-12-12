# Graph Report - adapter

## Corpus Check
- 61 files · ~17,974 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 682 nodes · 978 edges · 80 communities (4 shown, 76 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95529a80`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NoToolAdapter
- AgentOutputReader
- JsonEnvelopeReader
- ClaudeCodeAdapter
- ToolVersionProbe
- CodexAdapter
- ClaudeCodeOutputReader
- GitHostAdapter
- CursorAdapter
- CodexOutputReader
- GeminiAdapter
- HostResolver
- AiToolAdapter
- AntigravityRuleCheck
- PmToolLookup
- templates
- templates
- templates
- ProjectToolAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 46 edges
2. `AiToolAdapter` - 41 edges
3. `ProjectToolAdapter` - 30 edges
4. `NoToolAdapter` - 25 edges
5. `AgentOutputReader` - 17 edges
6. `ClaudeCodeAdapter` - 12 edges
7. `ToolVersionProbe` - 12 edges
8. `ClaudeCodeOutputReader` - 9 edges
9. `CodexAdapter` - 9 edges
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

## Communities (80 total, 76 thin omitted)

### Community 4 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 25 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 26 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 27 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **76 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `.delete_branch`, `.start_workflow`, `host.py`, `.pipeline_files`, `.push_branch`, `.current_account`, `.__init__`, `Degradation`, `.merge_pull_request`, `.check_status`, `.check_access`, `HostResolver`, `.set_branch_protection`?**
  _High betweenness centrality (0.244) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `tool.py`, `.check_available`, `JsonEnvelopeReader`, `ClaudeCodeAdapter`, `.instruction_files`, `CodexAdapter`, `ToolVersionProbe`, `CursorAdapter`, `.describe`, `.__init__`, `GeminiAdapter`, `.read_output`, `.scope`, `._lacks_of`, `.headless_command`, `._paths_at`, `.files`?**
  _High betweenness centrality (0.234) - this node is a cross-community bridge._
- **Should `tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10101010101010101 - nodes in this community are weakly interconnected._
- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `NoToolAdapter`, `host.py`, `.assign`, `.file_issue`, `.link`, `.check_access`, `BoardItem`, `Degradation`, `.describe`, `.ensure_project`, `._error`, `.__init__`, `PmToolLookup`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Should `host.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07051282051282051 - nodes in this community are weakly interconnected._