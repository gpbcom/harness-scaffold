# Graph Report - modules

## Corpus Check
- 137 files · ~57,537 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1448 nodes · 2305 edges · 136 communities (18 shown, 118 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 58 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupSequence
- WizardStep
- Upgrade
- Interview
- setup/exceptions/interview_errors.py
- Doctor
- LanguageStep
- Uninstall
- .confirm
- InterviewRecordFile
- AnswerRecorder
- SummaryBuilder
- InterviewFile
- ManagementToolStep
- AtomicWrite
- SetupStateFile
- topic_selection.py
- UpgradeDiff
- AiToolStep
- StepRender
- LifecycleFlow
- setup_errors.py
- MachineCheck
- SetupPlan
- InterviewAnswers
- ProjectStep
- lifecycle_errors.py
- ScopeRender
- topics
- topics
- interviews/exceptions/interview_errors.py
- StepPerformer
- QuestionScreen
- Toolset
- CompletionScreen
- PackSet
- SetupVerification
- setup_state_file_errors.py
- WelcomeScreen
- SetupGeneration
- InterviewSkillInstall
- RepositoryInit
- setup_resume_errors.py
- SetupWizard
- FolderCheck
- atomic_write_errors.py
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- hscaffold_exceptions
- hscaffold_exceptions_enums
- rows
- markers

## God Nodes (most connected - your core abstractions)
1. `Toolset` - 27 edges
2. `Uninstall` - 18 edges
3. `StepPerformer` - 17 edges
4. `InterviewRecordFile` - 16 edges
5. `SetupStateFile` - 16 edges
6. `SetupWizard` - 16 edges
7. `WizardStep` - 15 edges
8. `Doctor` - 14 edges
9. `Upgrade` - 14 edges
10. `AnswerRecorder` - 14 edges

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

## Communities (136 total, 118 thin omitted)

### Community 0 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 2 - "WizardStep"
Cohesion: 0.05
Nodes (3): GitHostStep, ModuleStep, WizardStep

### Community 3 - "Upgrade"
Cohesion: 0.05
Nodes (3): BackupFolder, PreviewScreen, Upgrade

### Community 4 - "Interview"
Cohesion: 0.05
Nodes (3): Interview, ProposalScan, QuestionSource

### Community 5 - "setup/exceptions/interview_errors.py"
Cohesion: 0.06
Nodes (9): CatalogFile, SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch (+1 more)

### Community 26 - "setup_errors.py"
Cohesion: 0.13
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 31 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 33 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 34 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 35 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 43 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 49 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 52 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 53 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 54 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 55 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 58 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 61 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **118 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `ScopeRender`, `upgrade.py`, `.__init__`, `Upgrade`, `Interview`, `StepPerformer`, `Doctor`, `.__init__`, `.__init__`, `SetupVerification`, `SetupPlan`, `SetupGeneration`, `InterviewSkillInstall`, `StepRender`, `.__init__`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05101327742837177 - nodes in this community are weakly interconnected._
- **Why does `Upgrade` connect `Upgrade` to `ScopeRender`, `upgrade.py`, `Toolset`, `UpgradeDiff`, `LifecycleFlow`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08974358974358974 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `Upgrade`, `LifecycleFlow`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `WizardStep` be split into smaller, more focused modules?**
  _Cohesion score 0.050980392156862744 - nodes in this community are weakly interconnected._