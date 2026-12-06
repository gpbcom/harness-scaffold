# Graph Report - claude_code

## Corpus Check
- 3 files · ~1,704 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 68 nodes · 81 edges · 7 communities (0 shown, 7 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ClaudeCodeAdapter

## God Nodes (most connected - your core abstractions)
1. `ClaudeCodeAdapter` - 18 edges
2. `The adapter of Claude Code, which says what to write and where, and writes…` - 1 edges
3. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
4. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
5. `List the files of one scope. Args: config (HarnessConfig): The configuration of…` - 1 edges
6. `Build one file spec. Args: kind (FileKind): The kind of file. path (str): The…` - 1 edges
7. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
8. `Build the error of an unreadable output. Args: cause (str): What is wrong,…` - 1 edges
9. `Read the tokens used per model. Args: data (Dict[str, JsonValue]): The output…` - 1 edges
10. `Read the structured result. Args: data (Dict[str, JsonValue]): The output…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (7 total, 7 thin omitted)

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `claude_code_adapter.py`, `._files`, `.read_output`, `.scope_folder`, `._headless_command`?**
  _High betweenness centrality (0.811) - this node is a cross-community bridge._
- **Should `claude_code_adapter.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._