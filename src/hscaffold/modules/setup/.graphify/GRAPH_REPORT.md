# Graph Report - setup

## Corpus Check
- 135 files · ~59,409 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1474 nodes · 2353 edges · 129 communities (21 shown, 108 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 72 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PackSet
- InterviewRecordFile
- SetupSequence
- SummaryScreen
- SetupWizard
- WizardStep
- StepPerformer
- exceptions/interview_errors.py
- ManagementToolStep
- setup_errors.py
- LanguageStep
- AnswerRecorder
- AtomicWrite
- InterviewFile
- ProposalScan
- interviews/exceptions/interview_errors.py
- SetupStateFile
- StepRender
- topic_selection.py
- InterviewKeyCarrier
- AiToolStep
- InterviewRevisit
- GitHostStep
- MachineCheck
- InterviewResume
- InterviewReportScreen
- topics
- topics
- Interview
- InterviewReport
- QuestionScreen
- WelcomeScreen
- CompletionScreen
- InterviewReview
- QuestionSource
- SESetupReplayError
- SESetupStateFileError
- RegistryCheck
- SESetupResumeError
- SummaryBuilder
- pack_set_errors.py
- setup_sequence_errors.py
- SEAtomicWriteError
- rows
- SEStepWriterError
- markers
- SERepositoryInitError
- SESetupVerificationError

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 29 edges
2. `PackSet` - 19 edges
3. `Interview` - 17 edges
4. `SetupWizard` - 17 edges
5. `AnswerRecorder` - 16 edges
6. `StepPerformer` - 16 edges
7. `SetupStateFile` - 16 edges
8. `SEInterviewError` - 15 edges
9. `InterviewKeyCarrier` - 15 edges
10. `InterviewReportScreen` - 15 edges

## Surprising Connections (you probably didn't know these)
- `SetupWizard` --uses--> `AiToolStep`  [INFERRED]
  wizards/wizard.py → ai_tools/ai_tool_step.py
- `SetupSequence` --uses--> `AtomicWrite`  [INFERRED]
  sequences/sequence.py → atomic_writes/atomic_write.py
- `SetupStateFile` --uses--> `AtomicWrite`  [INFERRED]
  states/state_file.py → atomic_writes/atomic_write.py
- `SetupGeneration` --uses--> `CompletionScreen`  [INFERRED]
  generations/generation.py → completions/completion_screen.py
- `SetupReplay` --uses--> `CredentialScan`  [INFERRED]
  replays/replay.py → credential_scans/credential_scan.py

## Import Cycles
- None detected.

## Communities (129 total, 108 thin omitted)

### Community 0 - "PackSet"
Cohesion: 0.05
Nodes (3): SetupGeneration, PackSet, SetupPlan

### Community 2 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 3 - "SummaryScreen"
Cohesion: 0.05
Nodes (3): SummaryConfirmation, SummaryScreen, UnattendedSummary

### Community 4 - "SetupWizard"
Cohesion: 0.05
Nodes (4): FolderCheck, SetupLaunch, SetupReplay, SetupWizard

### Community 5 - "WizardStep"
Cohesion: 0.05
Nodes (3): ModuleStep, ProjectStep, WizardStep

### Community 6 - "StepPerformer"
Cohesion: 0.05
Nodes (3): StepPerformer, RepositoryInit, SetupVerification

### Community 7 - "exceptions/interview_errors.py"
Cohesion: 0.06
Nodes (9): CatalogFile, SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch (+1 more)

### Community 8 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, ManagementToolStep, TokenCheck

### Community 9 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 19 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 32 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 33 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 44 - "SESetupReplayError"
Cohesion: 0.18
Nodes (5): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError

### Community 45 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 47 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 50 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 51 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 52 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 53 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 54 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 57 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **108 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `Interview`, `InterviewReport`, `typing`, `InterviewReview`, `InterviewRevisit`, `InterviewResume`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `InterviewRecordFile` (e.g. with `Interview` and `InterviewReport`) actually correct?**
  _`InterviewRecordFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `PackSet` be split into smaller, more focused modules?**
  _Cohesion score 0.05384150030248034 - nodes in this community are weakly interconnected._
- **Why does `SummaryBuilder` connect `SummaryBuilder` to `.__init__`, `SummaryScreen`, `confirmation.py`, `.build`, `RegistryCheck`, `.ai_tool_group`, `.__init__`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `SetupWizard` connect `SetupWizard` to `WizardStep`, `WelcomeScreen`, `ManagementToolStep`, `setup_errors.py`, `LanguageStep`, `AiToolStep`, `GitHostStep`, `MachineCheck`, `replay.py`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._