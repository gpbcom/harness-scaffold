# Graph Report - gemini

## Corpus Check
- 6 files · ~1,951 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 79 nodes · 89 edges · 9 communities (1 shown, 8 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GeminiOutputReader
- GeminiAdapter
- templates

## God Nodes (most connected - your core abstractions)
1. `GeminiAdapter` - 12 edges
2. `GeminiOutputReader` - 9 edges
3. `templates` - 8 edges
4. `The adapter of Gemini CLI, which says what to write and where, and writes…` - 1 edges
5. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
6. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
7. `List the files of one scope, in the order of ``TEMPLATES``. Args: config…` - 1 edges
8. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
9. `Declare the project and the global scopes. Returns: List[ScopeSpec]: The…` - 1 edges
10. `List the instruction files already present, read-only. Args: root (Path): The…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `GeminiAdapter` --uses--> `GeminiOutputReader`  [INFERRED]
  gemini_adapter.py → outputs/output_reader.py

## Import Cycles
- None detected.

## Communities (9 total, 8 thin omitted)

### Community 4 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GeminiAdapter` connect `GeminiAdapter` to `GeminiOutputReader`, `gemini_adapter.py`, `._files`, `.__init__`?**
  _High betweenness centrality (0.549) - this node is a cross-community bridge._
- **Should `GeminiAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `GeminiOutputReader` connect `GeminiOutputReader` to `GeminiAdapter`, `output_reader.py`?**
  _High betweenness centrality (0.343) - this node is a cross-community bridge._