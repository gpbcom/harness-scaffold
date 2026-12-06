# Graph Report - adapters

## Corpus Check
- 19 files · ~3,230 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 152 nodes · 190 edges · 23 communities (0 shown, 23 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ClaudeCodeAdapter
- AiToolAdapter

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 24 edges
2. `ClaudeCodeAdapter` - 21 edges
3. `Interface of an AI coding tool adapter (I-T05-01), with the logic every adapter…` - 1 edges
4. `Create the adapter. Args: executable (Optional[str]): A name or a path of the…` - 1 edges
5. `Find the executable on ``PATH``. Returns: Optional[str]: The full path, or…` - 1 edges
6. `Give the path of one file of the tool, relative to the root of the scope. Args:…` - 1 edges
7. `List the files to generate for the tool. Args: config (HarnessConfig): The…` - 1 edges
8. `Map each tier the tool knows to its model. Returns: Dict[AgentTier, str]: The…` - 1 edges
9. `Read the version of the installed tool. Args: executable (str): The full path…` - 1 edges
10. `Build the headless command that runs one request. Args: executable (str): The…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `ClaudeCodeAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/claude_code/claude_code_adapter.py → ai/ai_tool_adapter.py

## Import Cycles
- None detected.

## Communities (23 total, 23 thin omitted)

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `ClaudeCodeAdapter`, `claude_code_adapter.py`, `.files`, `.headless_command`?**
  _High betweenness centrality (0.530) - this node is a cross-community bridge._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06818181818181818 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `AiToolAdapter`, `claude_code_adapter.py`, `._files`, `.scope_folder`?**
  _High betweenness centrality (0.514) - this node is a cross-community bridge._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.08262108262108261 - nodes in this community are weakly interconnected._
- **Should `claude_code_adapter.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12666666666666668 - nodes in this community are weakly interconnected._
- **Should `.files` be split into smaller, more focused modules?**
  _Cohesion score 0.14210526315789473 - nodes in this community are weakly interconnected._