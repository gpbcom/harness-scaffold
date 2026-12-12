# Graph Report - setup

## Corpus Check
- 162 files · ~64,372 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1667 nodes · 2648 edges · 163 communities (19 shown, 144 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 73 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95529a80`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- WizardStep
- AiToolStep
- setup_errors.py
- ManagementToolStep
- MachineCheck
- LanguageStep
- SetupReplay
- .confirm
- InitFlow
- AnswerRecorder
- AtomicWrite
- SetupStateFile
- interview/exception/interview_errors.py
- StepRender
- selection.py
- InterviewKeyCarrier
- SetupPlan
- RepositoryInit
- InterviewRevisit
- InterviewResume
- InterviewFile
- InterviewReportScreen
- ProjectStep
- exception/interview_errors.py
- FragmentFile
- StepPerformer
- StepRun
- topics
- topics
- Interview
- InterviewReport
- SummaryBuilder
- QuestionScreen
- .skill_files
- WelcomeScreen
- SetupVerification
- setup_replay_errors.py
- PackSet
- ProposalScan
- CompletionScreen
- SetupInterruption
- RegistryCheck
- CoverageFile
- SetupGeneration
- setup_state_file_errors.py
- CatalogFile
- InterviewReview
- SetupPreview
- PerformedStep
- QuestionSource
- setup_resume_errors.py
- UnattendedSummary
- PerformedStepFactory
- pack_set_errors.py
- setup_sequence_errors.py
- atomic_write_errors.py
- step_writer_errors.py
- hscaffold_exception
- rows
- repository_init_errors.py
- setup_configuration_errors.py
- markers

## God Nodes (most connected - your core abstractions)
1. `PackSet` - 24 edges
2. `InterviewRecordFile` - 24 edges
3. `StepPerformer` - 20 edges
4. `InitFlow` - 17 edges
5. `SetupStateFile` - 17 edges
6. `SummaryBuilder` - 17 edges
7. `AnswerRecorder` - 16 edges
8. `WizardStep` - 16 edges
9. `InterviewKeyCarrier` - 15 edges
10. `SEInterviewError` - 15 edges

## Surprising Connections (you probably didn't know these)
- `SetupReplay` --uses--> `CredentialScan`  [INFERRED]
  flow/replay/replay.py → check/credential/scan.py
- `SetupWizard` --uses--> `FolderCheck`  [INFERRED]
  wizard/wizard.py → check/folder/check.py
- `RegistryCheck` --uses--> `PackSet`  [INFERRED]
  check/registry/check.py → generation/pack/set.py
- `RegistryCheck` --uses--> `SummaryBuilder`  [INFERRED]
  check/registry/check.py → summary/builder.py
- `StepPerformer` --uses--> `SetupVerification`  [INFERRED]
  generation/step/performer/performer.py → check/verification/verification.py

## Import Cycles
- None detected.

## Communities (163 total, 144 thin omitted)

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, StepRunFactory

### Community 2 - "WizardStep"
Cohesion: 0.05
Nodes (3): GitHostStep, ModuleStep, WizardStep

### Community 6 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 7 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 8 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 12 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 19 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 31 - "exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 36 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 37 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 45 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 53 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 60 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 63 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 64 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 65 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 66 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 70 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 76 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **144 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiToolStep` connect `AiToolStep` to `WizardStep`, `hscaffold_terminal_console_console`, `InitFlow`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `PackSet` connect `PackSet` to `StepPerformer`, `hscaffold_terminal_console_console`, `.__init__`, `.__init__`, `SetupReplay`, `.__init__`, `InitFlow`, `.__init__`, `SetupInterruption`, `RegistryCheck`, `.__init__`, `SetupGeneration`, `SetupPlan`, `SetupPreview`, `UnattendedSummary`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05176470588235294 - nodes in this community are weakly interconnected._
- **Why does `InitFlow` connect `InitFlow` to `AiToolStep`, `SetupReplay`, `.confirm`, `PackSet`, `SetupInterruption`, `SetupGeneration`, `SetupPreview`, `flow.py`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `WizardStep` be split into smaller, more focused modules?**
  _Cohesion score 0.052244897959183675 - nodes in this community are weakly interconnected._
- **Should `hscaffold_terminal_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.09435707678075855 - nodes in this community are weakly interconnected._