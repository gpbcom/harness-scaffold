# Graph Report - adapter

## Corpus Check
- 90 files · ~32,788 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1231 nodes · 1968 edges · 122 communities (8 shown, 114 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 20 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NoToolAdapter
- AgentOutputReader
- tool.py
- GitHubClient
- ClaudeCodeAdapter
- BitbucketPullRequests
- JsonEnvelopeReader
- ToolVersionProbe
- CodexAdapter
- BitbucketStatuses
- CursorAdapter
- bug-report.yml
- feature-request.yml
- GeminiAdapter
- BitbucketAccounts
- GitHostAdapter
- CodexOutputReader
- AiToolAdapter
- BitbucketApi
- BitbucketAdapter
- GitHubAdapter
- BranchPush
- BitbucketRestrictions
- HostResolver
- ProjectToolAdapter
- AntigravityRuleCheck
- BitbucketBranches
- PmToolLookup
- templates
- templates
- templates

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 48 edges
2. `AiToolAdapter` - 42 edges
3. `GitHubAdapter` - 42 edges
4. `BitbucketAdapter` - 37 edges
5. `ProjectToolAdapter` - 30 edges
6. `GitHubAnswer` - 28 edges
7. `BitbucketApi` - 27 edges
8. `NoToolAdapter` - 25 edges
9. `GitHubClient` - 20 edges
10. `BitbucketPullRequests` - 18 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `ToolVersionProbeFactory`  [INFERRED]
  ai/tool.py → ai/version/factory/factory.py
- `BitbucketAccounts` --uses--> `BitbucketApi`  [INFERRED]
  git/bitbucket/account/account.py → git/bitbucket/api/api.py
- `BitbucketAdapter` --uses--> `BitbucketAccounts`  [INFERRED]
  git/bitbucket/bitbucket.py → git/bitbucket/account/account.py
- `BitbucketAdapter` --uses--> `BitbucketApi`  [INFERRED]
  git/bitbucket/bitbucket.py → git/bitbucket/api/api.py
- `BitbucketBranches` --uses--> `BitbucketApi`  [INFERRED]
  git/bitbucket/branch/branch.py → git/bitbucket/api/api.py

## Import Cycles
- None detected.

## Communities (122 total, 114 thin omitted)

### Community 3 - "AgentOutputReader"
Cohesion: 0.05
Nodes (3): AgentOutputReader, ClaudeCodeOutputReader, CursorOutputReader

### Community 4 - "tool.py"
Cohesion: 0.07
Nodes (3): CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 8 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 16 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 17 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 45 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 46 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 47 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **114 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `HostResolver`, `.current_account`, `.__init__`, `.check_access`, `.check_status`, `.start_workflow`, `.delete_branch`, `Degradation`, `.push_branch`, `.set_branch_protection`, `.pipeline_files`, `BitbucketAdapter`, `GitHubAdapter`, `.merge_pull_request`?**
  _High betweenness centrality (0.202) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.052407614781634936 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `typing`, `GitHubAnswer`, `._repository`, `.open_pull_request`, `._start_workflow`, `GitHubClient`, `.list_branches`, `.read_branch_protection`, `.enable_automerge`, `Degradation`, `.__init__`, `GitHostAdapter`, `.pipeline_files`, `BranchPush`?**
  _High betweenness centrality (0.201) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `BitbucketAdapter` (e.g. with `BitbucketAccounts` and `BitbucketApi`) actually correct?**
  _`BitbucketAdapter` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `typing`, `._push_branch`, `.read_branch_protection`, `BitbucketRestrictions`, `BitbucketPullRequests`, `BitbucketBranches`, `.check_status`, `.create_issue`, `BitbucketStatuses`, `Degradation`, `BitbucketAccounts`, `GitHostAdapter`, `.approvals`, `.pipeline_files`, `BitbucketApi`, `.current_account`, `.follow_run`, `.__init__`?**
  _High betweenness centrality (0.169) - this node is a cross-community bridge._