# Graph Report - none

## Corpus Check
- 2 files · ~1,167 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 76 nodes · 119 edges · 14 communities (0 shown, 14 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NoToolAdapter

## God Nodes (most connected - your core abstractions)
1. `NoToolAdapter` - 25 edges
2. `The "no tool" project-management adapter, for a roadmap kept in files only…` - 1 edges
3. `Create the adapter. Args: project (Optional[ProjectManagementConfig]): The…` - 1 edges
4. `Say that an operation does nothing, and return its degradation. Args: operation…` - 1 edges
5. `Report that no access can be checked. Returns: Union[AccessCheck, Degradation]:…` - 1 edges
6. `Report that no board exists. Returns: Union[ProjectBoard, Degradation]: The…` - 1 edges
7. `Report that no columns exist. Returns: Union[List[str], Degradation]: The…` - 1 edges
8. `Report that no item is created. Args: kind (BoardItemKind): Ignored, as no tool…` - 1 edges
9. `Report that no item is updated. Args: tool_id (str): Ignored, as no tool is…` - 1 edges
10. `Report that no item is read. Args: tool_id (str): Ignored, as no tool is set.…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (14 total, 14 thin omitted)

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `NoToolAdapter` connect `NoToolAdapter` to `no_tool.py`, `.move_item`, `._no_op`, `Degradation`, `.assign`, `.file_issue`, `.link`, `.check_access`, `.ensure_project`, `.columns`, `.ensure_labels`, `.ensure_milestone`?**
  _High betweenness centrality (0.589) - this node is a cross-community bridge._
- **Should `no_tool.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._