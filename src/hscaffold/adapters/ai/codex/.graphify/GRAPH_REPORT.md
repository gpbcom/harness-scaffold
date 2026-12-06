# Graph Report - codex

## Corpus Check
- 5 files · ~2,373 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 87 nodes · 108 edges · 11 communities (0 shown, 11 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CodexOutputReader
- CodexAdapter

## God Nodes (most connected - your core abstractions)
1. `CodexAdapter` - 17 edges
2. `CodexOutputReader` - 11 edges
3. `The adapter of Codex, which says what to write and where, and writes nothing…` - 1 edges
4. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
5. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
6. `List the files of the adapter, with their template and template file. Returns:…` - 1 edges
7. `List the files of one scope. Args: config (HarnessConfig): The configuration of…` - 1 edges
8. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
9. `Declare the project scope, the only one Codex has here. Returns:…` - 1 edges
10. `List the folders Codex owns entirely. Args: scope (AiToolScope): The scope…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `CodexAdapter` --uses--> `CodexOutputReader`  [INFERRED]
  codex_adapter.py → outputs/output_reader.py

## Import Cycles
- None detected.

## Communities (11 total, 11 thin omitted)

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CodexAdapter` connect `CodexAdapter` to `CodexOutputReader`, `._files`, `codex_adapter.py`, `._headless_command`, `.lacks`, `.read_output`?**
  _High betweenness centrality (0.750) - this node is a cross-community bridge._
- **Should `CodexAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.14166666666666666 - nodes in this community are weakly interconnected._
- **Why does `CodexOutputReader` connect `CodexOutputReader` to `.__init__`, `CodexAdapter`, `output_reader.py`?**
  _High betweenness centrality (0.434) - this node is a cross-community bridge._
- **Should `codex_adapter.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._