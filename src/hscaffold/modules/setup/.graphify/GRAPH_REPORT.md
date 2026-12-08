# Graph Report - setup

## Corpus Check
- 123 files · ~57,019 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1377 nodes · 2185 edges · 122 communities (17 shown, 105 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 58 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- SetupWizard
- WizardStep
- StepPerformer
- SEInterviewError
- setup_errors.py
- LanguageStep
- .confirm
- AnswerRecorder
- SummaryBuilder
- AtomicWrite
- InterviewFile
- ManagementToolStep
- interviews/exceptions/interview_errors.py
- SetupStateFile
- StepRender
- topic_selection.py
- InterviewKeyCarrier
- InterviewRevisit
- GitHostStep
- MachineCheck
- SetupPlan
- InterviewResume
- InterviewReportScreen
- topics
- topics
- Interview
- InterviewReport
- QuestionScreen
- .skill_files
- WelcomeScreen
- CompletionScreen
- ProposalScan
- PackSet
- InterviewReview
- QuestionSource
- SESetupStateFileError
- SetupGeneration
- setup_resume_errors.py
- SEAtomicWriteError
- rows
- SEPackSetError
- SESetupSequenceError
- SEStepWriterError
- markers
- SERepositoryInitError
- SESetupVerificationError

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 29 edges
2. `Interview` - 17 edges
3. `AnswerRecorder` - 16 edges
4. `StepPerformer` - 16 edges
5. `SetupStateFile` - 16 edges
6. `SetupWizard` - 16 edges
7. `SEInterviewError` - 15 edges
8. `InterviewKeyCarrier` - 15 edges
9. `InterviewReportScreen` - 15 edges
10. `InterviewResume` - 15 edges

## Surprising Connections (you probably didn't know these)
- `SetupSequence` --uses--> `AtomicWrite`  [INFERRED]
  sequences/sequence.py → atomic_writes/atomic_write.py
- `SetupStateFile` --uses--> `AtomicWrite`  [INFERRED]
  states/state_file.py → atomic_writes/atomic_write.py
- `SetupGeneration` --uses--> `CompletionScreen`  [INFERRED]
  generations/generation.py → completions/completion_screen.py
- `SetupGeneration` --uses--> `PackSet`  [INFERRED]
  generations/generation.py → pack_sets/pack_set.py
- `SetupGeneration` --uses--> `StepPerformer`  [INFERRED]
  generations/generation.py → performers/performer.py

## Import Cycles
- None detected.

## Communities (122 total, 105 thin omitted)

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 2 - "SetupWizard"
Cohesion: 0.05
Nodes (3): AiToolStep, FolderCheck, SetupWizard

### Community 3 - "WizardStep"
Cohesion: 0.05
Nodes (3): ModuleStep, ProjectStep, WizardStep

### Community 4 - "StepPerformer"
Cohesion: 0.05
Nodes (3): StepPerformer, RepositoryInit, SetupVerification

### Community 5 - "SEInterviewError"
Cohesion: 0.06
Nodes (9): CatalogFile, SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch (+1 more)

### Community 7 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 17 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 30 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 31 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 45 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 47 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 49 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 50 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 51 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 52 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 53 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 57 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **105 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `Interview`, `InterviewReport`, `interview.py`, `InterviewReview`, `InterviewRevisit`, `InterviewResume`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `InterviewRecordFile` (e.g. with `Interview` and `InterviewReport`) actually correct?**
  _`InterviewRecordFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `InterviewReportScreen` connect `InterviewReportScreen` to `InterviewReport`, `interview.py`, `InterviewReview`, `.__init__`, `InterviewResume`, `._table`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._
- **Why does `StepRender` connect `StepRender` to `generation.py`, `StepPerformer`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Should `SetupWizard` be split into smaller, more focused modules?**
  _Cohesion score 0.053061224489795916 - nodes in this community are weakly interconnected._