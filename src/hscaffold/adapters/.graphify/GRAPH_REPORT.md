# Graph Report - adapters

## Corpus Check
- 56 files · ~17,168 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 646 nodes · 932 edges · 75 communities (4 shown, 71 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NoToolAdapter
- AgentOutputReader
- JsonEnvelopeReader
- ClaudeCodeAdapter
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
2. `AiToolAdapter` - 40 edges
3. `ProjectToolAdapter` - 30 edges
4. `NoToolAdapter` - 25 edges
5. `AgentOutputReader` - 17 edges
6. `ClaudeCodeAdapter` - 12 edges
7. `ClaudeCodeOutputReader` - 9 edges
8. `CodexAdapter` - 9 edges
9. `templates` - 8 edges
10. `CodexOutputReader` - 8 edges

## Surprising Connections (you probably didn't know these)
- `HostResolver` --uses--> `GitHostAdapter`  [INFERRED]
  git/host_resolver.py → git/git_host.py
- `PmToolLookup` --uses--> `ProjectToolAdapter`  [INFERRED]
  pm/pm_tool_lookup.py → pm/project_tool.py
- `ClaudeCodeOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/claude_code/outputs/output.py → ai/agent_output.py
- `CodexOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/codex/outputs/output.py → ai/agent_output.py
- `JsonEnvelopeReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/json_envelope.py → ai/agent_output.py

## Import Cycles
- None detected.

## Communities (75 total, 71 thin omitted)

### Community 3 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 24 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 25 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 26 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **71 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `ai_tool.py`, `.start_workflow`, `.pipeline_files`, `.push_branch`, `.current_account`, `.__init__`, `Degradation`, `.merge_pull_request`, `.check_status`, `.check_access`, `HostResolver`, `.set_branch_protection`, `.delete_branch`?**
  _High betweenness centrality (0.256) - this node is a cross-community bridge._
- **Should `ai_tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.050957481337228175 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `ai_tool.py`, `.instruction_files`, `JsonEnvelopeReader`, `ClaudeCodeAdapter`, `CodexAdapter`, `.describe`, `.__init__`, `.read_output`, `.scope`, `CursorAdapter`, `GeminiAdapter`, `._lacks_of`, `.headless_command`, `._paths_at`, `.files`, `.check_available`?**
  _High betweenness centrality (0.235) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `ai_tool.py`, `NoToolAdapter`, `.assign`, `.file_issue`, `.link`, `.check_access`, `BoardItem`, `Degradation`, `.describe`, `.ensure_project`, `._error`, `PmToolLookup`, `.__init__`?**
  _High betweenness centrality (0.182) - this node is a cross-community bridge._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Should `JsonEnvelopeReader` be split into smaller, more focused modules?**
  _Cohesion score 0.07635467980295567 - nodes in this community are weakly interconnected._