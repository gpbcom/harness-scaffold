# Graph Report - adapter

## Corpus Check
- 111 files · ~49,747 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1764 nodes · 3015 edges · 173 communities (6 shown, 167 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 26 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NoToolAdapter
- IssueFields
- GitHubClient
- GitLabApi
- ClaudeCodeAdapter
- BitbucketPullRequests
- MergeRequestReader
- PlainRepository
- JsonEnvelopeReader
- ToolVersionProbe
- JiraAdapter
- CodexAdapter
- JiraClient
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
- AgentOutputReader
- CodexOutputReader
- AiToolAdapter
- BitbucketAdapter
- BranchPush
- TransitionWalk
- ProjectToolAdapter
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
- hscaffold_module_rule_render_layout_layout
- CursorRuleLayout
- GeminiRuleLayout

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 50 edges
2. `JiraAdapter` - 44 edges
3. `AiToolAdapter` - 42 edges
4. `GitHubAdapter` - 42 edges
5. `GitLabAdapter` - 41 edges
6. `PlainGitAdapter` - 38 edges
7. `BitbucketAdapter` - 37 edges
8. `ProjectToolAdapter` - 31 edges
9. `GitHubAnswer` - 28 edges
10. `BitbucketApi` - 27 edges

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

## Communities (173 total, 167 thin omitted)

### Community 10 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 22 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 23 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 70 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 72 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 73 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **167 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `BitbucketAdapter`, `.merge_pull_request`, `GitHubAdapter`, `.current_account`, `.start_workflow`, `GitLabAdapter`, `.delete_branch`, `.__init__`, `.push_branch`, `.set_branch_protection`, `.check_access`, `.check_status`, `HostResolver`, `Degradation`, `.pipeline_files`, `PlainGitAdapter`?**
  _High betweenness centrality (0.197) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `JiraAdapter` (e.g. with `IssueFields` and `TransitionWalk`) actually correct?**
  _`JiraAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.052941176470588235 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `typing`, `GitHubAnswer`, `.enable_automerge`, `GitHubClient`, `._start_workflow`, `.read_branch_protection`, `BranchPush`, `.open_pull_request`, `._repository`, `._head_sha`, `.__init__`, `.pipeline_files`, `Degradation`, `GitHostAdapter`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `typing`, `BitbucketRestrictions`, `.current_account`, `.follow_run`, `.__init__`, `._push_branch`, `.read_branch_protection`, `BitbucketPullRequests`, `BitbucketStatuses`, `BitbucketApi`, `.check_status`, `.create_issue`, `Degradation`, `.approvals`, `.pipeline_files`, `BitbucketAccounts`, `GitHostAdapter`, `BitbucketBranches`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._