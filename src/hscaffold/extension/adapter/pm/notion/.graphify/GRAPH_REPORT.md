# Graph Report - notion

## Corpus Check
- 6 files · ~7,017 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 216 nodes · 403 edges · 20 communities (0 shown, 20 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NotionClient
- NotionReader
- NotionAdapter

## God Nodes (most connected - your core abstractions)
1. `NotionAdapter` - 44 edges
2. `NotionReader` - 37 edges
3. `NotionClient` - 13 edges
4. `Sends calls to the Notion API with the token of the credential store.…` - 1 edges
5. `Create the client. Args: api_url (Optional[str]): The address of the API,…` - 1 edges
6. `Return the token, read from the store at each call so that no field holds it.…` - 1 edges
7. `Return the wait after a rate limit or a failure of Notion itself. Args: status…` - 1 edges
8. `Say which error ends a call that every retry left without an answer. Args:…` - 1 edges
9. `Send one call to Notion, waiting and retrying after a 429 or a 5xx answer.…` - 1 edges
10. `Send a GET call. Args: operation (str): The operation, named by every error.…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `NotionAdapter` --uses--> `NotionClient`  [INFERRED]
  notion.py → client/client.py
- `NotionAdapter` --uses--> `NotionReader`  [INFERRED]
  notion.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (20 total, 20 thin omitted)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `NotionAdapter` connect `NotionAdapter` to `JsonValue`, `notion.py`, `NotionClient`, `NotionReader`, `._item`, `Degradation`, `._reader`, `.assign`, `.__init__`, `.link`, `._read_page`?**
  _High betweenness centrality (0.586) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `NotionAdapter` (e.g. with `NotionClient` and `NotionReader`) actually correct?**
  _`NotionAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `JsonValue` be split into smaller, more focused modules?**
  _Cohesion score 0.10541310541310542 - nodes in this community are weakly interconnected._
- **Why does `NotionReader` connect `NotionReader` to `JsonValue`, `notion.py`, `JsonValue`, `.item`, `._reader`, `._kind_of`, `NotionAdapter`, `.related_ids`, `._column_of`?**
  _High betweenness centrality (0.489) - this node is a cross-community bridge._
- **Should `notion.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1076923076923077 - nodes in this community are weakly interconnected._
- **Why does `NotionClient` connect `NotionClient` to `notion.py`, `.__init__`, `NotionAdapter`?**
  _High betweenness centrality (0.214) - this node is a cross-community bridge._
- **Should `NotionClient` be split into smaller, more focused modules?**
  _Cohesion score 0.11462450592885376 - nodes in this community are weakly interconnected._