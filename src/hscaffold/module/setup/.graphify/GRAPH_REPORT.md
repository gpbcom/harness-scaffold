# Graph Report - setup

## Corpus Check
- 150 files · ~61,977 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1566 nodes · 2509 edges · 156 communities (18 shown, 138 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 69 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- WizardStep
- ManagementToolStep
- setup_errors.py
- SetupReplay
- LanguageStep
- .confirm
- InitFlow
- AnswerRecorder
- AtomicWrite
- SetupStateFile
- interview/exception/interview_errors.py
- StepRender
- SetupWizard
- selection.py
- InterviewKeyCarrier
- AiToolStep
- InterviewRevisit
- MachineCheck
- SetupPlan
- GitHostStep
- InterviewResume
- InterviewFile
- InterviewReportScreen
- StepPerformer
- topics
- topics
- Interview
- InterviewReport
- SummaryBuilder
- SEInterviewError
- QuestionScreen
- .skill_files
- WelcomeScreen
- SetupVerification
- PackSet
- ProposalScan
- CompletionScreen
- SetupInterruption
- SESetupReplayError
- FragmentFile
- RegistryCheck
- CoverageFile
- SetupGeneration
- CatalogFile
- InterviewReview
- SetupPreview
- SESetupStateFileError
- QuestionSource
- setup_resume_errors.py
- RepositoryInit
- SEPackSetError
- SESetupSequenceError
- SEAtomicWriteError
- SEStepWriterError
- rows
- SESetupVerificationError
- SERepositoryInitError
- markers
- SESetupConfigurationError

## God Nodes (most connected - your core abstractions)
1. `PackSet` - 24 edges
2. `InterviewRecordFile` - 24 edges
3. `StepPerformer` - 18 edges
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
- `SetupReplay` --uses--> `FolderCheck`  [INFERRED]
  flow/replay/replay.py → check/folder/check.py
- `RegistryCheck` --uses--> `PackSet`  [INFERRED]
  check/registry/check.py → generation/pack/set.py
- `RegistryCheck` --uses--> `SummaryBuilder`  [INFERRED]
  check/registry/check.py → summary/builder.py
- `StepPerformer` --uses--> `SetupVerification`  [INFERRED]
  generation/step/performer/performer.py → check/verification/verification.py

## Import Cycles
- None detected.

## Communities (156 total, 138 thin omitted)

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 2 - "WizardStep"
Cohesion: 0.05
Nodes (3): ModuleStep, ProjectStep, WizardStep

### Community 5 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 6 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 8 - "SetupReplay"
Cohesion: 0.06
Nodes (3): SetupLaunch, SetupReplay, UnattendedSummary

### Community 16 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 33 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 34 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 38 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 48 - "SESetupReplayError"
Cohesion: 0.15
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 56 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 59 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 62 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 63 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 64 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 66 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 67 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 73 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **138 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InitFlow` connect `InitFlow` to `SetupReplay`, `.confirm`, `PackSet`, `SetupInterruption`, `SetupWizard`, `SetupGeneration`, `AiToolStep`, `SetupPreview`, `flow.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `PackSet` connect `PackSet` to `.__init__`, `.__init__`, `hscaffold_terminal_console_console`, `SetupReplay`, `InitFlow`, `.__init__`, `.__init__`, `SetupInterruption`, `.__init__`, `RegistryCheck`, `SetupGeneration`, `SetupPreview`, `SetupPlan`, `StepPerformer`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._
- **Why does `StepPerformer` connect `StepPerformer` to `.__init__`, `SetupSequence`, `pathlib`, `SetupVerification`, `PackSet`, `AtomicWrite`, `SetupInterruption`, `StepRender`, `SetupGeneration`, `RepositoryInit`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `WizardStep` be split into smaller, more focused modules?**
  _Cohesion score 0.05230496453900709 - nodes in this community are weakly interconnected._
- **Should `interview.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10202020202020202 - nodes in this community are weakly interconnected._