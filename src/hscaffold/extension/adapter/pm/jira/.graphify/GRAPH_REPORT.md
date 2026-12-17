# Graph Report - jira

## Corpus Check
- 7 files · ~7,036 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 219 nodes · 401 edges · 19 communities (0 shown, 19 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- IssueFields
- JiraClient
- JiraAdapter
- TransitionWalk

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
  jira.py → reader/reader.py
- `JiraAdapter` --uses--> `TransitionWalk`  [INFERRED]
  jira.py → reader/walk.py

## Import Cycles
- None detected.

## Communities (19 total, 19 thin omitted)

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JiraAdapter` connect `JiraAdapter` to `IssueFields`, `jira.py`, `JiraClient`, `._walk_to`, `TransitionWalk`, `._text`, `.__init__`, `._unsupported`, `.create_item`, `.file_issue`, `.link`, `._key`, `.ensure_project`, `.ensure_labels`?**
  _High betweenness centrality (0.671) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JiraAdapter` (e.g. with `JiraClient` and `IssueFields`) actually correct?**
  _`JiraAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `IssueFields` be split into smaller, more focused modules?**
  _Cohesion score 0.08668076109936575 - nodes in this community are weakly interconnected._
- **Why does `IssueFields` connect `IssueFields` to `jira.py`, `JiraAdapter`, `._unsupported`, `.create_item`, `.__init__`?**
  _High betweenness centrality (0.361) - this node is a cross-community bridge._
- **Should `jira.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08199643493761141 - nodes in this community are weakly interconnected._
- **Why does `JiraClient` connect `JiraClient` to `._unsupported`, `jira.py`, `JiraAdapter`?**
  _High betweenness centrality (0.225) - this node is a cross-community bridge._
- **Should `JiraClient` be split into smaller, more focused modules?**
  _Cohesion score 0.13043478260869565 - nodes in this community are weakly interconnected._