# Graph Report - setup

## Corpus Check
- 154 files · ~63,955 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1643 nodes · 2640 edges · 151 communities (19 shown, 132 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 89 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- StepPerformer
- SetupSequence
- SetupWizard
- setup_errors.py
- ManagementToolStep
- MachineCheck
- LanguageStep
- SetupReplay
- .confirm
- InterviewReview
- SetupInterruption
- AnswerRecorder
- SetupStateFile
- StepRender
- interview/exception/interview_errors.py
- SummaryBuilder
- selection.py
- InterviewKeyCarrier
- InterviewReportScreen
- RepositoryInit
- SetupPlan
- InterviewRevisit
- InterviewResume
- PackSet
- .write
- InterviewFile
- InitFlow
- Interview
- ProjectStep
- exception/interview_errors.py
- FragmentFile
- SetupPreview
- topics
- topics
- GitHostStep
- .__init__
- QuestionScreen
- .skill_files
- WelcomeScreen
- SetupVerification
- CompletionScreen
- setup_replay_errors.py
- ProposalScan
- ModuleStep
- WizardStep
- CoverageFile
- setup_state_file_errors.py
- RegistryCheck
- CatalogFile
- QuestionSource
- WizardConfiguration
- setup_resume_errors.py
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- hscaffold_core_exception
- rows
- repository_init_errors.py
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

## Communities (151 total, 132 thin omitted)

### Community 2 - "StepPerformer"
Cohesion: 0.06
Nodes (4): SetupGeneration, StepPerformer, PerformedStepFactory, PerformedStep

### Community 3 - "SetupSequence"
Cohesion: 0.05
Nodes (3): SetupSequence, StepRunFactory, StepRun

### Community 5 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 6 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 8 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 11 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 16 - "SetupInterruption"
Cohesion: 0.08
Nodes (3): ResumeOutcome, SetupInterruption, SetupResume

### Community 20 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 36 - "exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 39 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 40 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 48 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 53 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 59 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 60 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 61 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 62 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 65 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 72 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **132 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InitFlow` connect `InitFlow` to `StepPerformer`, `ProjectStep`, `SetupWizard`, `SetupPreview`, `.__init__`, `ManagementToolStep`, `GitHostStep`, `LanguageStep`, `SetupReplay`, `.confirm`, `SetupInterruption`, `ModuleStep`, `WizardStep`, `WizardConfiguration`, `flow.py`, `PackSet`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `InterviewRecordFile` (e.g. with `Interview` and `InterviewReport`) actually correct?**
  _`InterviewRecordFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `PackSet` connect `PackSet` to `.__init__`, `InitFlow`, `StepPerformer`, `.__init__`, `SetupPreview`, `hscaffold_core_terminal_output_console_console`, `.__init__`, `SetupReplay`, `.__init__`, `SetupInterruption`, `StepRender`, `RegistryCheck`, `SetupPlan`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `PackSet` (e.g. with `SetupGeneration` and `SetupPlan`) actually correct?**
  _`PackSet` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.07918367346938776 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `Interview`, `hscaffold_core_exception_enums`, `InterviewReview`, `InterviewRevisit`, `InterviewResume`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._