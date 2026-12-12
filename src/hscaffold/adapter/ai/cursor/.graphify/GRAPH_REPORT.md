# Graph Report - cursor

## Corpus Check
- 8 files · ~1,492 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 51 nodes · 48 edges · 10 communities (1 shown, 9 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95529a80`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- CursorOutputReader
- templates
- CursorAdapter

## God Nodes (most connected - your core abstractions)
1. `CursorAdapter` - 8 edges
2. `templates` - 8 edges
3. `CursorOutputReader` - 7 edges
4. `The adapter of Cursor, which says what to write and where, and writes nothing…` - 1 edges
5. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
6. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
7. `Build the command of one headless run, ``grok -p`` with the prompt on stdin.…` - 1 edges
8. `Give no version, as no argument of the command line is written while Q9 is…` - 1 edges
9. `Read what Cursor's command-line agent printed into an agent output. Attributes:…` - 1 edges
10. `Create the reader. Args: logger (Optional[Logger]): The logger to use, or None…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `CursorAdapter` --uses--> `CursorOutputReader`  [INFERRED]
  cursor.py → output/output.py

## Import Cycles
- None detected.

## Communities (10 total, 9 thin omitted)

### Community 2 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CursorAdapter` connect `CursorAdapter` to `CursorOutputReader`, `cursor.py`, `._headless_command`, `._target_path`?**
  _High betweenness centrality (0.428) - this node is a cross-community bridge._
- **Why does `CursorOutputReader` connect `CursorOutputReader` to `CursorAdapter`, `output.py`?**
  _High betweenness centrality (0.264) - this node is a cross-community bridge._