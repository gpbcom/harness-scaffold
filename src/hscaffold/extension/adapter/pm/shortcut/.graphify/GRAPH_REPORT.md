# Graph Report - shortcut

## Corpus Check
- 6 files · ~5,917 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 184 nodes · 371 edges · 11 communities (0 shown, 11 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ShortcutAdapter
- ShortcutStoryReader
- ShortcutRestClient

## God Nodes (most connected - your core abstractions)
1. `ShortcutAdapter` - 53 edges
2. `ShortcutStoryReader` - 13 edges
3. `ShortcutRestClient` - 8 edges
4. `Talk HTTP to the REST API v3 of Shortcut, with retries and the token from the…` - 1 edges
5. `Create the client, which makes no call and reads no credential. Args: endpoint…` - 1 edges
6. `Return the same wait before each retry, as Shortcut names none. Args: status…` - 1 edges
7. `Send one request to Shortcut, sending it again when it is rate-limited. Args:…` - 1 edges
8. `Read a Shortcut story as a ``BoardItem``. Attributes: ROADMAP_ID_PATTERN…` - 1 edges
9. `Create the reader. Args: mapping (Optional[ColumnMapping]): The columns of the…` - 1 edges
10. `Return a value as a list, empty when it is not one. Args: value (JsonValue):…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `ShortcutAdapter` --uses--> `ShortcutRestClient`  [INFERRED]
  shortcut.py → client/client.py
- `ShortcutAdapter` --uses--> `ShortcutStoryReader`  [INFERRED]
  shortcut.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (11 total, 11 thin omitted)

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ShortcutAdapter` connect `ShortcutAdapter` to `Degradation`, `ShortcutStoryReader`, `shortcut.py`, `JsonValue`, `ShortcutRestClient`, `._link_parent`, `._array`?**
  _High betweenness centrality (0.730) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ShortcutAdapter` (e.g. with `ShortcutRestClient` and `ShortcutStoryReader`) actually correct?**
  _`ShortcutAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `ShortcutAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.08478513356562137 - nodes in this community are weakly interconnected._
- **Why does `ShortcutStoryReader` connect `ShortcutStoryReader` to `ShortcutAdapter`, `shortcut.py`?**
  _High betweenness centrality (0.272) - this node is a cross-community bridge._
- **Should `Degradation` be split into smaller, more focused modules?**
  _Cohesion score 0.11363636363636363 - nodes in this community are weakly interconnected._
- **Why does `ShortcutRestClient` connect `ShortcutRestClient` to `ShortcutAdapter`, `shortcut.py`?**
  _High betweenness centrality (0.152) - this node is a cross-community bridge._
- **Should `ShortcutStoryReader` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._