# Graph Report - modules

## Corpus Check
- 149 files · ~64,754 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1636 nodes · 2665 edges · 151 communities (18 shown, 133 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 77 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- WizardStep
- SetupWizard
- Upgrade
- Doctor
- setup_errors.py
- LanguageStep
- Uninstall
- .confirm
- AnswerRecorder
- ScopeRender
- SummaryBuilder
- ManagementToolStep
- AtomicWrite
- interviews/exceptions/interview_errors.py
- SetupStateFile
- StepRender
- topic_selection.py
- InterviewKeyCarrier
- UpgradeDiff
- InterviewRevisit
- LifecycleFlow
- MachineCheck
- SetupPlan
- InterviewResume
- InterviewFile
- Toolset
- ProjectStep
- Interview
- InterviewReportScreen
- lifecycle_errors.py
- topics
- topics
- setup/exceptions/interview_errors.py
- InterviewReport
- StepPerformer
- QuestionScreen
- WelcomeScreen
- ProposalScan
- CompletionScreen
- PackSet
- FragmentFile
- SetupVerification
- CoverageFile
- CatalogFile
- InterviewReview
- setup_state_file_errors.py
- QuestionSource
- SetupGeneration
- RepositoryInit
- setup_resume_errors.py
- hscaffold_exceptions
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- rows
- repository_init_errors.py
- setup_verification_errors.py
- markers

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 29 edges
2. `Toolset` - 27 edges
3. `Uninstall` - 18 edges
4. `Interview` - 18 edges
5. `StepPerformer` - 17 edges
6. `AnswerRecorder` - 16 edges
7. `SetupStateFile` - 16 edges
8. `SetupWizard` - 16 edges
9. `SEInterviewError` - 15 edges
10. `InterviewKeyCarrier` - 15 edges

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

## Communities (151 total, 133 thin omitted)

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 2 - "WizardStep"
Cohesion: 0.05
Nodes (3): GitHostStep, ModuleStep, WizardStep

### Community 3 - "SetupWizard"
Cohesion: 0.05
Nodes (3): AiToolStep, FolderCheck, SetupWizard

### Community 4 - "Upgrade"
Cohesion: 0.05
Nodes (3): BackupFolder, PreviewScreen, Upgrade

### Community 8 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 20 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 36 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 37 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 38 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 39 - "setup/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 52 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 58 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 59 - "hscaffold_exceptions"
Cohesion: 0.28
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 61 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 62 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 63 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 64 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 72 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **133 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `.__init__`, `Interview`, `.__init__`, `Upgrade`, `upgrade.py`, `Doctor`, `.__init__`, `.__init__`, `StepPerformer`, `ScopeRender`, `SetupVerification`, `StepRender`, `SetupGeneration`, `SetupPlan`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `InterviewRecordFile` (e.g. with `Interview` and `InterviewReport`) actually correct?**
  _`InterviewRecordFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `Interview`, `InterviewReport`, `interview.py`, `InterviewReview`, `InterviewRevisit`, `InterviewResume`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `Toolset`, `InterviewRecordFile`, `.__init__`, `InterviewReport`, `interview.py`, `ProposalScan`, `AnswerRecorder`, `ScopeRender`, `InterviewReview`, `QuestionSource`, `InterviewRevisit`, `InterviewResume`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Should `WizardStep` be split into smaller, more focused modules?**
  _Cohesion score 0.050980392156862744 - nodes in this community are weakly interconnected._