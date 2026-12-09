# Graph Report - hscaffold

## Corpus Check
- 635 files · ~160,845 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 5402 nodes · 9497 edges · 553 communities (118 shown, 435 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 890 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TerminalConsole
- Toolset
- WizardAnswers
- Registry
- OverrideMerge
- ChangePreview
- RegistryEntry
- LanguagePack
- AiToolAdapter
- InterviewRecordFile
- ManagedFile
- HscaffoldCommand
- Uninstall
- Manifest
- CodeItem
- HarnessConfig
- SummaryBuilder
- ManagementToolStep
- SetupStep
- InterviewAnswer
- AiToolScope
- FragmentTopic
- SEInvalidInterviewAnswerException
- InterviewTopic
- GitHostStep
- ToolchainCommand
- InterviewRecord
- Topic
- FileKind
- ProjectStep
- AsyncRunnable
- HeadlessCommand
- Prompt
- TemplateRenderer
- AiToolStep
- ProgressTracker
- enum
- ProjectFacts
- SetupSummary
- setup_replay_errors.py
- PythonPack
- SecretMask
- SEInvalidInterviewQuestionException
- QuestionOption
- InterviewReport
- interviews/exceptions/interview_errors.py
- SetupStateFile
- Interview
- InterviewQuestion
- SetupState
- AnswerRecorder
- InterviewResume
- InterviewModel
- SetupSequence
- ExitCode
- TypeScriptPack
- TopicQuestion
- ProposalScan
- SEInvalidInterviewRecordException
- PackSetting
- StepRender
- InterviewKeyCarrier
- SummaryFileGroup
- ModeProbe
- AgentOutputReader
- SEInvalidInterviewTopicException
- Diagnostic
- setup_errors.py
- InterviewReportScreen
- ClaudeCodeAdapter
- OverrideFolder
- SettingsFile
- InterviewRevisit
- EslintSettingReader
- Lack
- AgentRequest
- CoverageRow
- SEInvalidTopicException
- PackDescription
- SEInvalidSetupStepException
- SetupWizard
- SettingsMerge
- DriftFinding
- SEInvalidManagedFileException
- InterviewAnswers
- HarnessConfigFile
- SEInvalidModelException
- InterviewFile
- ToolFolder
- CiStep
- RelativePath
- PackRule
- SkeletonFile
- SEInvalidChangePreviewException
- CheckResult
- LifecycleFlow
- SettingReader
- TypeScriptToolchain
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- LanguageConfig
- Catalog
- OverrideReport
- UpgradeDiff
- topics
- topics
- Template
- TextFile
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- SEInvalidHarnessConfigException
- SEInvalidTopicQuestionException
- DoctorCheck
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- lifecycle_errors.py
- setup/exceptions/interview_errors.py
- ResumeOutcome
- CodexOutputReader
- InterviewCommand
- GitIgnoreFile
- ToolAvailability
- PackRecognition
- StepWriter
- TsconfigSettingReader
- AgentOutput
- harness_file_errors.py
- HarnessSection
- hscaffold_exceptions
- runnable_factory.py
- DriftReport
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
- SummaryTable
- ContentDigest
- TopicOption
- AtomicWrite
- CompletionScreen
- CredentialScan
- SetupPreview
- generation_errors.py
- SEManifestFileError
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidGitConfigException
- SEInvalidFragmentTopicException
- ScanFinding
- SEInvalidCiStepException
- SEInvalidCodeItemException
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- SEInvalidOverrideReportException
- SEInvalidCheckResultException
- SummaryClash
- SEInvalidSummaryFileGroupException
- CatalogFile
- setup_state_file_errors.py
- LineWrapper
- AntigravityRuleCheck
- DriftCheck
- FolderCheck
- RepositoryInit
- options
- templates
- CursorOutputReader
- templates
- templates
- SESettingsFileError
- SETemplateError
- SEInvalidAgentOutputException
- SEInvalidLackException
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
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
- topics
- VersionFlag
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidFragmentException
- SEInvalidPackRecognitionException
- CheckStatus
- SEInvalidScopeRootsException
- atomic_write_errors.py
- rows
- pack_set_errors.py
- setup_sequence_errors.py
- SEInvalidModulesConfigException
- CheckStatus
- markers
- repository_init_errors.py
- setup_verification_errors.py

## God Nodes (most connected - your core abstractions)
1. `ExitCode` - 123 edges
2. `HarnessConfig` - 108 edges
3. `TerminalConsole` - 101 edges
4. `AiToolAdapter` - 71 edges
5. `AiToolScope` - 71 edges
6. `InterviewRecord` - 68 edges
7. `SEInvalidModelException` - 62 edges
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

## Communities (553 total, 435 thin omitted)

### Community 0 - "TerminalConsole"
Cohesion: 0.03
Nodes (10): DriftReportPrinter, DiagnosticPrinter, PreviewScreen, QuestionScreen, SummaryScreen, TerminalConsole, LineKind, ThemeRole (+2 more)

### Community 4 - "Toolset"
Cohesion: 0.04
Nodes (9): LifecycleCommand, ScopeRoots, Doctor, Toolset, Upgrade, SetupGeneration, SetupInterruption, StepPerformer (+1 more)

### Community 5 - "WizardAnswers"
Cohesion: 0.05
Nodes (6): ModulesConfig, WizardAnswers, WizardConfiguration, InitFlow, ModuleStep, WizardStep

### Community 7 - "Registry"
Cohesion: 0.05
Nodes (5): RegistryKind, PackSet, RegistryCheck, SetupReplay, Registry

### Community 8 - "OverrideMerge"
Cohesion: 0.06
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 9 - "ChangePreview"
Cohesion: 0.05
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 10 - "RegistryEntry"
Cohesion: 0.06
Nodes (4): RegistryContract, RegistryEntry, ContractVerifier, EntryPointScanner

### Community 11 - "LanguagePack"
Cohesion: 0.05
Nodes (4): LanguageChoice, LanguageStep, ToolchainQuestion, LanguagePack

### Community 15 - "ManagedFile"
Cohesion: 0.08
Nodes (5): Generation, PackClaim, ManagedFile, ManifestEntry, PackOwnership

### Community 16 - "HscaffoldCommand"
Cohesion: 0.05
Nodes (6): DoctorCommand, HscaffoldCommand, InitCommand, UpgradeCommand, SetupLaunch, PackageVersion

### Community 17 - "Uninstall"
Cohesion: 0.05
Nodes (6): UninstallCommand, BackupFolder, Uninstall, SetupResume, ConfirmAnswer, ConfirmPrompt

### Community 22 - "HarnessConfig"
Cohesion: 0.08
Nodes (3): AiToolConfig, HarnessConfig, SetupPlan

### Community 23 - "SummaryBuilder"
Cohesion: 0.08
Nodes (5): SummaryChoice, SummaryGroupKind, SummaryStep, SummaryConfirmation, SummaryBuilder

### Community 24 - "ManagementToolStep"
Cohesion: 0.07
Nodes (4): ProjectManagementTool, ProjectManagementConfig, ManagementToolStep, TokenCheck

### Community 29 - "FragmentTopic"
Cohesion: 0.08
Nodes (3): Fragment, FragmentTopic, FragmentFile

### Community 30 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 31 - "InterviewTopic"
Cohesion: 0.08
Nodes (3): InterviewPart, TopicState, InterviewTopic

### Community 32 - "GitHostStep"
Cohesion: 0.09
Nodes (3): GitHost, GitConfig, GitHostStep

### Community 33 - "ToolchainCommand"
Cohesion: 0.07
Nodes (3): CodeItemKind, CostClass, ToolchainCommand

### Community 35 - "Topic"
Cohesion: 0.11
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 36 - "FileKind"
Cohesion: 0.09
Nodes (4): CodexAdapter, CursorAdapter, AdapterCapability, FileKind

### Community 37 - "ProjectStep"
Cohesion: 0.08
Nodes (3): ProjectConfig, ProjectStep, TextPrompt

### Community 38 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 44 - "enum"
Cohesion: 0.08
Nodes (3): AntigravityAdapter, AgentTier, AgentTool

### Community 47 - "setup_replay_errors.py"
Cohesion: 0.10
Nodes (11): SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayError, SESetupReplayFileError, SESetupReplayUnknownNameError, SERegistryContractError, SERegistryDuplicateNameError (+3 more)

### Community 50 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 52 - "InterviewReport"
Cohesion: 0.09
Nodes (3): RecordStatus, InterviewReport, InterviewReview

### Community 53 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.11
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 55 - "Interview"
Cohesion: 0.11
Nodes (3): AiToolId, Interview, InterviewSkillInstall

### Community 60 - "InterviewModel"
Cohesion: 0.09
Nodes (3): Coverage, InterviewModel, CoverageFile

### Community 62 - "ExitCode"
Cohesion: 0.10
Nodes (4): ExitCode, SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 66 - "SEInvalidInterviewRecordException"
Cohesion: 0.13
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 73 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 75 - "setup_errors.py"
Cohesion: 0.14
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 85 - "SEInvalidTopicException"
Cohesion: 0.15
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 87 - "SEInvalidSetupStepException"
Cohesion: 0.15
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 93 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 96 - "SEInvalidModelException"
Cohesion: 0.15
Nodes (5): SEError, SEException, SEInvalidModelException, SESetupConfigurationError, SESetupConfigurationIncompleteError

### Community 103 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 108 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 115 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 116 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 119 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 120 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 122 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 123 - "SEInvalidTopicQuestionException"
Cohesion: 0.19
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 125 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 126 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 127 - "SEInvalidSetupStateException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 128 - "SEInvalidSetupSummaryException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 130 - "lifecycle_errors.py"
Cohesion: 0.19
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 131 - "setup/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 142 - "harness_file_errors.py"
Cohesion: 0.22
Nodes (6): SEHarnessFileError, SEHarnessFileKeyInvalid, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 144 - "hscaffold_exceptions"
Cohesion: 0.19
Nodes (5): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 148 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 150 - "SEInvalidCatalogException"
Cohesion: 0.22
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 151 - "SEInvalidCoverageRowException"
Cohesion: 0.22
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 152 - "SEInvalidProjectFactsException"
Cohesion: 0.22
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 153 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 154 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 155 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 156 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 166 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 167 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 168 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 169 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 170 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 171 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 172 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 173 - "SEInvalidFragmentTopicException"
Cohesion: 0.25
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 175 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 176 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 177 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 178 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 179 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 180 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 181 - "SEInvalidCheckResultException"
Cohesion: 0.25
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 183 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.25
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 186 - "setup_state_file_errors.py"
Cohesion: 0.25
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 194 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 195 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 197 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 198 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 200 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 201 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 202 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 203 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 204 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 205 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 206 - "SEInvalidCoverageException"
Cohesion: 0.31
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 207 - "SEInvalidTopicOptionException"
Cohesion: 0.31
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 208 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 209 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 210 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 211 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 212 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 213 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 214 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 215 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 216 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 217 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 218 - "SEInvalidLanguageChoiceException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 220 - "SEInvalidSummaryClashException"
Cohesion: 0.31
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 221 - "SEInvalidWizardAnswersException"
Cohesion: 0.31
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 222 - "setup_resume_errors.py"
Cohesion: 0.31
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 224 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 229 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 232 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 233 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 234 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 235 - "SEInvalidFragmentException"
Cohesion: 0.38
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 236 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 238 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 239 - "atomic_write_errors.py"
Cohesion: 0.38
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 240 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 241 - "pack_set_errors.py"
Cohesion: 0.38
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 242 - "setup_sequence_errors.py"
Cohesion: 0.38
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 251 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **435 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ExitCode` connect `ExitCode` to `.diagnose`, `lifecycle_errors.py`, `setup/exceptions/interview_errors.py`, `Toolset`, `WizardAnswers`, `Registry`, `harness_file_errors.py`, `HscaffoldCommand`, `Uninstall`, `DriftReport`, `CompletionScreen`, `generation_errors.py`, `enum`, `setup_replay_errors.py`, `language_pack_errors.py`, `InterviewReport`, `interviews/exceptions/interview_errors.py`, `Interview`, `setup_state_file_errors.py`, `InterviewResume`, `Diagnostic`, `setup_errors.py`, `InterviewRevisit`, `._remove`, `SetupWizard`, `setup_resume_errors.py`, `ErrorReport`, `SEInvalidModelException`, `terminal_errors.py`, `atomic_write_errors.py`, `pack_set_errors.py`, `setup_sequence_errors.py`, `adapter_errors.py`, `repository_init_errors.py`, `setup_verification_errors.py`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Are the 94 inferred relationships involving `ExitCode` (e.g. with `LifecycleCommand` and `SEHarnessFileKeyInvalid`) actually correct?**
  _`ExitCode` has 94 INFERRED edges - model-reasoned connections that need verification._
- **Should `TerminalConsole` be split into smaller, more focused modules?**
  _Cohesion score 0.03090909090909091 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidSetupSummaryException`, `hscaffold_exceptions`, `SEInvalidFileSpecException`, `SEInvalidCatalogException`, `SEInvalidCoverageRowException`, `SEInvalidProjectFactsException`, `SEInvalidQuestionOptionException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `SEInvalidInterviewAnswerException`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidFragmentTopicException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidInterviewQuestionException`, `SEInvalidPackSettingException`, `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidCheckResultException`, `SEInvalidSummaryFileGroupException`, `ExitCode`, `SEInvalidInterviewRecordException`, `SEInvalidInterviewTopicException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidCoverageException`, `SEInvalidTopicOptionException`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidTopicException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`, `SEInvalidLanguageChoiceException`, `SEInvalidSetupStepException`, `SEInvalidManagedFileException`, `SEInvalidSummaryClashException`, `SEInvalidWizardAnswersException`, `InterviewAnswers`, `SEInvalidChangePreviewException`, `SEInvalidFragmentException`, `SEInvalidPackRecognitionException`, `SEInvalidScopeRootsException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidTopicQuestionException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidSetupStateException`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `HarnessConfig` (e.g. with `AiToolAdapter` and `HarnessConfigFile`) actually correct?**
  _`HarnessConfig` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.034710269650028686 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `.diagnose`, `Toolset`, `WizardAnswers`, `language_step.py`, `Registry`, `LanguagePack`, `AiToolAdapter`, `HarnessSection`, `SummaryBuilder`, `ManagementToolStep`, `AiToolScope`, `JsonValue`, `GitHostStep`, `CredentialScan`, `ProjectStep`, `SetupPreview`, `TemplateRenderer`, `ProgressTracker`, `setup_replay_errors.py`, `PythonPack`, `Interview`, `ExitCode`, `TypeScriptPack`, `StepRender`, `SummaryFileGroup`, `HarnessConfigFile`, `.validate_modules`, `CiStep`, `SkeletonFile`, `LifecycleFlow`, `TypeScriptToolchain`, `LanguageConfig`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._