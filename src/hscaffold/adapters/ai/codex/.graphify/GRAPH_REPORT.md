# Graph Report - codex

## Corpus Check
- 5 files · ~1,685 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 53 nodes · 60 edges · 11 communities (0 shown, 11 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CodexOutputReader
- CodexAdapter

## God Nodes (most connected - your core abstractions)
1. `CodexAdapter` - 10 edges
2. `CodexOutputReader` - 9 edges
3. `The adapter of Codex, which says what to write and where, and writes nothing…` - 1 edges
4. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
5. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
6. `List the files of the adapter, with their template and template file. Returns:…` - 1 edges
7. `List the kind, name, template id and repository-only flag of each file, from…` - 1 edges
8. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
9. `List the templates of the adapter, in the order of its files. Returns:…` - 1 edges
10. `Read the JSON Lines that ``codex exec --json`` writes into an agent output.…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `CodexAdapter` --uses--> `CodexOutputReader`  [INFERRED]
  codex.py → outputs/output.py

## Import Cycles
- None detected.

## Communities (11 total, 11 thin omitted)

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CodexAdapter` connect `CodexAdapter` to `CodexOutputReader`, `codex.py`, `._headless_command`, `._entries`, `.templates`, `._target_path`?**
  _High betweenness centrality (0.675) - this node is a cross-community bridge._
- **Why does `CodexOutputReader` connect `CodexOutputReader` to `.__init__`, `output.py`, `CodexAdapter`?**
  _High betweenness centrality (0.474) - this node is a cross-community bridge._