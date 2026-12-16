# Graph Report - adapter

## Corpus Check
- 145 files · ~84,332 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2696 nodes · 5094 edges · 230 communities (6 shown, 224 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 34 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NoToolAdapter
- NotionAdapter
- GitHubApiClient
- IssueFields
- GitHubClient
- NotionPage
- GitLabApi
- TrelloApi
- ClaudeCodeAdapter
- BitbucketPullRequests
- MergeRequestReader
- NotionDatabase
- PlainRepository
- NotionClient
- JsonEnvelopeReader
- LinearIssueReader
- TrelloAdapter
- ShortcutStoryReader
- ToolVersionProbe
- BitbucketApi
- GitHubProjectAdapter
- TrelloBoard
- JiraAdapter
- LinearGraphqlClient
- CodexAdapter
- BitbucketStatuses
- JiraClient
- PipelineJobReader
- ShortcutRestClient
- AiToolAdapter
- CursorAdapter
- bug-report.yml
- feature-request.yml
- CardDescription
- ClaudeCodeOutputReader
- GeminiAdapter
- BitbucketAccounts
- GitHostAdapter
- PlainGitAdapter
- BitbucketRestrictions
- AgentOutputReader
- CodexOutputReader
- BitbucketAdapter
- BranchPush
- TransitionWalk
- ShortcutAdapter
- hscaffold_module_rule_render_layout_layout
- ProtectedBranchReader
- HostResolver
- LinearAdapter
- ProjectToolAdapter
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
1. `GitHubProjectAdapter` - 56 edges
2. `ShortcutAdapter` - 51 edges
3. `GitHostAdapter` - 50 edges
4. `AiToolAdapter` - 48 edges
5. `NotionAdapter` - 45 edges
6. `JiraAdapter` - 44 edges
7. `LinearAdapter` - 44 edges
8. `TrelloAdapter` - 43 edges
9. `GitHubAdapter` - 42 edges
10. `GitLabAdapter` - 41 edges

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

## Communities (230 total, 224 thin omitted)

### Community 17 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 44 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 45 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 104 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 106 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 107 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **224 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `BitbucketAdapter`, `.merge_pull_request`, `.pipeline_files`, `GitHubAdapter`, `Degradation`, `.start_workflow`, `GitLabAdapter`, `.delete_branch`, `.current_account`, `.__init__`, `.set_branch_protection`, `HostResolver`, `PlainGitAdapter`, `.push_branch`, `.check_access`, `.check_status`?**
  _High betweenness centrality (0.125) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.051543624161073824 - nodes in this community are weakly interconnected._
- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `typing`, `NoToolAdapter`, `NotionAdapter`, `.describe`, `._error`, `.__init__`, `.link`, `ShortcutAdapter`, `PmToolLookup`, `Degradation`, `TrelloAdapter`, `LinearAdapter`, `.assign`, `BoardItem`, `.file_issue`, `GitHubProjectAdapter`, `JiraAdapter`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `typing`, `._node`, `.file_issue`, `._obj`, `._item_of`, `._graphql`, `.__init__`, `ProjectToolAdapter`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Should `NotionAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07743496672716274 - nodes in this community are weakly interconnected._