# Graph Report - module

## Corpus Check
- 280 files · ~111,874 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3194 nodes · 5272 edges · 294 communities (24 shown, 270 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 150 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupStateFile
- Upgrade
- InterviewRecordFile
- SetupSequence
- SpecDocument
- Doctor
- InterviewKeyCarrier
- SESetupError
- ManagementToolStep
- SpecTree
- HookEventReader
- spec_errors.py
- LanguageStep
- .confirm
- SpecTemplateSet
- rule_errors.py
- AnswerRecorder
- SpecIdAllocator
- Uninstall
- interview/exception/interview_errors.py
- SpecIdCheck
- SpecFolder
- RuleIndexFile
- touched.py
- selection.py
- InterviewReportScreen
- SpecPageCreation
- UpgradeDiff
- RepositoryInit
- CommandOutputReader
- StepRender
- EnforcerCommandRun
- FormatEditedHook
- Toolset
- UpgradeMerge
- ScopeRender
- RuleText
- MachineCheck
- RuleCheck
- RuleProof
- MachineProbe
- SetupPlan
- PerformedStepFactory
- CheckTouchedHook
- RulePageFile
- EnforcementRegistryFile
- InterviewResume
- SpecLinkCheck
- EnforcerJudge
- RuleDefinitionFile
- PackSet
- AiToolStep
- InterviewFile
- RuleReportScreen
- RuleRender
- InitFlow
- SetupGeneration
- SpecNavigationCheck
- FragmentFile
- LifecycleFlow
- RuleLayout
- setup/exception/interview_errors.py
- StepPerformer
- StepRun
- topics
- topics
- IdAllocationLock
- SpecPageNavigation
- GitHostStep
- WorkerChange
- SELifecycleError
- PreviewScreen
- QuestionScreen
- RulesFlow
- HookFlow
- WelcomeScreen
- SetupPreview
- SpecCheckReport
- SpecFolderContents
- RuleCreation
- ProposalScan
- SetupReplay
- CompletionScreen
- UnattendedSummary
- WizardStep
- SpecSectionCheck
- .review
- .__init__
- SetupVerification
- ModuleStep
- CoverageFile
- ProjectStep
- FixRound
- SetupInterruption
- CatalogFile
- SetupWizard
- SpecFlow
- PageBatchFile
- SpecKindCatalog
- QuestionSource
- FolderCheck
- SetupLaunch
- SESetupReplayError
- SESetupStateFileError
- InterviewReport
- InterviewRevisit
- WizardConfiguration
- StructuralCheck
- PageTemplateSource
- RuleCheckFlow
- RuleSource
- RegistryCheck
- setup_resume_errors.py
- Interview
- InterviewSkillInstall
- kinds
- kinds
- PageFileName
- SpecWriteTransaction
- SummaryBuilder
- BackupFolder
- step_writer_errors.py
- templates
- SEPackSetError
- SESetupSequenceError
- SEAtomicWriteError
- rows
- SESetupVerificationError
- SERepositoryInitError
- markers
- SESetupConfigurationError

## God Nodes (most connected - your core abstractions)
1. `SpecDocument` - 57 edges
2. `SpecTree` - 43 edges
3. `Toolset` - 35 edges
4. `PackSet` - 26 edges
5. `InterviewRecordFile` - 24 edges
6. `SpecPageCreation` - 22 edges
7. `SESpecError` - 21 edges
8. `Upgrade` - 20 edges
9. `StepPerformer` - 20 edges
10. `RuleText` - 19 edges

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

## Communities (294 total, 270 thin omitted)

### Community 3 - "SetupStateFile"
Cohesion: 0.06
Nodes (3): AtomicWrite, SetupStateFile, StepWriter

### Community 6 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, StepRunFactory

### Community 11 - "SESetupError"
Cohesion: 0.06
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 12 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, TokenCheck, ManagementToolStep

### Community 14 - "HookEventReader"
Cohesion: 0.06
Nodes (6): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError, HookEventReader, HookSetFile

### Community 15 - "spec_errors.py"
Cohesion: 0.07
Nodes (19): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable (+11 more)

### Community 22 - "rule_errors.py"
Cohesion: 0.09
Nodes (16): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError (+8 more)

### Community 27 - "interview/exception/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 70 - "setup/exception/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 73 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 74 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 79 - "SELifecycleError"
Cohesion: 0.13
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 114 - "SESetupReplayError"
Cohesion: 0.18
Nodes (5): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError

### Community 115 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 124 - "setup_resume_errors.py"
Cohesion: 0.27
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 127 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 128 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 135 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 136 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 137 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 138 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 139 - "SEAtomicWriteError"
Cohesion: 0.29
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 140 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 154 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **270 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `upgrade.py`, `Upgrade`, `Doctor`, `.__init__`, `.__init__`, `.__init__`, `StepRender`, `ScopeRender`, `SetupPlan`, `RuleRender`, `InitFlow`, `SetupGeneration`, `StepPerformer`, `SetupPreview`, `SetupReplay`, `UnattendedSummary`, `SetupVerification`, `SetupInterruption`, `Interview`, `InterviewSkillInstall`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `StructuralCheck` and `SpecFlowchartCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07548076923076923 - nodes in this community are weakly interconnected._
- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `BackupFolder`, `LifecycleFlow`, `UpgradeDiff`, `Toolset`, `ScopeRender`, `PreviewScreen`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `SpecTree` (e.g. with `StructuralCheck` and `SpecCheck`) actually correct?**
  _`SpecTree` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold_terminal_console_console` be split into smaller, more focused modules?**
  _Cohesion score 0.07231638418079096 - nodes in this community are weakly interconnected._
- **Why does `SpecDocument` connect `SpecDocument` to `logging`, `SpecNavigationCheck`, `SpecTree`, `StructuralCheck`, `SpecLinkCheck`, `SpecIdCheck`, `.__init__`, `SpecSectionCheck`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._