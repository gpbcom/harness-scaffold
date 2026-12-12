# Graph Report - orchestrator

## Corpus Check
- 36 files · ~13,073 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 497 nodes · 761 edges · 34 communities (4 shown, 30 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- JournalRecorder
- WorktreeFolder
- AgentRunner
- JournalStateFile
- handoff_errors.py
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
8. `GitGuard` - 12 edges
9. `SEGraphError` - 11 edges
10. `WaveIntegration` - 11 edges

## Surprising Connections (you probably didn't know these)
- `HandoffFile` --uses--> `GitProcess`  [INFERRED]
  handoffs/handoff.py → worktrees/processes/worktree_process.py
- `WaveIntegration` --uses--> `GitProcess`  [INFERRED]
  handoffs/integrations/handoff_integration.py → worktrees/processes/worktree_process.py
- `WaveIntegration` --uses--> `HandoffFile`  [INFERRED]
  handoffs/integrations/handoff_integration.py → handoffs/handoff.py
- `JournalRecorder` --uses--> `JournalPlanDigest`  [INFERRED]
  journals/journal_recorder.py → journals/journal_plan_digest.py
- `JournalResumePlanner` --uses--> `JournalPlanDigest`  [INFERRED]
  journals/journal_resume_planner.py → journals/journal_plan_digest.py

## Import Cycles
- None detected.

## Communities (34 total, 30 thin omitted)

### Community 5 - "handoff_errors.py"
Cohesion: 0.10
Nodes (9): SEFixedCommandError, SEFixedCommandUnstartable, SEHandoffCommittedError, SEHandoffError, SEHandoffMissingError, SEHandoffUnreadableError, SEWorktreeActionRefusedError, SEWorktreeError (+1 more)

### Community 10 - "journal_errors.py"
Cohesion: 0.13
Nodes (9): SEJournalError, SEJournalMissing, SEJournalPlanChanged, SEJournalPlanInvalid, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnknownTask, SEJournalUnreadable (+1 more)

### Community 12 - "graph_errors.py"
Cohesion: 0.14
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 17 - "SEAgentRunError"
Cohesion: 0.21
Nodes (4): SEAgentOutputUnreadable, SEAgentRunError, SEAgentTimeout, SEAgentUnavailable

## Knowledge Gaps
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JournalRecorder` connect `JournalRecorder` to `agent_run.py`, `JournalStateFile`, `JournalResumePlanner`, `JournalPlanDigest`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JournalRecorder` (e.g. with `JournalPlanDigest` and `JournalResumePlanner`) actually correct?**
  _`JournalRecorder` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `agent_run.py` be split into smaller, more focused modules?**
  _Cohesion score 0.052917232021709636 - nodes in this community are weakly interconnected._
- **Why does `WorktreeFolder` connect `WorktreeFolder` to `agent_run.py`, `GitProcess`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Should `JournalRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.09291521486643438 - nodes in this community are weakly interconnected._
- **Why does `AgentRunner` connect `AgentRunner` to `agent_run.py`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._
- **Should `WorktreeFolder` be split into smaller, more focused modules?**
  _Cohesion score 0.10084033613445378 - nodes in this community are weakly interconnected._