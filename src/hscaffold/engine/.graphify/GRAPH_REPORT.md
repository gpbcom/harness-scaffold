# Graph Report - engine

## Corpus Check
- 103 files · ~31,670 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1217 nodes · 1808 edges · 112 communities (15 shown, 97 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AgentRun
- Generation
- SettingsFile
- JournalRecorder
- ScanReview
- OverrideMerge
- WorktreeFolder
- JournalResumePlanner
- JournalStateFile
- TaskGraph
- ThreeWayMerge
- OverrideFolder
- ScanPatternFile
- GitGuard
- ManifestFile
- FixedCommand
- HandoffFile
- journal_errors.py
- TemplateRenderer
- graph_errors.py
- WaveIntegration
- ToolFolder
- MergeBaseFolder
- AgentRunRequestBuilder
- GitIgnoreFile
- CreditLedger
- SECreditError
- .__init__
- DriftCheck
- MachineMeter
- CreditCheck
- generation_errors.py
- SEManifestFileError
- SEAgentRunError
- ProgressReporter
- DriftReportPrinter
- SESettingsFileError
- SETemplateError
- SEMergeError
- handoff_errors.py
- worktree_errors.py
- PlaceholderFile
- LimitGate
- hscaffold_core_exception
- patterns
- SEProgressError

## God Nodes (most connected - your core abstractions)
1. `JournalRecorder` - 21 edges
2. `OverrideMerge` - 20 edges
3. `AgentRun` - 20 edges
4. `CreditLedger` - 19 edges
5. `CreditCheck` - 16 edges
6. `JournalStateFile` - 16 edges
7. `WorktreeFolder` - 16 edges
8. `Generation` - 15 edges
9. `ThreeWayMerge` - 13 edges
10. `ManifestFile` - 12 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  managed/generation/generation.py → managed/file/manifest/manifest.py
- `Generation` --uses--> `ScanReview`  [INFERRED]
  managed/generation/generation.py → managed/generation/scan/review.py
- `SafetyScan` --uses--> `ScanPatternFile`  [INFERRED]
  managed/generation/scan/scan.py → managed/generation/scan/pattern_file.py
- `CreditCheck` --uses--> `CreditLedger`  [INFERRED]
  orchestrator/limit/credit/check.py → orchestrator/limit/credit/ledger/ledger.py
- `LimitGate` --uses--> `MachineMeter`  [INFERRED]
  orchestrator/limit/gate.py → orchestrator/limit/machine/meter.py

## Import Cycles
- None detected.

## Communities (112 total, 97 thin omitted)

### Community 4 - "ScanReview"
Cohesion: 0.06
Nodes (3): ScanQuestionView, ScanReview, SafetyScan

### Community 11 - "OverrideFolder"
Cohesion: 0.10
Nodes (3): SEOverrideError, SEOverrideInvalid, OverrideFolder

### Community 12 - "ScanPatternFile"
Cohesion: 0.12
Nodes (4): SEScanPatternFileError, SEScanPatternFileUnparsable, SEScanPatternFileUnreadable, ScanPatternFile

### Community 17 - "journal_errors.py"
Cohesion: 0.13
Nodes (9): SEJournalError, SEJournalMissing, SEJournalPlanChanged, SEJournalPlanInvalid, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnknownTask, SEJournalUnreadable (+1 more)

### Community 20 - "graph_errors.py"
Cohesion: 0.14
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 35 - "SECreditError"
Cohesion: 0.20
Nodes (6): SECreditDelayError, SECreditError, SECreditFolderError, SECreditLockTimeoutError, SECreditShareAboveBudgetError, SECreditTimeoutError

### Community 41 - "generation_errors.py"
Cohesion: 0.23
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 42 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 43 - "SEAgentRunError"
Cohesion: 0.21
Nodes (4): SEAgentOutputUnreadable, SEAgentRunError, SEAgentTimeout, SEAgentUnavailable

### Community 47 - "SESettingsFileError"
Cohesion: 0.27
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 48 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 49 - "SEMergeError"
Cohesion: 0.27
Nodes (4): SEMergeBaseUnreadable, SEMergeBaseUnwritable, SEMergeChoicesInvalid, SEMergeError

### Community 50 - "handoff_errors.py"
Cohesion: 0.27
Nodes (4): SEHandoffCommittedError, SEHandoffError, SEHandoffMissingError, SEHandoffUnreadableError

### Community 52 - "worktree_errors.py"
Cohesion: 0.28
Nodes (3): SEWorktreeActionRefusedError, SEWorktreeError, SEWorktreeGitFailedError

### Community 58 - "patterns"
Cohesion: 0.33
Nodes (5): patterns, kind, name, pattern, what

## Knowledge Gaps
- **97 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CreditLedger` connect `CreditLedger` to `._decide`, `CreditCheck`, `.live_shares`, `Path`, `check.py`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `JournalRecorder` (e.g. with `JournalPlanDigest` and `JournalResumePlanner`) actually correct?**
  _`JournalRecorder` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `AgentRun` be split into smaller, more focused modules?**
  _Cohesion score 0.05647058823529412 - nodes in this community are weakly interconnected._
- **Why does `ThreeWayMerge` connect `ThreeWayMerge` to `typing`?**
  _High betweenness centrality (0.085) - this node is a cross-community bridge._
- **Should `Generation` be split into smaller, more focused modules?**
  _Cohesion score 0.08139534883720931 - nodes in this community are weakly interconnected._
- **Why does `JournalRecorder` connect `JournalRecorder` to `JournalStateFile`, `JournalResumePlanner`, `journal.py`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Should `SettingsFile` be split into smaller, more focused modules?**
  _Cohesion score 0.07505285412262157 - nodes in this community are weakly interconnected._