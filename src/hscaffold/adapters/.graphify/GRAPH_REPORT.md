# Graph Report - adapters

## Corpus Check
- 17 files · ~1,403 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 93 nodes · 101 edges · 24 communities (0 shown, 24 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolAdapter

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 23 edges
2. `Interface of an AI coding tool adapter (I-T05-01), with the logic every adapter…` - 1 edges
3. `Create the adapter. Args: executable (Optional[str]): A name or a path of the…` - 1 edges
4. `Find the executable on ``PATH``. Returns: Optional[str]: The full path, or…` - 1 edges
5. `Give the path of one file of the tool, relative to the root of the scope. Args:…` - 1 edges
6. `List the files to generate for the tool. Args: config (HarnessConfig): The…` - 1 edges
7. `Map each tier the tool knows to its model. Returns: Dict[AgentTier, str]: The…` - 1 edges
8. `Read the version of the installed tool. Args: executable (str): The full path…` - 1 edges
9. `Build the headless command that runs one request. Args: executable (str): The…` - 1 edges
10. `Describe the adapter. Returns: AdapterDescription: Its id, name, scopes and…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (24 total, 24 thin omitted)

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolAdapter` connect `AiToolAdapter` to `ai_tool_adapter.py`, `.files`, `.check_available`, `.capability_gaps`, `.headless_command`, `.model_for_tier`, `.describe`?**
  _High betweenness centrality (0.580) - this node is a cross-community bridge._
- **Should `ai_tool_adapter.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._