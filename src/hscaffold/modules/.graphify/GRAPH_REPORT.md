# Graph Report - modules

## Corpus Check
- 161 files · ~67,144 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1732 nodes · 2835 edges · 166 communities (20 shown, 146 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 93 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AnswerRecorder
- InterviewRecordFile
- SetupSequence
- WizardStep
- SummaryScreen
- Upgrade
- Doctor
- ManagementToolStep
- setup_errors.py
- LanguageStep
- Uninstall
- SummaryBuilder
- AtomicWrite
- interviews/exceptions/interview_errors.py
- SetupStateFile
- topic_selection.py
- InterviewKeyCarrier
- UpgradeDiff
- Toolset
- AiToolStep
- StepRender
- LifecycleFlow
- SetupPlan
- InterviewResume
- InterviewFile
- ProjectStep
- Interview
- InterviewReportScreen
- lifecycle_errors.py
- ScopeRender
- topics
- topics
- setup/exceptions/interview_errors.py
- InterviewReport
- StepPerformer
- QuestionScreen
- MachineCheck
- ProposalScan
- CompletionScreen
- InterviewSkillInstall
- PackSet
- setup_replay_errors.py
- FragmentFile
- SetupVerification
- CoverageFile
- RegistryCheck
- CatalogFile
- InterviewReview
- setup_state_file_errors.py
- QuestionSource
- FolderCheck
- WelcomeScreen
- SetupGeneration
- RepositoryInit
- setup_resume_errors.py
- SetupWizard
- SetupLaunch
- atomic_write_errors.py
- pack_set_errors.py
- SetupReplay
- setup_sequence_errors.py
- step_writer_errors.py
- hscaffold_exceptions
- rows
- setup_verification_errors.py
- markers

## God Nodes (most connected - your core abstractions)
1. `Toolset` - 30 edges
2. `InterviewRecordFile` - 29 edges
3. `PackSet` - 19 edges
4. `Uninstall` - 18 edges
5. `Interview` - 18 edges
6. `StepPerformer` - 17 edges
7. `SetupWizard` - 17 edges
8. `AnswerRecorder` - 16 edges
9. `SetupStateFile` - 16 edges
10. `SEInterviewError` - 15 edges

## Surprising Connections (you probably didn't know these)
- `SetupVerification` --uses--> `Doctor`  [INFERRED]
  setup/verifications/verification.py → lifecycle/doctors/doctor.py
- `SetupGeneration` --uses--> `Toolset`  [INFERRED]
  setup/generations/generation.py → lifecycle/toolsets/toolset.py
- `Interview` --uses--> `Toolset`  [INFERRED]
  setup/interviews/interview.py → lifecycle/toolsets/toolset.py
- `InterviewSkillInstall` --uses--> `Toolset`  [INFERRED]
  setup/interviews/skills/interview_skill_install.py → lifecycle/toolsets/toolset.py
- `StepPerformer` --uses--> `Toolset`  [INFERRED]
  setup/performers/performer.py → lifecycle/toolsets/toolset.py

## Import Cycles
- None detected.

## Communities (166 total, 146 thin omitted)

### Community 2 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 3 - "WizardStep"
Cohesion: 0.05
Nodes (3): GitHostStep, ModuleStep, WizardStep

### Community 5 - "SummaryScreen"
Cohesion: 0.06
Nodes (3): SummaryConfirmation, SummaryScreen, UnattendedSummary

### Community 6 - "Upgrade"
Cohesion: 0.05
Nodes (3): BackupFolder, PreviewScreen, Upgrade

### Community 9 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, ManagementToolStep, TokenCheck

### Community 10 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 17 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 34 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 36 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 37 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 38 - "setup/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 48 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 56 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 62 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 65 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 66 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 68 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 69 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 71 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 80 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **146 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `Interview`, `ScopeRender`, `upgrade.py`, `SetupReplay`, `Upgrade`, `Doctor`, `StepPerformer`, `.__init__`, `.__init__`, `SummaryScreen`, `SetupPlan`, `InterviewSkillInstall`, `.__init__`, `SetupVerification`, `StepRender`, `SetupGeneration`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `AnswerRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.06429070580013976 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `Interview`, `AnswerRecorder`, `InterviewReport`, `hscaffold_exceptions_enums`, `InterviewReview`, `InterviewResume`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `AnswerRecorder`, `InterviewRecordFile`, `InterviewReport`, `.__init__`, `hscaffold_exceptions_enums`, `ProposalScan`, `InterviewSkillInstall`, `Toolset`, `InterviewReview`, `QuestionSource`, `InterviewResume`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._