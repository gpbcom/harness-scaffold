# Graph Report - modules

## Corpus Check
- 197 files · ~80,122 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2159 nodes · 3595 edges · 209 communities (23 shown, 186 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 141 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Doctor
- InterviewRecordFile
- SetupSequence
- Upgrade
- InterviewKeyCarrier
- ManagementToolStep
- RuleReportScreen
- setup_errors.py
- LanguageStep
- SummaryScreen
- AnswerRecorder
- ScopeRender
- rule_errors.py
- AtomicWrite
- interviews/exceptions/interview_errors.py
- SetupStateFile
- StepRender
- topic_selection.py
- UpgradeDiff
- RuleText
- AiToolStep
- RuleIndexFile
- InitFlow
- Toolset
- MachineCheck
- SetupPlan
- EnforcementRegistryFile
- InterviewResume
- SpecFolder
- PackSet
- InterviewFile
- ProjectStep
- SetupGeneration
- Interview
- InterviewReportScreen
- lifecycle_errors.py
- Uninstall
- RulePageFile
- RuleCheck
- topics
- topics
- setup/exceptions/interview_errors.py
- InterviewReport
- StepPerformer
- spec_errors.py
- GitHostStep
- QuestionScreen
- SetupPreview
- WelcomeScreen
- SetupWizard
- RuleCreation
- ProposalScan
- CompletionScreen
- setup_replay_errors.py
- SetupReplay
- WizardStep
- UnattendedSummary
- TemplateSectionCheck
- RuleEnforcement
- FragmentFile
- .review
- LifecycleFlow
- ModuleStep
- SpecTemplateSet
- CoverageFile
- RegistryCheck
- CatalogFile
- SetupInterruption
- InterviewReview
- setup_state_file_errors.py
- QuestionSource
- WizardConfiguration
- FolderCheck
- RepositoryInit
- setup_resume_errors.py
- SetupLaunch
- SummaryBuilder
- atomic_write_errors.py
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- templates
- hscaffold_exceptions
- rows
- repository_init_errors.py
- setup_verification_errors.py
- markers

## God Nodes (most connected - your core abstractions)
1. `Toolset` - 35 edges
2. `InterviewRecordFile` - 29 edges
3. `InitFlow` - 24 edges
4. `PackSet` - 24 edges
5. `StepPerformer` - 19 edges
6. `Uninstall` - 18 edges
7. `RuleIndexFile` - 18 edges
8. `Interview` - 18 edges
9. `SpecFolder` - 18 edges
10. `SetupStateFile` - 17 edges

## Surprising Connections (you probably didn't know these)
- `SpecFolder` --uses--> `BackupFolder`  [INFERRED]
  specs/folders/folder.py → lifecycle/backups/backup_folder.py
- `SpecFolder` --uses--> `PreviewScreen`  [INFERRED]
  specs/folders/folder.py → lifecycle/previews/preview_screen.py
- `SetupGeneration` --uses--> `Toolset`  [INFERRED]
  setup/generations/generation.py → lifecycle/toolsets/toolset.py
- `InitFlow` --uses--> `Toolset`  [INFERRED]
  setup/init_flows/init_flow.py → lifecycle/toolsets/toolset.py
- `SetupInterruption` --uses--> `Toolset`  [INFERRED]
  setup/interruptions/interruption.py → lifecycle/toolsets/toolset.py

## Import Cycles
- None detected.

## Communities (209 total, 186 thin omitted)

### Community 0 - "Doctor"
Cohesion: 0.05
Nodes (3): DiagnosticPrinter, Doctor, SetupVerification

### Community 2 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 3 - "Upgrade"
Cohesion: 0.05
Nodes (3): BackupFolder, PreviewScreen, Upgrade

### Community 7 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, ManagementToolStep, TokenCheck

### Community 8 - "RuleReportScreen"
Cohesion: 0.06
Nodes (3): RuleCheckFlow, RuleReportScreen, RulesFlow

### Community 9 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 18 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 20 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 42 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 46 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 47 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 48 - "setup/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 51 - "spec_errors.py"
Cohesion: 0.17
Nodes (7): SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecModuleOff, SESpecTemplateNoSection, SESpecTemplateSectionRemoved, SESpecTemplateSetUnreadable

### Community 61 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 77 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 83 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 88 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 89 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 90 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 91 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 92 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 96 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 105 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **186 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `Doctor`, `.__init__`, `.__init__`, `Upgrade`, `SetupPlan`, `UnattendedSummary`, `SetupGeneration`, `Interview`, `typing`, `SetupInterruption`, `ScopeRender`, `StepPerformer`, `StepRender`, `SetupPreview`, `InitFlow`, `SetupReplay`?**
  _High betweenness centrality (0.155) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `Doctor` be split into smaller, more focused modules?**
  _Cohesion score 0.05064935064935065 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `InterviewRecordFile`, `.__init__`, `InterviewResume`, `InterviewKeyCarrier`, `hscaffold_exceptions_enums`, `InterviewReview`, `QuestionSource`, `AnswerRecorder`, `InterviewReport`, `ScopeRender`, `ProposalScan`, `Toolset`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `InitFlow` connect `InitFlow` to `PackSet`, `ModuleStep`, `SetupGeneration`, `ManagementToolStep`, `ProjectStep`, `SetupInterruption`, `LanguageStep`, `SummaryScreen`, `WizardConfiguration`, `GitHostStep`, `init_flow.py`, `SetupLaunch`, `SetupPreview`, `SetupWizard`, `AiToolStep`, `Toolset`, `WizardStep`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._