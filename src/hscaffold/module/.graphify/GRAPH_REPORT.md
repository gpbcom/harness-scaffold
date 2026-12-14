# Graph Report - module

## Corpus Check
- 250 files · ~97,138 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2728 nodes · 4440 edges · 270 communities (26 shown, 244 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 123 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupStateFile
- InterviewRecordFile
- SetupSequence
- InterviewKeyCarrier
- CheckTouchedHook
- SpecTemplateSet
- AiToolStep
- setup_errors.py
- ManagementToolStep
- MachineCheck
- InterviewResume
- spec_errors.py
- .confirm
- AnswerRecorder
- SpecIdAllocator
- rule_errors.py
- interview/exception/interview_errors.py
- selection.py
- InterviewReportScreen
- UpgradeDiff
- HookSetFile
- RepositoryInit
- SpecFolder
- StepRender
- RuleIndexFile
- Doctor
- InitFlow
- FormatEditedHook
- Toolset
- GitHostStep
- RuleLayout
- SetupPlan
- Upgrade
- RulePageFile
- EnforcementRegistryFile
- LanguageStep
- RuleText
- PackSet
- InterviewFile
- ProjectStep
- SetupGeneration
- Interview
- SpecPageCreation
- FragmentFile
- HookEventReader
- lifecycle_errors.py
- Uninstall
- ScopeRender
- RuleCheck
- setup/exception/interview_errors.py
- topics
- topics
- IdAllocationLock
- SpecPageNavigation
- PreviewScreen
- QuestionScreen
- RulesFlow
- Hook
- WelcomeScreen
- SetupPreview
- SpecFolderContents
- RuleCreation
- ProposalScan
- setup_replay_errors.py
- SetupReplay
- StepPerformer
- CompletionScreen
- UnattendedSummary
- WizardStep
- ToolchainQuestion
- .review
- LifecycleFlow
- RuleReportScreen
- RuleSource
- SetupVerification
- ModuleStep
- CoverageFile
- RegistryCheck
- SetupInterruption
- CatalogFile
- InterviewReview
- PageBatchFile
- SpecKindCatalog
- DiagnosticPrinter
- HookFlow
- FolderCheck
- SetupLaunch
- SESetupStateFileError
- PerformedStep
- StepRun
- InterviewReport
- WizardConfiguration
- RuleCheckFlow
- setup_resume_errors.py
- InterviewSkillInstall
- kinds
- PageFileName
- SpecWriteTransaction
- PerformedStepFactory
- SummaryBuilder
- RuleEnforcement
- BackupFolder
- templates
- SEPackSetError
- SESetupSequenceError
- SEAtomicWriteError
- SEStepWriterError
- rows
- SESetupVerificationError
- SERepositoryInitError
- markers
- SESetupConfigurationError

## God Nodes (most connected - your core abstractions)
1. `Toolset` - 35 edges
2. `PackSet` - 26 edges
3. `InterviewRecordFile` - 24 edges
4. `SpecPageCreation` - 24 edges
5. `StepPerformer` - 20 edges
6. `SESpecError` - 19 edges
7. `Uninstall` - 18 edges
8. `InitFlow` - 17 edges
9. `SummaryBuilder` - 17 edges
10. `SERuleError` - 16 edges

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

## Communities (270 total, 244 thin omitted)

### Community 1 - "SetupStateFile"
Cohesion: 0.06
Nodes (3): AtomicWrite, SetupStateFile, StepWriter

### Community 4 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, StepRunFactory

### Community 7 - "CheckTouchedHook"
Cohesion: 0.06
Nodes (3): WorkerChange, FixRound, CheckTouchedHook

### Community 8 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): PageTemplateSource, TemplateSectionCheck, SpecTemplateSet

### Community 10 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 11 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 13 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 17 - "spec_errors.py"
Cohesion: 0.08
Nodes (17): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+9 more)

### Community 22 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 23 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 27 - "HookSetFile"
Cohesion: 0.11
Nodes (4): SEHookError, SEHookSetUnreadableError, SEHookUnknownError, HookSetFile

### Community 55 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 59 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 60 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 61 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 73 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 97 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 104 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 108 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 116 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 118 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 119 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 120 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 121 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 122 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 134 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **244 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `hscaffold_terminal_console_console`, `.__init__`, `.__init__`, `StepRender`, `Doctor`, `InitFlow`, `SetupPlan`, `Upgrade`, `SetupGeneration`, `Interview`, `ScopeRender`, `SetupPreview`, `SetupReplay`, `StepPerformer`, `UnattendedSummary`, `SetupVerification`, `SetupInterruption`, `InterviewSkillInstall`, `.__init__`, `.__init__`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.055178652193577565 - nodes in this community are weakly interconnected._
- **Why does `SpecPageCreation` connect `SpecPageCreation` to `logging`, `SpecFolderContents`, `SpecTemplateSet`, `.__init__`, `.create_all`, `PageFileName`, `SpecWriteTransaction`, `LifecycleFlow`, `SpecIdAllocator`, `PageBatchFile`, `SpecKindCatalog`, `IdAllocationLock`, `SpecPageNavigation`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `SetupStateFile` be split into smaller, more focused modules?**
  _Cohesion score 0.05576441102756892 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `interview.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Should `hscaffold_terminal_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.09610389610389611 - nodes in this community are weakly interconnected._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._