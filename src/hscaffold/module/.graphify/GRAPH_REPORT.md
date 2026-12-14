# Graph Report - module

## Corpus Check
- 230 files · ~90,436 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2502 nodes · 4079 edges · 246 communities (23 shown, 223 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 116 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupStateFile
- InterviewRecordFile
- InterviewKeyCarrier
- SpecTemplateSet
- setup_errors.py
- Doctor
- ManagementToolStep
- MachineCheck
- LanguageStep
- Uninstall
- spec_errors.py
- .confirm
- AnswerRecorder
- SpecIdAllocator
- ScopeRender
- rule_errors.py
- SpecFolder
- interview/exception/interview_errors.py
- StepRender
- selection.py
- Upgrade
- InterviewReportScreen
- UpgradeDiff
- RepositoryInit
- RuleIndexFile
- LifecycleFlow
- Toolset
- RuleText
- SetupPlan
- RulePageFile
- EnforcementRegistryFile
- InterviewResume
- PackSet
- InterviewReview
- AiToolStep
- InterviewFile
- RuleReportScreen
- InitFlow
- SetupGeneration
- Interview
- SpecPageCreation
- RuleCheck
- SetupSequence
- StepPerformer
- StepRun
- topics
- topics
- IdAllocationLock
- SpecPageNavigation
- GitHostStep
- SELifecycleError
- PreviewScreen
- QuestionScreen
- RulesFlow
- SEInterviewError
- WelcomeScreen
- SpecFolderContents
- RuleCreation
- ProposalScan
- SetupReplay
- CompletionScreen
- UnattendedSummary
- WizardStep
- RuleEnforcement
- FragmentFile
- .review
- SetupVerification
- SetupResume
- SummaryBuilder
- ModuleStep
- CoverageFile
- ProjectStep
- SetupInterruption
- CatalogFile
- SetupPreview
- SetupWizard
- PageBatchFile
- SpecKindCatalog
- QuestionSource
- FolderCheck
- SetupLaunch
- SESetupReplayError
- StepRunFactory
- SESetupStateFileError
- PerformedStep
- InterviewReport
- WizardConfiguration
- RuleCheckFlow
- RegistryCheck
- setup_resume_errors.py
- kinds
- PageFileName
- SpecWriteTransaction
- PerformedStepFactory
- BackupFolder
- pack_set_errors.py
- templates
- SESetupSequenceError
- SEAtomicWriteError
- SEStepWriterError
- rows
- ResumeOutcome
- SESetupVerificationError
- SERepositoryInitError
- markers
- SESetupConfigurationError

## God Nodes (most connected - your core abstractions)
1. `Toolset` - 35 edges
2. `PackSet` - 24 edges
3. `InterviewRecordFile` - 24 edges
4. `SpecPageCreation` - 24 edges
5. `StepPerformer` - 21 edges
6. `SESpecError` - 19 edges
7. `Uninstall` - 18 edges
8. `RuleIndexFile` - 18 edges
9. `InitFlow` - 17 edges
10. `SummaryBuilder` - 17 edges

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

## Communities (246 total, 223 thin omitted)

### Community 0 - "SetupStateFile"
Cohesion: 0.06
Nodes (3): AtomicWrite, SetupStateFile, StepWriter

### Community 5 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): PageTemplateSource, TemplateSectionCheck, SpecTemplateSet

### Community 6 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 8 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 9 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 14 - "spec_errors.py"
Cohesion: 0.08
Nodes (17): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+9 more)

### Community 21 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 23 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 55 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 56 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 60 - "SELifecycleError"
Cohesion: 0.13
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 64 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 91 - "SESetupReplayError"
Cohesion: 0.18
Nodes (5): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError

### Community 93 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 99 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 101 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 108 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 109 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 110 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 111 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 112 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 113 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 125 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **223 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `SetupReplay`, `SetupPlan`, `Doctor`, `UnattendedSummary`, `.__init__`, `SetupVerification`, `InitFlow`, `hscaffold_model_config_harness_config_config`, `SetupGeneration`, `SetupInterruption`, `.__init__`, `ScopeRender`, `StepPerformer`, `Interview`, `.__init__`, `StepRender`, `SetupPreview`, `Upgrade`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Should `SetupStateFile` be split into smaller, more focused modules?**
  _Cohesion score 0.05576441102756892 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `interview.py`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.07811447811447811 - nodes in this community are weakly interconnected._
- **Why does `SetupStateFile` connect `SetupStateFile` to `interruption.py`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Should `hscaffold_terminal_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.10448979591836735 - nodes in this community are weakly interconnected._