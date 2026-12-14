# Graph Report - adapter

## Corpus Check
- 101 files · ~39,455 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1447 nodes · 2381 edges · 141 communities (8 shown, 133 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NoToolAdapter
- tool.py
- AgentOutputReader
- GitHubClient
- GitLabApi
- ClaudeCodeAdapter
- BitbucketPullRequests
- MergeRequestReader
- JsonEnvelopeReader
- ToolVersionProbe
- CodexAdapter
- BitbucketStatuses
- PipelineJobReader
- BitbucketApi
- CursorAdapter
- bug-report.yml
- feature-request.yml
- ClaudeCodeOutputReader
- GeminiAdapter
- BitbucketAccounts
- GitHostAdapter
- BitbucketRestrictions
- AiToolAdapter
- BitbucketAdapter
- BranchPush
- ProtectedBranchReader
- HostResolver
- ProjectToolAdapter
- AntigravityRuleCheck
- BitbucketBranches
- PmToolLookup
- templates
- templates
- templates
- GitHubAdapter
- GitLabAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 49 edges
2. `AiToolAdapter` - 42 edges
3. `GitHubAdapter` - 42 edges
4. `GitLabAdapter` - 41 edges
5. `BitbucketAdapter` - 37 edges
6. `ProjectToolAdapter` - 30 edges
7. `GitHubAnswer` - 28 edges
8. `BitbucketApi` - 27 edges
9. `NoToolAdapter` - 25 edges
10. `GitHubClient` - 20 edges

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

## Communities (141 total, 133 thin omitted)

### Community 3 - "tool.py"
Cohesion: 0.07
Nodes (3): CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 4 - "AgentOutputReader"
Cohesion: 0.05
Nodes (3): AgentOutputReader, CodexOutputReader, CursorOutputReader

### Community 10 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 18 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 19 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 53 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 54 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 55 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **133 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `.merge_pull_request`, `.push_branch`, `.set_branch_protection`, `.pipeline_files`, `HostResolver`, `.check_access`, `.check_status`, `Degradation`, `.current_account`, `.__init__`, `GitHubAdapter`, `.start_workflow`, `GitLabAdapter`, `.delete_branch`, `BitbucketAdapter`?**
  _High betweenness centrality (0.204) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.053253394463057664 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `typing`, `GitHubAnswer`, `BranchPush`, `.open_pull_request`, `._repository`, `GitHubClient`, `._head_sha`, `.pipeline_files`, `._start_workflow`, `.read_branch_protection`, `.enable_automerge`, `Degradation`, `GitHostAdapter`, `.__init__`?**
  _High betweenness centrality (0.161) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitLabAdapter` (e.g. with `MergeRequestReader` and `PipelineJobReader`) actually correct?**
  _`GitLabAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `typing`, `.approvals`, `.pipeline_files`, `BitbucketRestrictions`, `BitbucketPullRequests`, `.current_account`, `.follow_run`, `.__init__`, `._push_branch`, `.read_branch_protection`, `BitbucketApi`, `BitbucketBranches`, `Degradation`, `BitbucketStatuses`, `BitbucketAccounts`, `.check_status`, `.create_issue`, `GitHostAdapter`?**
  _High betweenness centrality (0.150) - this node is a cross-community bridge._