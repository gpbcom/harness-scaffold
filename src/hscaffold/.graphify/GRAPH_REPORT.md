# Graph Report - hscaffold

## Corpus Check
- 678 files · ~169,154 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 5749 nodes · 10043 edges · 584 communities (125 shown, 459 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 924 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TerminalConsole
- Toolset
- LineKind
- HscaffoldCommand
- WizardAnswers
- Manifest
- HarnessConfig
- ChangePreview
- AiToolAdapter
- RegistryEntry
- OverrideMerge
- ToolchainCommand
- PlanTask
- InterviewRecordFile
- HarnessConfigFile
- SEInvalidAgentRequestException
- Registry
- CodeItem
- LanguageStep
- Doctor
- SetupStep
- FileKind
- InterviewAnswer
- FragmentTopic
- SEInvalidInterviewAnswerException
- InterviewQuestion
- InterviewTopic
- Diagnostic
- LanguagePack
- SkeletonFile
- PythonPack
- InterviewRecord
- Upgrade
- Topic
- UpgradeDiff
- Prompt
- AgentRequest
- GitHostStep
- ProjectFacts
- Template
- ManagementToolStep
- SettingReader
- setup_replay_errors.py
- SecretMask
- TemplateRenderer
- SEInvalidInterviewQuestionException
- InterviewReport
- Uninstall
- interviews/exceptions/interview_errors.py
- SetupStateFile
- SetupState
- AnswerRecorder
- AgentOutputReader
- InterviewModel
- SetupSequence
- enum
- SEInvalidModelException
- TypeScriptPack
- AdapterCapability
- hscaffold_exceptions
- DriftReport
- ManifestFile
- TopicQuestion
- Interview
- ProposalScan
- SEInvalidInterviewRecordException
- PackSetting
- InterviewKeyCarrier
- SummaryBuilder
- HeadlessCommand
- InitFlow
- ModeProbe
- ExitCode
- SafetyScanFinding
- QuestionOption
- SEInvalidInterviewTopicException
- SEInvalidPlanTaskException
- SummaryConfirmation
- setup_errors.py
- InterviewReportScreen
- SetupResume
- AiToolId
- OverrideFolder
- SettingsFile
- InterviewRevisit
- EslintSettingReader
- CoverageRow
- SEInvalidTopicException
- PackDescription
- SEInvalidSetupStepException
- SetupWizard
- SEGraphError
- ClaudeCodeAdapter
- SafetyScanPattern
- SettingsMerge
- DriftFinding
- SEInvalidManagedFileException
- InterviewAnswers
- InterviewFile
- ScanPatternFile
- SafetyScanQuestion
- ToolFolder
- CiStep
- PackRule
- SEInvalidChangePreviewException
- CheckResult
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- LanguageConfig
- Catalog
- topics
- topics
- ContentDigest
- TextFile
- adapter_errors.py
- FileSpec
- GitConfig
- SEInvalidHarnessConfigException
- ModulesConfig
- SEInvalidManifestException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- SetupSummary
- lifecycle_errors.py
- setup/exceptions/interview_errors.py
- StepPerformer
- CodexOutputReader
- FixedCommandResult
- ToolAvailability
- PackRecognition
- LifecycleFlow
- InterviewResume
- StepWriter
- FixedCommand
- TsconfigSettingReader
- AgentOutput
- harness_file_errors.py
- RunnableFactory
- AdapterDescription
- SEInvalidFileSpecException
- TopicCondition
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- SEInvalidQuestionOptionException
- SEInvalidPackDescriptionException
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SEInvalidSafetyScanFindingException
- SummaryFileGroup
- SummaryTable
- TopicOption
- AtomicWrite
- CredentialScan
- AsyncRunnable
- Runnable
- generation_errors.py
- SEManifestFileError
- GitIgnoreFile
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidGitConfigException
- SEInvalidFragmentTopicException
- SEInvalidCiStepException
- SEInvalidCodeItemException
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- SEInvalidOverrideReportException
- SEInvalidSafetyScanPatternException
- SEInvalidCheckResultException
- SummaryClash
- SEInvalidSummaryFileGroupException
- CatalogFile
- setup_state_file_errors.py
- LineWrapper
- MultipleChoicePrompt
- AntigravityRuleCheck
- ProjectManagementConfig
- FolderCheck
- RepositoryInit
- options
- templates
- CursorAdapter
- CursorOutputReader
- templates
- templates
- SESettingsFileError
- SETemplateError
- SEInvalidAgentOutputException
- SEInvalidLackException
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
- SEInvalidFixedCommandResultException
- SEInvalidCoverageException
- SEInvalidTopicOptionException
- SEInvalidScanFindingException
- SEInvalidScanMarkerException
- SEInvalidPackRuleException
- SEInvalidSkeletonFileException
- SEInvalidFileChangeException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidRegistryContractException
- SEInvalidLanguageChoiceException
- SetupStepState
- SEInvalidSummaryClashException
- SEInvalidWizardAnswersException
- WizardConfiguration
- setup_resume_errors.py
- ErrorReport
- terminal_errors.py
- ProjectConfig
- BackupFolder
- FixedCommandFactory
- topics
- VersionFlag
- SETextFileError
- SEScanPatternFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- FixedCommandStatus
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- SEInvalidPackOwnershipException
- SafetyScanAnswer
- atomic_write_errors.py
- rows
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- BaseRunnable
- patterns
- SEInvalidModulesConfigException
- CheckStatus
- markers
- setup_verification_errors.py

## God Nodes (most connected - your core abstractions)
1. `ExitCode` - 124 edges
2. `HarnessConfig` - 108 edges
3. `TerminalConsole` - 105 edges
4. `AiToolAdapter` - 71 edges
5. `AiToolScope` - 71 edges
6. `InterviewRecord` - 68 edges
7. `SEInvalidModelException` - 67 edges
8. `LanguagePack` - 52 edges
9. `WizardAnswers` - 46 edges
10. `Toolset` - 46 edges

## Surprising Connections (you probably didn't know these)
- `AgentOutputReader` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/agent_output.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `AgentTier`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/enums.py
- `AiToolAdapter` --uses--> `AgentTool`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/enums.py
- `AiToolAdapter` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `AgentRequest`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/requests/request.py

## Import Cycles
- None detected.

## Communities (584 total, 459 thin omitted)

### Community 2 - "TerminalConsole"
Cohesion: 0.04
Nodes (8): DriftReportPrinter, DiagnosticPrinter, PreviewScreen, QuestionScreen, SummaryScreen, UnattendedSummary, TerminalConsole, TerminalView

### Community 3 - "Toolset"
Cohesion: 0.04
Nodes (6): ScopeRoots, Toolset, SetupGeneration, SetupInterruption, PackSet, SetupPreview

### Community 4 - "LineKind"
Cohesion: 0.04
Nodes (6): CompletionScreen, StepState, ProgressTracker, LineKind, ThemeRole, Theme

### Community 5 - "HscaffoldCommand"
Cohesion: 0.04
Nodes (8): DoctorCommand, HscaffoldCommand, InitCommand, InterviewCommand, LifecycleCommand, UninstallCommand, UpgradeCommand, PackageVersion

### Community 7 - "WizardAnswers"
Cohesion: 0.05
Nodes (5): WizardAnswers, AiToolStep, ModuleStep, ProjectStep, WizardStep

### Community 8 - "Manifest"
Cohesion: 0.06
Nodes (6): Generation, PackClaim, ManagedFile, ManifestEntry, Manifest, PackOwnership

### Community 9 - "HarnessConfig"
Cohesion: 0.05
Nodes (3): AiToolConfig, HarnessConfig, SetupPlan

### Community 10 - "ChangePreview"
Cohesion: 0.05
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 13 - "RegistryEntry"
Cohesion: 0.06
Nodes (4): RegistryContract, RegistryEntry, ContractVerifier, EntryPointScanner

### Community 15 - "OverrideMerge"
Cohesion: 0.07
Nodes (4): OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 16 - "ToolchainCommand"
Cohesion: 0.05
Nodes (4): CodeItemKind, CostClass, ToolchainCommand, TypeScriptToolchain

### Community 17 - "PlanTask"
Cohesion: 0.06
Nodes (3): AgentRole, PlanTask, TaskGraph

### Community 22 - "SEInvalidAgentRequestException"
Cohesion: 0.06
Nodes (21): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException, SEInvalidTopicQuestionException (+13 more)

### Community 23 - "Registry"
Cohesion: 0.07
Nodes (4): RegistryKind, RegistryCheck, SetupReplay, Registry

### Community 25 - "LanguageStep"
Cohesion: 0.07
Nodes (3): LanguageChoice, LanguageStep, ToolchainQuestion

### Community 26 - "Doctor"
Cohesion: 0.09
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Doctor

### Community 28 - "FileKind"
Cohesion: 0.08
Nodes (3): CodexAdapter, FileKind, ScopeSpec

### Community 31 - "FragmentTopic"
Cohesion: 0.08
Nodes (3): Fragment, FragmentTopic, FragmentFile

### Community 32 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 34 - "InterviewTopic"
Cohesion: 0.08
Nodes (3): InterviewPart, TopicState, InterviewTopic

### Community 38 - "SkeletonFile"
Cohesion: 0.07
Nodes (3): SkeletonFile, ManagedFileKind, TypeScriptSkeleton

### Community 41 - "Upgrade"
Cohesion: 0.07
Nodes (6): ScanQuestionView, ScanReview, SafetyScan, Upgrade, ConfirmAnswer, ConfirmPrompt

### Community 42 - "Topic"
Cohesion: 0.11
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 46 - "GitHostStep"
Cohesion: 0.08
Nodes (3): GitHost, GitHostStep, ChoicePrompt

### Community 49 - "ManagementToolStep"
Cohesion: 0.10
Nodes (3): ProjectManagementTool, ManagementToolStep, TokenCheck

### Community 50 - "SettingReader"
Cohesion: 0.10
Nodes (5): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError, SettingReader

### Community 51 - "setup_replay_errors.py"
Cohesion: 0.10
Nodes (11): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError, SERegistryContractError, SERegistryDuplicateNameError (+3 more)

### Community 54 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 55 - "InterviewReport"
Cohesion: 0.09
Nodes (3): RecordStatus, InterviewReport, InterviewReview

### Community 57 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.11
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 62 - "InterviewModel"
Cohesion: 0.09
Nodes (3): Coverage, InterviewModel, CoverageFile

### Community 64 - "enum"
Cohesion: 0.10
Nodes (3): GeminiAdapter, AgentTier, AgentTool

### Community 65 - "SEInvalidModelException"
Cohesion: 0.11
Nodes (8): SEError, SEException, SEInvalidModelException, SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException, SEFixedCommandError, SEFixedCommandUnstartable

### Community 68 - "hscaffold_exceptions"
Cohesion: 0.11
Nodes (9): SEOverrideError, SEOverrideInvalid, SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions, SESetupConfigurationError (+1 more)

### Community 74 - "SEInvalidInterviewRecordException"
Cohesion: 0.13
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 81 - "ExitCode"
Cohesion: 0.11
Nodes (3): ExitCode, SERepositoryInitError, SERepositoryInitGitFailed

### Community 84 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 85 - "SEInvalidPlanTaskException"
Cohesion: 0.14
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 86 - "SummaryConfirmation"
Cohesion: 0.16
Nodes (4): SummaryChoice, SummaryGroupKind, SummaryStep, SummaryConfirmation

### Community 87 - "setup_errors.py"
Cohesion: 0.14
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 96 - "SEInvalidTopicException"
Cohesion: 0.15
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 98 - "SEInvalidSetupStepException"
Cohesion: 0.15
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 100 - "SEGraphError"
Cohesion: 0.15
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 105 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 113 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 115 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 120 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 121 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 124 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 127 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 129 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 130 - "SEInvalidSetupStateException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 131 - "SEInvalidSetupSummaryException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 133 - "lifecycle_errors.py"
Cohesion: 0.19
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 134 - "setup/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 148 - "harness_file_errors.py"
Cohesion: 0.22
Nodes (6): SEHarnessFileError, SEHarnessFileKeyInvalid, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 151 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 153 - "SEInvalidCatalogException"
Cohesion: 0.22
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 154 - "SEInvalidCoverageRowException"
Cohesion: 0.22
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 155 - "SEInvalidProjectFactsException"
Cohesion: 0.22
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 156 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 157 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 158 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 159 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 160 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.22
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 169 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 170 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 172 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 173 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 174 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 175 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 176 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 177 - "SEInvalidFragmentTopicException"
Cohesion: 0.25
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 178 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 179 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 180 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 181 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 182 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 183 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.25
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 184 - "SEInvalidCheckResultException"
Cohesion: 0.25
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 186 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.25
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 188 - "setup_state_file_errors.py"
Cohesion: 0.25
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 197 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 198 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 201 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 202 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 205 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 206 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 207 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 208 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 209 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 210 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 211 - "SEInvalidFixedCommandResultException"
Cohesion: 0.31
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 212 - "SEInvalidCoverageException"
Cohesion: 0.31
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 213 - "SEInvalidTopicOptionException"
Cohesion: 0.31
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 214 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 215 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 216 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 217 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 218 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 219 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 220 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 221 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 222 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 223 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 224 - "SEInvalidLanguageChoiceException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 226 - "SEInvalidSummaryClashException"
Cohesion: 0.31
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 227 - "SEInvalidWizardAnswersException"
Cohesion: 0.31
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 229 - "setup_resume_errors.py"
Cohesion: 0.31
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 231 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 237 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 241 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 242 - "SEScanPatternFileError"
Cohesion: 0.38
Nodes (3): SEScanPatternFileError, SEScanPatternFileUnparsable, SEScanPatternFileUnreadable

### Community 243 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 244 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 246 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 247 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 248 - "SEInvalidPackOwnershipException"
Cohesion: 0.38
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 250 - "atomic_write_errors.py"
Cohesion: 0.38
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 251 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 252 - "pack_set_errors.py"
Cohesion: 0.38
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 253 - "setup_sequence_errors.py"
Cohesion: 0.38
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 254 - "step_writer_errors.py"
Cohesion: 0.38
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 258 - "patterns"
Cohesion: 0.33
Nodes (5): patterns, kind, name, pattern, what

### Community 264 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **459 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidManifestException`, `SEInvalidSetupStateException`, `SEInvalidSetupSummaryException`, `SEInvalidAgentRequestException`, `SEInvalidFileSpecException`, `SEInvalidCatalogException`, `SEInvalidCoverageRowException`, `SEInvalidProjectFactsException`, `SEInvalidQuestionOptionException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `SEInvalidInterviewAnswerException`, `SEInvalidSafetyScanFindingException`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidPlanTaskException`, `SEInvalidFragmentTopicException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidPackSettingException`, `SEInvalidToolchainCommandException`, `SEInvalidInterviewQuestionException`, `SEInvalidOverrideReportException`, `SEInvalidSafetyScanPatternException`, `SEInvalidCheckResultException`, `SEInvalidSummaryFileGroupException`, `hscaffold_exceptions`, `SEInvalidInterviewRecordException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `ExitCode`, `SEInvalidFixedCommandResultException`, `SEInvalidCoverageException`, `SEInvalidTopicOptionException`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidInterviewTopicException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidTopicException`, `SEInvalidRegistryContractException`, `SEInvalidLanguageChoiceException`, `SEInvalidSetupStepException`, `SEInvalidSummaryClashException`, `SEInvalidWizardAnswersException`, `SEInvalidManagedFileException`, `InterviewAnswers`, `SEInvalidChangePreviewException`, `SEInvalidPackRecognitionException`, `SEInvalidScopeRootsException`, `SEInvalidPackOwnershipException`, `SEInvalidHarnessConfigException`?**
  _High betweenness centrality (0.135) - this node is a cross-community bridge._
- **Are the 95 inferred relationships involving `ExitCode` (e.g. with `LifecycleCommand` and `SEHarnessFileKeyInvalid`) actually correct?**
  _`ExitCode` has 95 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.02932508104921898 - nodes in this community are weakly interconnected._
- **Why does `ExitCode` connect `ExitCode` to `Toolset`, `LineKind`, `HscaffoldCommand`, `lifecycle_errors.py`, `setup/exceptions/interview_errors.py`, `HarnessConfig`, `setup_verification_errors.py`, `InterviewResume`, `harness_file_errors.py`, `Registry`, `Doctor`, `Diagnostic`, `generation_errors.py`, `Upgrade`, `SettingReader`, `setup_replay_errors.py`, `InterviewReport`, `Uninstall`, `interviews/exceptions/interview_errors.py`, `setup_state_file_errors.py`, `SEInvalidModelException`, `hscaffold_exceptions`, `DriftReport`, `Interview`, `InitFlow`, `setup_errors.py`, `InterviewRevisit`, `SetupWizard`, `SEGraphError`, `setup_resume_errors.py`, `ErrorReport`, `terminal_errors.py`, `pack_set_errors.py`, `atomic_write_errors.py`, `adapter_errors.py`, `setup_sequence_errors.py`, `step_writer_errors.py`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `HarnessConfig` (e.g. with `AiToolAdapter` and `HarnessConfigFile`) actually correct?**
  _`HarnessConfig` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.06317954745812518 - nodes in this community are weakly interconnected._
- **Why does `TerminalConsole` connect `TerminalConsole` to `Toolset`, `LineKind`, `WizardAnswers`, `init_flow.py`, `LifecycleFlow`, `InterviewResume`, `Registry`, `LanguageStep`, `Doctor`, `SummaryTable`, `Upgrade`, `Prompt`, `GitHostStep`, `ManagementToolStep`, `InterviewReport`, `Uninstall`, `LineWrapper`, `MultipleChoicePrompt`, `Interview`, `InitFlow`, `ModeProbe`, `SummaryConfirmation`, `InterviewReportScreen`, `SetupResume`, `InterviewRevisit`, `SetupWizard`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._