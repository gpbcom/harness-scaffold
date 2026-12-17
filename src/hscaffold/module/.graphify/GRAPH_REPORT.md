# Graph Report - module

## Corpus Check
- 314 files · ~124,962 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3625 nodes · 5971 edges · 336 communities (24 shown, 312 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 164 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupStateFile
- Upgrade
- InterviewRecordFile
- SpecDocument
- Doctor
- AiToolStep
- setup_errors.py
- ManagementToolStep
- SpecTree
- HookEventReader
- spec_errors.py
- ticket_errors.py
- .confirm
- SpecTemplateSet
- rule_errors.py
- SpecIdAllocator
- AnswerRecorder
- Uninstall
- interview/exception/interview_errors.py
- SpecIdCheck
- SpecFolder
- RuleIndexFile
- selection.py
- InterviewReportScreen
- SpecPageCreation
- TicketPlanning
- UpgradeDiff
- touched.py
- Toolset
- RepositoryInit
- TicketPlanFile
- CommandOutputReader
- StepRender
- InterviewRevisit
- Roadmap
- EnforcerCommandRun
- InitFlow
- InterviewKeyCarrier
- FormatEditedHook
- UpgradeMerge
- RuleText
- PlaceholderFile
- GitHostStep
- MachineCheck
- RuleCheck
- RuleProof
- MachineProbe
- SetupPlan
- PlannerFacts
- CheckTouchedHook
- RulePageFile
- EnforcementRegistryFile
- InterviewResume
- LanguageStep
- SpecLinkCheck
- SpecItemIndex
- EnforcerJudge
- RuleDefinitionFile
- PackSet
- InterviewReview
- TicketProgressFile
- InterviewFile
- ProjectStep
- QuestionSource
- RuleReportScreen
- SetupGeneration
- Interview
- SpecNavigationCheck
- TicketOpening
- FragmentFile
- lifecycle_errors.py
- LifecycleFlow
- ScopeRender
- RuleLayout
- setup/exception/interview_errors.py
- StepPerformer
- StepRun
- topics
- topics
- InterviewReport
- IdAllocationLock
- SpecKindCatalog
- SpecPageNavigation
- WorkerChange
- PreviewScreen
- QuestionScreen
- RulesFlow
- HookFlow
- WelcomeScreen
- SetupPreview
- SpecCheckReport
- SpecFolderContents
- PlanPage
- TicketAgent
- RuleCreation
- RuleRender
- ProposalScan
- SetupReplay
- SetupSequence
- InterviewSkillInstall
- CompletionScreen
- UnattendedSummary
- WizardStep
- ToolchainQuestion
- SpecSectionCheck
- .review
- .__init__
- SetupVerification
- SetupResume
- ModuleStep
- TicketFlow
- PlanApprovalGate
- CoverageFile
- FixRound
- SetupInterruption
- StepRunFactory
- CatalogFile
- SpecFlow
- PageBatchFile
- TicketCheck
- PlanArrangement
- TicketHolding
- FolderCheck
- SetupLaunch
- SESetupReplayError
- SESetupStateFileError
- PerformedStep
- WizardConfiguration
- StructuralCheck
- PageTemplateSource
- PlanScreen
- RuleCheckFlow
- RuleSource
- RegistryCheck
- kinds
- kinds
- PageFileName
- SpecWriteTransaction
- SESetupResumeError
- PerformedStepFactory
- SummaryBuilder
- BackupFolder
- pack_set_errors.py
- setup_sequence_errors.py
- templates
- SEAtomicWriteError
- SEStepWriterError
- rows
- ResumeOutcome
- SESetupVerificationError
- SERepositoryInitError
- markers
- SESetupConfigurationError

## God Nodes (most connected - your core abstractions)
1. `SpecDocument` - 57 edges
2. `SpecTree` - 43 edges
3. `Toolset` - 37 edges
4. `PackSet` - 26 edges
5. `InterviewRecordFile` - 24 edges
6. `SpecPageCreation` - 22 edges
7. `TicketPlanFile` - 22 edges
8. `SESpecError` - 21 edges
9. `Upgrade` - 20 edges
10. `StepPerformer` - 20 edges

## Surprising Connections (you probably didn't know these)
- `SpecFolder` --uses--> `BackupFolder`  [INFERRED]
  spec/folder/folder.py → lifecycle/backup/folder.py
- `SetupVerification` --uses--> `Doctor`  [INFERRED]
  setup/check/verification/verification.py → lifecycle/doctor/doctor.py
- `SpecFolder` --uses--> `PreviewScreen`  [INFERRED]
  spec/folder/folder.py → lifecycle/preview/screen.py
- `SetupVerification` --uses--> `Toolset`  [INFERRED]
  setup/check/verification/verification.py → lifecycle/toolset/toolset.py
- `InitFlow` --uses--> `Toolset`  [INFERRED]
  setup/flow/init/flow.py → lifecycle/toolset/toolset.py

## Import Cycles
- None detected.

## Communities (336 total, 312 thin omitted)

### Community 3 - "SetupStateFile"
Cohesion: 0.06
Nodes (3): AtomicWrite, SetupStateFile, StepWriter

### Community 9 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 11 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 13 - "HookEventReader"
Cohesion: 0.06
Nodes (6): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError, HookEventReader, HookSetFile

### Community 15 - "spec_errors.py"
Cohesion: 0.07
Nodes (19): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable (+11 more)

### Community 17 - "ticket_errors.py"
Cohesion: 0.08
Nodes (18): SETicketAgentAnswerInvalid, SETicketCheckFailed, SETicketConfigRefused, SETicketError, SETicketIdInvalid, SETicketItemUnknown, SETicketModuleOff, SETicketPlaceholderMissing (+10 more)

### Community 20 - "rule_errors.py"
Cohesion: 0.09
Nodes (16): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError (+8 more)

### Community 27 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 81 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 85 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 88 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 89 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 137 - "SESetupReplayError"
Cohesion: 0.18
Nodes (5): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError

### Community 138 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 147 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 148 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 151 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 158 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 159 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 160 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 163 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 164 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 165 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 174 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **312 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `Upgrade`, `Doctor`, `folder/folder.py`, `.__init__`, `.__init__`, `StepRender`, `InitFlow`, `SetupPlan`, `SetupGeneration`, `Interview`, `ScopeRender`, `StepPerformer`, `SetupPreview`, `TicketAgent`, `SetupReplay`, `InterviewSkillInstall`, `UnattendedSummary`, `SetupVerification`, `SetupInterruption`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `StructuralCheck` and `SpecFlowchartCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.06436487638533675 - nodes in this community are weakly interconnected._
- **Why does `SpecDocument` connect `SpecDocument` to `logging`, `SpecLinkCheck`, `SpecTree`, `StructuralCheck`, `SpecNavigationCheck`, `.__init__`, `SpecSectionCheck`, `SpecIdCheck`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.06564364876385337 - nodes in this community are weakly interconnected._
- **Why does `Upgrade` connect `Upgrade` to `hscaffold_terminal_console_console`, `UpgradeDiff`, `Toolset`, `LifecycleFlow`, `ScopeRender`, `BackupFolder`, `PreviewScreen`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Should `hscaffold_terminal_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.06605222734254992 - nodes in this community are weakly interconnected._