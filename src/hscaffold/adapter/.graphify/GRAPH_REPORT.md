# Graph Report - adapter

## Corpus Check
- 132 files · ~69,750 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2312 nodes · 4212 edges · 208 communities (6 shown, 202 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 31 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NoToolAdapter
- IssueFields
- GitHubClient
- NotionPage
- GitLabApi
- NotionAdapter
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
- BitbucketApi
- JiraAdapter
- LinearGraphqlClient
- CodexAdapter
- BitbucketStatuses
- JiraClient
- PipelineJobReader
- ShortcutRestClient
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
3. `NotionAdapter` - 45 edges
4. `JiraAdapter` - 44 edges
5. `LinearAdapter` - 44 edges
6. `AiToolAdapter` - 42 edges
7. `GitHubAdapter` - 42 edges
8. `GitLabAdapter` - 41 edges
9. `PlainGitAdapter` - 38 edges
10. `BitbucketAdapter` - 37 edges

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

## Communities (208 total, 202 thin omitted)

### Community 15 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 35 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 36 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 90 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 92 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 93 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **202 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `.start_workflow`, `GitLabAdapter`, `.delete_branch`, `.current_account`, `Degradation`, `.__init__`, `HostResolver`, `.push_branch`, `.set_branch_protection`, `PlainGitAdapter`, `.check_access`, `.check_status`, `.pipeline_files`, `BitbucketAdapter`, `.merge_pull_request`, `GitHubAdapter`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `NotionAdapter` (e.g. with `NotionDatabase` and `NotionPage`) actually correct?**
  _`NotionAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05268168835290384 - nodes in this community are weakly interconnected._
- **Why does `GitLabAdapter` connect `GitLabAdapter` to `typing`, `._first`, `._notes_of`, `.__init__`, `.read_branch_protection`, `ProtectedBranchReader`, `.list_branches`, `MergeRequestReader`, `._path`, `Degradation`, `GitHostAdapter`, `.find_pull_request`, `PipelineJobReader`, `._object`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `JiraAdapter` connect `JiraAdapter` to `typing`, `._walk_to`, `IssueFields`, `.file_issue`, `._unsupported`, `._reader`, `.__init__`, `.create_item`, `TransitionWalk`, `ProjectToolAdapter`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._