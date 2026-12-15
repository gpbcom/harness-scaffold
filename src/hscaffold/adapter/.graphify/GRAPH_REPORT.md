# Graph Report - adapter

## Corpus Check
- 104 files · ~42,713 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1571 nodes · 2615 edges · 156 communities (7 shown, 149 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NoToolAdapter
- tool.py
- GitHubClient
- GitLabApi
- ClaudeCodeAdapter
- BitbucketPullRequests
- MergeRequestReader
- PlainRepository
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
- PlainGitAdapter
- BitbucketRestrictions
- ProjectToolAdapter
- AgentOutputReader
- CodexOutputReader
- AiToolAdapter
- BitbucketAdapter
- BranchPush
- ProtectedBranchReader
- HostResolver
- AntigravityRuleCheck
- BitbucketBranches
- PmToolLookup
- templates
- CursorOutputReader
- templates
- templates
- GitHubAdapter
- GitLabAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 50 edges
2. `AiToolAdapter` - 42 edges
3. `GitHubAdapter` - 42 edges
4. `GitLabAdapter` - 41 edges
5. `PlainGitAdapter` - 38 edges
6. `BitbucketAdapter` - 37 edges
7. `ProjectToolAdapter` - 30 edges
8. `GitHubAnswer` - 28 edges
9. `BitbucketApi` - 27 edges
10. `NoToolAdapter` - 25 edges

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

## Communities (156 total, 149 thin omitted)

### Community 3 - "tool.py"
Cohesion: 0.07
Nodes (3): CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 10 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 19 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 20 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 61 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 63 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 64 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **149 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `GitHubAdapter`, `.__init__`, `.start_workflow`, `GitLabAdapter`, `BitbucketAdapter`, `.delete_branch`, `.merge_pull_request`, `.check_access`, `.check_status`, `.push_branch`, `.set_branch_protection`, `.pipeline_files`, `HostResolver`, `Degradation`, `PlainGitAdapter`, `.current_account`?**
  _High betweenness centrality (0.238) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.0671892497200448 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `typing`, `GitHubAnswer`, `GitHostAdapter`, `GitHubClient`, `.__init__`, `BranchPush`, `.open_pull_request`, `._repository`, `._head_sha`, `.pipeline_files`, `.enable_automerge`, `._start_workflow`, `.read_branch_protection`, `Degradation`?**
  _High betweenness centrality (0.155) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitLabAdapter` (e.g. with `MergeRequestReader` and `PipelineJobReader`) actually correct?**
  _`GitLabAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `typing`, `GitHostAdapter`, `.check_status`, `.create_issue`, `BitbucketPullRequests`, `.approvals`, `.pipeline_files`, `BitbucketStatuses`, `BitbucketApi`, `Degradation`, `.current_account`, `.follow_run`, `.__init__`, `BitbucketAccounts`, `.read_branch_protection`, `BitbucketBranches`, `._push_branch`, `BitbucketRestrictions`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._