# Graph Report - module

## Corpus Check
- 202 files · ~80,124 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2164 nodes · 3555 edges · 215 communities (20 shown, 195 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 101 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- InterviewKeyCarrier
- Doctor
- ManagementToolStep
- setup_errors.py
- LanguageStep
- Uninstall
- .confirm
- AnswerRecorder
- SpecTemplateSet
- ScopeRender
- rule_errors.py
- AtomicWrite
- SpecFolder
- SetupStateFile
- interview/exception/interview_errors.py
- StepRender
- selection.py
- Upgrade
- InterviewReportScreen
- UpgradeDiff
- RuleText
- RuleIndexFile
- LifecycleFlow
- Toolset
- MachineCheck
- SetupPlan
- EnforcementRegistryFile
- InterviewResume
- AiToolStep
- PackSet
- InterviewReview
- InterviewFile
- InitFlow
- Interview
- FragmentFile
- lifecycle_errors.py
- RuleCheck
- RulePageFile
- setup/exception/interview_errors.py
- StepPerformer
- topics
- topics
- spec_errors.py
- GitHostStep
- PreviewScreen
- QuestionScreen
- RulesFlow
- WelcomeScreen
- SetupPreview
- RuleCreation
- ProposalScan
- setup_replay_errors.py
- SetupReplay
- CompletionScreen
- UnattendedSummary
- WizardStep
- .review
- RuleReportScreen
- SetupVerification
- ModuleStep
- CoverageFile
- ProjectStep
- RegistryCheck
- SetupInterruption
- SetupGeneration
- setup_state_file_errors.py
- CatalogFile
- QuestionSource
- FolderCheck
- InterviewReport
- WizardConfiguration
- RuleCheckFlow
- setup_resume_errors.py
- RepositoryInit
- SetupWizard
- SetupLaunch
- SummaryBuilder
- RuleEnforcement
- BackupFolder
- pack_set_errors.py
- setup_sequence_errors.py
- atomic_write_errors.py
- step_writer_errors.py
- templates
- hscaffold_exception
- rows
- repository_init_errors.py
- setup_configuration_errors.py
- markers

## God Nodes (most connected - your core abstractions)
1. `Toolset` - 35 edges
2. `PackSet` - 24 edges
3. `InterviewRecordFile` - 24 edges
4. `StepPerformer` - 19 edges
5. `Uninstall` - 18 edges
6. `RuleIndexFile` - 18 edges
7. `InitFlow` - 17 edges
8. `SummaryBuilder` - 17 edges
9. `SERuleError` - 16 edges
10. `AnswerRecorder` - 16 edges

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

## Communities (215 total, 195 thin omitted)

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 5 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 6 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 18 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 22 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 45 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 48 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 50 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 51 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 52 - "spec_errors.py"
Cohesion: 0.17
Nodes (7): SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecModuleOff, SESpecTemplateNoSection, SESpecTemplateSectionRemoved, SESpecTemplateSetUnreadable

### Community 61 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 75 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 82 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 91 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 92 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 93 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 94 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 95 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 97 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 108 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **195 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `UnattendedSummary`, `SetupPlan`, `Doctor`, `SetupVerification`, `.__init__`, `.__init__`, `folder/folder.py`, `SetupInterruption`, `InitFlow`, `SetupGeneration`, `.__init__`, `Interview`, `ScopeRender`, `StepPerformer`, `StepRender`, `Upgrade`, `SetupPreview`, `SetupReplay`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `hscaffold_exception_enums`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._
- **Why does `SetupStateFile` connect `SetupStateFile` to `AtomicWrite`, `interruption.py`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Should `InterviewKeyCarrier` be split into smaller, more focused modules?**
  _Cohesion score 0.06294326241134751 - nodes in this community are weakly interconnected._