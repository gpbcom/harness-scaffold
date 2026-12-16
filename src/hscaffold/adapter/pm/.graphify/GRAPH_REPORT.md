# Graph Report - pm

## Corpus Check
- 37 files · ~29,870 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 917 nodes · 1845 edges · 66 communities (0 shown, 66 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LinearAdapter
- jira.py
- NoToolAdapter
- IssueFields
- NotionClient
- NotionAdapter
- LinearGraphqlClient
- LinearIssueReader
- ShortcutStoryReader
- NotionDatabase
- JiraAdapter
- ShortcutRestClient
- JiraClient
- ProjectToolAdapter
- TransitionWalk
- ShortcutAdapter
- PmToolLookup
- NotionPage

## God Nodes (most connected - your core abstractions)
1. `ShortcutAdapter` - 51 edges
2. `JiraAdapter` - 45 edges
3. `NotionAdapter` - 45 edges
4. `LinearAdapter` - 44 edges
5. `ProjectToolAdapter` - 34 edges
6. `NotionPage` - 26 edges
7. `NoToolAdapter` - 25 edges
8. `IssueFields` - 24 edges
9. `NotionDatabase` - 20 edges
10. `NotionClient` - 15 edges

## Surprising Connections (you probably didn't know these)
- `JiraAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  jira/jira.py → project_tool.py
- `LinearAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  linear/linear.py → project_tool.py
- `NoToolAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  none/no_tool.py → project_tool.py
- `NotionAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  notion/notion.py → project_tool.py
- `ShortcutAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  shortcut/shortcut.py → project_tool.py

## Import Cycles
- None detected.

## Communities (66 total, 66 thin omitted)

## Knowledge Gaps
- **66 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `LinearAdapter`, `jira.py`, `NoToolAdapter`, `NotionAdapter`, `.assign`, `.link`, `.check_access`, `JiraAdapter`, `.describe`, `Degradation`, `BoardItem`, `ShortcutAdapter`, `PmToolLookup`, `.__init__`?**
  _High betweenness centrality (0.549) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JiraAdapter` (e.g. with `JiraClient` and `IssueFields`) actually correct?**
  _`JiraAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `LinearAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05299145299145299 - nodes in this community are weakly interconnected._
- **Why does `JiraAdapter` connect `JiraAdapter` to `jira.py`, `IssueFields`, `._unsupported`, `JiraClient`, `._walk_to`, `.file_issue`, `ProjectToolAdapter`, `TransitionWalk`, `._reader`, `.__init__`, `.create_item`?**
  _High betweenness centrality (0.288) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `NotionAdapter` (e.g. with `NotionDatabase` and `NotionPage`) actually correct?**
  _`NotionAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `jira.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10496671786994367 - nodes in this community are weakly interconnected._
- **Why does `NotionAdapter` connect `NotionAdapter` to `.check_access`, `jira.py`, `.__init__`, `NotionPage`, `._schema`, `.link`, `.ensure_labels`, `.ensure_project`, `NotionDatabase`, `.ensure_milestone`, `ProjectToolAdapter`?**
  _High betweenness centrality (0.287) - this node is a cross-community bridge._