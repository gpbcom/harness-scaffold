# Graph Report - adapters

## Corpus Check
- 52 files · ~14,335 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 492 nodes · 685 edges · 63 communities (4 shown, 59 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- JsonEnvelopeReader
- ClaudeCodeAdapter
- AgentOutputReader
- CodexAdapter
- ClaudeCodeOutputReader
- GitHostAdapter
- CursorAdapter
- CodexOutputReader
- GeminiAdapter
- HostResolver
- AiToolAdapter
- AntigravityRuleCheck
- templates
- CursorOutputReader
- templates
- templates

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 46 edges
2. `AiToolAdapter` - 40 edges
3. `AgentOutputReader` - 17 edges
4. `ClaudeCodeAdapter` - 12 edges
5. `ClaudeCodeOutputReader` - 9 edges
6. `CodexAdapter` - 9 edges
7. `templates` - 8 edges
8. `CodexOutputReader` - 8 edges
9. `templates` - 8 edges
10. `templates` - 8 edges

## Surprising Connections (you probably didn't know these)
- `HostResolver` --uses--> `GitHostAdapter`  [INFERRED]
  git/host_resolver.py → git/git_host.py
- `ClaudeCodeOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/claude_code/outputs/output.py → ai/agent_output.py
- `CodexOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/codex/outputs/output.py → ai/agent_output.py
- `CursorOutputReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/cursor/outputs/output.py → ai/agent_output.py
- `JsonEnvelopeReader` --inherits--> `AgentOutputReader`  [EXTRACTED]
  ai/json_envelope.py → ai/agent_output.py

## Import Cycles
- None detected.

## Communities (63 total, 59 thin omitted)

### Community 1 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 20 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 22 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 23 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **59 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `.current_account`, `.__init__`, `git_host.py`, `.check_access`, `.create_issue`, `Degradation`, `.merge_pull_request`, `HostResolver`, `.set_branch_protection`, `.delete_branch`, `.start_workflow`, `.push_branch`, `.pipeline_files`?**
  _High betweenness centrality (0.313) - this node is a cross-community bridge._
- **Should `ai_tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10570824524312897 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `ai_tool.py`, `JsonEnvelopeReader`, `.describe`, `.__init__`, `.read_output`, `ClaudeCodeAdapter`, `CodexAdapter`, `CursorAdapter`, `.scope`, `GeminiAdapter`, `._lacks_of`, `.headless_command`, `._paths_at`, `.files`, `.check_available`, `.instruction_files`?**
  _High betweenness centrality (0.303) - this node is a cross-community bridge._
- **Should `JsonEnvelopeReader` be split into smaller, more focused modules?**
  _Cohesion score 0.07635467980295567 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `ai_tool.py`, `AiToolAdapter`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.08374384236453201 - nodes in this community are weakly interconnected._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.11384615384615385 - nodes in this community are weakly interconnected._