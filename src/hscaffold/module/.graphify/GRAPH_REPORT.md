# Graph Report - module

## Corpus Check
- 236 files · ~92,721 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2560 nodes · 4173 edges · 257 communities (23 shown, 234 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 119 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupStateFile
- InterviewRecordFile
- InterviewKeyCarrier
- SpecTemplateSet
- setup_errors.py
- ManagementToolStep
- MachineCheck
- LanguageStep
- Uninstall
- InterviewResume
- spec_errors.py
- .confirm
- AnswerRecorder
- SpecIdAllocator
- rule_errors.py
- interview/exception/interview_errors.py
- SpecPageCreation
- Doctor
- selection.py
- InterviewReportScreen
- UpgradeDiff
- Toolset
- RepositoryInit
- SpecFolder
- StepRender
- RuleIndexFile
- StepPerformer
- SetupPlan
- Upgrade
- RulePageFile
- EnforcementRegistryFile
- RuleText
- PackSet
- AiToolStep
- InterviewFile
- InitFlow
- SetupGeneration
- Interview
- FragmentFile
- lifecycle_errors.py
- LifecycleFlow
- ScopeRender
- RuleCheck
- setup/exception/interview_errors.py
- SetupSequence
- StepRun
- topics
- topics
- IdAllocationLock
- SpecPageNavigation
- GitHostStep
- PreviewScreen
- QuestionScreen
- RulesFlow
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
- .review
- RuleReportScreen
- RuleLayout
- SetupVerification
- SetupResume
- ModuleStep
- CoverageFile
- ProjectStep
- RegistryCheck
- SetupInterruption
- setup_state_file_errors.py
- CatalogFile
- InterviewReview
- SetupWizard
- PageBatchFile
- SpecKindCatalog
- DiagnosticPrinter
- FolderCheck
- SetupLaunch
- StepRunFactory
- PerformedStep
- InterviewReport
- WizardConfiguration
- RuleCheckFlow
- RuleSource
- setup_resume_errors.py
- InterviewSkillInstall
- kinds
- PageFileName
- SpecWriteTransaction
- PerformedStepFactory
- SummaryBuilder
- RuleEnforcement
- BackupFolder
- pack_set_errors.py
- setup_sequence_errors.py
- atomic_write_errors.py
- step_writer_errors.py
- templates
- hscaffold_exception
- RuleRender
- rows
- ResumeOutcome
- repository_init_errors.py
- setup_configuration_errors.py
- markers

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

## Communities (257 total, 234 thin omitted)

### Community 1 - "SetupStateFile"
Cohesion: 0.06
Nodes (3): AtomicWrite, SetupStateFile, StepWriter

### Community 6 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): PageTemplateSource, TemplateSectionCheck, SpecTemplateSet

### Community 9 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 10 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 11 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 16 - "spec_errors.py"
Cohesion: 0.08
Nodes (17): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+9 more)

### Community 20 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 21 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 47 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 51 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 54 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 55 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 67 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 82 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 98 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 101 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 108 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 109 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 110 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 111 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 112 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 115 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 130 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **234 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `folder/folder.py`, `.__init__`, `Doctor`, `StepRender`, `StepPerformer`, `SetupPlan`, `Upgrade`, `InitFlow`, `SetupGeneration`, `Interview`, `ScopeRender`, `SetupPreview`, `SetupReplay`, `UnattendedSummary`, `SetupVerification`, `SetupInterruption`, `InterviewSkillInstall`, `.__init__`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.062146892655367235 - nodes in this community are weakly interconnected._
- **Why does `StepPerformer` connect `StepPerformer` to `SetupStateFile`, `interruption.py`, `PackSet`, `PerformedStepFactory`, `SetupVerification`, `SetupGeneration`, `SetupInterruption`, `PerformedStep`, `Toolset`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `SetupStateFile` be split into smaller, more focused modules?**
  _Cohesion score 0.05576441102756892 - nodes in this community are weakly interconnected._
- **Why does `RuleIndexFile` connect `RuleIndexFile` to `RuleCreation`, `RuleSource`, `RuleText`, `pathlib`, `RuleEnforcement`, `.__init__`, `.__init__`, `RuleCheck`, `.__init__`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `folder/folder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08766233766233766 - nodes in this community are weakly interconnected._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._