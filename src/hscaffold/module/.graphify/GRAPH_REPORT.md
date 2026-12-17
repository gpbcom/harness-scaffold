# Graph Report - module

## Corpus Check
- 303 files · ~121,694 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3540 nodes · 5795 edges · 347 communities (25 shown, 322 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 149 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RuleRender
- SpecDocument
- CheckTouchedHook
- setup_errors.py
- ManagementToolStep
- spec_errors.py
- LanguageStep
- ticket_errors.py
- ScopeRender
- InterviewResume
- SetupReplay
- .confirm
- rule_errors.py
- SpecIdAllocator
- SpecTree
- AnswerRecorder
- interview/exception/interview_errors.py
- Roadmap
- TicketPlanFile
- RuleIndexFile
- SpecIdCheck
- selection.py
- SetupStateFile
- InterviewReportScreen
- SpecPageCreation
- RepositoryInit
- EnforcementRegistryFile
- InterviewRevisit
- Doctor
- LifecycleFlow
- EnforcerCommandRun
- InitFlow
- SummaryBuilder
- InterviewKeyCarrier
- SpecFolder
- FormatEditedHook
- AiToolStep
- TicketProgressFile
- GitHostStep
- UpgradeDiff
- MachineCheck
- RuleCheck
- .__init__
- CommandOutputReader
- RuleProof
- RulePageFile
- MachineProbe
- SetupPlan
- InterviewRecordFile
- PlannerFacts
- TicketPlanning
- Uninstall
- SpecItemIndex
- EnforcerJudge
- InterviewReview
- WizardStep
- SpecCheck
- InterviewFile
- MergeScreen
- ProjectStep
- RuleReportScreen
- HookSetFile
- Interview
- SetupWizard
- SpecNavigationCheck
- FragmentFile
- lifecycle_errors.py
- setup/exception/interview_errors.py
- StepPerformer
- SetupPreview
- topics
- topics
- InterviewReport
- SpecPageNavigation
- TicketAgent
- PreviewScreen
- QuestionScreen
- RulesFlow
- Hook
- WelcomeScreen
- SpecCheckReport
- SpecFolderContents
- PlanPage
- HookEventReader
- UpgradeMerge
- RuleCreation
- ProposalScan
- CompletionScreen
- PackSet
- SetupSequence
- .write
- setup_replay_errors.py
- SpecSectionCheck
- TemplateSectionCheck
- TicketOpening
- .review
- TicketTemplate
- RuleEnforcement
- SetupInterruption
- SetupResume
- ModuleStep
- SpecTemplateSet
- TicketFlow
- PlanApprovalGate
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
- SESetupStateFileError
- PerformedStep
- StepRun
- WizardConfiguration
- StructuralCheck
- PageTemplateSource
- PlanScreen
- Upgrade
- RuleCheckFlow
- UnattendedSummary
- kinds
- PageFileName
- kinds
- SEHookError
- SetupVerification
- PerformedStepFactory
- SESetupResumeError
- BackupFolder
- step_writer_errors.py
- templates
- SEPackSetError
- SESetupSequenceError
- rows
- ResumeOutcome
- setup_verification_errors.py
- setup_configuration_errors.py
- SERepositoryInitError
- markers

## God Nodes (most connected - your core abstractions)
1. `SpecDocument` - 57 edges
2. `SpecTree` - 42 edges
3. `InterviewRecordFile` - 29 edges
4. `SESpecError` - 21 edges
5. `TicketPlanFile` - 21 edges
6. `InitFlow` - 20 edges
7. `SETicketError` - 20 edges
8. `Upgrade` - 19 edges
9. `RuleIndexFile` - 19 edges
10. `Uninstall` - 18 edges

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

## Communities (347 total, 322 thin omitted)

### Community 4 - "RuleRender"
Cohesion: 0.06
Nodes (3): RuleRender, RuleSource, StepRender

### Community 6 - "CheckTouchedHook"
Cohesion: 0.06
Nodes (3): WorkerChange, CheckTouchedHook, FixRound

### Community 7 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 9 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 11 - "spec_errors.py"
Cohesion: 0.07
Nodes (19): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable (+11 more)

### Community 13 - "ticket_errors.py"
Cohesion: 0.08
Nodes (18): SETicketAgentAnswerInvalid, SETicketCheckFailed, SETicketConfigRefused, SETicketError, SETicketIdInvalid, SETicketItemUnknown, SETicketModuleOff, SETicketPlaceholderMissing (+10 more)

### Community 17 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 19 - "rule_errors.py"
Cohesion: 0.09
Nodes (16): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError (+8 more)

### Community 23 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 77 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 78 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 81 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 82 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 103 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 134 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 145 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 147 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 149 - "SEHookError"
Cohesion: 0.22
Nodes (4): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError

### Community 152 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 154 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 155 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 160 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 161 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 163 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 177 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **322 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CommandOutputReader` connect `CommandOutputReader` to `EnforcerJudge`, `typing`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `SpecFlowchartCheck` and `SpecNavigationCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.05257312106627175 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `LifecycleFlow`, `.__init__`, `PreviewScreen`, `BackupFolder`, `.uninstall`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `hscaffold_core_terminal_output_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.06164383561643835 - nodes in this community are weakly interconnected._
- **Why does `SpecDocument` connect `SpecDocument` to `logging`, `SpecSectionCheck`, `StructuralCheck`, `SpecNavigationCheck`, `.__init__`, `SpecTree`, `SpecIdCheck`, `.add`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.07163461538461538 - nodes in this community are weakly interconnected._