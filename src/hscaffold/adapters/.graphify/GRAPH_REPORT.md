# Graph Report - adapters

## Corpus Check
- 23 files · ~5,421 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 204 nodes · 281 edges · 24 communities (0 shown, 24 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolAdapter
- ClaudeCodeAdapter
- CodexAdapter
- CodexOutputReader

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 25 edges
2. `ClaudeCodeAdapter` - 18 edges
3. `CodexAdapter` - 14 edges
4. `CodexOutputReader` - 11 edges
5. `Interface of an AI coding tool adapter (I-T05-01), with the logic every adapter…` - 1 edges
6. `Create the adapter. Args: executable (Optional[str]): A name or a path of the…` - 1 edges
7. `Find the executable on ``PATH``. Returns: Optional[str]: The full path, or…` - 1 edges
8. `Give the path of one file of the tool, relative to the root of the scope. Args:…` - 1 edges
9. `List the files to generate for the tool. Args: config (HarnessConfig): The…` - 1 edges
10. `Map each tier the tool knows to its model. Returns: Dict[AgentTier, str]: A…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `CodexAdapter` --uses--> `CodexOutputReader`  [INFERRED]
  ai/codex/codex_adapter.py → ai/codex/outputs/output_reader.py
- `ClaudeCodeAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/claude_code/claude_code_adapter.py → ai/ai_tool_adapter.py
- `CodexAdapter` --inherits--> `AiToolAdapter`  [EXTRACTED]
  ai/codex/codex_adapter.py → ai/ai_tool_adapter.py

## Import Cycles
- None detected.

## Communities (24 total, 24 thin omitted)

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `ClaudeCodeAdapter`, `CodexAdapter`, `ai_tool_adapter.py`, `.files`?**
  _High betweenness centrality (0.568) - this node is a cross-community bridge._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06906906906906907 - nodes in this community are weakly interconnected._
- **Why does `CodexAdapter` connect `CodexAdapter` to `AiToolAdapter`, `ai_tool_adapter.py`, `CodexOutputReader`?**
  _High betweenness centrality (0.397) - this node is a cross-community bridge._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07563025210084033 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `AiToolAdapter`, `ai_tool_adapter.py`, `.read_output`?**
  _High betweenness centrality (0.364) - this node is a cross-community bridge._
- **Should `CodexAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07196969696969698 - nodes in this community are weakly interconnected._
- **Should `CodexOutputReader` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._