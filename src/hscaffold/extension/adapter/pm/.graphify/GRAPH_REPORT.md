# Graph Report - pm

## Corpus Check
- 40 files · ~39,687 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1162 nodes · 2457 edges · 94 communities (0 shown, 94 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NotionReader
- NoToolAdapter
- JiraAdapter
- JiraReader
- GitHubApiClient
- TrelloReader
- LinearIssueReader
- ShortcutStoryReader
- TrelloApi
- NotionAdapter
- NotionClient
- TrelloAdapter
- GitHubProjectAdapter
- LinearGraphqlClient
- LinearAdapter
- ShortcutRestClient
- ShortcutAdapter
- ProjectToolAdapter
- JiraClient

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 57 edges
2. `ShortcutAdapter` - 51 edges
3. `JiraAdapter` - 43 edges
4. `LinearAdapter` - 42 edges
5. `NotionAdapter` - 42 edges
6. `TrelloAdapter` - 41 edges
7. `NotionReader` - 36 edges
8. `ProjectToolAdapter` - 34 edges
9. `JiraReader` - 27 edges
10. `NoToolAdapter` - 25 edges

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

## Communities (94 total, 94 thin omitted)

## Knowledge Gaps
- **94 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `.link`, `NoToolAdapter`, `jira.py`, `JiraAdapter`, `ShortcutAdapter`, `.check_access`, `BoardItem`, `Degradation`, `.describe`, `.__init__`, `.ensure_project`, `NotionAdapter`, `._error`, `TrelloAdapter`, `GitHubProjectAdapter`, `.assign`, `LinearAdapter`?**
  _High betweenness centrality (0.467) - this node is a cross-community bridge._
- **Should `NotionReader` be split into smaller, more focused modules?**
  _Cohesion score 0.05487269534679543 - nodes in this community are weakly interconnected._
- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `jira.py`, `GitHubApiClient`, `ProjectToolAdapter`, `.file_issue`, `._item_of`, `._obj`, `._project`, `._graphql`, `._text`?**
  _High betweenness centrality (0.235) - this node is a cross-community bridge._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `JiraAdapter` connect `JiraAdapter` to `jira.py`, `JiraReader`, `ProjectToolAdapter`, `.board_url`, `.__init__`, `.ensure_labels`, `._reader`, `._unsupported`, `.link`?**
  _High betweenness centrality (0.220) - this node is a cross-community bridge._
- **Should `jira.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13914095583787053 - nodes in this community are weakly interconnected._
- **Should `JiraAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.08880666049953746 - nodes in this community are weakly interconnected._