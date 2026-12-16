# Graph Report - adapter

## Corpus Check
- 137 files · ~76,229 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2490 nodes · 4667 edges · 218 communities (6 shown, 212 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 32 edges (avg confidence: 0.95)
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
- ClaudeCodeAdapter
- BitbucketPullRequests
- MergeRequestReader
- NotionDatabase
- PlainRepository
- NotionClient
- JsonEnvelopeReader
- LinearIssueReader
- ShortcutStoryReader
- ToolVersionProbe
- GitHubProjectAdapter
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
1. `GitHubProjectAdapter` - 56 edges
2. `ShortcutAdapter` - 51 edges
3. `GitHostAdapter` - 50 edges
4. `NotionAdapter` - 45 edges
5. `JiraAdapter` - 44 edges
6. `LinearAdapter` - 44 edges
7. `AiToolAdapter` - 42 edges
8. `GitHubAdapter` - 42 edges
9. `GitLabAdapter` - 41 edges
10. `PlainGitAdapter` - 38 edges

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

## Communities (218 total, 212 thin omitted)

### Community 16 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 39 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 40 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 96 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 98 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 99 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **212 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `GitHubAdapter`, `.start_workflow`, `GitLabAdapter`, `Degradation`, `.delete_branch`, `.current_account`, `.__init__`, `HostResolver`, `PlainGitAdapter`, `.push_branch`, `.set_branch_protection`, `.check_access`, `.check_status`, `.pipeline_files`, `BitbucketAdapter`, `.merge_pull_request`?**
  _High betweenness centrality (0.164) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05447070914696814 - nodes in this community are weakly interconnected._
- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `typing`, `NoToolAdapter`, `NotionAdapter`, `ShortcutAdapter`, `LinearAdapter`, `.assign`, `BoardItem`, `.file_issue`, `Degradation`, `GitHubProjectAdapter`, `JiraAdapter`, `.describe`, `._error`, `.__init__`, `PmToolLookup`?**
  _High betweenness centrality (0.113) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `ShortcutAdapter` connect `ShortcutAdapter` to `typing`, `ProjectToolAdapter`, `._convert`, `._link_parent`, `._states`, `.create_item`, `Degradation`, `JsonValue`, `._text`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Should `NotionAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07743496672716274 - nodes in this community are weakly interconnected._