# Graph Report - pm

## Corpus Check
- 29 files · ~22,216 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 701 nodes · 1396 edges · 49 communities (0 shown, 49 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LinearAdapter
- NoToolAdapter
- jira.py
- IssueFields
- LinearIssueReader
- LinearGraphqlClient
- ShortcutStoryReader
- JiraAdapter
- ShortcutRestClient
- JiraClient
- ProjectToolAdapter
- TransitionWalk
- ShortcutAdapter
- PmToolLookup

## God Nodes (most connected - your core abstractions)
1. `ShortcutAdapter` - 51 edges
2. `JiraAdapter` - 45 edges
3. `LinearAdapter` - 44 edges
4. `ProjectToolAdapter` - 33 edges
5. `NoToolAdapter` - 25 edges
6. `IssueFields` - 24 edges
7. `LinearIssueReader` - 13 edges
8. `JiraClient` - 12 edges
9. `LinearGraphqlClient` - 12 edges
10. `ShortcutStoryReader` - 12 edges

## Surprising Connections (you probably didn't know these)
- `JiraAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  jira/jira.py → project_tool.py
- `LinearAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  linear/linear.py → project_tool.py
- `NoToolAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  none/no_tool.py → project_tool.py
- `ShortcutAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  shortcut/shortcut.py → project_tool.py
- `JiraAdapter` --uses--> `JiraClient`  [INFERRED]
  jira/jira.py → jira/client/client.py

## Import Cycles
- None detected.

## Communities (49 total, 49 thin omitted)

## Knowledge Gaps
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `LinearAdapter`, `NoToolAdapter`, `jira.py`, `.check_access`, `.describe`, `JiraAdapter`, `Degradation`, `BoardItem`, `ShortcutAdapter`, `PmToolLookup`, `.__init__`, `.assign`, `.link`?**
  _High betweenness centrality (0.547) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JiraAdapter` (e.g. with `JiraClient` and `IssueFields`) actually correct?**
  _`JiraAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `LinearAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05207835642618251 - nodes in this community are weakly interconnected._
- **Why does `JiraAdapter` connect `JiraAdapter` to `jira.py`, `IssueFields`, `JiraClient`, `._walk_to`, `.file_issue`, `ProjectToolAdapter`, `TransitionWalk`, `._reader`, `.__init__`, `.create_item`, `._unsupported`?**
  _High betweenness centrality (0.373) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `LinearAdapter` (e.g. with `LinearQuery` and `LinearIssueReader`) actually correct?**
  _`LinearAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `LinearAdapter` connect `LinearAdapter` to `ProjectToolAdapter`, `jira.py`, `LinearIssueReader`, `LinearGraphqlClient`?**
  _High betweenness centrality (0.303) - this node is a cross-community bridge._