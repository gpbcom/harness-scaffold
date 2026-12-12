# Graph Report - orchestrator

## Corpus Check
- 46 files · ~14,637 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 573 nodes · 852 edges · 41 communities (4 shown, 37 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- JournalRecorder
- WorktreeFolder
- reporter.py
- AgentRunner
- handoff_errors.py
- JournalStateFile
- MachineMeter
- TaskGraph
- FixedCommand
- GitGuard
- HandoffFile
- journal_errors.py
- GitProcess
- graph_errors.py
- WaveIntegration
- JournalResumePlanner
- JournalPlanDigest
- AgentRunRequestBuilder
- SEAgentRunError

## God Nodes (most connected - your core abstractions)
1. `JournalRecorder` - 21 edges
2. `WorktreeFolder` - 17 edges
3. `JournalStateFile` - 16 edges
4. `AgentRunner` - 13 edges
5. `GitProcess` - 13 edges
6. `TaskGraph` - 12 edges
7. `HandoffFile` - 12 edges
8. `MachineMeter` - 12 edges
9. `GitGuard` - 12 edges
10. `SEGraphError` - 11 edges

## Surprising Connections (you probably didn't know these)
- `HandoffFile` --uses--> `GitProcess`  [INFERRED]
  handoffs/handoff.py → worktrees/processes/process.py
- `WaveIntegration` --uses--> `GitProcess`  [INFERRED]
  handoffs/integrations/integration.py → worktrees/processes/process.py
- `ProgressReporter` --uses--> `MachineMeter`  [INFERRED]
  progress/reporter.py → machines/meter.py
- `LimitGate` --uses--> `MachineMeter`  [INFERRED]
  limits/gate.py → machines/meter.py
- `WaveIntegration` --uses--> `HandoffFile`  [INFERRED]
  handoffs/integrations/integration.py → handoffs/handoff.py

## Import Cycles
- None detected.

## Communities (41 total, 37 thin omitted)

### Community 5 - "handoff_errors.py"
Cohesion: 0.08
Nodes (11): SEFixedCommandError, SEFixedCommandUnstartable, SEHandoffCommittedError, SEHandoffError, SEHandoffMissingError, SEHandoffUnreadableError, SEProgressError, SEProgressSourceError (+3 more)

### Community 12 - "journal_errors.py"
Cohesion: 0.13
Nodes (9): SEJournalError, SEJournalMissing, SEJournalPlanChanged, SEJournalPlanInvalid, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnknownTask, SEJournalUnreadable (+1 more)

### Community 14 - "graph_errors.py"
Cohesion: 0.14
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 19 - "SEAgentRunError"
Cohesion: 0.21
Nodes (4): SEAgentOutputUnreadable, SEAgentRunError, SEAgentTimeout, SEAgentUnavailable

## Knowledge Gaps
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JournalRecorder` connect `JournalRecorder` to `typing`, `JournalPlanDigest`, `JournalResumePlanner`, `JournalStateFile`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JournalRecorder` (e.g. with `JournalPlanDigest` and `JournalResumePlanner`) actually correct?**
  _`JournalRecorder` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05010351966873706 - nodes in this community are weakly interconnected._
- **Why does `WorktreeFolder` connect `WorktreeFolder` to `typing`, `GitProcess`?**
  _High betweenness centrality (0.109) - this node is a cross-community bridge._
- **Should `JournalRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.09291521486643438 - nodes in this community are weakly interconnected._
- **Why does `AgentRunner` connect `AgentRunner` to `typing`?**
  _High betweenness centrality (0.102) - this node is a cross-community bridge._
- **Should `WorktreeFolder` be split into smaller, more focused modules?**
  _Cohesion score 0.10084033613445378 - nodes in this community are weakly interconnected._