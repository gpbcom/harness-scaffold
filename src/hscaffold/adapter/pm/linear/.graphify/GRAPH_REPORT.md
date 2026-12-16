# Graph Report - linear

## Corpus Check
- 7 files · ~5,999 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 186 nodes · 359 edges · 17 communities (0 shown, 17 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- linear.py
- LinearIssueReader
- LinearGraphqlClient
- LinearAdapter

## God Nodes (most connected - your core abstractions)
1. `LinearAdapter` - 45 edges
2. `LinearGraphqlClient` - 13 edges
3. `LinearIssueReader` - 13 edges
4. `LinearQuery` - 3 edges
5. `Send GraphQL documents to Linear with the standard library, using the token of…` - 1 edges
6. `Create one client, without any call and without reading a credential. Args:…` - 1 edges
7. `Log and build one project tool error. Args: error_type…` - 1 edges
8. `Read the token from the store, once. Args: operation (str): The operation that…` - 1 edges
9. `Build the headers of a request. Args: token (str): The token. Returns:…` - 1 edges
10. `Decode a body as a JSON object. Args: raw (bytes): The body. Returns: Dict[str,…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `LinearAdapter` --uses--> `LinearGraphqlClient`  [INFERRED]
  linear.py → graphql/client.py
- `LinearAdapter` --uses--> `LinearQuery`  [INFERRED]
  linear.py → graphql/query.py
- `LinearAdapter` --uses--> `LinearIssueReader`  [INFERRED]
  linear.py → issue/reader.py

## Import Cycles
- None detected.

## Communities (17 total, 17 thin omitted)

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LinearAdapter` connect `LinearAdapter` to `linear.py`, `LinearIssueReader`, `._update`, `LinearGraphqlClient`, `._object`, `._text`, `.check_columns`, `.ensure_project`, `._label_ids`, `._projects`, `._team`, `.link`, `.find_account`?**
  _High betweenness centrality (0.725) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `LinearAdapter` (e.g. with `LinearGraphqlClient` and `LinearQuery`) actually correct?**
  _`LinearAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `linear.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07765151515151515 - nodes in this community are weakly interconnected._
- **Why does `LinearGraphqlClient` connect `LinearGraphqlClient` to `linear.py`, `.check_columns`, `LinearAdapter`?**
  _High betweenness centrality (0.279) - this node is a cross-community bridge._
- **Should `LinearIssueReader` be split into smaller, more focused modules?**
  _Cohesion score 0.12315270935960591 - nodes in this community are weakly interconnected._
- **Why does `LinearIssueReader` connect `LinearIssueReader` to `linear.py`, `LinearAdapter`?**
  _High betweenness centrality (0.275) - this node is a cross-community bridge._
- **Should `._update` be split into smaller, more focused modules?**
  _Cohesion score 0.12333333333333334 - nodes in this community are weakly interconnected._