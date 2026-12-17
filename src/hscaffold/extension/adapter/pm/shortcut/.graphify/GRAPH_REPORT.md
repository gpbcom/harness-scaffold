# Graph Report - shortcut

## Corpus Check
- 6 files · ~6,340 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 195 nodes · 392 edges · 12 communities (0 shown, 12 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ShortcutAdapter
- ShortcutStoryReader
- ShortcutRestClient

## God Nodes (most connected - your core abstractions)
1. `ShortcutAdapter` - 53 edges
2. `ShortcutStoryReader` - 13 edges
3. `ShortcutRestClient` - 11 edges
4. `Talk HTTP to the REST API v3 of Shortcut, with retries and the token from the…` - 1 edges
5. `Create the client, which makes no call and reads no credential. Args: endpoint…` - 1 edges
6. `Build an error that names the adapter and the operation, for ``raise…` - 1 edges
7. `Return the token, reading it from the store the first time. Args: operation…` - 1 edges
8. `Return the message of an error answer, or its HTTP status. Args: text (str):…` - 1 edges
9. `Send one request. Args: operation (str): The operation the errors name. method…` - 1 edges
10. `Parse the body of a successful answer. Args: operation (str): The operation the…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `ShortcutAdapter` --uses--> `ShortcutRestClient`  [INFERRED]
  shortcut.py → client/client.py
- `ShortcutAdapter` --uses--> `ShortcutStoryReader`  [INFERRED]
  shortcut.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (12 total, 12 thin omitted)

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ShortcutAdapter` connect `ShortcutAdapter` to `JsonValue`, `shortcut.py`, `ShortcutStoryReader`, `ShortcutRestClient`, `._text`, `.create_item`, `.check_columns`, `.ensure_project`?**
  _High betweenness centrality (0.733) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ShortcutAdapter` (e.g. with `ShortcutRestClient` and `ShortcutStoryReader`) actually correct?**
  _`ShortcutAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `ShortcutAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.10796221322537113 - nodes in this community are weakly interconnected._
- **Why does `ShortcutStoryReader` connect `ShortcutStoryReader` to `ShortcutAdapter`, `shortcut.py`?**
  _High betweenness centrality (0.258) - this node is a cross-community bridge._
- **Should `JsonValue` be split into smaller, more focused modules?**
  _Cohesion score 0.09747899159663866 - nodes in this community are weakly interconnected._
- **Why does `ShortcutRestClient` connect `ShortcutRestClient` to `ShortcutAdapter`, `shortcut.py`, `.check_columns`?**
  _High betweenness centrality (0.232) - this node is a cross-community bridge._
- **Should `shortcut.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._