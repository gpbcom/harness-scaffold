# Graph Report - trello

## Corpus Check
- 7 files · ~7,146 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 214 nodes · 399 edges · 17 communities (0 shown, 17 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TrelloApi
- TrelloBoard
- CardDescription
- TrelloAdapter

## God Nodes (most connected - your core abstractions)
1. `TrelloAdapter` - 44 edges
2. `TrelloBoard` - 21 edges
3. `TrelloApi` - 20 edges
4. `CardDescription` - 10 edges
5. `Sends one call to Trello's REST API with the credentials of the store.…` - 1 edges
6. `Create the client, with no I/O and no credential read. Args: store…` - 1 edges
7. `Build one failure's error. Args: error_class (Type[SEProjectToolError]): The…` - 1 edges
8. `Read one credential of the store. Args: name (CredentialName): The credential…` - 1 edges
9. `Refuse a secret that cannot travel in a header or an address. Args: name…` - 1 edges
10. `Return the key and the token, read from the store at the first call only. Args:…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `TrelloBoard` --uses--> `TrelloApi`  [INFERRED]
  reader/reader.py → client/client.py
- `TrelloAdapter` --uses--> `TrelloApi`  [INFERRED]
  trello.py → client/client.py
- `TrelloAdapter` --uses--> `CardDescription`  [INFERRED]
  trello.py → reader/description.py
- `TrelloAdapter` --uses--> `TrelloBoard`  [INFERRED]
  trello.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (17 total, 17 thin omitted)

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TrelloAdapter` connect `TrelloAdapter` to `trello.py`, `TrelloApi`, `TrelloBoard`, `CardDescription`, `._text`, `._item`, `.move_item`, `._no_board`, `.create_item`, `.link`, `._card`, `.describe`?**
  _High betweenness centrality (0.638) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `TrelloAdapter` (e.g. with `TrelloApi` and `CardDescription`) actually correct?**
  _`TrelloAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `trello.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0766488413547237 - nodes in this community are weakly interconnected._
- **Why does `TrelloApi` connect `TrelloApi` to `trello.py`, `TrelloBoard`, `.move_item`, `TrelloAdapter`, `.__init__`?**
  _High betweenness centrality (0.366) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `TrelloBoard` (e.g. with `TrelloApi` and `TrelloAdapter`) actually correct?**
  _`TrelloBoard` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `TrelloApi` be split into smaller, more focused modules?**
  _Cohesion score 0.10795454545454546 - nodes in this community are weakly interconnected._
- **Why does `TrelloBoard` connect `TrelloBoard` to `trello.py`, `TrelloApi`, `._text`, `._item`, `.move_item`, `TrelloAdapter`?**
  _High betweenness centrality (0.238) - this node is a cross-community bridge._