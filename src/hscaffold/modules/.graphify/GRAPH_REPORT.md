# Graph Report - modules

## Corpus Check
- 171 files · ~69,710 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1817 nodes · 3021 edges · 178 communities (20 shown, 158 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 120 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- SummaryScreen
- Upgrade
- Doctor
- ManagementToolStep
- setup_errors.py
- LanguageStep
- Uninstall
- SetupReplay
- AnswerRecorder
- ScopeRender
- AtomicWrite
- interviews/exceptions/interview_errors.py
- SetupStateFile
- StepRender
- topic_selection.py
- InterviewKeyCarrier
- UpgradeDiff
- AiToolStep
- InterviewRevisit
- LifecycleFlow
- InitFlow
- Toolset
- MachineCheck
- SetupPlan
- InterviewResume
- InterviewFile
- ProjectStep
- SetupGeneration
- Interview
- InterviewReportScreen
- topics
- topics
- InterviewReport
- StepPerformer
- GitHostStep
- SELifecycleError
- QuestionScreen
- SEInterviewError
- WelcomeScreen
- SetupWizard
- ProposalScan
- CompletionScreen
- PackSet
- WizardStep
- FragmentFile
- ModuleStep
- SummaryBuilder
- SetupVerification
- CoverageFile
- CatalogFile
- SetupInterruption
- InterviewReview
- SetupPreview
- QuestionSource
- WizardConfiguration
- SESetupReplayError
- SESetupStateFileError
- RegistryCheck
- RepositoryInit
- SESetupResumeError
- SEAtomicWriteError
- rows
- SEPackSetError
- SESetupSequenceError
- SEStepWriterError
- SESetupConfigurationError
- markers
- SERepositoryInitError
- SESetupVerificationError

## God Nodes (most connected - your core abstractions)
1. `Toolset` - 35 edges
2. `InterviewRecordFile` - 29 edges
3. `InitFlow` - 24 edges
4. `PackSet` - 24 edges
5. `StepPerformer` - 19 edges
6. `Uninstall` - 18 edges
7. `Interview` - 18 edges
8. `SetupStateFile` - 17 edges
9. `WizardStep` - 17 edges
10. `SummaryBuilder` - 17 edges

## Surprising Connections (you probably didn't know these)
- `SetupVerification` --uses--> `Doctor`  [INFERRED]
  setup/verifications/verification.py → lifecycle/doctors/doctor.py
- `SetupGeneration` --uses--> `Toolset`  [INFERRED]
  setup/generations/generation.py → lifecycle/toolsets/toolset.py
- `InitFlow` --uses--> `Toolset`  [INFERRED]
  setup/init_flows/init_flow.py → lifecycle/toolsets/toolset.py
- `SetupInterruption` --uses--> `Toolset`  [INFERRED]
  setup/interruptions/interruption.py → lifecycle/toolsets/toolset.py
- `Interview` --uses--> `Toolset`  [INFERRED]
  setup/interviews/interview.py → lifecycle/toolsets/toolset.py

## Import Cycles
- None detected.

## Communities (178 total, 158 thin omitted)

### Community 1 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 2 - "SummaryScreen"
Cohesion: 0.06
Nodes (3): SummaryConfirmation, SummaryScreen, UnattendedSummary

### Community 5 - "Upgrade"
Cohesion: 0.05
Nodes (3): BackupFolder, PreviewScreen, Upgrade

### Community 8 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, ManagementToolStep, TokenCheck

### Community 9 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 13 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 17 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 40 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 41 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 45 - "SELifecycleError"
Cohesion: 0.13
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 47 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 65 - "SESetupReplayError"
Cohesion: 0.18
Nodes (5): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError

### Community 66 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 69 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 71 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 72 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 73 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 74 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 75 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 83 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **158 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `SummaryScreen`, `upgrade.py`, `SetupGeneration`, `Upgrade`, `Doctor`, `Interview`, `StepPerformer`, `.__init__`, `.__init__`, `SetupInterruption`, `ScopeRender`, `SetupReplay`, `StepRender`, `SetupVerification`, `InitFlow`, `.__init__`, `SetupPreview`, `SetupPlan`?**
  _High betweenness centrality (0.145) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `InitFlow` connect `InitFlow` to `WizardConfiguration`, `SummaryScreen`, `init_flow.py`, `ProjectStep`, `SetupGeneration`, `ManagementToolStep`, `LanguageStep`, `GitHostStep`, `SetupReplay`, `SetupWizard`, `PackSet`, `WizardStep`, `ModuleStep`, `AiToolStep`, `SetupInterruption`, `Toolset`, `SetupPreview`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `InterviewRecordFile`, `InterviewResume`, `interview.py`, `InterviewReport`, `.__init__`, `AnswerRecorder`, `ScopeRender`, `ProposalScan`, `InterviewReview`, `InterviewRevisit`, `Toolset`, `QuestionSource`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Should `SummaryScreen` be split into smaller, more focused modules?**
  _Cohesion score 0.055272108843537414 - nodes in this community are weakly interconnected._