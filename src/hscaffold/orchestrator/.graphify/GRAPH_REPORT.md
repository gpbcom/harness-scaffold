# Graph Report - orchestrator

## Corpus Check
- 62 files · ~19,388 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 753 nodes · 1105 edges · 61 communities (4 shown, 57 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 15 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95529a80`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AgentRun
- hscaffold_exception
- JournalRecorder
- CreditCheck
- WorktreeFolder
- CreditLedger
- JournalStateFile
- MachineMeter
- GitCommand
- TaskGraph
- ProgressReporter
- FixedCommand
- GitGuard
- HandoffFile
- journal_errors.py
- CreditLock
- graph_errors.py
- WaveIntegration
- JournalResumePlanner
- JournalPlanDigest
- GitProcess
- AgentRunRequestBuilder
- SECreditError

## God Nodes (most connected - your core abstractions)
1. `JournalRecorder` - 21 edges
2. `CreditLedger` - 20 edges
3. `AgentRun` - 20 edges
4. `WorktreeFolder` - 17 edges
5. `CreditCheck` - 16 edges
6. `JournalStateFile` - 16 edges
7. `TaskGraph` - 12 edges
8. `HandoffFile` - 12 edges
9. `MachineMeter` - 12 edges
10. `GitGuard` - 12 edges

## Surprising Connections (you probably didn't know these)
- `HandoffFile` --uses--> `GitProcess`  [INFERRED]
  handoff/handoff.py → worktree/process/process.py
- `WaveIntegration` --uses--> `GitProcess`  [INFERRED]
  handoff/integration/integration.py → worktree/process/process.py
- `ProgressReporter` --uses--> `MachineMeter`  [INFERRED]
  progress/reporter.py → machine/meter.py
- `LimitGate` --uses--> `MachineMeter`  [INFERRED]
  limit/gate.py → machine/meter.py
- `CreditCheck` --uses--> `CreditLedger`  [INFERRED]
  credit/check.py → credit/ledger/ledger.py

## Import Cycles
- None detected.

## Communities (61 total, 57 thin omitted)

### Community 1 - "hscaffold_exception"
Cohesion: 0.06
Nodes (15): SEFixedCommandError, SEFixedCommandUnstartable, SEHandoffCommittedError, SEHandoffError, SEHandoffMissingError, SEHandoffUnreadableError, SEProgressError, SEProgressSourceError (+7 more)

### Community 14 - "journal_errors.py"
Cohesion: 0.13
Nodes (9): SEJournalError, SEJournalMissing, SEJournalPlanChanged, SEJournalPlanInvalid, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnknownTask, SEJournalUnreadable (+1 more)

### Community 16 - "graph_errors.py"
Cohesion: 0.14
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 25 - "SECreditError"
Cohesion: 0.20
Nodes (6): SECreditDelayError, SECreditError, SECreditFolderError, SECreditLockTimeoutError, SECreditShareAboveBudgetError, SECreditTimeoutError

## Knowledge Gaps
- **57 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AgentRun` connect `AgentRun` to `run.py`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JournalRecorder` (e.g. with `JournalPlanDigest` and `JournalResumePlanner`) actually correct?**
  _`JournalRecorder` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `AgentRun` be split into smaller, more focused modules?**
  _Cohesion score 0.05647058823529412 - nodes in this community are weakly interconnected._
- **Why does `CreditLedger` connect `CreditLedger` to `check.py`, `CreditCheck`, `CreditLock`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `CreditLedger` (e.g. with `CreditCheck` and `CreditLock`) actually correct?**
  _`CreditLedger` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold_exception` be split into smaller, more focused modules?**
  _Cohesion score 0.05708245243128964 - nodes in this community are weakly interconnected._
- **Why does `JournalRecorder` connect `JournalRecorder` to `JournalResumePlanner`, `recorder.py`, `JournalPlanDigest`, `JournalStateFile`?**
  _High betweenness centrality (0.096) - this node is a cross-community bridge._