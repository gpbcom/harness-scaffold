# Graph Report - hscaffold

## Corpus Check
- 656 files · ~164,732 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 5575 nodes · 9742 edges · 582 communities (125 shown, 457 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 896 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolScope
- Manifest
- HarnessConfig
- LineKind
- Doctor
- TypeScriptPack
- OverrideMerge
- HarnessConfigFile
- SetupSummary
- WizardAnswers
- LanguageStep
- PlanTask
- InterviewRecordFile
- AiToolAdapter
- LanguagePack
- Registry
- PythonPack
- RegistryEntry
- ManagementToolStep
- TerminalConsole
- SetupStep
- InterviewAnswer
- InterviewRecord
- GitHostStep
- FragmentTopic
- SEInvalidInterviewAnswerException
- InterviewTopic
- InitFlow
- SummaryScreen
- ScanFinding
- Topic
- Prompt
- ExitCode
- ProjectFacts
- SetupState
- AiToolStep
- SEInvalidInterviewQuestionException
- Uninstall
- interviews/exceptions/interview_errors.py
- InterviewQuestion
- AnswerRecorder
- InterviewResume
- InterviewModel
- SetupGeneration
- HeadlessCommand
- hscaffold_exceptions
- DriftReport
- TopicQuestion
- SEInvalidInterviewRecordException
- InterviewKeyCarrier
- ProjectStep
- ModeProbe
- AgentOutputReader
- ClaudeCodeAdapter
- QuestionOption
- SEInvalidInterviewTopicException
- PackDescription
- SEInvalidPlanTaskException
- InterviewReportScreen
- SetupResume
- ToolAvailability
- FileKind
- ManifestFile
- SettingsFile
- Template
- InterviewRevisit
- Lack
- AgentRequest
- HscaffoldCommand
- PackageVersion
- SEInvalidModelException
- CoverageRow
- SEInvalidTopicException
- CodeItem
- ChangePreview
- SEInvalidSetupStepException
- SEGraphError
- TypeScriptCodeItemScanner
- SettingsMerge
- FileChange
- DriftFinding
- SEInvalidManagedFileException
- InterviewAnswers
- InterviewFile
- ToolFolder
- PackRule
- SEInvalidChangePreviewException
- CheckResult
- EslintSettingReader
- SettingReader
- ScopeSpec
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- LifecycleCommand
- .uninstall
- SecretMask
- Catalog
- topics
- topics
- UpgradeCommand
- ContentDigest
- TextFile
- SEInvalidAgentRequestException
- adapter_errors.py
- SEInvalidHarnessConfigException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- lifecycle_errors.py
- setup/exceptions/interview_errors.py
- StepPerformer
- CodexOutputReader
- FixedCommandResult
- LifecycleFlow
- InterviewReview
- FixedCommand
- TsconfigSettingReader
- AgentOutput
- harness_file_errors.py
- RenderedFile
- RunnableFactory
- AdapterDescription
- SEInvalidFileSpecException
- TopicCondition
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- SEInvalidQuestionOptionException
- SEInvalidPackDescriptionException
- PackSetting
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- Upgrade
- setup_replay_errors.py
- SetupStepRunner
- SummaryTable
- OverrideFolder
- TopicOption
- AtomicWrite
- InterviewReport
- SetupWizard
- TypeScriptSkeleton
- AsyncRunnable
- Runnable
- AgentTier
- CursorAdapter
- LogSetup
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
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- SEInvalidOverrideReportException
- SEInvalidCheckResultException
- SummaryClash
- SEInvalidSummaryFileGroupException
- DiagnosticPrinter
- PreviewScreen
- CatalogFile
- setup_state_file_errors.py
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- AntigravityRuleCheck
- FolderCheck
- RepositoryInit
- options
- PrettierSettingReader
- AntigravityAdapter
- templates
- CursorOutputReader
- templates
- GeminiAdapter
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
- setup_resume_errors.py
- ErrorReport
- terminal_errors.py
- BackupFolder
- FixedCommandFactory
- topics
- VersionFlag
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- FixedCommandStatus
- CostClass
- SEInvalidScopeRootsException
- SEInvalidPackOwnershipException
- atomic_write_errors.py
- rows
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- BaseRunnable
- SEInvalidModulesConfigException
- CheckStatus
- markers
- repository_init_errors.py
- setup_verification_errors.py

## God Nodes (most connected - your core abstractions)
1. `ExitCode` - 124 edges
2. `HarnessConfig` - 108 edges
3. `TerminalConsole` - 101 edges
4. `AiToolAdapter` - 71 edges
5. `AiToolScope` - 71 edges
6. `InterviewRecord` - 68 edges
7. `SEInvalidModelException` - 64 edges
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

## Communities (582 total, 457 thin omitted)

### Community 0 - "AiToolScope"
Cohesion: 0.03
Nodes (9): DoctorCommand, InterviewCommand, AiToolId, AiToolScope, ScopeRoots, Toolset, ScopeRender, Interview (+1 more)

### Community 2 - "Manifest"
Cohesion: 0.04
Nodes (9): Generation, PackClaim, ManagedFile, ManifestEntry, Manifest, OverrideReport, PackOwnership, UpgradeDiff (+1 more)

### Community 3 - "HarnessConfig"
Cohesion: 0.04
Nodes (7): AiToolConfig, HarnessConfig, CredentialScan, PackSet, SetupPlan, RegistryCheck, SetupReplay

### Community 5 - "LineKind"
Cohesion: 0.04
Nodes (6): SetupInterruption, StepState, ProgressTracker, LineKind, ThemeRole, Theme

### Community 6 - "Doctor"
Cohesion: 0.05
Nodes (6): DoctorCheck, CheckSection, CheckStatus, Diagnostic, Doctor, SetupVerification

### Community 8 - "TypeScriptPack"
Cohesion: 0.04
Nodes (4): CiStep, ToolchainCommand, TypeScriptToolchain, TypeScriptPack

### Community 9 - "OverrideMerge"
Cohesion: 0.05
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 10 - "HarnessConfigFile"
Cohesion: 0.05
Nodes (3): HarnessConfigFile, HarnessSection, LanguageConfig

### Community 12 - "SetupSummary"
Cohesion: 0.05
Nodes (5): SummaryFileGroup, SetupSummary, SetupPreview, SummaryBuilder, UnattendedSummary

### Community 13 - "WizardAnswers"
Cohesion: 0.05
Nodes (5): ModulesConfig, WizardAnswers, WizardConfiguration, ModuleStep, WizardStep

### Community 14 - "LanguageStep"
Cohesion: 0.05
Nodes (4): LanguageChoice, LanguageStep, ToolchainQuestion, ChoicePrompt

### Community 16 - "PlanTask"
Cohesion: 0.06
Nodes (3): AgentRole, PlanTask, TaskGraph

### Community 19 - "LanguagePack"
Cohesion: 0.06
Nodes (4): SkeletonFile, ManagedFileKind, StepRender, LanguagePack

### Community 20 - "Registry"
Cohesion: 0.06
Nodes (3): RegistryKind, EntryPointScanner, Registry

### Community 22 - "PythonPack"
Cohesion: 0.06
Nodes (3): PackRecognition, RelativePath, PythonPack

### Community 23 - "RegistryEntry"
Cohesion: 0.08
Nodes (3): RegistryContract, RegistryEntry, ContractVerifier

### Community 24 - "ManagementToolStep"
Cohesion: 0.07
Nodes (4): ProjectManagementTool, ProjectManagementConfig, ManagementToolStep, TokenCheck

### Community 25 - "TerminalConsole"
Cohesion: 0.07
Nodes (3): DriftReportPrinter, WelcomeScreen, TerminalConsole

### Community 31 - "GitHostStep"
Cohesion: 0.08
Nodes (3): GitHost, GitConfig, GitHostStep

### Community 32 - "FragmentTopic"
Cohesion: 0.08
Nodes (3): Fragment, FragmentTopic, FragmentFile

### Community 33 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 34 - "InterviewTopic"
Cohesion: 0.08
Nodes (3): InterviewPart, TopicState, InterviewTopic

### Community 35 - "InitFlow"
Cohesion: 0.09
Nodes (5): SummaryChoice, SummaryGroupKind, SummaryStep, SummaryConfirmation, InitFlow

### Community 36 - "SummaryScreen"
Cohesion: 0.06
Nodes (3): QuestionScreen, SummaryScreen, TerminalView

### Community 37 - "ScanFinding"
Cohesion: 0.08
Nodes (3): ScanFinding, ScanMarker, ProposalScan

### Community 38 - "Topic"
Cohesion: 0.11
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 40 - "ExitCode"
Cohesion: 0.11
Nodes (11): ExitCode, SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError (+3 more)

### Community 43 - "AiToolStep"
Cohesion: 0.08
Nodes (3): AiToolStep, ConfirmAnswer, ConfirmPrompt

### Community 44 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 46 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.11
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 51 - "InterviewModel"
Cohesion: 0.09
Nodes (3): Coverage, InterviewModel, CoverageFile

### Community 52 - "SetupGeneration"
Cohesion: 0.11
Nodes (3): CompletionScreen, SetupGeneration, SetupSequence

### Community 54 - "hscaffold_exceptions"
Cohesion: 0.11
Nodes (9): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager, SEDriftReportInvalidFindings, SEInvalidDriftReportException, SESetupConfigurationError, SESetupConfigurationIncompleteError, SEFixedCommandError (+1 more)

### Community 57 - "SEInvalidInterviewRecordException"
Cohesion: 0.13
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 64 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 66 - "SEInvalidPlanTaskException"
Cohesion: 0.14
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 70 - "FileKind"
Cohesion: 0.14
Nodes (3): CodexAdapter, AdapterCapability, FileKind

### Community 78 - "PackageVersion"
Cohesion: 0.11
Nodes (3): InitCommand, SetupLaunch, PackageVersion

### Community 79 - "SEInvalidModelException"
Cohesion: 0.13
Nodes (6): SEError, SEException, SEInvalidModelException, SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 81 - "SEInvalidTopicException"
Cohesion: 0.15
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 84 - "SEInvalidSetupStepException"
Cohesion: 0.15
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 85 - "SEGraphError"
Cohesion: 0.15
Nodes (8): SEGraphAgentUnknown, SEGraphCycle, SEGraphDependencyUnknown, SEGraphEmpty, SEGraphError, SEGraphFileShared, SEGraphTaskDuplicated, SEGraphTestsMissing

### Community 90 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 96 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 101 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 108 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 109 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 113 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 114 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 115 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 116 - "SEInvalidTopicQuestionException"
Cohesion: 0.19
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 117 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 118 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 119 - "SEInvalidSetupStateException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 120 - "SEInvalidSetupSummaryException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 121 - "lifecycle_errors.py"
Cohesion: 0.19
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 122 - "setup/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 133 - "harness_file_errors.py"
Cohesion: 0.22
Nodes (6): SEHarnessFileError, SEHarnessFileKeyInvalid, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 137 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 139 - "SEInvalidCatalogException"
Cohesion: 0.22
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 140 - "SEInvalidCoverageRowException"
Cohesion: 0.22
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 141 - "SEInvalidProjectFactsException"
Cohesion: 0.22
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 142 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 143 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 145 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 146 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 148 - "setup_replay_errors.py"
Cohesion: 0.22
Nodes (6): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError

### Community 164 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 165 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 167 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 168 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 169 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 170 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 171 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 172 - "SEInvalidFragmentTopicException"
Cohesion: 0.25
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 173 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 174 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 175 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 176 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 177 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 178 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 179 - "SEInvalidCheckResultException"
Cohesion: 0.25
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 181 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.25
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 185 - "setup_state_file_errors.py"
Cohesion: 0.25
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 186 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 200 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 203 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 205 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 207 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 208 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 209 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 210 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 211 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 212 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 213 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 214 - "SEInvalidFixedCommandResultException"
Cohesion: 0.31
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 215 - "SEInvalidCoverageException"
Cohesion: 0.31
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 216 - "SEInvalidTopicOptionException"
Cohesion: 0.31
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 217 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 218 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 219 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 220 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 221 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 222 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 223 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 224 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 225 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 227 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 228 - "SEInvalidLanguageChoiceException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 230 - "SEInvalidSummaryClashException"
Cohesion: 0.31
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 231 - "SEInvalidWizardAnswersException"
Cohesion: 0.31
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 232 - "setup_resume_errors.py"
Cohesion: 0.31
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 234 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 240 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 244 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 245 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 246 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 249 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 250 - "SEInvalidPackOwnershipException"
Cohesion: 0.38
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 251 - "atomic_write_errors.py"
Cohesion: 0.38
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 252 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 253 - "pack_set_errors.py"
Cohesion: 0.38
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 254 - "setup_sequence_errors.py"
Cohesion: 0.38
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 255 - "step_writer_errors.py"
Cohesion: 0.38
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 265 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **457 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidFileSpecException`, `SEInvalidCatalogException`, `SEInvalidCoverageRowException`, `SEInvalidProjectFactsException`, `SEInvalidQuestionOptionException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `SEInvalidInterviewAnswerException`, `SEInvalidToolAvailabilityException`, `ExitCode`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidFragmentTopicException`, `SEInvalidInterviewQuestionException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidPackSettingException`, `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidCheckResultException`, `SEInvalidSummaryFileGroupException`, `hscaffold_exceptions`, `SEInvalidInterviewRecordException`, `SEInvalidInterviewTopicException`, `SEInvalidPlanTaskException`, `InterviewAnswers`, `SEInvalidTopicException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidSetupStepException`, `SEInvalidFixedCommandResultException`, `SEInvalidCoverageException`, `SEInvalidTopicOptionException`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidManagedFileException`, `SEInvalidChangePreviewException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`, `SEInvalidLanguageChoiceException`, `SEInvalidSummaryClashException`, `SEInvalidWizardAnswersException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidTopicQuestionException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidSetupStateException`, `SEInvalidSetupSummaryException`, `SEInvalidScopeRootsException`, `SEInvalidPackOwnershipException`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 95 inferred relationships involving `ExitCode` (e.g. with `LifecycleCommand` and `SEHarnessFileKeyInvalid`) actually correct?**
  _`ExitCode` has 95 INFERRED edges - model-reasoned connections that need verification._
- **Should `AiToolScope` be split into smaller, more focused modules?**
  _Cohesion score 0.0289395070948469 - nodes in this community are weakly interconnected._
- **Why does `ExitCode` connect `ExitCode` to `AiToolScope`, `InterviewReview`, `HarnessConfig`, `LineKind`, `harness_file_errors.py`, `Doctor`, `repository_init_errors.py`, `setup_verification_errors.py`, `Upgrade`, `setup_replay_errors.py`, `InterviewReport`, `SetupWizard`, `InitFlow`, `generation_errors.py`, `Uninstall`, `interviews/exceptions/interview_errors.py`, `language_pack_errors.py`, `InterviewResume`, `SetupGeneration`, `hscaffold_exceptions`, `DriftReport`, `setup_state_file_errors.py`, `registry_errors.py`, `InterviewRevisit`, `PackageVersion`, `SEInvalidModelException`, `SEGraphError`, `LifecycleCommand`, `setup_resume_errors.py`, `ErrorReport`, `terminal_errors.py`, `adapter_errors.py`, `lifecycle_errors.py`, `setup/exceptions/interview_errors.py`, `atomic_write_errors.py`, `pack_set_errors.py`, `setup_sequence_errors.py`, `step_writer_errors.py`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `HarnessConfig` (e.g. with `AiToolAdapter` and `HarnessConfigFile`) actually correct?**
  _`HarnessConfig` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.03474747474747475 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `AiToolScope`, `typing`, `Doctor`, `TypeScriptPack`, `HarnessConfigFile`, `SetupSummary`, `WizardAnswers`, `AiToolAdapter`, `Upgrade`, `LanguagePack`, `PythonPack`, `ManagementToolStep`, `GitHostStep`, `InitFlow`, `SetupGeneration`, `ProjectStep`, `Template`, `.validate_modules`, `StepPerformer`, `LifecycleFlow`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._