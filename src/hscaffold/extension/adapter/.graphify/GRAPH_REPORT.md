# Graph Report - adapter

## Corpus Check
- 144 files · ~85,205 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2716 nodes · 5137 edges · 228 communities (7 shown, 221 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 28 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NotionAdapter
- NoToolAdapter
- GitHubApiClient
- IssueFields
- GitHubClient
- NotionPage
- GitLabApi
- TrelloApi
- BitbucketPullRequests
- BitbucketApi
- MergeRequestReader
- PlainRepository
- NotionClient
- TrelloAdapter
- JsonEnvelopeReader
- ClaudeCodeAdapter
- LinearIssueReader
- NotionDatabase
- ShortcutStoryReader
- ToolVersionProbe
- GitHubProjectAdapter
- TrelloBoard
- LinearGraphqlClient
- BitbucketStatuses
- JiraClient
- hscaffold_extension_adapter_ai_layout
- CodexAdapter
- PipelineJobReader
- LinearAdapter
- ShortcutRestClient
- RuleLayout
- AiToolAdapter
- CursorAdapter
- bug-report.yml
- feature-request.yml
- GitHostAdapter
- Toolset
- CardDescription
- ClaudeCodeOutputReader
- BitbucketAccounts
- PlainGitAdapter
- GeminiAdapter
- BitbucketRestrictions
- CodexOutputReader
- AgentOutputReader
- BitbucketAdapter
- BranchPush
- TransitionWalk
- ProtectedBranchReader
- HostResolver
- ShortcutAdapter
- ProjectToolAdapter
- AntigravityRuleCheck
- BitbucketBranches
- .adapter
- templates
- CursorOutputReader
- templates
- templates
- GitHubAdapter
- GitLabAdapter
- JiraAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 56 edges
2. `AiToolAdapter` - 52 edges
3. `ShortcutAdapter` - 51 edges
4. `GitHostAdapter` - 50 edges
5. `NotionAdapter` - 44 edges
6. `JiraAdapter` - 43 edges
7. `LinearAdapter` - 43 edges
8. `TrelloAdapter` - 42 edges
9. `GitLabAdapter` - 41 edges
10. `GitHubAdapter` - 40 edges

## Surprising Connections (you probably didn't know these)
- `Toolset` --uses--> `AiToolAdapter`  [INFERRED]
  lookup/toolset/toolset.py → ai/tool.py
- `HostResolver` --uses--> `GitHostAdapter`  [INFERRED]
  lookup/lookup.py → git/host.py
- `ClaudeCodeAdapter` --uses--> `ClaudeCodeRuleLayout`  [INFERRED]
  ai/claude/claude.py → ai/claude/rule/layout.py
- `AiToolAdapter` --uses--> `ToolVersionProbeFactory`  [INFERRED]
  ai/tool.py → ai/version/factory/factory.py
- `BitbucketAdapter` --uses--> `BitbucketApi`  [INFERRED]
  git/bitbucket/bitbucket.py → git/bitbucket/client/client.py

## Import Cycles
- None detected.

## Communities (228 total, 221 thin omitted)

### Community 16 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, JsonEnvelopeReader, GeminiOutputReader

### Community 34 - "hscaffold_extension_adapter_ai_layout"
Cohesion: 0.10
Nodes (4): ClaudeCodeRuleLayout, CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 47 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 48 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 105 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 107 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 108 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **221 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `typing`, `BitbucketAdapter`, `.merge_pull_request`, `.pipeline_files`, `Degradation`, `GitHubAdapter`, `.set_branch_protection`, `.current_account`, `GitLabAdapter`, `.delete_branch`, `.__init__`, `HostResolver`, `PlainGitAdapter`, `.check_status`, `.start_workflow`, `.push_branch`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `AiToolAdapter` (e.g. with `ToolVersionProbeFactory` and `Toolset`) actually correct?**
  _`AiToolAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05080167305681422 - nodes in this community are weakly interconnected._
- **Why does `ShortcutAdapter` connect `ShortcutAdapter` to `typing`, `._text`, `._link_parent`, `ProjectToolAdapter`, `._convert`, `._object`, `.file_issue`, `Degradation`, `._states`, `JsonValue`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `GitLabAdapter` connect `GitLabAdapter` to `typing`, `PipelineJobReader`, `.find_pull_request`, `._object`, `ProtectedBranchReader`, `MergeRequestReader`, `._first`, `._notes_of`, `.__init__`, `.read_branch_protection`, `GitHostAdapter`, `.list_branches`, `._path`, `Degradation`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Should `NotionAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07244843997884717 - nodes in this community are weakly interconnected._