# Graph Report - setup

## Corpus Check
- 85 files · ~43,496 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 946 nodes · 1430 edges · 80 communities (14 shown, 66 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 27 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupSequence
- InterviewFile
- SetupWizard
- setup_errors.py
- LanguageStep
- .confirm
- Interview
- InterviewRecordFile
- AnswerRecorder
- WizardStep
- SummaryBuilder
- ManagementToolStep
- SetupStateFile
- AiToolStep
- MachineCheck
- TopicSelection
- ProjectStep
- topics
- topics
- exceptions/interview_errors.py
- interviews/exceptions/interview_errors.py
- QuestionScreen
- .skill_files
- WelcomeScreen
- ProposalScan
- AtomicWrite
- CoverageFile
- setup_state_file_errors.py
- hscaffold_exceptions_enums
- hscaffold_exceptions
- atomic_write_errors.py
- rows
- markers

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 16 edges
2. `SetupStateFile` - 16 edges
3. `SetupWizard` - 16 edges
4. `WizardStep` - 15 edges
5. `AnswerRecorder` - 14 edges
6. `LanguageStep` - 13 edges
7. `SetupSequence` - 13 edges
8. `AiToolStep` - 12 edges
9. `SESetupError` - 12 edges
10. `Interview` - 12 edges

## Surprising Connections (you probably didn't know these)
- `SetupWizard` --uses--> `AiToolStep`  [INFERRED]
  wizards/wizard.py → ai_tools/ai_tool_step.py
- `SetupSequence` --uses--> `AtomicWrite`  [INFERRED]
  sequences/sequence.py → atomic_writes/atomic_write.py
- `SetupStateFile` --uses--> `AtomicWrite`  [INFERRED]
  states/state_file.py → atomic_writes/atomic_write.py
- `SetupWizard` --uses--> `InterviewAnswers`  [INFERRED]
  wizards/wizard.py → interviews/interview_answers.py
- `SetupWizard` --uses--> `LanguageStep`  [INFERRED]
  wizards/wizard.py → languages/language_step.py

## Import Cycles
- None detected.

## Communities (80 total, 66 thin omitted)

### Community 0 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 1 - "InterviewFile"
Cohesion: 0.06
Nodes (3): CatalogFile, FragmentFile, InterviewFile

### Community 2 - "SetupWizard"
Cohesion: 0.05
Nodes (3): FolderCheck, GitHostStep, SetupWizard

### Community 3 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 22 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 23 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 24 - "exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 26 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 34 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 35 - "hscaffold_exceptions_enums"
Cohesion: 0.24
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 37 - "hscaffold_exceptions"
Cohesion: 0.28
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 38 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 39 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 40 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **66 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SetupWizard` connect `SetupWizard` to `setup_errors.py`, `wizard.py`, `LanguageStep`, `WizardStep`, `ManagementToolStep`, `AiToolStep`, `MachineCheck`, `ProjectStep`, `WelcomeScreen`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SetupStateFile` (e.g. with `SetupResume` and `SetupSequence`) actually correct?**
  _`SetupStateFile` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05101327742837177 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `typing`, `Interview`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Should `InterviewFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06262626262626263 - nodes in this community are weakly interconnected._
- **Why does `AnswerRecorder` connect `AnswerRecorder` to `typing`, `Interview`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Should `SetupWizard` be split into smaller, more focused modules?**
  _Cohesion score 0.05391120507399577 - nodes in this community are weakly interconnected._