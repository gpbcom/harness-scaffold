# Graph Report - module

## Corpus Check
- 263 files · ~103,385 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2932 nodes · 4785 edges · 272 communities (24 shown, 248 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 127 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Upgrade
- InterviewRecordFile
- SetupSequence
- InterviewKeyCarrier
- Doctor
- SpecTemplateSet
- SESetupError
- ManagementToolStep
- HookEventReader
- LanguageStep
- StepRun
- spec_errors.py
- .confirm
- ScopeRender
- rule_errors.py
- AnswerRecorder
- SpecIdAllocator
- AtomicWrite
- SpecFolder
- SetupStateFile
- interview/exception/interview_errors.py
- Uninstall
- RuleIndexFile
- touched.py
- selection.py
- InterviewReportScreen
- UpgradeDiff
- RuleText
- RepositoryInit
- CommandOutputReader
- StepRender
- EnforcerCommandRun
- FormatEditedHook
- Toolset
- UpgradeMerge
- MachineCheck
- RuleCheck
- RuleProof
- RuleRender
- MachineProbe
- SetupPlan
- CheckTouchedHook
- EnforcementRegistryFile
- InterviewResume
- EnforcerJudge
- RuleDefinitionFile
- PackSet
- InterviewReview
- AiToolStep
- InterviewFile
- RuleReportScreen
- InitFlow
- SetupGeneration
- Interview
- SpecPageCreation
- LifecycleFlow
- RulePageFile
- StepPerformer
- topics
- topics
- IdAllocationLock
- SpecPageNavigation
- GitHostStep
- WorkerChange
- SELifecycleError
- PreviewScreen
- QuestionScreen
- RulesFlow
- HookFlow
- SEInterviewError
- WelcomeScreen
- SetupPreview
- SpecFolderContents
- RuleCreation
- ProposalScan
- setup_replay_errors.py
- SetupReplay
- CompletionScreen
- UnattendedSummary
- WizardStep
- FragmentFile
- .review
- .__init__
- RuleLayout
- SetupVerification
- ModuleStep
- CoverageFile
- ProjectStep
- FixRound
- RegistryCheck
- SetupInterruption
- setup_state_file_errors.py
- CatalogFile
- SetupWizard
- PageBatchFile
- SpecKindCatalog
- QuestionSource
- FolderCheck
- SetupLaunch
- InterviewReport
- WizardConfiguration
- RuleCheckFlow
- RuleSource
- setup_resume_errors.py
- kinds
- PageFileName
- SpecWriteTransaction
- SummaryBuilder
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
5. `Upgrade` - 20 edges
6. `StepPerformer` - 20 edges
7. `RuleText` - 19 edges
8. `SESpecError` - 19 edges
9. `Uninstall` - 18 edges
10. `SERuleError` - 18 edges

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

## Communities (272 total, 248 thin omitted)

### Community 6 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, StepRunFactory

### Community 9 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): PageTemplateSource, TemplateSectionCheck, SpecTemplateSet

### Community 10 - "SESetupError"
Cohesion: 0.06
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 11 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 13 - "HookEventReader"
Cohesion: 0.06
Nodes (6): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError, HookEventReader, HookSetFile

### Community 16 - "StepRun"
Cohesion: 0.06
Nodes (3): PerformedStepFactory, PerformedStep, StepRun

### Community 17 - "spec_errors.py"
Cohesion: 0.08
Nodes (17): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+9 more)

### Community 20 - "rule_errors.py"
Cohesion: 0.09
Nodes (16): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError (+8 more)

### Community 27 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 66 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 67 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 72 - "SELifecycleError"
Cohesion: 0.13
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 77 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 83 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 99 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 112 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 115 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 121 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 123 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 124 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 125 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 126 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 127 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 138 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **248 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `StepPerformer`, `SetupInterruption`, `Upgrade`, `.__init__`, `.__init__`, `StepRender`, `Doctor`, `SetupGeneration`, `RuleRender`, `SetupPlan`, `SetupPreview`, `ScopeRender`, `SetupReplay`, `UnattendedSummary`, `folder/folder.py`, `InitFlow`, `SetupVerification`, `Interview`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.06720321931589537 - nodes in this community are weakly interconnected._
- **Why does `Upgrade` connect `Upgrade` to `hscaffold_terminal_console_console`, `UpgradeDiff`, `PreviewScreen`, `Toolset`, `ScopeRender`, `BackupFolder`, `LifecycleFlow`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Should `hscaffold_terminal_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.06512890094979647 - nodes in this community are weakly interconnected._
- **Why does `SpecPageCreation` connect `SpecPageCreation` to `logging`, `IdAllocationLock`, `SpecPageNavigation`, `PageBatchFile`, `SpecKindCatalog`, `SpecTemplateSet`, `.__init__`, `SpecFolderContents`, `.create_all`, `PageFileName`, `SpecWriteTransaction`, `SpecIdAllocator`, `LifecycleFlow`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.05961426066627703 - nodes in this community are weakly interconnected._
- **Should `Upgrade` be split into smaller, more focused modules?**
  _Cohesion score 0.05387205387205387 - nodes in this community are weakly interconnected._