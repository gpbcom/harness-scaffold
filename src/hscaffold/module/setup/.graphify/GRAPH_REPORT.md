# Graph Report - setup

## Corpus Check
- 122 files · ~61,276 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1465 nodes · 2413 edges · 132 communities (13 shown, 119 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 71 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupWizard
- InterviewRecordFile
- SummaryFlow
- SetupReplay
- MachineCheck
- SetupSequence
- interview_errors.py
- InterviewAnswers
- ManagementToolStep
- InterviewResume
- InterviewReport
- StepFiles
- AnswerRecorder
- SetupResume
- LanguageStep
- InterviewFile
- SetupStateFile
- selection.py
- setup_errors.py
- RepositoryInit
- InterviewRevisit
- CatalogFile
- GitHostStep
- SetupGeneration
- InterviewReview
- PackSet
- StepPerformer
- topics
- topics
- QuestionScreen
- SetupVerification
- InitFlow
- ProposalScan
- ModuleStep
- WizardStep
- ProjectStep
- SESetupStateFileError
- PerformedStep
- StepRun
- Interview
- .skill_files
- PerformedStepFactory
- SESetupResumeError
- SEPackSetError
- SESetupSequenceError
- SEStepWriterError
- rows
- repository_init_errors.py
- setup_configuration_errors.py
- SESetupVerificationError
- markers

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 29 edges
2. `SummaryFlow` - 27 edges
3. `PackSet` - 23 edges
4. `InitFlow` - 23 edges
5. `SetupWizard` - 23 edges
6. `InterviewAnswers` - 21 edges
7. `SEInterviewError` - 21 edges
8. `SetupSequence` - 19 edges
9. `StepPerformer` - 19 edges
10. `InterviewReport` - 19 edges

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
  init/init.py → generation/generation.py

## Import Cycles
- None detected.

## Communities (132 total, 119 thin omitted)

### Community 3 - "SetupReplay"
Cohesion: 0.05
Nodes (8): FolderCheck, SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError, SetupReplay

### Community 5 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 7 - "interview_errors.py"
Cohesion: 0.07
Nodes (19): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewMarkersUnreadable (+11 more)

### Community 23 - "setup_errors.py"
Cohesion: 0.12
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 34 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 35 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 43 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 49 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 50 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 51 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 52 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 55 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 67 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **119 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InitFlow` connect `InitFlow` to `PackSet`, `SetupWizard`, `.__init__`, `SetupReplay`, `SummaryFlow`, `ModuleStep`, `WizardStep`, `ManagementToolStep`, `ProjectStep`, `init/init.py`, `SetupResume`, `LanguageStep`, `.confirm`, `GitHostStep`, `SetupGeneration`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `InterviewRecordFile` (e.g. with `Interview` and `InterviewReport`) actually correct?**
  _`InterviewRecordFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `SetupWizard` be split into smaller, more focused modules?**
  _Cohesion score 0.05084745762711865 - nodes in this community are weakly interconnected._
- **Why does `SetupWizard` connect `SetupWizard` to `SetupReplay`, `MachineCheck`, `InitFlow`, `ModuleStep`, `InterviewAnswers`, `ManagementToolStep`, `ProjectStep`, `init/init.py`, `LanguageStep`, `GitHostStep`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SummaryFlow` (e.g. with `InitFlow` and `SetupReplay`) actually correct?**
  _`SummaryFlow` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `SummaryFlow` connect `SummaryFlow` to `PackSet`, `SetupReplay`, `InitFlow`, `file/file.py`, `.__init__`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._