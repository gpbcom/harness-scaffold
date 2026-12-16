# Graph Report - pm

## Corpus Check
- 23 files · ~15,866 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 530 nodes · 1006 edges · 38 communities (0 shown, 38 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LinearAdapter
- NoToolAdapter
- jira.py
- IssueFields
- LinearIssueReader
- LinearGraphqlClient
- JiraClient
- TransitionWalk
- ProjectToolAdapter
- JiraAdapter
- PmToolLookup

## God Nodes (most connected - your core abstractions)
1. `JiraAdapter` - 45 edges
2. `LinearAdapter` - 44 edges
3. `ProjectToolAdapter` - 32 edges
4. `NoToolAdapter` - 25 edges
5. `IssueFields` - 24 edges
6. `LinearIssueReader` - 13 edges
7. `JiraClient` - 12 edges
8. `LinearGraphqlClient` - 12 edges
9. `TransitionWalk` - 7 edges
10. `PmToolLookup` - 5 edges

## Surprising Connections (you probably didn't know these)
- `JiraAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  jira/jira.py → project_tool.py
- `LinearAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  linear/linear.py → project_tool.py
- `NoToolAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  none/no_tool.py → project_tool.py
- `JiraAdapter` --uses--> `JiraClient`  [INFERRED]
  jira/jira.py → jira/client/client.py
- `JiraAdapter` --uses--> `IssueFields`  [INFERRED]
  jira/jira.py → jira/issue/fields.py

## Import Cycles
- None detected.

## Communities (38 total, 38 thin omitted)

## Knowledge Gaps
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `LinearAdapter`, `NoToolAdapter`, `jira.py`, `Degradation`, `BoardItem`, `JiraAdapter`, `PmToolLookup`, `.__init__`, `.assign`, `.file_issue`, `.link`, `.check_access`, `.ensure_project`?**
  _High betweenness centrality (0.550) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JiraAdapter` (e.g. with `JiraClient` and `IssueFields`) actually correct?**
  _`JiraAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `LinearAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05207835642618251 - nodes in this community are weakly interconnected._
- **Why does `JiraAdapter` connect `JiraAdapter` to `jira.py`, `IssueFields`, `JiraClient`, `._call`, `._walk_to`, `TransitionWalk`, `ProjectToolAdapter`, `._text`, `.create_item`, `._unsupported`, `.file_issue`, `.__init__`?**
  _High betweenness centrality (0.470) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `LinearAdapter` (e.g. with `LinearQuery` and `LinearIssueReader`) actually correct?**
  _`LinearAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `LinearAdapter` connect `LinearAdapter` to `jira.py`, `ProjectToolAdapter`, `LinearIssueReader`, `LinearGraphqlClient`?**
  _High betweenness centrality (0.389) - this node is a cross-community bridge._