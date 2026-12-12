# Graph Report - orchestrator

## Corpus Check
- 56 files · ~17,946 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 704 nodes · 1043 edges · 56 communities (4 shown, 52 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- graph_errors.py
- JournalRecorder
- CreditCheck
- WorktreeFolder
- CreditLedger
- AgentRunner
- JournalStateFile
- MachineMeter
- TaskGraph
- ProgressReporter
- FixedCommand
- GitGuard
- HandoffFile
- journal_errors.py
- GitProcess
- CreditLock
- WaveIntegration
- JournalResumePlanner
- JournalPlanDigest
- AgentRunRequestBuilder
- SECreditError
- SEAgentRunError

## God Nodes (most connected - your core abstractions)
1. `JournalRecorder` - 21 edges
2. `CreditLedger` - 20 edges
3. `WorktreeFolder` - 17 edges
4. `CreditCheck` - 16 edges
5. `JournalStateFile` - 16 edges
6. `AgentRunner` - 13 edges
7. `GitProcess` - 13 edges
8. `TaskGraph` - 12 edges
9. `HandoffFile` - 12 edges
10. `MachineMeter` - 12 edges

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

## Communities (56 total, 52 thin omitted)

### Community 0 - "graph_errors.py"
Cohesion: 0.05
Nodes (19): SEFixedCommandError, SEFixedCommandUnstartable, SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared (+11 more)

### Community 13 - "journal_errors.py"
Cohesion: 0.13
Nodes (9): SEJournalError, SEJournalMissing, SEJournalPlanChanged, SEJournalPlanInvalid, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnknownTask, SEJournalUnreadable (+1 more)

### Community 23 - "SECreditError"
Cohesion: 0.20
Nodes (6): SECreditDelayError, SECreditError, SECreditFolderError, SECreditLockTimeoutError, SECreditShareAboveBudgetError, SECreditTimeoutError

### Community 26 - "SEAgentRunError"
Cohesion: 0.21
Nodes (4): SEAgentOutputUnreadable, SEAgentRunError, SEAgentTimeout, SEAgentUnavailable

## Knowledge Gaps
- **52 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CreditLedger` connect `CreditLedger` to `check.py`, `CreditCheck`, `CreditLock`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JournalRecorder` (e.g. with `JournalPlanDigest` and `JournalResumePlanner`) actually correct?**
  _`JournalRecorder` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `graph_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05052790346907994 - nodes in this community are weakly interconnected._
- **Why does `JournalRecorder` connect `JournalRecorder` to `JournalResumePlanner`, `recorder.py`, `JournalPlanDigest`, `JournalStateFile`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `CreditLedger` (e.g. with `CreditCheck` and `CreditLock`) actually correct?**
  _`CreditLedger` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `JournalRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.09291521486643438 - nodes in this community are weakly interconnected._
- **Why does `WorktreeFolder` connect `WorktreeFolder` to `handoff.py`, `GitProcess`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._