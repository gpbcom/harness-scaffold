# Graph Report - module

## Corpus Check
- 236 files · ~92,328 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2554 nodes · 4164 edges · 255 communities (21 shown, 234 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 119 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- InterviewKeyCarrier
- SpecTemplateSet
- setup_errors.py
- Doctor
- MachineCheck
- LanguageStep
- InterviewResume
- spec_errors.py
- .confirm
- InterviewReview
- AnswerRecorder
- SpecIdAllocator
- rule_errors.py
- AtomicWrite
- SetupStateFile
- interview/exception/interview_errors.py
- SummaryBuilder
- SpecPageCreation
- selection.py
- InterviewReportScreen
- UpgradeDiff
- RepositoryInit
- SpecFolder
- StepRender
- RuleIndexFile
- SetupPlan
- RuleText
- SetupResume
- Upgrade
- RulePageFile
- EnforcementRegistryFile
- AiToolStep
- InterviewFile
- ManagementToolStep
- RuleReportScreen
- PackSet
- InitFlow
- Interview
- FragmentFile
- Uninstall
- ScopeRender
- RuleCheck
- RuleLayout
- setup/exception/interview_errors.py
- StepRunFactory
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
- WelcomeScreen
- SetupPreview
- SpecFolderContents
- Toolset
- RuleCreation
- RuleRender
- ProposalScan
- InterviewSkillInstall
- CompletionScreen
- UnattendedSummary
- WizardStep
- RuleEnforcement
- .review
- LifecycleFlow
- SetupVerification
- SESetupReplayError
- ModuleStep
- CoverageFile
- ProjectStep
- RegistryCheck
- SetupInterruption
- SetupGeneration
- setup_state_file_errors.py
- CatalogFile
- SetupWizard
- PageBatchFile
- SpecKindCatalog
- FolderCheck
- SetupLaunch
- PerformedStep
- WizardConfiguration
- RuleCheckFlow
- RuleSource
- CredentialScan
- TokenCheck
- kinds
- PageFileName
- SpecWriteTransaction
- SESetupResumeError
- PerformedStepFactory
- BackupFolder
- SetupReplay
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
5. `RuleIndexFile` - 20 edges
6. `StepPerformer` - 20 edges
7. `SESpecError` - 19 edges
8. `Uninstall` - 18 edges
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

## Communities (255 total, 234 thin omitted)

### Community 3 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): PageTemplateSource, TemplateSectionCheck, SpecTemplateSet

### Community 4 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 8 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 12 - "spec_errors.py"
Cohesion: 0.08
Nodes (17): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+9 more)

### Community 20 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 24 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 54 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 59 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 60 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 64 - "SELifecycleError"
Cohesion: 0.13
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 83 - "SESetupReplayError"
Cohesion: 0.15
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 90 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 104 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 108 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 112 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 114 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 115 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 116 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 117 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 118 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 128 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **234 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `Doctor`, `.__init__`, `hscaffold_model_config_harness_config_config`, `.__init__`, `StepRender`, `SetupPlan`, `Upgrade`, `InitFlow`, `Interview`, `ScopeRender`, `StepPerformer`, `SetupPreview`, `InterviewSkillInstall`, `UnattendedSummary`, `SetupVerification`, `SetupInterruption`, `SetupGeneration`, `SetupReplay`, `.__init__`, `.__init__`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `RuleIndexFile` connect `RuleIndexFile` to `RuleText`, `RuleSource`, `RuleCreation`, `PackSet`, `RuleEnforcement`, `pathlib`, `RuleCheck`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `hscaffold_terminal_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.09879336349924585 - nodes in this community are weakly interconnected._
- **Why does `SetupPlan` connect `SetupPlan` to `Toolset`, `PackSet`, `hscaffold_model_config_harness_config_config`, `SetupInterruption`, `SetupGeneration`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `InterviewKeyCarrier` be split into smaller, more focused modules?**
  _Cohesion score 0.06294326241134751 - nodes in this community are weakly interconnected._
- **Should `SpecTemplateSet` be split into smaller, more focused modules?**
  _Cohesion score 0.051207729468599035 - nodes in this community are weakly interconnected._