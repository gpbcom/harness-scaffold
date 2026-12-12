# Graph Report - module

## Corpus Check
- 214 files · ~82,525 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2266 nodes · 3694 edges · 227 communities (21 shown, 206 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 105 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95529a80`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- SetupInterruption
- InterviewRecordFile
- Uninstall
- InterviewKeyCarrier
- setup_errors.py
- ManagementToolStep
- MachineCheck
- LanguageStep
- .confirm
- AnswerRecorder
- rule_errors.py
- AtomicWrite
- SetupStateFile
- interview/exception/interview_errors.py
- SummaryBuilder
- StepRender
- selection.py
- Upgrade
- SetupReplay
- InterviewReportScreen
- UpgradeDiff
- RepositoryInit
- SpecFolder
- Doctor
- RuleIndexFile
- RuleText
- RulePageFile
- EnforcementRegistryFile
- InterviewResume
- InterviewReview
- AiToolStep
- InterviewFile
- RuleReportScreen
- InitFlow
- Interview
- FragmentFile
- lifecycle_errors.py
- LifecycleFlow
- ScopeRender
- RuleCheck
- setup/exception/interview_errors.py
- StepRunFactory
- SetupSequence
- StepPerformer
- StepRun
- topics
- topics
- spec_errors.py
- GitHostStep
- QuestionScreen
- RulesFlow
- WelcomeScreen
- SetupPreview
- Toolset
- RuleCreation
- ProposalScan
- setup_replay_errors.py
- PackSet
- InterviewSkillInstall
- CompletionScreen
- UnattendedSummary
- WizardStep
- RuleEnforcement
- .review
- SetupVerification
- ModuleStep
- SpecTemplateSet
- CoverageFile
- ProjectStep
- RegistryCheck
- SetupGeneration
- setup_state_file_errors.py
- CatalogFile
- SetupWizard
- DiagnosticPrinter
- QuestionSource
- FolderCheck
- PerformedStep
- InterviewReport
- WizardConfiguration
- RuleCheckFlow
- setup_resume_errors.py
- TemplateSectionCheck
- PerformedStepFactory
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
4. `StepPerformer` - 21 edges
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

## Communities (227 total, 206 thin omitted)

### Community 2 - "SetupInterruption"
Cohesion: 0.05
Nodes (4): SetupInterruption, ResumeOutcome, SetupResume, SetupPlan

### Community 6 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 7 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 9 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 15 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 18 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 43 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 47 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 52 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 53 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 54 - "spec_errors.py"
Cohesion: 0.17
Nodes (7): SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecModuleOff, SESpecTemplateNoSection, SESpecTemplateSectionRemoved, SESpecTemplateSetUnreadable

### Community 63 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 78 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 88 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 92 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 93 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 94 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 95 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 96 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 98 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 110 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **206 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `hscaffold_model_config_harness_config_config`, `SetupInterruption`, `StepRender`, `Upgrade`, `SetupReplay`, `Doctor`, `InitFlow`, `Interview`, `ScopeRender`, `StepPerformer`, `SetupPreview`, `InterviewSkillInstall`, `UnattendedSummary`, `SetupVerification`, `SetupGeneration`, `.__init__`, `.__init__`, `.__init__`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.057512797350195724 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `hscaffold_terminal_console_console`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `hscaffold_model_config_harness_config_config` be split into smaller, more focused modules?**
  _Cohesion score 0.06504494976203067 - nodes in this community are weakly interconnected._
- **Why does `SetupStateFile` connect `SetupStateFile` to `AtomicWrite`, `interruption.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Should `SetupInterruption` be split into smaller, more focused modules?**
  _Cohesion score 0.05380852550663871 - nodes in this community are weakly interconnected._