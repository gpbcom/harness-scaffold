# Graph Report - linear

## Corpus Check
- 6 files · ~5,472 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 168 nodes · 329 edges · 18 communities (0 shown, 18 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LinearIssueReader
- LinearGraphqlClient
- LinearAdapter

## God Nodes (most connected - your core abstractions)
1. `LinearAdapter` - 44 edges
2. `LinearIssueReader` - 13 edges
3. `LinearGraphqlClient` - 9 edges
4. `Send GraphQL documents to Linear with the standard library, using the token of…` - 1 edges
5. `Create one client, without any call and without reading a credential. Args:…` - 1 edges
6. `Read the message and the code of the first GraphQL error. Args: body (Dict[str,…` - 1 edges
7. `Return the same wait before each retry of a call Linear rate-limits, by its…` - 1 edges
8. `Send one GraphQL document, retrying after a rate limit at most ``RETRIES_MAX``…` - 1 edges
9. `The project-management interface of I-T04-01 on Linear (REQ-T04-08).…` - 1 edges
10. `Create the adapter, with no call and no credential read. Args: project…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `LinearAdapter` --uses--> `LinearGraphqlClient`  [INFERRED]
  linear.py → client/client.py
- `LinearAdapter` --uses--> `LinearIssueReader`  [INFERRED]
  linear.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (18 total, 18 thin omitted)

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LinearAdapter` connect `LinearAdapter` to `._object`, `linear.py`, `LinearIssueReader`, `LinearGraphqlClient`, `.ensure_milestone`, `._unsupported`, `.check_columns`, `.create_item`, `.ensure_project`, `.move_item`, `.link`, `._label_ids`, `._update`?**
  _High betweenness centrality (0.720) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `LinearAdapter` (e.g. with `LinearGraphqlClient` and `LinearIssueReader`) actually correct?**
  _`LinearAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `._object` be split into smaller, more focused modules?**
  _Cohesion score 0.1476923076923077 - nodes in this community are weakly interconnected._
- **Why does `LinearIssueReader` connect `LinearIssueReader` to `linear.py`, `LinearAdapter`, `.__init__`?**
  _High betweenness centrality (0.301) - this node is a cross-community bridge._
- **Should `linear.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11 - nodes in this community are weakly interconnected._
- **Why does `LinearGraphqlClient` connect `LinearGraphqlClient` to `linear.py`, `LinearAdapter`, `.check_columns`?**
  _High betweenness centrality (0.184) - this node is a cross-community bridge._