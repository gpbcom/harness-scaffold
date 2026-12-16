# Graph Report - cursor

## Corpus Check
- 10 files · ~1,728 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 62 nodes · 60 edges · 11 communities (1 shown, 10 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CursorAdapter
- CursorOutputReader
- templates
- CursorRuleLayout

## God Nodes (most connected - your core abstractions)
1. `CursorAdapter` - 10 edges
2. `templates` - 8 edges
3. `CursorOutputReader` - 7 edges
4. `CursorRuleLayout` - 5 edges
5. `The adapter of Cursor, which says what to write and where, and writes nothing…` - 1 edges
6. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
7. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
8. `Build the command of one headless run, ``grok -p`` with the prompt on stdin.…` - 1 edges
9. `Give no version, as no argument of the command line is written while Q9 is…` - 1 edges
10. `Give the layout of the rules of the tool. Returns: Optional[RuleLayout]: A new…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `CursorAdapter` --uses--> `CursorOutputReader`  [INFERRED]
  cursor.py → output/output.py
- `CursorAdapter` --uses--> `CursorRuleLayout`  [INFERRED]
  cursor.py → rule/layout.py

## Import Cycles
- None detected.

## Communities (11 total, 10 thin omitted)

### Community 3 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CursorAdapter` connect `CursorAdapter` to `cursor.py`, `CursorOutputReader`, `CursorRuleLayout`, `._target_path`, `.__init__`?**
  _High betweenness centrality (0.483) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `CursorAdapter` (e.g. with `CursorOutputReader` and `CursorRuleLayout`) actually correct?**
  _`CursorAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Why does `CursorOutputReader` connect `CursorOutputReader` to `cursor.py`, `CursorAdapter`?**
  _High betweenness centrality (0.232) - this node is a cross-community bridge._
- **Why does `CursorRuleLayout` connect `CursorRuleLayout` to `cursor.py`, `CursorAdapter`?**
  _High betweenness centrality (0.112) - this node is a cross-community bridge._