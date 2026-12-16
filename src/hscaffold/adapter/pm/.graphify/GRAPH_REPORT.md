# Graph Report - pm

## Corpus Check
- 50 files · ~43,493 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1283 nodes · 2699 edges · 92 communities (0 shown, 92 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- NoToolAdapter
- NotionAdapter
- GitHubApiClient
- IssueFields
- NotionPage
- TrelloApi
- NotionDatabase
- NotionClient
- LinearIssueReader
- TrelloAdapter
- ShortcutStoryReader
- TrelloBoard
- JiraAdapter
- LinearGraphqlClient
- JiraClient
- ShortcutRestClient
- GitHubProjectAdapter
- CardDescription
- TransitionWalk
- ShortcutAdapter
- ProjectToolAdapter
- LinearAdapter
- PmToolLookup

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 57 edges
2. `ShortcutAdapter` - 51 edges
3. `NotionAdapter` - 45 edges
4. `JiraAdapter` - 44 edges
5. `LinearAdapter` - 44 edges
6. `TrelloAdapter` - 44 edges
7. `ProjectToolAdapter` - 36 edges
8. `NotionPage` - 26 edges
9. `NoToolAdapter` - 25 edges
10. `IssueFields` - 24 edges

## Surprising Connections (you probably didn't know these)
- `GitHubProjectAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  github/project/project.py → project_tool.py
- `JiraAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  jira/jira.py → project_tool.py
- `LinearAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  linear/linear.py → project_tool.py
- `NoToolAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  none/no_tool.py → project_tool.py
- `NotionAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  notion/notion.py → project_tool.py

## Import Cycles
- None detected.

## Communities (92 total, 92 thin omitted)

## Knowledge Gaps
- **92 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `typing`, `NoToolAdapter`, `NotionAdapter`, `Degradation`, `.describe`, `._error`, `ShortcutAdapter`, `LinearAdapter`, `BoardItem`, `TrelloAdapter`, `PmToolLookup`, `JiraAdapter`, `.__init__`, `GitHubProjectAdapter`, `.assign`, `.link`, `.check_access`?**
  _High betweenness centrality (0.610) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `NotionAdapter` (e.g. with `NotionDatabase` and `NotionPage`) actually correct?**
  _`NotionAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.0992982456140351 - nodes in this community are weakly interconnected._
- **Why does `NotionAdapter` connect `NotionAdapter` to `typing`, `NotionPage`, `NotionDatabase`, `ProjectToolAdapter`, `.file_issue`, `.__init__`?**
  _High betweenness centrality (0.228) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `JiraAdapter` (e.g. with `IssueFields` and `TransitionWalk`) actually correct?**
  _`JiraAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `typing`, `._text`, `GitHubApiClient`, `ProjectToolAdapter`, `._item_of`, `.file_issue`, `._obj`, `._project`, `._graphql`?**
  _High betweenness centrality (0.211) - this node is a cross-community bridge._