# Graph Report - jira

## Corpus Check
- 8 files · ~7,034 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 220 nodes · 401 edges · 20 communities (0 shown, 20 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- IssueFields
- JiraClient
- TransitionWalk
- JiraAdapter

## God Nodes (most connected - your core abstractions)
1. `JiraAdapter` - 45 edges
2. `IssueFields` - 24 edges
3. `JiraClient` - 12 edges
4. `TransitionWalk` - 7 edges
5. `Make the HTTP calls of the Jira adapter with the standard library. Attributes:…` - 1 edges
6. `Create one client. Args: site (str): The address of the Jira site. email (str):…` - 1 edges
7. `Log and build one adapter error. Args: error_type (type): The…` - 1 edges
8. `Read Jira's own reason from an error body. Args: raw (bytes): The body.…` - 1 edges
9. `Say how long to wait before retrying a rate limit. Args: error (HTTPError): The…` - 1 edges
10. `Raise the error of an HTTP status that ends the call. Args: operation (str):…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `JiraAdapter` --uses--> `JiraClient`  [INFERRED]
  jira.py → client/client.py
- `JiraAdapter` --uses--> `IssueFields`  [INFERRED]
  jira.py → issue/fields.py
- `JiraAdapter` --uses--> `TransitionWalk`  [INFERRED]
  jira.py → transition/walk.py

## Import Cycles
- None detected.

## Communities (20 total, 20 thin omitted)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JiraAdapter` connect `JiraAdapter` to `IssueFields`, `jira.py`, `JiraClient`, `._walk_to`, `TransitionWalk`, `._call`, `.__init__`, `.create_item`, `.file_issue`, `._text`, `._reader`, `._list`, `.board_url`, `.ensure_labels`?**
  _High betweenness centrality (0.665) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JiraAdapter` (e.g. with `JiraClient` and `IssueFields`) actually correct?**
  _`JiraAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `IssueFields` be split into smaller, more focused modules?**
  _Cohesion score 0.08668076109936575 - nodes in this community are weakly interconnected._
- **Why does `IssueFields` connect `IssueFields` to `jira.py`, `._reader`, `.__init__`, `JiraAdapter`?**
  _High betweenness centrality (0.358) - this node is a cross-community bridge._
- **Should `jira.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08199643493761141 - nodes in this community are weakly interconnected._
- **Why does `JiraClient` connect `JiraClient` to `jira.py`, `JiraAdapter`?**
  _High betweenness centrality (0.223) - this node is a cross-community bridge._
- **Should `JiraClient` be split into smaller, more focused modules?**
  _Cohesion score 0.13043478260869565 - nodes in this community are weakly interconnected._