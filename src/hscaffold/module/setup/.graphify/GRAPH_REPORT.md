# Graph Report - setup

## Corpus Check
- 154 files · ~63,849 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1641 nodes · 2631 edges · 162 communities (17 shown, 145 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 88 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- SetupWizard
- setup_errors.py
- ManagementToolStep
- MachineCheck
- LanguageStep
- SetupReplay
- .confirm
- InterviewReview
- AnswerRecorder
- SetupStateFile
- StepRender
- interview/exception/interview_errors.py
- selection.py
- SESetupReplayError
- InterviewKeyCarrier
- InterviewReportScreen
- RepositoryInit
- SetupPlan
- InterviewRevisit
- GitHostStep
- InterviewResume
- .write
- InterviewFile
- InitFlow
- StepPerformer
- StepRun
- topics
- topics
- Interview
- SEInterviewError
- QuestionScreen
- .skill_files
- WelcomeScreen
- SetupVerification
- CompletionScreen
- PackSet
- ProposalScan
- FragmentFile
- SetupInterruption
- ModuleStep
- WizardStep
- CoverageFile
- SetupGeneration
- SetupPreview
- CatalogFile
- ProjectStep
- SESetupStateFileError
- PerformedStep
- QuestionSource
- WizardConfiguration
- setup_resume_errors.py
- UnattendedSummary
- PerformedStepFactory
- SummaryBuilder
- SEPackSetError
- SESetupSequenceError
- SEStepWriterError
- rows
- SESetupVerificationError
- SERepositoryInitError
- markers
- SESetupConfigurationError

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 29 edges
2. `PackSet` - 24 edges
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

## Communities (162 total, 145 thin omitted)

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): SetupSequence, StepRunFactory, ResumeOutcome, SetupResume

### Community 3 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 4 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 6 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 10 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 18 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 20 - "SESetupReplayError"
Cohesion: 0.08
Nodes (7): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError, RegistryCheck

### Community 36 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 37 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 39 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 57 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 61 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 67 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 68 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 69 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 71 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 79 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **145 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InitFlow` connect `InitFlow` to `SetupWizard`, `ManagementToolStep`, `LanguageStep`, `SetupReplay`, `.confirm`, `.__init__`, `PackSet`, `GitHostStep`, `SetupInterruption`, `ModuleStep`, `WizardStep`, `SetupGeneration`, `SetupPreview`, `ProjectStep`, `flow.py`, `WizardConfiguration`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `InterviewRecordFile` (e.g. with `Interview` and `InterviewReport`) actually correct?**
  _`InterviewRecordFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `PackSet` connect `PackSet` to `InitFlow`, `StepPerformer`, `hscaffold_core_terminal_output_console_console`, `.__init__`, `.__init__`, `SetupReplay`, `.__init__`, `SetupInterruption`, `.__init__`, `.__init__`, `SetupGeneration`, `SESetupReplayError`, `SetupPreview`, `SetupPlan`, `UnattendedSummary`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05176470588235294 - nodes in this community are weakly interconnected._
- **Why does `StepPerformer` connect `StepPerformer` to `PerformedStepFactory`, `.__init__`, `interruption.py`, `SetupVerification`, `PackSet`, `SetupInterruption`, `StepRender`, `SetupGeneration`, `PerformedStep`, `.write`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Should `SetupWizard` be split into smaller, more focused modules?**
  _Cohesion score 0.06659619450317125 - nodes in this community are weakly interconnected._