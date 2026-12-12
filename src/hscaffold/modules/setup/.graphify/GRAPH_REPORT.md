# Graph Report - setup

## Corpus Check
- 145 files · ~61,975 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1561 nodes · 2506 edges · 152 communities (16 shown, 136 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 66 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- SetupReplay
- ManagementToolStep
- setup_errors.py
- LanguageStep
- .confirm
- InterviewReview
- InitFlow
- AnswerRecorder
- AtomicWrite
- ProposalScan
- interviews/exceptions/interview_errors.py
- SetupStateFile
- StepRender
- SetupWizard
- selection.py
- InterviewKeyCarrier
- InterviewReportScreen
- AiToolStep
- SetupPlan
- InterviewRevisit
- MachineCheck
- InterviewResume
- InterviewFile
- topics
- topics
- Interview
- StepPerformer
- SEInterviewError
- GitHostStep
- QuestionScreen
- WelcomeScreen
- CompletionScreen
- SetupVerification
- PackSet
- WizardStep
- FragmentFile
- ModuleStep
- CatalogFile
- CoverageFile
- SetupGeneration
- SetupPreview
- ProjectStep
- QuestionSource
- SESetupStateFileError
- RepositoryInit
- UnattendedSummary
- SESetupResumeError
- SummaryBuilder
- step_writer_errors.py
- SEAtomicWriteError
- rows
- SetupInterruption
- SEPackSetError
- SESetupSequenceError
- SESetupConfigurationError
- markers
- SERepositoryInitError
- SESetupVerificationError

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 24 edges
2. `PackSet` - 24 edges
3. `StepPerformer` - 18 edges
4. `InitFlow` - 17 edges
5. `SummaryBuilder` - 17 edges
6. `AnswerRecorder` - 16 edges
7. `Interview` - 16 edges
8. `WizardStep` - 16 edges
9. `SetupGeneration` - 15 edges
10. `SEInterviewError` - 15 edges

## Surprising Connections (you probably didn't know these)
- `InitFlow` --uses--> `AiToolStep`  [INFERRED]
  init_flows/init_flow.py → ai_tools/step.py
- `SetupWizard` --uses--> `AiToolStep`  [INFERRED]
  wizards/wizard.py → ai_tools/step.py
- `SetupSequence` --uses--> `AtomicWrite`  [INFERRED]
  sequences/sequence.py → atomic_writes/atomic_write.py
- `SetupStateFile` --uses--> `AtomicWrite`  [INFERRED]
  states/file.py → atomic_writes/atomic_write.py
- `SetupGeneration` --uses--> `CompletionScreen`  [INFERRED]
  generations/generation.py → completions/screen.py

## Import Cycles
- None detected.

## Communities (152 total, 136 thin omitted)

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 2 - "SetupReplay"
Cohesion: 0.04
Nodes (9): SetupLaunch, RegistryCheck, SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError (+1 more)

### Community 3 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, ManagementToolStep, TokenCheck

### Community 6 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 16 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 31 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 32 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 37 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 54 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 57 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 60 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 61 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 62 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 64 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 66 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 73 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **136 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `interview.py`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `interview.py`, `InterviewReview`, `AnswerRecorder`, `ProposalScan`, `QuestionSource`, `InterviewRevisit`, `.__init__`, `InterviewResume`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._
- **Why does `PackSet` connect `PackSet` to `.__init__`, `SetupReplay`, `.__init__`, `.__init__`, `StepPerformer`, `hscaffold_terminal_consoles_console`, `InitFlow`, `.__init__`, `.__init__`, `.__init__`, `SetupGeneration`, `SetupPreview`, `UnattendedSummary`, `SetupPlan`, `SetupInterruption`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Should `SetupReplay` be split into smaller, more focused modules?**
  _Cohesion score 0.04343971631205674 - nodes in this community are weakly interconnected._
- **Should `ManagementToolStep` be split into smaller, more focused modules?**
  _Cohesion score 0.06155632984901278 - nodes in this community are weakly interconnected._