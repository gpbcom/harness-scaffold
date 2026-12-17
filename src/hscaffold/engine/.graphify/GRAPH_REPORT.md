# Graph Report - engine

## Corpus Check
- 89 files · ~30,206 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1125 nodes · 1695 edges · 98 communities (12 shown, 86 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- JournalRecorder
- OverrideFolder
- AgentRun
- Generation
- SafetyScan
- SettingsFile
- HandoffFile
- WorktreeFolder
- TaskGraph
- generation_errors.py
- JournalResumePlanner
- ThreeWayMerge
- GitGuard
- ManifestFile
- FixedCommand
- TemplateRenderer
- journal_errors.py
- graph_errors.py
- ToolFolder
- MergeBaseFolder
- DriftCheck
- MachineMeter
- AgentRunRequestBuilder
- GitIgnoreFile
- CreditLedger
- CreditCheck
- SEManifestFileError
- SECreditError
- SEAgentRunError
- ProgressReporter
- SESettingsFileError
- SETemplateError
- SEMergeError
- ProgressSource
- SEScanPatternFileError
- LimitGate
- hscaffold_core_exception
- patterns
- SEProgressError

## God Nodes (most connected - your core abstractions)
1. `JournalRecorder` - 30 edges
2. `OverrideFolder` - 26 edges
3. `AgentRun` - 20 edges
4. `SafetyScan` - 19 edges
5. `CreditLedger` - 19 edges
6. `SettingsFile` - 17 edges
7. `CreditCheck` - 16 edges
8. `HandoffFile` - 16 edges
9. `WorktreeFolder` - 16 edges
10. `Generation` - 15 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  managed/generation/generation.py → managed/file/manifest/manifest.py
- `Generation` --uses--> `SafetyScan`  [INFERRED]
  managed/generation/generation.py → managed/generation/scan/scan.py
- `CreditCheck` --uses--> `CreditLedger`  [INFERRED]
  orchestrator/limit/credit/check.py → orchestrator/limit/credit/ledger/ledger.py
- `LimitGate` --uses--> `MachineMeter`  [INFERRED]
  orchestrator/limit/gate.py → orchestrator/limit/machine/meter.py
- `ProgressReporter` --uses--> `MachineMeter`  [INFERRED]
  orchestrator/run/progress/progress.py → orchestrator/limit/machine/meter.py

## Import Cycles
- None detected.

## Communities (98 total, 86 thin omitted)

### Community 1 - "OverrideFolder"
Cohesion: 0.05
Nodes (3): SEOverrideError, SEOverrideInvalid, OverrideFolder

### Community 9 - "generation_errors.py"
Cohesion: 0.09
Nodes (11): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders, SEWorktreeActionRefusedError, SEWorktreeError, SEHandoffCommittedError (+3 more)

### Community 17 - "journal_errors.py"
Cohesion: 0.13
Nodes (9): SEJournalError, SEJournalMissing, SEJournalPlanChanged, SEJournalPlanInvalid, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnknownTask, SEJournalUnreadable (+1 more)

### Community 19 - "graph_errors.py"
Cohesion: 0.14
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 35 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 36 - "SECreditError"
Cohesion: 0.23
Nodes (5): SECreditDelayError, SECreditError, SECreditFolderError, SECreditShareAboveBudgetError, SECreditTimeoutError

### Community 37 - "SEAgentRunError"
Cohesion: 0.21
Nodes (4): SEAgentOutputUnreadable, SEAgentRunError, SEAgentTimeout, SEAgentUnavailable

### Community 41 - "SESettingsFileError"
Cohesion: 0.27
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 42 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 43 - "SEMergeError"
Cohesion: 0.27
Nodes (4): SEMergeBaseUnreadable, SEMergeBaseUnwritable, SEMergeChoicesInvalid, SEMergeError

### Community 45 - "SEScanPatternFileError"
Cohesion: 0.32
Nodes (3): SEScanPatternFileError, SEScanPatternFileUnparsable, SEScanPatternFileUnreadable

### Community 49 - "patterns"
Cohesion: 0.33
Nodes (5): patterns, kind, name, pattern, what

## Knowledge Gaps
- **86 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JournalRecorder` connect `JournalRecorder` to `JournalResumePlanner`, `journal.py`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Should `JournalRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.06646825396825397 - nodes in this community are weakly interconnected._
- **Why does `SettingsFile` connect `SettingsFile` to `pathlib`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Should `OverrideFolder` be split into smaller, more focused modules?**
  _Cohesion score 0.05478750640040963 - nodes in this community are weakly interconnected._
- **Why does `HandoffFile` connect `HandoffFile` to `handoff.py`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Should `AgentRun` be split into smaller, more focused modules?**
  _Cohesion score 0.05647058823529412 - nodes in this community are weakly interconnected._
- **Should `Generation` be split into smaller, more focused modules?**
  _Cohesion score 0.08139534883720931 - nodes in this community are weakly interconnected._