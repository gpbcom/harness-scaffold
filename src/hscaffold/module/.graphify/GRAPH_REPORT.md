# Graph Report - module

## Corpus Check
- 303 files · ~121,761 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3529 nodes · 5798 edges · 341 communities (24 shown, 317 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 149 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- InterviewKeyCarrier
- SpecTree
- CheckTouchedHook
- setup_errors.py
- ManagementToolStep
- SpecDocument
- spec_errors.py
- ScopeRender
- InterviewResume
- SetupReplay
- .confirm
- SpecTemplateSet
- ticket_errors.py
- AnswerRecorder
- SpecIdAllocator
- SummaryBuilder
- rule_errors.py
- interview/exception/interview_errors.py
- Roadmap
- TicketPlanFile
- StepRender
- AiToolStep
- selection.py
- SetupStateFile
- InterviewReportScreen
- SpecPageCreation
- StructuralCheck
- RepositoryInit
- SetupPlan
- RuleIndexFile
- Doctor
- EnforcerCommandRun
- InitFlow
- TicketOpening
- SpecFolder
- TicketProgressFile
- GitHostStep
- HookEventReader
- UpgradeDiff
- MachineCheck
- RuleCheck
- CommandOutputReader
- RuleProof
- RulePageFile
- MachineProbe
- InterviewRecordFile
- PlannerFacts
- TicketPlanning
- Uninstall
- EnforcementRegistryFile
- LanguageStep
- ToolchainQuestion
- SpecItemIndex
- EnforcerJudge
- RuleRender
- InterviewReview
- WizardStep
- SpecCheck
- PlanApprovalGate
- PackSet
- InterviewFile
- MergeScreen
- ProjectStep
- RuleReportScreen
- .write
- Interview
- SetupWizard
- SpecNavigationCheck
- FormatEditedHook
- LifecycleFlow
- RuleDefinitionFile
- StepPerformer
- StepRun
- SetupPreview
- topics
- topics
- InterviewReport
- SpecFlowchartCheck
- SpecPageNavigation
- TicketFlow
- TicketAgent
- SELifecycleError
- PreviewScreen
- QuestionScreen
- RulesFlow
- SEInterviewError
- .__init__
- WelcomeScreen
- SpecCheckReport
- SpecFolderContents
- PlanPage
- UpgradeMerge
- RuleCreation
- ProposalScan
- CompletionScreen
- SetupSequence
- SpecSectionCheck
- FragmentFile
- .review
- RuleEnforcement
- HookSetFile
- RuleSource
- SESetupReplayError
- SetupInterruption
- SetupResume
- ModuleStep
- TicketTemplate
- CoverageFile
- RegistryCheck
- SetupGeneration
- StepRunFactory
- CatalogFile
- SpecFlow
- PageBatchFile
- SpecKindCatalog
- TicketCheck
- PlanArrangement
- TicketHolding
- DiagnosticPrinter
- HookFlow
- Hook
- SESetupStateFileError
- PerformedStep
- WizardConfiguration
- PageTemplateSource
- PlanScreen
- Upgrade
- RuleCheckFlow
- kinds
- PageFileName
- kinds
- SetupVerification
- PerformedStepFactory
- SESetupResumeError
- BackupFolder
- setup_sequence_errors.py
- templates
- SEHookError
- SEPackSetError
- SEStepWriterError
- rows
- ResumeOutcome
- SESetupVerificationError
- markers
- SESetupConfigurationError
- SETicketPlanStale

## God Nodes (most connected - your core abstractions)
1. `SpecDocument` - 57 edges
2. `SpecTree` - 42 edges
3. `InterviewRecordFile` - 29 edges
4. `TicketPlanFile` - 21 edges
5. `InitFlow` - 20 edges
6. `SESpecError` - 20 edges
7. `Upgrade` - 19 edges
8. `RuleIndexFile` - 19 edges
9. `PackSet` - 19 edges
10. `SETicketError` - 19 edges

## Surprising Connections (you probably didn't know these)
- `SpecFolder` --uses--> `BackupFolder`  [INFERRED]
  spec/folder/folder.py → lifecycle/backup/backup.py
- `SetupVerification` --uses--> `Doctor`  [INFERRED]
  setup/check/verification/verification.py → lifecycle/doctor/doctor.py
- `SpecFolder` --uses--> `UpgradeDiff`  [INFERRED]
  spec/folder/folder.py → lifecycle/upgrade/diff/diff.py
- `SpecFolder` --uses--> `PreviewScreen`  [INFERRED]
  spec/folder/folder.py → lifecycle/upgrade/preview/preview.py
- `SpecFlow` --inherits--> `LifecycleFlow`  [EXTRACTED]
  spec/flow.py → lifecycle/flow.py

## Import Cycles
- None detected.

## Communities (341 total, 317 thin omitted)

### Community 7 - "CheckTouchedHook"
Cohesion: 0.06
Nodes (3): WorkerChange, CheckTouchedHook, FixRound

### Community 9 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 10 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 14 - "spec_errors.py"
Cohesion: 0.08
Nodes (18): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+10 more)

### Community 17 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 20 - "ticket_errors.py"
Cohesion: 0.09
Nodes (16): SETicketAgentAnswerInvalid, SETicketCheckFailed, SETicketConfigRefused, SETicketError, SETicketIdInvalid, SETicketItemUnknown, SETicketModuleOff, SETicketPlanApproved (+8 more)

### Community 24 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 25 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 83 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 84 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 90 - "SELifecycleError"
Cohesion: 0.13
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 94 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 113 - "SESetupReplayError"
Cohesion: 0.15
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 134 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 142 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 145 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 148 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 150 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 151 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 157 - "SEHookError"
Cohesion: 0.29
Nodes (3): SEHookError, SEHookSetUnreadableError, SEHookUnknownError

### Community 158 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 160 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 161 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 170 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **317 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CommandOutputReader` connect `CommandOutputReader` to `.__init__`, `.__init__`, `typing`, `EnforcerJudge`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `SpecFlowchartCheck` and `SpecNavigationCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.0629399585921325 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `.__init__`, `LifecycleFlow`, `BackupFolder`, `.uninstall`, `PreviewScreen`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `hscaffold_core_terminal_output_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.05755693581780538 - nodes in this community are weakly interconnected._
- **Why does `SpecDocument` connect `SpecDocument` to `logging`, `StructuralCheck`, `SpecTree`, `._blank`, `SpecSectionCheck`, `.__init__`, `SpecNavigationCheck`, `._ranges`, `SpecFlowchartCheck`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.07211538461538461 - nodes in this community are weakly interconnected._