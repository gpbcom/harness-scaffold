# Graph Report - pm

## Corpus Check
- 46 files · ~43,269 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1267 nodes · 2675 edges · 92 communities (0 shown, 92 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- NotionAdapter
- NoToolAdapter
- GitHubApiClient
- IssueFields
- NotionPage
- TrelloApi
- NotionClient
- LinearIssueReader
- NotionDatabase
- ShortcutStoryReader
- TrelloBoard
- LinearGraphqlClient
- JiraClient
- TrelloAdapter
- ShortcutRestClient
- GitHubProjectAdapter
- CardDescription
- TransitionWalk
- LinearAdapter
- ShortcutAdapter
- ProjectToolAdapter
- JiraAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 57 edges
2. `ShortcutAdapter` - 51 edges
3. `JiraAdapter` - 44 edges
4. `NotionAdapter` - 44 edges
5. `LinearAdapter` - 43 edges
6. `TrelloAdapter` - 42 edges
7. `ProjectToolAdapter` - 34 edges
8. `NoToolAdapter` - 25 edges
9. `NotionPage` - 25 edges
10. `IssueFields` - 24 edges

## Surprising Connections (you probably didn't know these)
- `GitHubProjectAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  github/github.py → tool.py
- `JiraAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  jira/jira.py → tool.py
- `LinearAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  linear/linear.py → tool.py
- `NoToolAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  none/none.py → tool.py
- `NotionAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  notion/notion.py → tool.py

## Import Cycles
- None detected.

## Communities (92 total, 92 thin omitted)

## Knowledge Gaps
- **92 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `typing`, `NotionAdapter`, `NoToolAdapter`, `LinearAdapter`, `.check_access`, `Degradation`, `.describe`, `.ensure_project`, `._error`, `ShortcutAdapter`, `BoardItem`, `.link`, `.__init__`, `JiraAdapter`, `TrelloAdapter`, `GitHubProjectAdapter`, `.assign`?**
  _High betweenness centrality (0.520) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `JiraAdapter` (e.g. with `IssueFields` and `TransitionWalk`) actually correct?**
  _`JiraAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.1050228310502283 - nodes in this community are weakly interconnected._
- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `typing`, `._text`, `GitHubApiClient`, `ProjectToolAdapter`, `._item_of`, `.file_issue`, `._obj`, `._project`, `._graphql`?**
  _High betweenness centrality (0.203) - this node is a cross-community bridge._
- **Should `NotionAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07244843997884717 - nodes in this community are weakly interconnected._
- **Why does `JiraAdapter` connect `JiraAdapter` to `typing`, `TransitionWalk`, `IssueFields`, `.create_item`, `ProjectToolAdapter`, `.__init__`, `._unsupported`, `._call`, `._walk_to`, `.file_issue`?**
  _High betweenness centrality (0.188) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._