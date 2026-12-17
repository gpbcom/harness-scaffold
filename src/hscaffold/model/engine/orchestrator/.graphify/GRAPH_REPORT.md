# Graph Report - orchestrator

## Corpus Check
- 90 files · ~13,684 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 722 nodes · 951 edges · 80 communities (17 shown, 63 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- hscaffold_core_exception
- MachineReading
- CreditGrant
- CreditWait
- RunJournal
- SEInvalidRunSnapshotException
- RunSnapshot
- PlanTask
- SEInvalidPlanTaskException
- SEInvalidJournalTaskException
- Handoff
- IntegrationResult
- enum
- JournalTask
- CreditBudget
- SEInvalidHandoffException
- ProgressAgentLine
- FixedCommandResult
- SEInvalidProgressAgentLineException
- SEInvalidIntegrationResultException
- GitRefusal
- CreditHold
- Worktree
- SEInvalidCreditGrantException
- SEInvalidCreditWaitException
- SEInvalidWorktreeException
- SEInvalidMachineReadingException
- SEInvalidProgressReportException
- SEInvalidCreditHoldException
- SEInvalidFixedCommandResultException
- SEInvalidGitRefusalException
- SEInvalidCreditShareException

## God Nodes (most connected - your core abstractions)
1. `RunSnapshot` - 15 edges
2. `SEInvalidRunSnapshotException` - 13 edges
3. `SEInvalidPlanTaskException` - 12 edges
4. `PlanTask` - 12 edges
5. `RunJournal` - 12 edges
6. `SEInvalidJournalTaskException` - 12 edges
7. `JournalTask` - 12 edges
8. `ProgressAgentLine` - 12 edges
9. `SEInvalidHandoffException` - 11 edges
10. `Handoff` - 11 edges

## Surprising Connections (you probably didn't know these)
- `RunSnapshot` --uses--> `ProgressAgentLine`  [INFERRED]
  run/progress/run/snapshot/snapshot.py → run/progress/agent/line/line.py
- `ProgressReport` --uses--> `RunSnapshot`  [INFERRED]
  run/progress/report/report.py → run/progress/run/snapshot/snapshot.py
- `CreditPolicy` --uses--> `CreditBudget`  [INFERRED]
  limit/credit/policy/policy.py → limit/credit/budget/budget.py
- `CreditGrant` --uses--> `CreditShare`  [INFERRED]
  limit/credit/grant/grant.py → limit/credit/share/share.py
- `CreditWait` --uses--> `CreditWaitReason`  [INFERRED]
  limit/credit/wait/wait.py → limit/credit/wait/enums.py

## Import Cycles
- None detected.

## Communities (80 total, 63 thin omitted)

### Community 1 - "hscaffold_core_exception"
Cohesion: 0.08
Nodes (13): SECreditBudgetInvalidRequestsPerMinute, SECreditBudgetInvalidTokensPerMinute, SEInvalidCreditBudgetException, SECreditPolicyInvalidBackoffStep, SECreditPolicyInvalidBudgets, SEInvalidCreditPolicyException, SEInvalidRunJournalException, SERunJournalDuplicateTask (+5 more)

### Community 6 - "SEInvalidRunSnapshotException"
Cohesion: 0.12
Nodes (11): SEInvalidRunSnapshotException, SERunSnapshotIntegratedAboveTasks, SERunSnapshotInvalidAgents, SERunSnapshotInvalidElapsed, SERunSnapshotInvalidIntegrated, SERunSnapshotInvalidTasks, SERunSnapshotInvalidTicketId, SERunSnapshotInvalidTitle (+3 more)

### Community 9 - "SEInvalidPlanTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 10 - "SEInvalidJournalTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidJournalTaskException, SEJournalTaskEndedBeforeStarted, SEJournalTaskInvalidDigest, SEJournalTaskInvalidEnded, SEJournalTaskInvalidHandoff, SEJournalTaskInvalidId, SEJournalTaskInvalidStarted, SEJournalTaskInvalidState (+2 more)

### Community 13 - "enum"
Cohesion: 0.10
Nodes (4): AgentRole, JournalTaskState, AgentLineState, HandoffStatus

### Community 16 - "SEInvalidHandoffException"
Cohesion: 0.14
Nodes (9): SEHandoffBlockedWithoutBlockers, SEHandoffInvalidAssumptions, SEHandoffInvalidBaseTree, SEHandoffInvalidBlockedBy, SEHandoffInvalidFiles, SEHandoffInvalidPatch, SEHandoffInvalidStatus, SEHandoffInvalidTask (+1 more)

### Community 19 - "SEInvalidProgressAgentLineException"
Cohesion: 0.16
Nodes (8): SEInvalidProgressAgentLineException, SEProgressAgentLineInvalidAgent, SEProgressAgentLineInvalidDoing, SEProgressAgentLineInvalidResult, SEProgressAgentLineInvalidState, SEProgressAgentLineInvalidTaskId, SEProgressAgentLineInvalidTier, SEProgressAgentLineInvalidTokens

### Community 20 - "SEInvalidIntegrationResultException"
Cohesion: 0.16
Nodes (8): SEIntegrationResultConflictWithoutTask, SEIntegrationResultInvalidAppended, SEIntegrationResultInvalidConflictOwners, SEIntegrationResultInvalidConflictTask, SEIntegrationResultInvalidIntegrated, SEIntegrationResultInvalidPending, SEIntegrationResultInvalidRefused, SEInvalidIntegrationResultException

### Community 24 - "SEInvalidCreditGrantException"
Cohesion: 0.20
Nodes (6): SECreditGrantInvalidProvider, SECreditGrantInvalidShare, SECreditGrantInvalidShareId, SECreditGrantInvalidTakenAt, SECreditGrantInvalidTask, SEInvalidCreditGrantException

### Community 25 - "SEInvalidCreditWaitException"
Cohesion: 0.20
Nodes (6): SECreditWaitInvalidProvider, SECreditWaitInvalidReason, SECreditWaitInvalidTask, SECreditWaitInvalidUntil, SECreditWaitRateLimitedWithoutUntil, SEInvalidCreditWaitException

### Community 26 - "SEInvalidWorktreeException"
Cohesion: 0.20
Nodes (6): SEInvalidWorktreeException, SEWorktreeInvalidBaseTree, SEWorktreeInvalidPath, SEWorktreeInvalidStartCommit, SEWorktreeInvalidTask, SEWorktreeInvalidTicket

### Community 27 - "SEInvalidMachineReadingException"
Cohesion: 0.23
Nodes (5): SEInvalidMachineReadingException, SEMachineReadingInvalidCpuPercent, SEMachineReadingInvalidMemoryTotalBytes, SEMachineReadingInvalidMemoryUsedBytes, SEMachineReadingMemoryUsedAboveTotal

### Community 28 - "SEInvalidProgressReportException"
Cohesion: 0.23
Nodes (5): SEInvalidProgressReportException, SEProgressReportInvalidLimits, SEProgressReportInvalidMachine, SEProgressReportInvalidNumber, SEProgressReportInvalidSnapshot

### Community 29 - "SEInvalidCreditHoldException"
Cohesion: 0.27
Nodes (4): SECreditHoldInvalidBackoffStep, SECreditHoldInvalidReportedAt, SECreditHoldInvalidUntil, SEInvalidCreditHoldException

### Community 30 - "SEInvalidFixedCommandResultException"
Cohesion: 0.27
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 31 - "SEInvalidGitRefusalException"
Cohesion: 0.27
Nodes (4): SEGitRefusalInvalidAction, SEGitRefusalInvalidAt, SEGitRefusalInvalidTask, SEInvalidGitRefusalException

### Community 32 - "SEInvalidCreditShareException"
Cohesion: 0.32
Nodes (3): SECreditShareInvalidRequestsPerMinute, SECreditShareInvalidTokensPerMinute, SEInvalidCreditShareException

## Knowledge Gaps
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RunSnapshot` connect `RunSnapshot` to `pydantic`, `ProgressAgentLine`, `MachineReading`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `RunSnapshot` (e.g. with `ProgressReport` and `ProgressAgentLine`) actually correct?**
  _`RunSnapshot` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.05731523378582202 - nodes in this community are weakly interconnected._
- **Why does `Handoff` connect `Handoff` to `pydantic`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Should `hscaffold_core_exception` be split into smaller, more focused modules?**
  _Cohesion score 0.07954545454545454 - nodes in this community are weakly interconnected._
- **Why does `CreditWait` connect `CreditWait` to `pydantic`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Should `MachineReading` be split into smaller, more focused modules?**
  _Cohesion score 0.0846774193548387 - nodes in this community are weakly interconnected._