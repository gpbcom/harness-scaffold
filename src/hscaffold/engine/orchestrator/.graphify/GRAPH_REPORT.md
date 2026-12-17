# Graph Report - orchestrator

## Corpus Check
- 51 files · ~16,705 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 649 nodes · 955 edges · 55 communities (5 shown, 50 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- JournalRecorder
- AgentRun
- CreditCheck
- HandoffFile
- WorktreeFolder
- CreditLedger
- hscaffold_core_exception
- JournalResumePlanner
- TaskGraph
- GitGuard
- FixedCommand
- journal_errors.py
- graph_errors.py
- MachineMeter
- AgentRunRequestBuilder
- SECreditError
- SEAgentRunError
- ProgressReporter
- ProgressSource
- LimitGate

## God Nodes (most connected - your core abstractions)
1. `JournalRecorder` - 30 edges
2. `AgentRun` - 20 edges
3. `CreditLedger` - 19 edges
4. `CreditCheck` - 16 edges
5. `HandoffFile` - 16 edges
6. `WorktreeFolder` - 16 edges
7. `JournalResumePlanner` - 15 edges
8. `MachineMeter` - 12 edges
9. `TaskGraph` - 12 edges
10. `GitGuard` - 12 edges

## Surprising Connections (you probably didn't know these)
- `ProgressReporter` --uses--> `MachineMeter`  [INFERRED]
  run/progress/progress.py → limit/machine/meter.py
- `CreditCheck` --uses--> `CreditLedger`  [INFERRED]
  limit/credit/check.py → limit/credit/ledger/ledger.py
- `LimitGate` --uses--> `MachineMeter`  [INFERRED]
  limit/gate.py → limit/machine/meter.py
- `JournalRecorder` --uses--> `JournalResumePlanner`  [INFERRED]
  run/journal/journal.py → run/journal/resume/resume.py
- `ProgressReporter` --uses--> `ProgressSource`  [INFERRED]
  run/progress/progress.py → run/progress/source/source.py

## Import Cycles
- None detected.

## Communities (55 total, 50 thin omitted)

### Community 6 - "hscaffold_core_exception"
Cohesion: 0.08
Nodes (10): SEFixedCommandError, SEFixedCommandUnstartable, SEProgressError, SEProgressSourceError, SEWorktreeActionRefusedError, SEWorktreeError, SEHandoffCommittedError, SEHandoffError (+2 more)

### Community 11 - "journal_errors.py"
Cohesion: 0.13
Nodes (9): SEJournalError, SEJournalMissing, SEJournalPlanChanged, SEJournalPlanInvalid, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnknownTask, SEJournalUnreadable (+1 more)

### Community 12 - "graph_errors.py"
Cohesion: 0.14
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 20 - "SECreditError"
Cohesion: 0.23
Nodes (5): SECreditDelayError, SECreditError, SECreditFolderError, SECreditShareAboveBudgetError, SECreditTimeoutError

### Community 21 - "SEAgentRunError"
Cohesion: 0.21
Nodes (4): SEAgentOutputUnreadable, SEAgentRunError, SEAgentTimeout, SEAgentUnavailable

## Knowledge Gaps
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JournalRecorder` connect `JournalRecorder` to `journal.py`, `JournalResumePlanner`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Should `JournalRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.06646825396825397 - nodes in this community are weakly interconnected._
- **Why does `AgentRun` connect `AgentRun` to `agent.py`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Should `AgentRun` be split into smaller, more focused modules?**
  _Cohesion score 0.05647058823529412 - nodes in this community are weakly interconnected._
- **Why does `CreditLedger` connect `CreditLedger` to `CreditCheck`, `check.py`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Should `CreditCheck` be split into smaller, more focused modules?**
  _Cohesion score 0.08258258258258258 - nodes in this community are weakly interconnected._
- **Should `HandoffFile` be split into smaller, more focused modules?**
  _Cohesion score 0.0873015873015873 - nodes in this community are weakly interconnected._