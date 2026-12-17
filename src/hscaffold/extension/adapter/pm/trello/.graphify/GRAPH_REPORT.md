# Graph Report - trello

## Corpus Check
- 6 files · ~6,258 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 186 nodes · 343 edges · 10 communities (0 shown, 10 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TrelloAdapter
- TrelloReader
- TrelloApi

## God Nodes (most connected - your core abstractions)
1. `TrelloAdapter` - 43 edges
2. `TrelloReader` - 21 edges
3. `TrelloApi` - 14 edges
4. `Sends one call to Trello's REST API with the credentials of the store.…` - 1 edges
5. `Create the client, with no I/O and no credential read. Args: store…` - 1 edges
6. `Read one secret from the store, and refuse one that cannot travel in a header…` - 1 edges
7. `Return the wait after a rate limit, longer at each retry when Trello names…` - 1 edges
8. `Return the key and the token, read from the store at the first call only. Args:…` - 1 edges
9. `Return the start of Trello's answer, without any secret. Args: raw (bytes): The…` - 1 edges
10. `Send one authenticated call and return its parsed JSON answer. Args: method…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `TrelloReader` --uses--> `TrelloApi`  [INFERRED]
  reader/reader.py → client/client.py
- `TrelloAdapter` --uses--> `TrelloApi`  [INFERRED]
  trello.py → client/client.py
- `TrelloAdapter` --uses--> `TrelloReader`  [INFERRED]
  trello.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (10 total, 10 thin omitted)

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TrelloAdapter` connect `TrelloAdapter` to `TrelloReader`, `._item`, `trello.py`, `TrelloApi`, `.file_issue`, `.describe`?**
  _High betweenness centrality (0.675) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `TrelloAdapter` (e.g. with `TrelloApi` and `TrelloReader`) actually correct?**
  _`TrelloAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `TrelloAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.08115942028985507 - nodes in this community are weakly interconnected._
- **Why does `TrelloReader` connect `TrelloReader` to `TrelloAdapter`, `trello.py`, `TrelloApi`?**
  _High betweenness centrality (0.351) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `TrelloReader` (e.g. with `TrelloApi` and `TrelloAdapter`) actually correct?**
  _`TrelloReader` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `TrelloReader` be split into smaller, more focused modules?**
  _Cohesion score 0.09759759759759759 - nodes in this community are weakly interconnected._
- **Why does `TrelloApi` connect `TrelloApi` to `TrelloAdapter`, `TrelloReader`, `trello.py`, `.file_issue`?**
  _High betweenness centrality (0.263) - this node is a cross-community bridge._