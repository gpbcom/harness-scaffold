# Graph Report - adapter

## Corpus Check
- 118 files · ~55,746 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1925 nodes · 3373 edges · 184 communities (6 shown, 178 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 28 edges (avg confidence: 0.95)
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
- LinearIssueReader
- ToolVersionProbe
- BitbucketApi
- JiraAdapter
- LinearGraphqlClient
- CodexAdapter
- BitbucketStatuses
- JiraClient
- PipelineJobReader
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
- LinearAdapter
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
3. `LinearAdapter` - 44 edges
4. `AiToolAdapter` - 42 edges
5. `GitHubAdapter` - 42 edges
6. `GitLabAdapter` - 41 edges
7. `PlainGitAdapter` - 38 edges
8. `BitbucketAdapter` - 37 edges
9. `ProjectToolAdapter` - 32 edges
10. `GitHubAnswer` - 28 edges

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

## Communities (184 total, 178 thin omitted)

### Community 10 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 26 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 27 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 76 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 78 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 79 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **178 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `PlainGitAdapter`, `.pipeline_files`, `BitbucketAdapter`, `.merge_pull_request`, `.set_branch_protection`, `GitHubAdapter`, `.start_workflow`, `GitLabAdapter`, `.delete_branch`, `.current_account`, `.__init__`, `HostResolver`, `.push_branch`, `Degradation`, `.check_access`, `.check_status`?**
  _High betweenness centrality (0.172) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `JiraAdapter` (e.g. with `IssueFields` and `TransitionWalk`) actually correct?**
  _`JiraAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.052825396825396824 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `typing`, `GitHubAnswer`, `Degradation`, `.pipeline_files`, `GitHubClient`, `GitHostAdapter`, `.enable_automerge`, `._start_workflow`, `.read_branch_protection`, `BranchPush`, `.open_pull_request`, `._repository`, `._head_sha`, `.__init__`?**
  _High betweenness centrality (0.123) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `LinearAdapter` (e.g. with `LinearQuery` and `LinearIssueReader`) actually correct?**
  _`LinearAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `typing`, `.approvals`, `BitbucketAccounts`, `.pipeline_files`, `GitHostAdapter`, `BitbucketBranches`, `BitbucketRestrictions`, `BitbucketPullRequests`, `.current_account`, `.follow_run`, `.__init__`, `BitbucketApi`, `._push_branch`, `.read_branch_protection`, `BitbucketStatuses`, `Degradation`, `.check_status`, `.create_issue`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._