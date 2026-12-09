# Graph Report - setup

## Corpus Check
- 145 files · ~61,975 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1561 nodes · 2536 edges · 155 communities (19 shown, 136 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 96 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- SummaryScreen
- SetupWizard
- ManagementToolStep
- setup_errors.py
- LanguageStep
- SetupReplay
- AnswerRecorder
- AtomicWrite
- interviews/exceptions/interview_errors.py
- SetupStateFile
- StepRender
- topic_selection.py
- InterviewKeyCarrier
- AiToolStep
- SetupPlan
- InterviewRevisit
- GitHostStep
- InterviewResume
- InterviewFile
- InitFlow
- InterviewReportScreen
- topics
- topics
- Interview
- InterviewReport
- StepPerformer
- SummaryBuilder
- SEInterviewError
- QuestionScreen
- .skill_files
- CompletionScreen
- SetupVerification
- ProposalScan
- PackSet
- WizardStep
- FragmentFile
- ModuleStep
- SESetupReplayError
- CatalogFile
- CoverageFile
- SetupGeneration
- InterviewReview
- SetupPreview
- ProjectStep
- RegistryCheck
- WizardConfiguration
- QuestionSource
- SESetupStateFileError
- RepositoryInit
- SESetupResumeError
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
1. `InterviewRecordFile` - 29 edges
2. `PackSet` - 24 edges
3. `InitFlow` - 23 edges
4. `StepPerformer` - 18 edges
5. `Interview` - 17 edges
6. `SetupStateFile` - 17 edges
7. `WizardStep` - 17 edges
8. `SummaryBuilder` - 17 edges
9. `SetupWizard` - 17 edges
10. `AnswerRecorder` - 16 edges

## Surprising Connections (you probably didn't know these)
- `InitFlow` --uses--> `AiToolStep`  [INFERRED]
  init_flows/init_flow.py → ai_tools/ai_tool_step.py
- `SetupWizard` --uses--> `AiToolStep`  [INFERRED]
  wizards/wizard.py → ai_tools/ai_tool_step.py
- `SetupSequence` --uses--> `AtomicWrite`  [INFERRED]
  sequences/sequence.py → atomic_writes/atomic_write.py
- `SetupStateFile` --uses--> `AtomicWrite`  [INFERRED]
  states/state_file.py → atomic_writes/atomic_write.py
- `CatalogFile` --uses--> `FragmentFile`  [INFERRED]
  catalogs/catalog_file.py → fragments/fragment_file.py

## Import Cycles
- None detected.

## Communities (155 total, 136 thin omitted)

### Community 2 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 3 - "SummaryScreen"
Cohesion: 0.05
Nodes (3): SummaryConfirmation, SummaryScreen, UnattendedSummary

### Community 4 - "SetupWizard"
Cohesion: 0.05
Nodes (3): MachineCheck, WelcomeScreen, SetupWizard

### Community 5 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, ManagementToolStep, TokenCheck

### Community 6 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 10 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 13 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 29 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 30 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 37 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 47 - "SESetupReplayError"
Cohesion: 0.15
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 58 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 60 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 62 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 63 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 64 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 66 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 68 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 75 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **136 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InitFlow` connect `InitFlow` to `init_flow.py`, `SetupInterruption`, `SummaryScreen`, `SetupWizard`, `ManagementToolStep`, `LanguageStep`, `.__init__`, `PackSet`, `WizardStep`, `SetupReplay`, `ModuleStep`, `SetupGeneration`, `AiToolStep`, `SetupPreview`, `ProjectStep`, `GitHostStep`, `WizardConfiguration`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `InterviewRecordFile` (e.g. with `Interview` and `InterviewReport`) actually correct?**
  _`InterviewRecordFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `interruption.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05889724310776942 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `Interview`, `InterviewReport`, `interview.py`, `InterviewReview`, `InterviewRevisit`, `InterviewResume`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `PackSet` connect `PackSet` to `SetupInterruption`, `StepPerformer`, `.__init__`, `.__init__`, `.__init__`, `SummaryScreen`, `hscaffold_terminal_consoles_console`, `SetupReplay`, `.__init__`, `SetupGeneration`, `.__init__`, `SetupPlan`, `SetupPreview`, `RegistryCheck`, `InitFlow`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._