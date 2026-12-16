# Graph Report - pm

## Corpus Check
- 16 files · ~9,867 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 369 nodes · 648 edges · 32 communities (0 shown, 32 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NoToolAdapter
- IssueFields
- JiraClient
- TransitionWalk
- ProjectToolAdapter
- JiraAdapter
- PmToolLookup

## God Nodes (most connected - your core abstractions)
1. `JiraAdapter` - 45 edges
2. `ProjectToolAdapter` - 31 edges
3. `NoToolAdapter` - 25 edges
4. `IssueFields` - 24 edges
5. `JiraClient` - 12 edges
6. `TransitionWalk` - 7 edges
7. `PmToolLookup` - 5 edges
8. `Make the HTTP calls of the Jira adapter with the standard library. Attributes:…` - 1 edges
9. `Create one client. Args: site (str): The address of the Jira site. email (str):…` - 1 edges
10. `Log and build one adapter error. Args: error_type (type): The…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `JiraAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  jira/jira.py → project_tool.py
- `NoToolAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  none/no_tool.py → project_tool.py
- `JiraAdapter` --uses--> `JiraClient`  [INFERRED]
  jira/jira.py → jira/client/client.py
- `JiraAdapter` --uses--> `IssueFields`  [INFERRED]
  jira/jira.py → jira/issue/fields.py
- `JiraAdapter` --uses--> `TransitionWalk`  [INFERRED]
  jira/jira.py → jira/transition/walk.py

## Import Cycles
- None detected.

## Communities (32 total, 32 thin omitted)

## Knowledge Gaps
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JiraAdapter` connect `JiraAdapter` to `IssueFields`, `jira.py`, `JiraClient`, `._call`, `._walk_to`, `TransitionWalk`, `ProjectToolAdapter`, `._text`, `.create_item`, `._unsupported`, `.file_issue`, `.__init__`?**
  _High betweenness centrality (0.622) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JiraAdapter` (e.g. with `JiraClient` and `IssueFields`) actually correct?**
  _`JiraAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `NoToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05875706214689266 - nodes in this community are weakly interconnected._
- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `NoToolAdapter`, `jira.py`, `Degradation`, `BoardItem`, `JiraAdapter`, `PmToolLookup`, `.__init__`, `.assign`, `.file_issue`, `.link`, `.check_access`, `.ensure_project`?**
  _High betweenness centrality (0.521) - this node is a cross-community bridge._
- **Should `IssueFields` be split into smaller, more focused modules?**
  _Cohesion score 0.0786308973172988 - nodes in this community are weakly interconnected._
- **Why does `NoToolAdapter` connect `NoToolAdapter` to `jira.py`, `ProjectToolAdapter`?**
  _High betweenness centrality (0.274) - this node is a cross-community bridge._
- **Should `jira.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._