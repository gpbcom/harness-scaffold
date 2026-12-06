# Graph Report - claude_code

## Corpus Check
- 3 files · ~1,827 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 76 nodes · 89 edges · 9 communities (0 shown, 9 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ClaudeCodeAdapter

## God Nodes (most connected - your core abstractions)
1. `ClaudeCodeAdapter` - 21 edges
2. `The adapter of Claude Code, which says what to write and where, and writes…` - 1 edges
3. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
4. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
5. `List the files of one scope. Args: config (HarnessConfig): The configuration of…` - 1 edges
6. `Build one file spec. Args: kind (FileKind): The kind of file. path (str): The…` - 1 edges
7. `Give the model of each tier. Returns: Dict[AgentTier, str]: A copy of the tier…` - 1 edges
8. `Read the version of the tool. Args: executable (str): The resolved executable.…` - 1 edges
9. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
10. `Build the error of an unreadable output. Args: cause (str): What is wrong,…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (9 total, 9 thin omitted)

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `claude_code_adapter.py`, `._files`, `.read_output`, `.scope_folder`, `._headless_command`, `._tier_models`, `.lacks`?**
  _High betweenness centrality (0.837) - this node is a cross-community bridge._
- **Should `claude_code_adapter.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._