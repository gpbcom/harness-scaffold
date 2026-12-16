# Graph Report - adapter

## Corpus Check
- 124 files · ~62,096 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2096 nodes · 3763 edges · 198 communities (6 shown, 192 thin omitted)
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
- ShortcutStoryReader
- ToolVersionProbe
- JiraAdapter
- LinearGraphqlClient
- CodexAdapter
- BitbucketStatuses
- JiraClient
- PipelineJobReader
- ShortcutRestClient
- BitbucketApi
- CursorAdapter
- bug-report.yml
- feature-request.yml
- AgentOutputReader
- ClaudeCodeOutputReader
- GeminiAdapter
- BitbucketAccounts
- GitHostAdapter
- PlainGitAdapter
- BitbucketRestrictions
- CodexOutputReader
- AiToolAdapter
- BitbucketAdapter
- BranchPush
- TransitionWalk
- ProjectToolAdapter
- ShortcutAdapter
- hscaffold_module_rule_render_layout_layout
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
- GeminiRuleLayout

## God Nodes (most connected - your core abstractions)
1. `ShortcutAdapter` - 51 edges
2. `GitHostAdapter` - 50 edges
3. `JiraAdapter` - 44 edges
4. `LinearAdapter` - 44 edges
5. `AiToolAdapter` - 42 edges
6. `GitHubAdapter` - 42 edges
7. `GitLabAdapter` - 41 edges
8. `PlainGitAdapter` - 38 edges
9. `BitbucketAdapter` - 37 edges
10. `ProjectToolAdapter` - 33 edges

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

## Communities (198 total, 192 thin omitted)

### Community 10 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 30 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 31 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 85 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 87 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 88 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **192 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `Degradation`, `HostResolver`, `.push_branch`, `.set_branch_protection`, `.check_access`, `.check_status`, `PlainGitAdapter`, `.pipeline_files`, `BitbucketAdapter`, `.merge_pull_request`, `.current_account`, `GitHubAdapter`, `.__init__`, `.start_workflow`, `GitLabAdapter`, `.delete_branch`?**
  _High betweenness centrality (0.184) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `JiraAdapter` (e.g. with `IssueFields` and `TransitionWalk`) actually correct?**
  _`JiraAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.055241141732283464 - nodes in this community are weakly interconnected._
- **Why does `GitLabAdapter` connect `GitLabAdapter` to `typing`, `.list_branches`, `._object`, `._first`, `._path`, `Degradation`, `MergeRequestReader`, `ProtectedBranchReader`, `GitHostAdapter`, `.find_pull_request`, `PipelineJobReader`, `._notes_of`, `.__init__`, `.read_branch_protection`?**
  _High betweenness centrality (0.102) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `JiraAdapter` connect `JiraAdapter` to `typing`, `.file_issue`, `IssueFields`, `._unsupported`, `._reader`, `.__init__`, `.create_item`, `TransitionWalk`, `ProjectToolAdapter`, `._walk_to`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._