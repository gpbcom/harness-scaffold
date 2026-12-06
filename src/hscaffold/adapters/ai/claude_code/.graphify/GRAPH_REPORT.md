# Graph Report - claude_code

## Corpus Check
- 7 files · ~2,323 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 66 nodes · 74 edges · 10 communities (0 shown, 10 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ClaudeCodeOutputReader
- ClaudeCodeAdapter

## God Nodes (most connected - your core abstractions)
1. `ClaudeCodeAdapter` - 13 edges
2. `ClaudeCodeOutputReader` - 10 edges
3. `The adapter of Claude Code, which says what to write and where, and writes…` - 1 edges
4. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
5. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
6. `List the kind, name, template id and repository-only flag of each file.…` - 1 edges
7. `List every hook command of a settings object. Args: settings (Dict[str,…` - 1 edges
8. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
9. `List the templates of the adapter, sorted by id. Returns: List[Template]: One…` - 1 edges
10. `Check a settings object, without opening any file. Args: settings (Dict[str,…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `ClaudeCodeAdapter` --uses--> `ClaudeCodeOutputReader`  [INFERRED]
  claude_code.py → outputs/output.py

## Import Cycles
- None detected.

## Communities (10 total, 10 thin omitted)

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `claude_code.py`, `ClaudeCodeOutputReader`, `.templates`, `._hook_commands`, `._headless_command`?**
  _High betweenness centrality (0.717) - this node is a cross-community bridge._
- **Should `claude_code.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14166666666666666 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeOutputReader` connect `ClaudeCodeOutputReader` to `claude_code.py`, `ClaudeCodeAdapter`, `.__init__`?**
  _High betweenness centrality (0.427) - this node is a cross-community bridge._