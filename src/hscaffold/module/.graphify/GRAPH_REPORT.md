# Graph Report - module

## Corpus Check
- 253 files · ~99,217 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2798 nodes · 4551 edges · 276 communities (25 shown, 251 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 124 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- InterviewKeyCarrier
- Doctor
- CheckTouchedHook
- SpecTemplateSet
- AiToolStep
- setup_errors.py
- ManagementToolStep
- MachineCheck
- LanguageStep
- InterviewResume
- spec_errors.py
- .confirm
- AnswerRecorder
- SpecIdAllocator
- rule_errors.py
- AtomicWrite
- SetupStateFile
- interview/exception/interview_errors.py
- touched.py
- HookSetFile
- selection.py
- InterviewReportScreen
- SpecFolder
- RepositoryInit
- RuleIndexFile
- StepRender
- InitFlow
- FormatEditedHook
- Toolset
- UpgradeMerge
- ScopeRender
- SetupPlan
- RulePageFile
- EnforcementRegistryFile
- RuleText
- PackSet
- InterviewFile
- UpgradeDiff
- RuleRender
- SetupGeneration
- Interview
- SpecPageCreation
- FragmentFile
- lifecycle_errors.py
- Uninstall
- RuleCheck
- RuleLayout
- setup/exception/interview_errors.py
- StepPerformer
- topics
- topics
- IdAllocationLock
- SpecPageNavigation
- GitHostStep
- QuestionScreen
- RulesFlow
- HookFlow
- WelcomeScreen
- SetupPreview
- SpecFolderContents
- HookEventReader
- RuleCreation
- ProposalScan
- setup_replay_errors.py
- SetupReplay
- CompletionScreen
- UnattendedSummary
- WizardStep
- .review
- LifecycleFlow
- MergeScreen
- RuleReportScreen
- ModuleStep
- CoverageFile
- ProjectStep
- RegistryCheck
- SetupInterruption
- setup_state_file_errors.py
- CatalogFile
- InterviewReview
- PageBatchFile
- SpecKindCatalog
- PreviewScreen
- FolderCheck
- SetupLaunch
- PerformedStep
- StepRun
- InterviewReport
- WizardConfiguration
- Upgrade
- RuleCheckFlow
- RuleSource
- InterviewSkillInstall
- kinds
- PageFileName
- SpecWriteTransaction
- SetupVerification
- SESetupResumeError
- PerformedStepFactory
- SummaryBuilder
- RuleEnforcement
- BackupFolder
- templates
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
1. `Toolset` - 35 edges
2. `PackSet` - 26 edges
3. `InterviewRecordFile` - 24 edges
4. `SpecPageCreation` - 24 edges
5. `Upgrade` - 20 edges
6. `StepPerformer` - 20 edges
7. `SESpecError` - 19 edges
8. `Uninstall` - 18 edges
9. `InitFlow` - 17 edges
10. `SummaryBuilder` - 17 edges

## Surprising Connections (you probably didn't know these)
- `SpecFolder` --uses--> `BackupFolder`  [INFERRED]
  spec/folder/folder.py → lifecycle/backup/folder.py
- `SetupVerification` --uses--> `Doctor`  [INFERRED]
  setup/check/verification/verification.py → lifecycle/doctor/doctor.py
- `SpecFolder` --uses--> `PreviewScreen`  [INFERRED]
  spec/folder/folder.py → lifecycle/preview/screen.py
- `SetupVerification` --uses--> `Toolset`  [INFERRED]
  setup/check/verification/verification.py → lifecycle/toolset/toolset.py
- `InitFlow` --uses--> `Toolset`  [INFERRED]
  setup/flow/init/flow.py → lifecycle/toolset/toolset.py

## Import Cycles
- None detected.

## Communities (276 total, 251 thin omitted)

### Community 4 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, StepRunFactory

### Community 9 - "CheckTouchedHook"
Cohesion: 0.06
Nodes (3): WorkerChange, FixRound, CheckTouchedHook

### Community 10 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): PageTemplateSource, TemplateSectionCheck, SpecTemplateSet

### Community 12 - "setup_errors.py"
Cohesion: 0.07
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 13 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 15 - "MachineCheck"
Cohesion: 0.06
Nodes (3): MachineCheck, MachineProbeFactory, MachineProbe

### Community 18 - "spec_errors.py"
Cohesion: 0.08
Nodes (17): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+9 more)

### Community 22 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 25 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 27 - "HookSetFile"
Cohesion: 0.10
Nodes (5): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError, HookSetFile

### Community 52 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 56 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 58 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 59 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 73 - "setup_replay_errors.py"
Cohesion: 0.20
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 88 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 108 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 113 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 118 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 121 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 122 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 123 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 124 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 125 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 139 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **251 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `upgrade.py`, `.__init__`, `.__init__`, `Doctor`, `.__init__`, `.__init__`, `StepRender`, `InitFlow`, `ScopeRender`, `SetupPlan`, `RuleRender`, `SetupGeneration`, `Interview`, `StepPerformer`, `SetupPreview`, `SetupReplay`, `UnattendedSummary`, `SetupInterruption`, `Upgrade`, `InterviewSkillInstall`, `SetupVerification`, `.__init__`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.05737704918032787 - nodes in this community are weakly interconnected._
- **Why does `InitFlow` connect `InitFlow` to `init/flow.py`, `Toolset`, `SetupPreview`, `WizardConfiguration`, `AiToolStep`, `PackSet`, `SetupGeneration`, `.confirm`, `SetupInterruption`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07622504537205081 - nodes in this community are weakly interconnected._
- **Why does `Upgrade` connect `Upgrade` to `._upgrade_scope`, `upgrade.py`, `Toolset`, `ScopeRender`, `UpgradeDiff`, `LifecycleFlow`, `MergeScreen`, `._replaceable`, `._offered`, `BackupFolder`, `PreviewScreen`, `.__init__`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.08145363408521303 - nodes in this community are weakly interconnected._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._