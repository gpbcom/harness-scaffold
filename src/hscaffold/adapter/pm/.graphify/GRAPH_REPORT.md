# Graph Report - pm

## Corpus Check
- 42 files · ~36,349 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1096 nodes · 2300 edges · 83 communities (0 shown, 83 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- jira.py
- NoToolAdapter
- GitHubApiClient
- IssueFields
- NotionClient
- NotionAdapter
- LinearIssueReader
- ShortcutStoryReader
- NotionDatabase
- JiraAdapter
- LinearGraphqlClient
- JiraClient
- ShortcutRestClient
- GitHubProjectAdapter
- ProjectToolAdapter
- TransitionWalk
- ShortcutAdapter
- LinearAdapter
- NotionPage
- PmToolLookup

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 57 edges
2. `ShortcutAdapter` - 51 edges
3. `NotionAdapter` - 45 edges
4. `JiraAdapter` - 44 edges
5. `LinearAdapter` - 44 edges
6. `ProjectToolAdapter` - 35 edges
7. `NotionPage` - 26 edges
8. `NoToolAdapter` - 25 edges
9. `IssueFields` - 24 edges
10. `GitHubApiClient` - 20 edges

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

## Communities (83 total, 83 thin omitted)

## Knowledge Gaps
- **83 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `jira.py`, `NoToolAdapter`, `LinearAdapter`, `ShortcutAdapter`, `BoardItem`, `NotionAdapter`, `PmToolLookup`, `.__init__`, `JiraAdapter`, `GitHubProjectAdapter`, `.assign`, `.link`, `Degradation`, `.check_access`, `.describe`?**
  _High betweenness centrality (0.579) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `NotionAdapter` (e.g. with `NotionDatabase` and `NotionPage`) actually correct?**
  _`NotionAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `jira.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10230179028132992 - nodes in this community are weakly interconnected._
- **Why does `NotionAdapter` connect `NotionAdapter` to `jira.py`, `NotionPage`, `._schema`, `.file_issue`, `NotionDatabase`, `.__init__`, `.link`, `.ensure_labels`, `.ensure_project`, `ProjectToolAdapter`?**
  _High betweenness centrality (0.255) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `JiraAdapter` (e.g. with `IssueFields` and `TransitionWalk`) actually correct?**
  _`JiraAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `jira.py`, `GitHubApiClient`, `._item_of`, `.file_issue`, `._obj`, `._project`, `._graphql`, `ProjectToolAdapter`, `._text`?**
  _High betweenness centrality (0.247) - this node is a cross-community bridge._