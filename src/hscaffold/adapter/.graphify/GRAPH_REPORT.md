# Graph Report - adapter

## Corpus Check
- 145 files · ~83,373 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2677 nodes · 5064 edges · 231 communities (6 shown, 225 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 34 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NoToolAdapter
- NotionAdapter
- GitHubApiClient
- GitHubClient
- IssueFields
- NotionPage
- GitLabApi
- JiraAdapter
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
- LinearGraphqlClient
- CodexAdapter
- BitbucketStatuses
- JiraClient
- PipelineJobReader
- ShortcutRestClient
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
- AiToolAdapter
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
4. `NotionAdapter` - 45 edges
5. `JiraAdapter` - 44 edges
6. `LinearAdapter` - 44 edges
7. `TrelloAdapter` - 43 edges
8. `AiToolAdapter` - 42 edges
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

## Communities (231 total, 225 thin omitted)

### Community 18 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 43 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 44 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 100 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 102 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 103 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **225 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `BitbucketAdapter`, `typing`, `.merge_pull_request`, `.pipeline_files`, `GitHubAdapter`, `.start_workflow`, `Degradation`, `GitLabAdapter`, `.delete_branch`, `HostResolver`, `.current_account`, `.__init__`, `PlainGitAdapter`, `.push_branch`, `.set_branch_protection`, `.check_access`, `.check_status`?**
  _High betweenness centrality (0.138) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.051543624161073824 - nodes in this community are weakly interconnected._
- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `typing`, `NoToolAdapter`, `NotionAdapter`, `.__init__`, `.describe`, `._error`, `.file_issue`, `ShortcutAdapter`, `JiraAdapter`, `PmToolLookup`, `LinearAdapter`, `BoardItem`, `TrelloAdapter`, `.assign`, `Degradation`, `.link`, `GitHubProjectAdapter`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `typing`, `._node`, `.file_issue`, `._graphql`, `._obj`, `._item_of`, `.__init__`, `ProjectToolAdapter`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Should `NotionAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07743496672716274 - nodes in this community are weakly interconnected._