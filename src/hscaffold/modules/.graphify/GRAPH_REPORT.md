# Graph Report - modules

## Corpus Check
- 197 files · ~80,122 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2159 nodes · 3559 edges · 213 communities (21 shown, 192 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 105 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- SetupSequence
- Upgrade
- InterviewKeyCarrier
- ManagementToolStep
- setup_errors.py
- AiToolStep
- LanguageStep
- Uninstall
- .confirm
- AnswerRecorder
- ScopeRender
- rule_errors.py
- AtomicWrite
- interviews/exceptions/interview_errors.py
- SetupStateFile
- StepRender
- selection.py
- InterviewReportScreen
- UpgradeDiff
- RuleIndexFile
- InitFlow
- Toolset
- Doctor
- MachineCheck
- SetupPlan
- EnforcementRegistryFile
- InterviewResume
- SpecFolder
- RuleText
- InterviewReview
- PackSet
- InterviewFile
- SetupGeneration
- Interview
- FragmentFile
- lifecycle_errors.py
- LifecycleFlow
- RulePageFile
- RuleCheck
- topics
- topics
- setup/exceptions/interview_errors.py
- StepPerformer
- spec_errors.py
- GitHostStep
- QuestionScreen
- RulesFlow
- SetupPreview
- WelcomeScreen
- RuleCreation
- ProposalScan
- CompletionScreen
- SetupReplay
- WizardStep
- UnattendedSummary
- .__init__
- .review
- RuleReportScreen
- ModuleStep
- SetupVerification
- SpecTemplateSet
- CoverageFile
- ProjectStep
- CatalogFile
- SetupInterruption
- DiagnosticPrinter
- QuestionSource
- WizardConfiguration
- FolderCheck
- InterviewReport
- SESetupReplayError
- SESetupStateFileError
- RuleCheckFlow
- RegistryCheck
- RepositoryInit
- SetupLaunch
- SESetupResumeError
- SummaryBuilder
- RuleEnforcement
- atomic_write_errors.py
- templates
- rows
- SEPackSetError
- SESetupSequenceError
- SEStepWriterError
- repository_init_errors.py
- SESetupConfigurationError
- markers
- SESetupVerificationError

## God Nodes (most connected - your core abstractions)
1. `Toolset` - 35 edges
2. `InterviewRecordFile` - 24 edges
3. `PackSet` - 24 edges
4. `StepPerformer` - 19 edges
5. `Uninstall` - 18 edges
6. `RuleIndexFile` - 18 edges
7. `InitFlow` - 18 edges
8. `Interview` - 17 edges
9. `SummaryBuilder` - 17 edges
10. `SpecFolder` - 17 edges

## Surprising Connections (you probably didn't know these)
- `SpecFolder` --uses--> `BackupFolder`  [INFERRED]
  specs/folders/folder.py → lifecycle/backups/folder.py
- `SetupVerification` --uses--> `Doctor`  [INFERRED]
  setup/verifications/verification.py → lifecycle/doctors/doctor.py
- `SpecFolder` --uses--> `PreviewScreen`  [INFERRED]
  specs/folders/folder.py → lifecycle/previews/screen.py
- `SetupGeneration` --uses--> `Toolset`  [INFERRED]
  setup/generations/generation.py → lifecycle/toolsets/toolset.py
- `InitFlow` --uses--> `Toolset`  [INFERRED]
  setup/init_flows/init_flow.py → lifecycle/toolsets/toolset.py

## Import Cycles
- None detected.

## Communities (213 total, 192 thin omitted)

### Community 2 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 4 - "Upgrade"
Cohesion: 0.05
Nodes (3): BackupFolder, PreviewScreen, Upgrade

### Community 6 - "ManagementToolStep"
Cohesion: 0.06
Nodes (3): CredentialScan, ManagementToolStep, TokenCheck

### Community 7 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 18 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 20 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.10
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 44 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 48 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 49 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 50 - "setup/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 52 - "spec_errors.py"
Cohesion: 0.17
Nodes (7): SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecModuleOff, SESpecTemplateNoSection, SESpecTemplateSectionRemoved, SESpecTemplateSetUnreadable

### Community 80 - "SESetupReplayError"
Cohesion: 0.18
Nodes (5): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError

### Community 81 - "SESetupStateFileError"
Cohesion: 0.18
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 86 - "SESetupResumeError"
Cohesion: 0.22
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 89 - "atomic_write_errors.py"
Cohesion: 0.32
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 90 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

### Community 91 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 92 - "SEPackSetError"
Cohesion: 0.29
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 93 - "SESetupSequenceError"
Cohesion: 0.29
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 94 - "SEStepWriterError"
Cohesion: 0.29
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 105 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **192 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `.__init__`, `.__init__`, `SetupPlan`, `folders/folder.py`, `.__init__`, `Upgrade`, `SetupVerification`, `SetupGeneration`, `SetupInterruption`, `Interview`, `ScopeRender`, `StepPerformer`, `StepRender`, `SetupPreview`, `InitFlow`, `SetupReplay`, `Doctor`, `UnattendedSummary`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.07890122735242548 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `.__init__`, `InterviewResume`, `InterviewKeyCarrier`, `InterviewReview`, `interview.py`, `QuestionSource`, `InterviewReport`, `AnswerRecorder`, `ScopeRender`, `ProposalScan`, `Toolset`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06359189378057302 - nodes in this community are weakly interconnected._
- **Why does `AnswerRecorder` connect `AnswerRecorder` to `Interview`, `interview.py`, `InterviewKeyCarrier`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05279034690799397 - nodes in this community are weakly interconnected._