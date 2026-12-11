# Graph Report - orchestrator

## Corpus Check
- 24 files · ~6,955 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 273 nodes · 382 edges · 22 communities (3 shown, 19 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- handoff.py
- WorktreeFolder
- TaskGraph
- FixedCommand
- GitGuard
- HandoffFile
- GitProcess
- graph_errors.py
- WaveIntegration
- handoff_errors.py

## God Nodes (most connected - your core abstractions)
1. `WorktreeFolder` - 17 edges
2. `GitProcess` - 13 edges
3. `TaskGraph` - 12 edges
4. `HandoffFile` - 12 edges
5. `GitGuard` - 12 edges
6. `SEGraphError` - 11 edges
7. `WaveIntegration` - 11 edges
8. `FixedCommand` - 10 edges
9. `FixedCommandFactory` - 6 edges
10. `SEHandoffError` - 6 edges

## Surprising Connections (you probably didn't know these)
- `HandoffFile` --uses--> `GitProcess`  [INFERRED]
  handoffs/handoff.py → worktrees/processes/worktree_process.py
- `WaveIntegration` --uses--> `GitProcess`  [INFERRED]
  handoffs/integrations/handoff_integration.py → worktrees/processes/worktree_process.py
- `WaveIntegration` --uses--> `HandoffFile`  [INFERRED]
  handoffs/integrations/handoff_integration.py → handoffs/handoff.py
- `WorktreeFolder` --uses--> `GitProcess`  [INFERRED]
  worktrees/worktree.py → worktrees/processes/worktree_process.py
- `FixedCommandFactory` --uses--> `FixedCommand`  [INFERRED]
  fixed_commands/factories/fixed_command_factory.py → fixed_commands/fixed_command.py

## Import Cycles
- None detected.

## Communities (22 total, 19 thin omitted)

### Community 0 - "handoff.py"
Cohesion: 0.06
Nodes (3): SEWorktreeActionRefusedError, SEWorktreeError, SEWorktreeGitFailedError

### Community 7 - "graph_errors.py"
Cohesion: 0.14
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 9 - "handoff_errors.py"
Cohesion: 0.14
Nodes (6): SEFixedCommandError, SEFixedCommandUnstartable, SEHandoffCommittedError, SEHandoffError, SEHandoffMissingError, SEHandoffUnreadableError

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `WorktreeFolder` connect `WorktreeFolder` to `handoff.py`, `GitProcess`?**
  _High betweenness centrality (0.218) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitProcess` (e.g. with `HandoffFile` and `WaveIntegration`) actually correct?**
  _`GitProcess` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `handoff.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06294326241134751 - nodes in this community are weakly interconnected._
- **Why does `GitProcess` connect `GitProcess` to `WaveIntegration`, `handoff.py`, `HandoffFile`, `WorktreeFolder`?**
  _High betweenness centrality (0.179) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `HandoffFile` (e.g. with `GitProcess` and `WaveIntegration`) actually correct?**
  _`HandoffFile` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `WorktreeFolder` be split into smaller, more focused modules?**
  _Cohesion score 0.10084033613445378 - nodes in this community are weakly interconnected._
- **Why does `TaskGraph` connect `TaskGraph` to `handoff.py`?**
  _High betweenness centrality (0.155) - this node is a cross-community bridge._