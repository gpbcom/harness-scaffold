# Graph Report - pm

## Corpus Check
- 8 files · ~2,833 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 164 nodes · 247 edges · 27 communities (0 shown, 27 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ProjectToolAdapter
- PmToolLookup
- NoToolAdapter

## God Nodes (most connected - your core abstractions)
1. `ProjectToolAdapter` - 30 edges
2. `NoToolAdapter` - 25 edges
3. `PmToolLookup` - 5 edges
4. `The "no tool" project-management adapter, for a roadmap kept in files only…` - 1 edges
5. `Create the adapter. Args: project (Optional[ProjectManagementConfig]): The…` - 1 edges
6. `Say that an operation does nothing, and return its degradation. Args: operation…` - 1 edges
7. `Report that no access can be checked. Returns: Union[AccessCheck, Degradation]:…` - 1 edges
8. `Report that no board exists. Returns: Union[ProjectBoard, Degradation]: The…` - 1 edges
9. `Report that no columns exist. Returns: Union[List[str], Degradation]: The…` - 1 edges
10. `Report that no item is created. Args: kind (BoardItemKind): Ignored, as no tool…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `NoToolAdapter` --inherits--> `ProjectToolAdapter`  [EXTRACTED]
  none/no_tool.py → project_tool.py
- `PmToolLookup` --uses--> `ProjectToolAdapter`  [INFERRED]
  pm_tool_lookup.py → project_tool.py

## Import Cycles
- None detected.

## Communities (27 total, 27 thin omitted)

## Knowledge Gaps
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `project_tool.py`, `Degradation`, `BoardItem`, `PmToolLookup`, `.__init__`, `NoToolAdapter`, `.assign`, `.file_issue`, `.link`, `.check_access`, `._error`?**
  _High betweenness centrality (0.657) - this node is a cross-community bridge._
- **Should `Degradation` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `NoToolAdapter` connect `NoToolAdapter` to `project_tool.py`, `ProjectToolAdapter`, `BoardItem`, `.check_columns`, `Degradation`, `._no_op`, `.assign`, `.file_issue`, `.link`, `.check_access`, `.ensure_project`, `.read_item`?**
  _High betweenness centrality (0.506) - this node is a cross-community bridge._
- **Why does `PmToolLookup` connect `PmToolLookup` to `project_tool.py`, `ProjectToolAdapter`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._