# Graph Report - modules

## Corpus Check
- 188 files · ~76,980 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2062 nodes · 3438 edges · 200 communities (20 shown, 180 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 136 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AnswerRecorder
- InterviewRecordFile
- SetupSequence
- Uninstall
- SummaryScreen
- Doctor
- ManagementToolStep
- setup_errors.py
- LanguageStep
- MachineCheck
- SetupReplay
- rule_errors.py
- AtomicWrite
- interviews/exceptions/interview_errors.py
- SetupStateFile
- topic_selection.py
- InterviewKeyCarrier
- UpgradeDiff
- AiToolStep
- CompletionScreen
- StepRender
- RuleIndexFile
- InitFlow
- RuleText
- SetupPlan
- RulePageFile
- EnforcementRegistryFile
- InterviewResume
- InterviewFile
- Toolset
- ProjectStep
- RuleReportScreen
- Interview
- InterviewReportScreen
- LifecycleFlow
- ScopeRender
- RuleCheck
- topics
- topics
- setup/exceptions/interview_errors.py
- InterviewReport
- StepPerformer
- GitHostStep
- SELifecycleError
- QuestionScreen
- RulesFlow
- SetupWizard
- RuleCreation
- ProposalScan
- InterviewSkillInstall
- PackSet
- WizardStep
- RuleEnforcement
- FragmentFile
- .review
- ModuleStep
- SummaryBuilder
- SetupVerification
- CoverageFile
- Upgrade
- CatalogFile
- SetupGeneration
- SetupInterruption
- InterviewReview
- SetupPreview
- setup_state_file_errors.py
- QuestionSource
- WizardConfiguration
- SESetupReplayError
- RuleCheckFlow
- RegistryCheck
- setup_resume_errors.py
- BackupFolder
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
7. `RuleIndexFile` - 18 edges
8. `Interview` - 18 edges
9. `SetupStateFile` - 17 edges
10. `WizardStep` - 17 edges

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

## Communities (200 total, 180 thin omitted)

### Community 2 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 4 - "SummaryScreen"
Cohesion: 0.06
Nodes (3): SummaryConfirmation, SummaryScreen, UnattendedSummary

### Community 9 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, ManagementToolStep, TokenCheck

### Community 10 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 15 - "SetupReplay"
Cohesion: 0.06
Nodes (3): FolderCheck, SetupLaunch, SetupReplay

### Community 16 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 20 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 44 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 45 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 46 - "setup/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 51 - "SELifecycleError"
Cohesion: 0.13
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 73 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 76 - "SESetupReplayError"
Cohesion: 0.18
Nodes (5): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError

### Community 79 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 83 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 84 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 85 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 86 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 87 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 98 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **180 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `SummaryScreen`, `upgrade.py`, `Doctor`, `SetupReplay`, `StepRender`, `InitFlow`, `SetupPlan`, `Interview`, `ScopeRender`, `StepPerformer`, `InterviewSkillInstall`, `SetupVerification`, `Upgrade`, `SetupGeneration`, `SetupInterruption`, `SetupPreview`, `.__init__`, `.__init__`, `.__init__`, `.__init__`, `.__init__`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.161) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `AnswerRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.06429070580013976 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `AnswerRecorder`, `InterviewRecordFile`, `InterviewResume`, `Toolset`, `InterviewReview`, `hscaffold_terminal_consoles_console`, `QuestionSource`, `InterviewReport`, `ProposalScan`, `InterviewSkillInstall`, `.__init__`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `InitFlow` connect `InitFlow` to `Toolset`, `SummaryScreen`, `SetupGeneration`, `SetupInterruption`, `SetupPreview`, `ManagementToolStep`, `ProjectStep`, `WizardConfiguration`, `LanguageStep`, `SetupReplay`, `GitHostStep`, `init_flow.py`, `SetupWizard`, `AiToolStep`, `PackSet`, `WizardStep`, `ModuleStep`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05333333333333334 - nodes in this community are weakly interconnected._