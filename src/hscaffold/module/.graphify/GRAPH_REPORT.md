# Graph Report - module

## Corpus Check
- 303 files · ~121,690 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3525 nodes · 5793 edges · 341 communities (24 shown, 317 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 149 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewKeyCarrier
- SpecTree
- CheckTouchedHook
- SESetupError
- ManagementToolStep
- SpecDocument
- spec_errors.py
- ScopeRender
- InterviewResume
- SetupReplay
- ticket_errors.py
- .confirm
- SpecTemplateSet
- AnswerRecorder
- SpecIdAllocator
- SummaryBuilder
- rule_errors.py
- interview/exception/interview_errors.py
- Roadmap
- TicketPlanFile
- StepRender
- AiToolStep
- Doctor
- hook/check/check.py
- selection.py
- SetupStateFile
- InterviewReportScreen
- SpecPageCreation
- StructuralCheck
- RepositoryInit
- RuleIndexFile
- SpecFolder
- LifecycleFlow
- EnforcerCommandRun
- InitFlow
- FormatEditedHook
- SetupSequence
- TicketProgressFile
- GitHostStep
- MachineCheck
- RuleCheck
- CommandOutputReader
- RuleProof
- RulePageFile
- MachineProbe
- SetupPlan
- InterviewRecordFile
- PlannerFacts
- TicketPlanning
- SetupResume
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
- PackSet
- InterviewFile
- MergeScreen
- ProjectStep
- RuleReportScreen
- HookSetFile
- .write
- Interview
- SetupWizard
- SpecNavigationCheck
- RuleDefinitionFile
- StepPerformer
- StepRun
- SetupPreview
- topics
- topics
- InterviewReport
- SpecFlowchartCheck
- SpecPageNavigation
- TicketAgent
- UpgradeDiff
- PreviewScreen
- QuestionScreen
- RulesFlow
- HookFlow
- SEInterviewError
- .__init__
- WelcomeScreen
- SpecCheckReport
- SpecFolderContents
- PlanPage
- HookEventReader
- lifecycle_errors.py
- UpgradeMerge
- RuleCreation
- ProposalScan
- CompletionScreen
- SpecSectionCheck
- TicketOpening
- FragmentFile
- .review
- RuleEnforcement
- RuleSource
- SESetupReplayError
- SetupInterruption
- ModuleStep
- TicketTemplate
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
- SESetupStateFileError
- PerformedStep
- WizardConfiguration
- PageTemplateSource
- PlanScreen
- Upgrade
- RuleCheckFlow
- setup_resume_errors.py
- kinds
- PageFileName
- kinds
- SEHookError
- SetupVerification
- PerformedStepFactory
- BackupFolder
- step_writer_errors.py
- templates
- SEPackSetError
- SESetupSequenceError
- rows
- SESetupVerificationError
- SERepositoryInitError
- markers
- SESetupConfigurationError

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

### Community 5 - "CheckTouchedHook"
Cohesion: 0.06
Nodes (3): WorkerChange, CheckTouchedHook, FixRound

### Community 8 - "SESetupError"
Cohesion: 0.06
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 9 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 12 - "spec_errors.py"
Cohesion: 0.08
Nodes (18): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+10 more)

### Community 15 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 16 - "ticket_errors.py"
Cohesion: 0.08
Nodes (17): SETicketAgentAnswerInvalid, SETicketCheckFailed, SETicketConfigRefused, SETicketError, SETicketIdInvalid, SETicketItemUnknown, SETicketModuleOff, SETicketPlanApproved (+9 more)

### Community 24 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 26 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 84 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 85 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 95 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 102 - "lifecycle_errors.py"
Cohesion: 0.20
Nodes (6): SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 115 - "SESetupReplayError"
Cohesion: 0.15
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 137 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 145 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 146 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 149 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 151 - "SEHookError"
Cohesion: 0.22
Nodes (4): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError

### Community 156 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 157 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 162 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 163 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 164 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 172 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **317 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CommandOutputReader` connect `CommandOutputReader` to `EnforcerJudge`, `.__init__`, `.__init__`, `hscaffold_core_file_text_text`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `SpecFlowchartCheck` and `SpecNavigationCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold_core_terminal_output_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.061971830985915494 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `LifecycleFlow`, `.__init__`, `BackupFolder`, `PreviewScreen`, `.uninstall`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.06293706293706294 - nodes in this community are weakly interconnected._
- **Why does `TicketPlanFile` connect `TicketPlanFile` to `.approved`, `PlanArrangement`, `planning.py`, `PlanScreen`, `.__init__`, `PlanApprovalGate`, `TicketPlanning`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10106382978723404 - nodes in this community are weakly interconnected._