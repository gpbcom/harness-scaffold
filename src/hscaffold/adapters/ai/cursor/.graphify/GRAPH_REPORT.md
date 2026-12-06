# Graph Report - cursor

## Corpus Check
- 8 files · ~1,974 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 85 nodes · 90 edges · 10 communities (1 shown, 9 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CursorAdapter
- CursorOutputReader
- templates

## God Nodes (most connected - your core abstractions)
1. `CursorAdapter` - 16 edges
2. `templates` - 8 edges
3. `CursorOutputReader` - 7 edges
4. `The adapter of Cursor, which says what to write and where, and writes nothing…` - 1 edges
5. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
6. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
7. `List the files of one scope. Args: config (HarnessConfig): The configuration of…` - 1 edges
8. `Give no version, as no argument of the command line is written while Q9 is…` - 1 edges
9. `Build the command of one headless run, the executable alone. Args: executable…` - 1 edges
10. `Declare the project scope, the only one Cursor has here. Returns:…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `CursorAdapter` --uses--> `CursorOutputReader`  [INFERRED]
  cursor_adapter.py → outputs/output_reader.py

## Import Cycles
- None detected.

## Communities (10 total, 9 thin omitted)

### Community 4 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CursorAdapter` connect `CursorAdapter` to `cursor_adapter.py`, `CursorOutputReader`, `._files`, `AiToolScope`, `._headless_command`?**
  _High betweenness centrality (0.596) - this node is a cross-community bridge._
- **Should `cursor_adapter.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._
- **Why does `CursorOutputReader` connect `CursorOutputReader` to `cursor_adapter.py`, `CursorAdapter`?**
  _High betweenness centrality (0.276) - this node is a cross-community bridge._
- **Should `CursorAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._