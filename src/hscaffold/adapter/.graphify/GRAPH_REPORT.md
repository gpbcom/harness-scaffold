# Graph Report - adapter

## Corpus Check
- 77 files · ~26,524 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1003 nodes · 1544 edges · 101 communities (8 shown, 93 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NoToolAdapter
- AgentOutputReader
- tool.py
- GitHubClient
- ClaudeCodeAdapter
- JsonEnvelopeReader
- ToolVersionProbe
- CodexAdapter
- CursorAdapter
- bug-report.yml
- feature-request.yml
- GeminiAdapter
- GitHostAdapter
- CodexOutputReader
- AiToolAdapter
- GitHubAdapter
- BranchPush
- HostResolver
- ProjectToolAdapter
- AntigravityRuleCheck
- PmToolLookup
- templates
- templates
- templates

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 47 edges
2. `AiToolAdapter` - 42 edges
3. `GitHubAdapter` - 42 edges
4. `ProjectToolAdapter` - 30 edges
5. `GitHubAnswer` - 28 edges
6. `NoToolAdapter` - 25 edges
7. `GitHubClient` - 20 edges
8. `AgentOutputReader` - 17 edges
9. `ClaudeCodeAdapter` - 14 edges
10. `ToolVersionProbe` - 12 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `ToolVersionProbeFactory`  [INFERRED]
  ai/tool.py → ai/version/factory/factory.py
- `GitHubAdapter` --uses--> `GitHubAnswer`  [INFERRED]
  git/github/github.py → git/github/answer/answer.py
- `GitHubAdapter` --uses--> `GitHubClient`  [INFERRED]
  git/github/github.py → git/github/client/client.py
- `GitHubAdapter` --uses--> `BranchPush`  [INFERRED]
  git/github/github.py → git/push.py
- `HostResolver` --uses--> `GitHostAdapter`  [INFERRED]
  git/host_resolver.py → git/host.py

## Import Cycles
- None detected.

## Communities (101 total, 93 thin omitted)

### Community 2 - "AgentOutputReader"
Cohesion: 0.05
Nodes (3): AgentOutputReader, ClaudeCodeOutputReader, CursorOutputReader

### Community 3 - "tool.py"
Cohesion: 0.07
Nodes (3): CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 6 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 13 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 14 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 39 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 40 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 41 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **93 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `github.py`, `.set_branch_protection`, `.delete_branch`, `.start_workflow`, `.push_branch`, `Degradation`, `.pipeline_files`, `HostResolver`, `GitHubAdapter`, `.merge_pull_request`, `.current_account`, `.__init__`, `.approvals`, `.check_access`?**
  _High betweenness centrality (0.179) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `GitHubAnswer`, `GitHubClient`, `.enable_automerge`, `github.py`, `Degradation`, `.__init__`, `GitHostAdapter`, `.pipeline_files`, `._start_workflow`, `.list_branches`, `.read_branch_protection`, `.open_pull_request`, `._repository`, `BranchPush`?**
  _High betweenness centrality (0.166) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `._lacks_of`, `tool.py`, `.headless_command`, `ClaudeCodeAdapter`, `JsonEnvelopeReader`, `ToolVersionProbe`, `CodexAdapter`, `CursorAdapter`, `.check_available`, `GeminiAdapter`, `.scopes`, `.files`, `.scope`, `.instruction_files`, `.model_for_tier`?**
  _High betweenness centrality (0.160) - this node is a cross-community bridge._
- **Should `AgentOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.050980392156862744 - nodes in this community are weakly interconnected._