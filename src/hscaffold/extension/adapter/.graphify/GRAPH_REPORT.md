# Graph Report - adapter

## Corpus Check
- 128 files · ~80,348 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2530 nodes · 4758 edges · 236 communities (6 shown, 230 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NotionReader
- GitHubAnswer
- TrelloReader
- NoToolAdapter
- GitLabReader
- JiraAdapter
- JiraReader
- ai/tool.py
- GitHubApiClient
- HttpClient
- PlainRepository
- JsonEnvelopeReader
- LinearIssueReader
- ShortcutStoryReader
- ToolVersionProbe
- GitHubProjectAdapter
- AdapterLookup
- NotionAdapter
- GitLabApi
- GitHostClient
- TrelloAdapter
- BitbucketReader
- ClaudeCodeAdapter
- BitbucketApi
- CodexAdapter
- RuleLayout
- CursorAdapter
- AiToolAdapter
- bug-report.yml
- feature-request.yml
- GitHostAdapter
- ClaudeCodeOutputReader
- PlainGitAdapter
- GeminiAdapter
- GitHubClient
- NotionClient
- CodexOutputReader
- AgentOutputReader
- BitbucketAdapter
- GitHubAdapter
- ProjectToolAdapter
- ProjectToolClient
- LinearAdapter
- ShortcutAdapter
- AntigravityRuleCheck
- GitLabAdapter
- JiraClient
- templates
- CursorOutputReader
- templates
- templates
- LinearGraphqlClient
- lookup_errors.py
- ClaudeCodeRuleLayout
- CursorRuleLayout
- GeminiRuleLayout

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 56 edges
2. `GitHostAdapter` - 53 edges
3. `AiToolAdapter` - 52 edges
4. `ShortcutAdapter` - 51 edges
5. `JiraAdapter` - 42 edges
6. `LinearAdapter` - 42 edges
7. `NotionAdapter` - 42 edges
8. `TrelloAdapter` - 41 edges
9. `GitHubAdapter` - 39 edges
10. `GitLabAdapter` - 38 edges

## Surprising Connections (you probably didn't know these)
- `AdapterLookup` --uses--> `AiToolAdapter`  [INFERRED]
  lookup/lookup.py → ai/tool.py
- `AdapterLookup` --uses--> `GitHostAdapter`  [INFERRED]
  lookup/lookup.py → git/host.py
- `BitbucketApi` --inherits--> `GitHostClient`  [EXTRACTED]
  git/bitbucket/client/client.py → http/git.py
- `GitHubClient` --inherits--> `GitHostClient`  [EXTRACTED]
  git/github/client/client.py → http/git.py
- `GitLabApi` --inherits--> `GitHostClient`  [EXTRACTED]
  git/gitlab/client/client.py → http/git.py

## Import Cycles
- None detected.

## Communities (236 total, 230 thin omitted)

### Community 14 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, JsonEnvelopeReader, GeminiOutputReader

### Community 43 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 44 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 94 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 96 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 97 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **230 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `.file_issue`, `.link`, `NoToolAdapter`, `JiraAdapter`, `BoardItem`, `LinearAdapter`, `jira.py`, `.create_item`, `._error`, `GitHubProjectAdapter`, `ShortcutAdapter`, `AdapterLookup`, `NotionAdapter`, `Degradation`, `.assign`, `TrelloAdapter`, `.__init__`?**
  _High betweenness centrality (0.142) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `AiToolAdapter` (e.g. with `ToolVersionProbeFactory` and `AdapterLookup`) actually correct?**
  _`AiToolAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `NotionReader` be split into smaller, more focused modules?**
  _Cohesion score 0.05487269534679543 - nodes in this community are weakly interconnected._
- **Why does `GitHostAdapter` connect `GitHostAdapter` to `.merge_pull_request`, `.pipeline_files`, `.set_branch_protection`, `Degradation`, `gitlab.py`, `._push_with_git`, `.create_issue`, `PlainGitAdapter`, `.push_branch`, `.current_account`, `.__init__`, `AdapterLookup`, `.start_workflow`, `GitLabAdapter`, `BitbucketAdapter`, `GitHubAdapter`, `.check_caller`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `PlainGitAdapter` connect `PlainGitAdapter` to `.find_pull_request`, `.__init__`, `.pipeline_files`, `gitlab.py`, `.check_access`, `.check_status`, `.create_issue`, `GitHostAdapter`, `PlainRepository`, `.off`, `Degradation`, `.follow_run`, `.read_branch_protection`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Should `TrelloReader` be split into smaller, more focused modules?**
  _Cohesion score 0.05136612021857923 - nodes in this community are weakly interconnected._