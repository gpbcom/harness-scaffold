# Graph Report - gemini

## Corpus Check
- 6 files · ~1,038 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 41 nodes · 38 edges · 8 communities (1 shown, 7 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- templates
- GeminiAdapter
- GeminiOutputReader

## God Nodes (most connected - your core abstractions)
1. `templates` - 8 edges
2. `GeminiAdapter` - 7 edges
3. `GeminiOutputReader` - 4 edges
4. `The adapter of Gemini CLI, which says what to write and where, and writes…` - 1 edges
5. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
6. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
7. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
8. `Read the JSON envelope that ``gemini -p --output-format json`` prints into an…` - 1 edges
9. `id` - 1 edges
10. `version` - 1 edges

## Surprising Connections (you probably didn't know these)
- `GeminiAdapter` --uses--> `GeminiOutputReader`  [INFERRED]
  gemini.py → outputs/output.py

## Import Cycles
- None detected.

## Communities (8 total, 7 thin omitted)

### Community 1 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GeminiAdapter` connect `GeminiAdapter` to `gemini.py`, `GeminiOutputReader`, `._headless_command`, `._target_path`?**
  _High betweenness centrality (0.386) - this node is a cross-community bridge._
- **Why does `GeminiOutputReader` connect `GeminiOutputReader` to `GeminiAdapter`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._