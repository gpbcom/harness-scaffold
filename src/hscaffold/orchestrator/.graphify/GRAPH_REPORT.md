# Graph Report - orchestrator

## Corpus Check
- 10 files · ~2,127 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 99 nodes · 119 edges · 12 communities (1 shown, 11 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- graph_errors.py
- TaskGraph
- FixedCommand
- FixedCommandFactory
- SEFixedCommandError

## God Nodes (most connected - your core abstractions)
1. `TaskGraph` - 12 edges
2. `SEGraphError` - 11 edges
3. `FixedCommand` - 10 edges
4. `FixedCommandFactory` - 6 edges
5. `SEFixedCommandError` - 4 edges
6. `SEFixedCommandUnstartable` - 3 edges
7. `SEGraphAgentUnknown` - 3 edges
8. `SEGraphCycle` - 3 edges
9. `SEGraphDependencyUnknown` - 3 edges
10. `SEGraphEmpty` - 3 edges

## Surprising Connections (you probably didn't know these)
- `FixedCommandFactory` --uses--> `FixedCommand`  [INFERRED]
  fixed_commands/factories/fixed_command_factory.py → fixed_commands/fixed_command.py

## Import Cycles
- None detected.

## Communities (12 total, 11 thin omitted)

### Community 0 - "graph_errors.py"
Cohesion: 0.13
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaskGraph` connect `TaskGraph` to `fixed_command.py`, `.__init__`?**
  _High betweenness centrality (0.372) - this node is a cross-community bridge._
- **Should `graph_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12857142857142856 - nodes in this community are weakly interconnected._
- **Why does `FixedCommand` connect `FixedCommand` to `fixed_command.py`, `FixedCommandFactory`?**
  _High betweenness centrality (0.269) - this node is a cross-community bridge._
- **Should `TaskGraph` be split into smaller, more focused modules?**
  _Cohesion score 0.14761904761904762 - nodes in this community are weakly interconnected._
- **Why does `FixedCommandFactory` connect `FixedCommandFactory` to `fixed_command.py`, `FixedCommand`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Should `FixedCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._