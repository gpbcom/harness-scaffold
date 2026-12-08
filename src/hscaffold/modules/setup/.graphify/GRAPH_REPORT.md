# Graph Report - setup

## Corpus Check
- 111 files · ~49,802 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1189 nodes · 1825 edges · 100 communities (17 shown, 83 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 39 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PackSet
- SetupSequence
- Interview
- exceptions/interview_errors.py
- SetupWizard
- LanguageStep
- .confirm
- InterviewRecordFile
- StepPerformer
- AnswerRecorder
- WizardStep
- SummaryBuilder
- AtomicWrite
- InterviewFile
- ManagementToolStep
- SetupStateFile
- StepRender
- AiToolStep
- setup_errors.py
- GitHostStep
- MachineCheck
- InterviewAnswers
- TopicSelection
- topics
- topics
- interviews/exceptions/interview_errors.py
- QuestionScreen
- .skill_files
- WelcomeScreen
- CompletionScreen
- SetupVerification
- setup_state_file_errors.py
- setup_resume_errors.py
- atomic_write_errors.py
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- rows
- hscaffold_exceptions
- hscaffold_exceptions_enums
- markers

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 16 edges
2. `StepPerformer` - 16 edges
3. `SetupStateFile` - 16 edges
4. `SetupWizard` - 16 edges
5. `WizardStep` - 15 edges
6. `AnswerRecorder` - 14 edges
7. `PackSet` - 14 edges
8. `SetupSequence` - 14 edges
9. `LanguageStep` - 13 edges
10. `AiToolStep` - 12 edges

## Surprising Connections (you probably didn't know these)
- `SetupWizard` --uses--> `AiToolStep`  [INFERRED]
  wizards/wizard.py → ai_tools/ai_tool_step.py
- `SetupSequence` --uses--> `AtomicWrite`  [INFERRED]
  sequences/sequence.py → atomic_writes/atomic_write.py
- `SetupStateFile` --uses--> `AtomicWrite`  [INFERRED]
  states/state_file.py → atomic_writes/atomic_write.py
- `SetupGeneration` --uses--> `CompletionScreen`  [INFERRED]
  generations/generation.py → completions/completion_screen.py
- `SetupGeneration` --uses--> `StepPerformer`  [INFERRED]
  generations/generation.py → performers/performer.py

## Import Cycles
- None detected.

## Communities (100 total, 83 thin omitted)

### Community 0 - "PackSet"
Cohesion: 0.05
Nodes (3): SetupGeneration, PackSet, SetupPlan

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 2 - "Interview"
Cohesion: 0.05
Nodes (3): Interview, ProposalScan, QuestionSource

### Community 3 - "exceptions/interview_errors.py"
Cohesion: 0.06
Nodes (9): CatalogFile, SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch (+1 more)

### Community 5 - "SetupWizard"
Cohesion: 0.05
Nodes (3): FolderCheck, ProjectStep, SetupWizard

### Community 22 - "setup_errors.py"
Cohesion: 0.13
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 29 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 30 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 31 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 37 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 39 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 40 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 41 - "pack_set_errors.py"
Cohesion: 0.32
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 42 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 43 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 44 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 47 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **83 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `Interview`, `interview.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Should `PackSet` be split into smaller, more focused modules?**
  _Cohesion score 0.05384150030248034 - nodes in this community are weakly interconnected._
- **Why does `ManagementToolStep` connect `ManagementToolStep` to `SetupWizard`, `WizardStep`, `language_step.py`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05101327742837177 - nodes in this community are weakly interconnected._
- **Why does `SetupResume` connect `SetupSequence` to `pathlib`, `SetupStateFile`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Should `Interview` be split into smaller, more focused modules?**
  _Cohesion score 0.05087881591119334 - nodes in this community are weakly interconnected._
- **Should `exceptions/interview_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06025369978858351 - nodes in this community are weakly interconnected._