# Graph Report - module

## Corpus Check
- 236 files · ~115,651 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3122 nodes · 5285 edges · 269 communities (21 shown, 248 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 123 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewAnswers
- SpecPageCreation
- RuleEnforcer
- AnswerRecorder
- InterviewRecordFile
- SummaryFlow
- Doctor
- InterviewReport
- Upgrade
- InterviewFile
- SpecDocument
- SetupReplay
- interview_errors.py
- spec_errors.py
- ManagementToolStep
- ticket_errors.py
- RuleIndexFile
- CheckTouchedHook
- StepFiles
- RuleCheck
- LanguageStep
- rule_errors.py
- RulePageFile
- SpecTree
- SetupStateFile
- Roadmap
- SpecIdCheck
- SpecFolder
- PlannerFacts
- selection.py
- UpgradePreview
- SpecPageNavigation
- SpecPageTemplate
- UpgradeDiff
- RepositoryInit
- SpecIdAllocator
- EnforcementRegistryFile
- LifecycleFlow
- ScopeRender
- EnforcerCommandRun
- FormatEditedHook
- RuleRender
- InitFlow
- AiToolStep
- SetupWizard
- SpecCheck
- TicketCheck
- TicketProgressFile
- GitHostStep
- MachineCheck
- MachineProbe
- TicketPlanning
- HookFlow
- Uninstall
- SetupSequence
- InterviewResume
- TicketOpening
- SetupGeneration
- SetupResume
- WizardStep
- TicketPlanFile
- PackSet
- ProjectStep
- Interview
- SpecNavigationCheck
- StepPerformer
- StepRun
- topics
- topics
- TicketFlow
- TicketAgent
- QuestionScreen
- RulesFlow
- Hook
- ProposalScan
- SpecSectionCheck
- .review
- SELifecycleError
- RuleEnforcement
- HookSetFile
- ModuleStep
- PlanApprovalGate
- SpecFlow
- PlanArrangement
- QuestionSource
- SESetupStateFileError
- PerformedStep
- StructuralCheck
- InterviewSkillInstall
- kinds
- kinds
- SEHookError
- PerformedStepFactory
- SESetupResumeError
- BackupFolder
- step_writer_errors.py
- templates
- SEPackSetError
- SESetupSequenceError
- StepRunFactory
- rows
- ResumeOutcome
- SESetupVerificationError
- SERepositoryInitError
- markers
- SESetupConfigurationError

## God Nodes (most connected - your core abstractions)
1. `SpecDocument` - 57 edges
2. `SpecTree` - 42 edges
3. `TicketPlanFile` - 30 edges
4. `InterviewRecordFile` - 29 edges
5. `SummaryFlow` - 26 edges
6. `RuleEnforcer` - 25 edges
7. `Upgrade` - 23 edges
8. `SetupWizard` - 23 edges
9. `InitFlow` - 22 edges
10. `RuleIndexFile` - 21 edges

## Surprising Connections (you probably didn't know these)
- `SpecFolder` --uses--> `BackupFolder`  [INFERRED]
  spec/folder/folder.py → lifecycle/backup/backup.py
- `SpecFolder` --uses--> `UpgradeDiff`  [INFERRED]
  spec/folder/folder.py → lifecycle/upgrade/diff/diff.py
- `SpecFolder` --uses--> `UpgradePreview`  [INFERRED]
  spec/folder/folder.py → lifecycle/upgrade/preview/preview.py
- `InterviewSkillInstall` --uses--> `ScopeRender`  [INFERRED]
  setup/interview/skill/install.py → lifecycle/upgrade/render/render.py
- `SetupVerification` --uses--> `Doctor`  [INFERRED]
  setup/check/verification/verification.py → lifecycle/doctor/doctor.py

## Import Cycles
- None detected.

## Communities (269 total, 248 thin omitted)

### Community 1 - "InterviewAnswers"
Cohesion: 0.05
Nodes (12): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+4 more)

### Community 12 - "InterviewFile"
Cohesion: 0.06
Nodes (3): CatalogFile, CoverageFile, InterviewFile

### Community 15 - "SetupReplay"
Cohesion: 0.05
Nodes (8): FolderCheck, SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError, SetupReplay

### Community 16 - "interview_errors.py"
Cohesion: 0.07
Nodes (19): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewMarkersUnreadable (+11 more)

### Community 17 - "spec_errors.py"
Cohesion: 0.08
Nodes (18): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+10 more)

### Community 19 - "ticket_errors.py"
Cohesion: 0.08
Nodes (17): SETicketAgentAnswerInvalid, SETicketCheckFailed, SETicketConfigRefused, SETicketError, SETicketIdInvalid, SETicketItemUnknown, SETicketModuleOff, SETicketPlanApproved (+9 more)

### Community 27 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 78 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 79 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 89 - "SELifecycleError"
Cohesion: 0.15
Nodes (6): SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 100 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 106 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 107 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 108 - "SEHookError"
Cohesion: 0.22
Nodes (4): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError

### Community 110 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 113 - "step_writer_errors.py"
Cohesion: 0.32
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 114 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 118 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 119 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 121 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 136 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **248 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleEnforcer` connect `RuleEnforcer` to `RuleCheck`, `logging`, `EnforcerCommandRun`, `.__init__`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `SpecFlowchartCheck` and `SpecNavigationCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.07067603160667252 - nodes in this community are weakly interconnected._
- **Why does `SpecDocument` connect `SpecDocument` to `logging`, `SpecIdCheck`, `.add`, `StructuralCheck`, `SpecNavigationCheck`, `SpecSectionCheck`, `.__init__`, `SpecTree`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `SpecTree` (e.g. with `SpecCheck` and `SpecFlowchartCheck`) actually correct?**
  _`SpecTree` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewAnswers` be split into smaller, more focused modules?**
  _Cohesion score 0.054098360655737705 - nodes in this community are weakly interconnected._
- **Why does `RulePageFile` connect `RulePageFile` to `RuleCheck`, `logging`, `RuleIndexFile`, `.__init__`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._