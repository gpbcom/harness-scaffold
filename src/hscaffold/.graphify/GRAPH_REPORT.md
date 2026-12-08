# Graph Report - hscaffold

## Corpus Check
- 613 files · ~155,778 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 5248 nodes · 9099 edges · 540 communities (112 shown, 428 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 807 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- HarnessConfig
- HarnessConfigFile
- SetupSummary
- Toolset
- AiToolAdapter
- LineKind
- TerminalConsole
- InterviewRecordFile
- SEInvalidSetupStepException
- WizardAnswers
- Template
- FileKind
- PackSetting
- ManagementToolStep
- SetupStep
- InterviewAnswer
- InterviewRecord
- Registry
- FragmentTopic
- SEInvalidInterviewAnswerException
- Interview
- InterviewTopic
- CiStep
- SkeletonFile
- Manifest
- ManagedFile
- SummaryBuilder
- PackOwnership
- Topic
- ToolchainCommand
- PythonPack
- GitHostStep
- TypeScriptPack
- ChangePreview
- AsyncRunnable
- Prompt
- LanguageStep
- Uninstall
- LanguagePack
- ProjectFacts
- Generation
- SEInvalidInterviewQuestionException
- interviews/exceptions/interview_errors.py
- SetupStateFile
- TypeScriptCodeItemScanner
- ProgressTracker
- InterviewQuestion
- SetupState
- AnswerRecorder
- InterviewResume
- InterviewModel
- SetupSequence
- AdapterCapability
- ClaudeCodeAdapter
- DriftReport
- TopicQuestion
- SEInvalidInterviewRecordException
- InterviewKeyCarrier
- ChoicePrompt
- ProjectStep
- ModeProbe
- AgentOutputReader
- HeadlessCommand
- enum
- QuestionOption
- SEInvalidInterviewTopicException
- PackDescription
- Diagnostic
- RegistryKind
- setup_errors.py
- InterviewReportScreen
- SetupResume
- OverrideMerge
- SettingsFile
- InterviewRevisit
- Upgrade
- EslintSettingReader
- AgentRequest
- SEInvalidModelException
- CoverageRow
- SEInvalidTopicException
- CodeItem
- RegistryEntry
- SettingsMerge
- FileChange
- DriftFinding
- SEInvalidManagedFileException
- InterviewAnswers
- PackageVersion
- InterviewFile
- ToolFolder
- PackRule
- SEInvalidChangePreviewException
- RegistryContract
- CheckResult
- LifecycleFlow
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- HscaffoldCommand
- LifecycleCommand
- .uninstall
- SecretMask
- Catalog
- OverrideReport
- UpgradeDiff
- topics
- topics
- UpgradeCommand
- ContentDigest
- TextFile
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- SEInvalidHarnessConfigException
- SEInvalidTopicQuestionException
- DoctorCheck
- SEInvalidRegistryEntryException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- lifecycle_errors.py
- setup/exceptions/interview_errors.py
- StepPerformer
- CodexOutputReader
- InitCommand
- ToolAvailability
- InterviewReview
- StepWriter
- TsconfigSettingReader
- AgentOutput
- harness_file_errors.py
- ExitCode
- hscaffold_exceptions
- runnable_factory.py
- SEOverrideInvalid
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
- OverrideFolder
- TopicOption
- AtomicWrite
- CompletionScreen
- InterviewReport
- LogSetup
- generation_errors.py
- SEManifestFileError
- GitIgnoreFile
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidGitConfigException
- SEInvalidFragmentTopicException
- ScanMarker
- SEInvalidCiStepException
- SEInvalidCodeItemException
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- SEInvalidOverrideReportException
- Override
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- CatalogFile
- setup_state_file_errors.py
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- AntigravityRuleCheck
- EntryPointScanner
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
- topics
- VersionFlag
- AntigravityAdapter
- GeminiAdapter
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidPackRecognitionException
- CheckStatus
- SEInvalidScopeRootsException
- OverrideFormat
- SEInvalidPackOwnershipException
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
1. `ExitCode` - 112 edges
2. `TerminalConsole` - 93 edges
3. `HarnessConfig` - 91 edges
4. `AiToolAdapter` - 71 edges
5. `AiToolScope` - 71 edges
6. `InterviewRecord` - 68 edges
7. `SEInvalidModelException` - 62 edges
8. `LanguagePack` - 52 edges
9. `Manifest` - 45 edges
10. `WizardAnswers` - 41 edges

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

## Communities (540 total, 428 thin omitted)

### Community 2 - "HarnessConfig"
Cohesion: 0.04
Nodes (5): AiToolConfig, HarnessConfig, SetupGeneration, PackSet, SetupPlan

### Community 4 - "HarnessConfigFile"
Cohesion: 0.05
Nodes (3): HarnessConfigFile, HarnessSection, LanguageConfig

### Community 5 - "SetupSummary"
Cohesion: 0.05
Nodes (6): SummaryClash, SummaryChoice, SummaryGroupKind, SummaryStep, SetupSummary, SummaryConfirmation

### Community 6 - "Toolset"
Cohesion: 0.04
Nodes (6): InterviewCommand, AiToolId, ScopeRoots, Toolset, InterviewSkillInstall, SetupVerification

### Community 8 - "LineKind"
Cohesion: 0.05
Nodes (3): LineKind, ThemeRole, Theme

### Community 9 - "TerminalConsole"
Cohesion: 0.05
Nodes (8): DriftReportPrinter, DiagnosticPrinter, Doctor, PreviewScreen, QuestionScreen, SummaryScreen, TerminalConsole, TerminalView

### Community 12 - "SEInvalidSetupStepException"
Cohesion: 0.06
Nodes (21): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion, SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion (+13 more)

### Community 13 - "WizardAnswers"
Cohesion: 0.06
Nodes (4): ModulesConfig, WizardAnswers, ModuleStep, WizardStep

### Community 15 - "Template"
Cohesion: 0.07
Nodes (3): TemplateRenderer, RenderedFile, Template

### Community 16 - "FileKind"
Cohesion: 0.07
Nodes (3): CodexAdapter, FileKind, ScopeSpec

### Community 17 - "PackSetting"
Cohesion: 0.07
Nodes (3): PackSetting, PrettierSettingReader, SettingReader

### Community 19 - "ManagementToolStep"
Cohesion: 0.07
Nodes (4): ProjectManagementTool, ProjectManagementConfig, ManagementToolStep, TokenCheck

### Community 23 - "Registry"
Cohesion: 0.06
Nodes (4): AiToolStep, WelcomeScreen, SetupWizard, Registry

### Community 24 - "FragmentTopic"
Cohesion: 0.08
Nodes (3): Fragment, FragmentTopic, FragmentFile

### Community 25 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 26 - "Interview"
Cohesion: 0.08
Nodes (3): ScanFinding, Interview, ProposalScan

### Community 27 - "InterviewTopic"
Cohesion: 0.08
Nodes (3): InterviewPart, TopicState, InterviewTopic

### Community 30 - "SkeletonFile"
Cohesion: 0.07
Nodes (3): RelativePath, SkeletonFile, TypeScriptSkeleton

### Community 33 - "ManagedFile"
Cohesion: 0.10
Nodes (3): ManagedFileKind, ManagedFile, ScopeRender

### Community 36 - "Topic"
Cohesion: 0.11
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 37 - "ToolchainCommand"
Cohesion: 0.08
Nodes (3): CodeItemKind, CostClass, ToolchainCommand

### Community 39 - "GitHostStep"
Cohesion: 0.10
Nodes (3): GitHost, GitConfig, GitHostStep

### Community 42 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 49 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 50 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.11
Nodes (13): SEInterviewConfirmerMissing, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionsConflict, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordConflicted, SEInterviewRecordMissing (+5 more)

### Community 58 - "InterviewModel"
Cohesion: 0.09
Nodes (3): Coverage, InterviewModel, CoverageFile

### Community 64 - "SEInvalidInterviewRecordException"
Cohesion: 0.13
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 73 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 77 - "setup_errors.py"
Cohesion: 0.14
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 83 - "Upgrade"
Cohesion: 0.12
Nodes (3): Upgrade, ConfirmAnswer, ConfirmPrompt

### Community 86 - "SEInvalidModelException"
Cohesion: 0.13
Nodes (6): SEError, SEException, SEInvalidModelException, SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 88 - "SEInvalidTopicException"
Cohesion: 0.15
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 94 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 100 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 104 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 113 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 114 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 118 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 119 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 121 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 122 - "SEInvalidTopicQuestionException"
Cohesion: 0.19
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 124 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 125 - "SEInvalidSetupStateException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 126 - "SEInvalidSetupSummaryException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 128 - "lifecycle_errors.py"
Cohesion: 0.19
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 129 - "setup/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 138 - "harness_file_errors.py"
Cohesion: 0.22
Nodes (6): SEHarnessFileError, SEHarnessFileKeyInvalid, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 139 - "ExitCode"
Cohesion: 0.21
Nodes (4): ExitCode, SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 141 - "hscaffold_exceptions"
Cohesion: 0.19
Nodes (5): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 145 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 147 - "SEInvalidCatalogException"
Cohesion: 0.22
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 148 - "SEInvalidCoverageRowException"
Cohesion: 0.22
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 149 - "SEInvalidProjectFactsException"
Cohesion: 0.22
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 150 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 151 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 152 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 153 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 164 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 165 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 167 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 168 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 169 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 170 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 171 - "SEInvalidFragmentTopicException"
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

### Community 180 - "SEInvalidCheckResultException"
Cohesion: 0.25
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 181 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.25
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 184 - "setup_state_file_errors.py"
Cohesion: 0.25
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 185 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 193 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 194 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 197 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 198 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 199 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 200 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 201 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 202 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 203 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 204 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 205 - "SEInvalidCoverageException"
Cohesion: 0.31
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 206 - "SEInvalidTopicOptionException"
Cohesion: 0.31
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 207 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 208 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 209 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 210 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 211 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 212 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 213 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 214 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 215 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 216 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 217 - "SEInvalidLanguageChoiceException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 219 - "SEInvalidSummaryClashException"
Cohesion: 0.31
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 220 - "SEInvalidWizardAnswersException"
Cohesion: 0.31
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 221 - "setup_resume_errors.py"
Cohesion: 0.31
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 223 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 227 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 233 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 234 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 235 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 237 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 239 - "SEInvalidPackOwnershipException"
Cohesion: 0.38
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 240 - "atomic_write_errors.py"
Cohesion: 0.38
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 241 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 242 - "pack_set_errors.py"
Cohesion: 0.38
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 243 - "setup_sequence_errors.py"
Cohesion: 0.38
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 251 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **428 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ExitCode` connect `ExitCode` to `lifecycle_errors.py`, `setup/exceptions/interview_errors.py`, `HarnessConfig`, `InterviewReview`, `TerminalConsole`, `harness_file_errors.py`, `Registry`, `Interview`, `CompletionScreen`, `InterviewReport`, `generation_errors.py`, `Uninstall`, `language_pack_errors.py`, `interviews/exceptions/interview_errors.py`, `._apply`, `setup_state_file_errors.py`, `InterviewResume`, `registry_errors.py`, `DriftReport`, `enum`, `Diagnostic`, `setup_errors.py`, `InterviewRevisit`, `Upgrade`, `SEInvalidModelException`, `setup_resume_errors.py`, `ErrorReport`, `terminal_errors.py`, `LifecycleCommand`, `atomic_write_errors.py`, `pack_set_errors.py`, `setup_sequence_errors.py`, `adapter_errors.py`, `repository_init_errors.py`, `setup_verification_errors.py`, `.diagnose`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._
- **Are the 88 inferred relationships involving `ExitCode` (e.g. with `LifecycleCommand` and `SEHarnessFileKeyInvalid`) actually correct?**
  _`ExitCode` has 88 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.02858641489640703 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `ExitCode`, `SEInvalidSetupStepException`, `hscaffold_exceptions`, `SEInvalidFileSpecException`, `SEInvalidCatalogException`, `SEInvalidCoverageRowException`, `SEInvalidProjectFactsException`, `SEInvalidQuestionOptionException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidInterviewAnswerException`, `SEInvalidDiagnosticException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidFragmentTopicException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidPackSettingException`, `SEInvalidInterviewQuestionException`, `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidCheckResultException`, `SEInvalidSummaryFileGroupException`, `SEInvalidInterviewRecordException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidInterviewTopicException`, `SEInvalidCoverageException`, `SEInvalidTopicOptionException`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidTopicException`, `SEInvalidRegistryContractException`, `SEInvalidLanguageChoiceException`, `SEInvalidSummaryClashException`, `SEInvalidWizardAnswersException`, `SEInvalidManagedFileException`, `InterviewAnswers`, `SEInvalidChangePreviewException`, `SEInvalidPackRecognitionException`, `SEInvalidScopeRootsException`, `SEInvalidPackOwnershipException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidTopicQuestionException`, `SEInvalidRegistryEntryException`, `SEInvalidSetupStateException`, `SEInvalidSetupSummaryException`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `TerminalConsole` (e.g. with `DriftReportPrinter` and `DiagnosticPrinter`) actually correct?**
  _`TerminalConsole` has 42 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold_models_config_ai_tools_enums` be split into smaller, more focused modules?**
  _Cohesion score 0.05554035567715458 - nodes in this community are weakly interconnected._
- **Why does `TerminalConsole` connect `TerminalConsole` to `HarnessConfig`, `SetupSummary`, `Toolset`, `InterviewReview`, `LineKind`, `WizardAnswers`, `ManagementToolStep`, `Registry`, `Interview`, `SummaryTable`, `wizard.py`, `CompletionScreen`, `InterviewReport`, `GitHostStep`, `Prompt`, `LanguageStep`, `Uninstall`, `ProgressTracker`, `InterviewResume`, `LineWrapper`, `MultipleChoicePrompt`, `ChoicePrompt`, `ProjectStep`, `ModeProbe`, `InterviewReportScreen`, `SetupResume`, `InterviewRevisit`, `Upgrade`, `LifecycleFlow`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._