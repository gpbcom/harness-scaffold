# Graph Report - orchestrator

## Corpus Check
- 55 files · ~17,288 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 681 nodes · 996 edges · 58 communities (4 shown, 54 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AgentRun
- hscaffold_core_exception
- JournalRecorder
- WorktreeFolder
- progress.py
- JournalStateFile
- MachineMeter
- TaskGraph
- GitGuard
- FixedCommand
- HandoffFile
- journal_errors.py
- graph_errors.py
- WaveIntegration
- JournalResumePlanner
- JournalPlanDigest
- AgentRunRequestBuilder
- CreditLedger
- CreditCheck
- SEAgentRunError

## God Nodes (most connected - your core abstractions)
1. `JournalRecorder` - 21 edges
2. `AgentRun` - 20 edges
3. `CreditLedger` - 19 edges
4. `CreditCheck` - 16 edges
5. `JournalStateFile` - 16 edges
6. `WorktreeFolder` - 16 edges
7. `MachineMeter` - 12 edges
8. `TaskGraph` - 12 edges
9. `GitGuard` - 12 edges
10. `SEGraphError` - 11 edges

## Surprising Connections (you probably didn't know these)
- `ProgressReporter` --uses--> `MachineMeter`  [INFERRED]
  run/progress/progress.py → limit/machine/meter.py
- `CreditCheck` --uses--> `CreditLedger`  [INFERRED]
  limit/credit/check.py → limit/credit/ledger/ledger.py
- `JournalRecorder` --uses--> `JournalPlanDigest`  [INFERRED]
  run/journal/journal.py → run/journal/resume/plan_digest.py
- `JournalRecorder` --uses--> `JournalResumePlanner`  [INFERRED]
  run/journal/journal.py → run/journal/resume/resume.py
- `JournalRecorder` --uses--> `JournalStateFile`  [INFERRED]
  run/journal/journal.py → run/journal/state_file.py

## Import Cycles
- None detected.

## Communities (58 total, 54 thin omitted)

### Community 1 - "hscaffold_core_exception"
Cohesion: 0.06
Nodes (17): SECreditDelayError, SECreditError, SECreditFolderError, SECreditLockTimeoutError, SECreditShareAboveBudgetError, SECreditTimeoutError, SEFixedCommandError, SEFixedCommandUnstartable (+9 more)

### Community 12 - "journal_errors.py"
Cohesion: 0.13
Nodes (9): SEJournalError, SEJournalMissing, SEJournalPlanChanged, SEJournalPlanInvalid, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnknownTask, SEJournalUnreadable (+1 more)

### Community 13 - "graph_errors.py"
Cohesion: 0.14
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 25 - "SEAgentRunError"
Cohesion: 0.21
Nodes (4): SEAgentOutputUnreadable, SEAgentRunError, SEAgentTimeout, SEAgentUnavailable

## Knowledge Gaps
- **54 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AgentRun` connect `AgentRun` to `agent.py`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JournalRecorder` (e.g. with `JournalPlanDigest` and `JournalResumePlanner`) actually correct?**
  _`JournalRecorder` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `AgentRun` be split into smaller, more focused modules?**
  _Cohesion score 0.05647058823529412 - nodes in this community are weakly interconnected._
- **Why does `JournalRecorder` connect `JournalRecorder` to `JournalPlanDigest`, `journal.py`, `JournalStateFile`, `JournalResumePlanner`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Should `hscaffold_core_exception` be split into smaller, more focused modules?**
  _Cohesion score 0.05603864734299517 - nodes in this community are weakly interconnected._
- **Why does `CreditLedger` connect `CreditLedger` to `check.py`, `._decide`, `CreditCheck`, `.live_shares`, `Path`?**
  _High betweenness centrality (0.102) - this node is a cross-community bridge._
- **Should `JournalRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.09291521486643438 - nodes in this community are weakly interconnected._