# Graph Report - jira

## Corpus Check
- 6 files · ~6,483 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 194 nodes · 366 edges · 16 communities (0 shown, 16 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- JiraAdapter
- JiraClient
- JiraReader

## God Nodes (most connected - your core abstractions)
1. `JiraAdapter` - 44 edges
2. `JiraReader` - 27 edges
3. `JiraClient` - 8 edges
4. `Make the HTTP calls of the Jira adapter with the standard library. Attributes:…` - 1 edges
5. `Create one client. Args: site (str): The address of the Jira site. email (str):…` - 1 edges
6. `Join the messages of an error answer. Args: body (JsonValue): The parsed body,…` - 1 edges
7. `Make one REST call, retrying a rate limit a bounded number of times. Args:…` - 1 edges
8. `The Jira Cloud project-management adapter, on the REST API v3 (REQ-T04-03).…` - 1 edges
9. `Create the adapter, reading no credential and making no call. Args: project…` - 1 edges
10. `Read the site and the project key of the configuration. Args: operation (str):…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `JiraAdapter` --uses--> `JiraClient`  [INFERRED]
  jira.py → client/client.py
- `JiraAdapter` --uses--> `JiraReader`  [INFERRED]
  jira.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (16 total, 16 thin omitted)

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JiraAdapter` connect `JiraAdapter` to `._call`, `jira.py`, `JiraClient`, `JiraReader`, `.__init__`, `.link`?**
  _High betweenness centrality (0.630) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `JiraAdapter` (e.g. with `JiraClient` and `JiraReader`) actually correct?**
  _`JiraAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `._call` be split into smaller, more focused modules?**
  _Cohesion score 0.09358974358974359 - nodes in this community are weakly interconnected._
- **Why does `JiraReader` connect `JiraReader` to `JiraAdapter`, `jira.py`, `JiraClient`, `.to_item`, `JsonValue`, `._text`, `.state_of`, `.account`, `._kind_of`?**
  _High betweenness centrality (0.442) - this node is a cross-community bridge._
- **Should `JiraAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.0858974358974359 - nodes in this community are weakly interconnected._
- **Why does `JiraClient` connect `JiraClient` to `JiraAdapter`, `jira.py`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Should `jira.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09359605911330049 - nodes in this community are weakly interconnected._