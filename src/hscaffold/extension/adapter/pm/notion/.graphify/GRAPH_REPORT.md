# Graph Report - notion

## Corpus Check
- 8 files · ~7,656 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 242 nodes · 450 edges · 16 communities (0 shown, 16 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NotionPage
- NotionDatabase
- NotionClient
- NotionAdapter

## God Nodes (most connected - your core abstractions)
1. `NotionAdapter` - 46 edges
2. `NotionPage` - 26 edges
3. `NotionDatabase` - 20 edges
4. `NotionClient` - 16 edges
5. `Sends calls to the Notion API with the token of the credential store.…` - 1 edges
6. `Create the client. Args: api_url (Optional[str]): The address of the API,…` - 1 edges
7. `Build the error of a missing, unusable or refused token. Args: operation (str):…` - 1 edges
8. `Build the error of an API that cannot be reached. Args: operation (str): The…` - 1 edges
9. `Read the ``message`` of an error body, defensively. Args: raw (bytes): The body…` - 1 edges
10. `Return how long to wait before the next attempt. Args: retry_after…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `NotionAdapter` --uses--> `NotionClient`  [INFERRED]
  notion.py → client/client.py
- `NotionAdapter` --uses--> `NotionDatabase`  [INFERRED]
  notion.py → reader/database/database.py
- `NotionAdapter` --uses--> `NotionPage`  [INFERRED]
  notion.py → reader/reader.py
- `NotionPage` --uses--> `NotionDatabase`  [INFERRED]
  reader/reader.py → reader/database/database.py

## Import Cycles
- None detected.

## Communities (16 total, 16 thin omitted)

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `NotionAdapter` connect `NotionAdapter` to `NotionPage`, `NotionDatabase`, `notion.py`, `NotionClient`, `.file_issue`, `._item`, `Degradation`, `.assign`, `.__init__`, `.link`, `._pages`?**
  _High betweenness centrality (0.610) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `NotionAdapter` (e.g. with `NotionClient` and `NotionDatabase`) actually correct?**
  _`NotionAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `NotionPage` be split into smaller, more focused modules?**
  _Cohesion score 0.08456659619450317 - nodes in this community are weakly interconnected._
- **Why does `NotionPage` connect `NotionPage` to `NotionDatabase`, `notion.py`, `.file_issue`, `._item`, `NotionAdapter`, `._pages`?**
  _High betweenness centrality (0.328) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `NotionPage` (e.g. with `NotionAdapter` and `NotionDatabase`) actually correct?**
  _`NotionPage` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `NotionDatabase` be split into smaller, more focused modules?**
  _Cohesion score 0.08901515151515152 - nodes in this community are weakly interconnected._
- **Why does `NotionClient` connect `NotionClient` to `.__init__`, `notion.py`, `NotionAdapter`?**
  _High betweenness centrality (0.259) - this node is a cross-community bridge._