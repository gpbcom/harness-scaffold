# Graph Report - setup

## Corpus Check
- 154 files · ~63,956 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1643 nodes · 2640 edges · 161 communities (17 shown, 144 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 89 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupStateFile
- InterviewRecordFile
- SetupWizard
- setup_errors.py
- ManagementToolStep
- MachineCheck
- LanguageStep
- SetupReplay
- InterviewResume
- .confirm
- InterviewReview
- AnswerRecorder
- StepRender
- interview/exception/interview_errors.py
- selection.py
- InterviewKeyCarrier
- InterviewReportScreen
- RepositoryInit
- SetupPlan
- InterviewRevisit
- PackSet
- .write
- InterviewFile
- InitFlow
- exception/interview_errors.py
- StepPerformer
- StepRun
- SetupPreview
- SummaryBuilder
- topics
- topics
- GitHostStep
- QuestionScreen
- WelcomeScreen
- SetupVerification
- CompletionScreen
- setup_replay_errors.py
- ProposalScan
- FragmentFile
- SetupInterruption
- ModuleStep
- WizardStep
- CoverageFile
- SetupGeneration
- setup_state_file_errors.py
- RegistryCheck
- CatalogFile
- ProjectStep
- StepRunFactory
- WizardConfiguration
- setup_resume_errors.py
- UnattendedSummary
- .skill_files
- PerformedStepFactory
- Interview
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- hscaffold_core_exception
- rows
- repository_init_errors.py
- PerformedStep
- setup_configuration_errors.py
- markers

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 29 edges
2. `PackSet` - 27 edges
3. `InitFlow` - 23 edges
4. `StepPerformer` - 20 edges
5. `SummaryBuilder` - 17 edges
6. `WizardStep` - 17 edges
7. `SetupWizard` - 17 edges
8. `SetupStateFile` - 16 edges
9. `AnswerRecorder` - 16 edges
10. `Interview` - 16 edges

## Surprising Connections (you probably didn't know these)
- `SetupReplay` --uses--> `CredentialScan`  [INFERRED]
  init/replay/replay.py → check/credential/credential.py
- `SetupWizard` --uses--> `FolderCheck`  [INFERRED]
  wizard/wizard.py → check/folder/folder.py
- `SetupWizard` --uses--> `MachineCheck`  [INFERRED]
  wizard/wizard.py → check/machine/machine.py
- `StepPerformer` --uses--> `SetupVerification`  [INFERRED]
  generation/step/performer/performer.py → check/verification/verification.py
- `InitFlow` --uses--> `SetupGeneration`  [INFERRED]
  init/flow.py → generation/generation.py

## Import Cycles
- None detected.

## Communities (161 total, 144 thin omitted)

### Community 0 - "SetupStateFile"
Cohesion: 0.05
Nodes (4): SetupSequence, SetupStateFile, ResumeOutcome, SetupResume

### Community 4 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 5 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 7 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 10 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 18 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 30 - "exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 35 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 36 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 42 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 50 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 58 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 63 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 64 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 65 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 69 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 79 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **144 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InitFlow` connect `InitFlow` to `SetupPreview`, `SetupWizard`, `GitHostStep`, `ManagementToolStep`, `LanguageStep`, `SetupReplay`, `.__init__`, `SetupInterruption`, `.confirm`, `ModuleStep`, `WizardStep`, `SetupGeneration`, `ProjectStep`, `WizardConfiguration`, `flow.py`, `PackSet`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `InterviewRecordFile` (e.g. with `Interview` and `InterviewReport`) actually correct?**
  _`InterviewRecordFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `SetupStateFile` be split into smaller, more focused modules?**
  _Cohesion score 0.051203277009728626 - nodes in this community are weakly interconnected._
- **Why does `PackSet` connect `PackSet` to `SetupPreview`, `.__init__`, `hscaffold_core_terminal_output_console_console`, `.__init__`, `SetupReplay`, `SetupInterruption`, `.__init__`, `SetupGeneration`, `StepRender`, `.__init__`, `RegistryCheck`, `SetupPlan`, `UnattendedSummary`, `InitFlow`, `StepPerformer`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `PackSet` (e.g. with `SetupGeneration` and `SetupPlan`) actually correct?**
  _`PackSet` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `hscaffold_core_exception_enums`, `InterviewResume`, `InterviewReview`, `InterviewRevisit`, `Interview`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._