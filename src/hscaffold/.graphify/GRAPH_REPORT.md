# Graph Report - hscaffold

## Corpus Check
- 601 files · ~146,838 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 5049 nodes · 8611 edges · 521 communities (120 shown, 401 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 736 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LineKind
- TerminalConsole
- OverrideMerge
- HarnessConfig
- ToolchainCommand
- HarnessConfigFile
- ChangePreview
- AiToolAdapter
- HscaffoldCommand
- Manifest
- Toolset
- Interview
- LanguageStep
- WizardAnswers
- Doctor
- ManagementToolStep
- Diagnostic
- SetupStep
- InterviewTopic
- PackSetting
- SetupResume
- AiToolScope
- FragmentTopic
- SkeletonFile
- LanguagePack
- ManagedFile
- InterviewQuestion
- InterviewAnswer
- SEInvalidInterviewAnswerException
- Registry
- Topic
- TypeScriptPack
- GitHostStep
- AsyncRunnable
- Prompt
- InterviewRecordFile
- ProjectFacts
- UpgradeDiff
- Generation
- InterviewRecord
- SecretMask
- TemplateRenderer
- SEInvalidInterviewQuestionException
- Uninstall
- TypeScriptCodeItemScanner
- SetupState
- AnswerRecorder
- PythonPack
- ScopeSpec
- LifecycleCommand
- Template
- InterviewAnswers
- InterviewModel
- SetupSequence
- SetupStateFile
- ClaudeCodeAdapter
- ExitCode
- TopicQuestion
- SetupSummary
- ProjectStep
- ModeProbe
- AgentOutputReader
- HeadlessCommand
- QuestionOption
- SEInvalidInterviewTopicException
- RegistryKind
- SummaryConfirmation
- setup_errors.py
- GeminiAdapter
- FileKind
- OverrideFolder
- SettingsFile
- EslintSettingReader
- Lack
- AgentRequest
- SEInvalidModelException
- CoverageRow
- SEInvalidTopicException
- CiStep
- PackDescription
- RegistryEntry
- SEInvalidSetupStepException
- SettingsMerge
- DriftFinding
- SEInvalidManagedFileException
- SummaryFileGroup
- SummaryBuilder
- InterviewFile
- ToolFolder
- SEInvalidInterviewRecordException
- CodeItem
- PackRule
- SEInvalidChangePreviewException
- PackOwnership
- RegistryContract
- CheckResult
- LifecycleFlow
- SettingReader
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- .uninstall
- Catalog
- OverrideReport
- topics
- topics
- TextFile
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- SEInvalidHarnessConfigException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- lifecycle_errors.py
- setup/exceptions/interview_errors.py
- interviews/exceptions/interview_errors.py
- StepPerformer
- CodexOutputReader
- DoctorCommand
- GitIgnoreFile
- ToolAvailability
- StepWriter
- AgentOutput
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
- Upgrade
- SummaryTable
- TopicOption
- AtomicWrite
- CompletionScreen
- CursorAdapter
- SEHarnessFileError
- generation_errors.py
- SEManifestFileError
- SEInvalidToolAvailabilityException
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
- SEInvalidCheckResultException
- SummaryClash
- SEInvalidSummaryFileGroupException
- CatalogFile
- setup_state_file_errors.py
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- AntigravityRuleCheck
- EntryPointScanner
- DriftCheck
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
- PackRecognition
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
- terminal_errors.py
- ChoicePrompt
- BackupFolder
- FolderCheck
- topics
- VersionFlag
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- atomic_write_errors.py
- rows
- pack_set_errors.py
- setup_sequence_errors.py
- step_writer_errors.py
- SEInvalidModulesConfigException
- AnswerState
- CheckStatus
- markers
- setup_verification_errors.py

## God Nodes (most connected - your core abstractions)
1. `ExitCode` - 96 edges
2. `HarnessConfig` - 91 edges
3. `TerminalConsole` - 83 edges
4. `AiToolAdapter` - 71 edges
5. `AiToolScope` - 71 edges
6. `SEInvalidModelException` - 62 edges
7. `LanguagePack` - 52 edges
8. `Manifest` - 45 edges
9. `WizardAnswers` - 40 edges
10. `SetupStep` - 39 edges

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

## Communities (521 total, 401 thin omitted)

### Community 2 - "LineKind"
Cohesion: 0.04
Nodes (5): StepState, ProgressTracker, LineKind, ThemeRole, Theme

### Community 3 - "TerminalConsole"
Cohesion: 0.05
Nodes (7): DriftReportPrinter, DiagnosticPrinter, PreviewScreen, QuestionScreen, SummaryScreen, TerminalConsole, TerminalView

### Community 5 - "OverrideMerge"
Cohesion: 0.06
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 6 - "HarnessConfig"
Cohesion: 0.06
Nodes (3): HarnessConfig, PackSet, SetupPlan

### Community 7 - "ToolchainCommand"
Cohesion: 0.05
Nodes (4): CodeItemKind, CostClass, ToolchainCommand, TypeScriptToolchain

### Community 8 - "HarnessConfigFile"
Cohesion: 0.06
Nodes (3): HarnessConfigFile, HarnessSection, LanguageConfig

### Community 10 - "ChangePreview"
Cohesion: 0.06
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 12 - "HscaffoldCommand"
Cohesion: 0.05
Nodes (4): HscaffoldCommand, InitCommand, InterviewCommand, PackageVersion

### Community 14 - "Toolset"
Cohesion: 0.06
Nodes (3): ScopeRoots, Toolset, SetupGeneration

### Community 15 - "Interview"
Cohesion: 0.06
Nodes (4): ScanFinding, Interview, ProposalScan, QuestionSource

### Community 16 - "LanguageStep"
Cohesion: 0.07
Nodes (3): LanguageChoice, LanguageStep, ToolchainQuestion

### Community 18 - "WizardAnswers"
Cohesion: 0.07
Nodes (3): WizardAnswers, ModuleStep, WizardStep

### Community 19 - "Doctor"
Cohesion: 0.09
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Doctor

### Community 20 - "ManagementToolStep"
Cohesion: 0.07
Nodes (4): ProjectManagementTool, ProjectManagementConfig, ManagementToolStep, TokenCheck

### Community 24 - "InterviewTopic"
Cohesion: 0.08
Nodes (3): InterviewPart, TopicState, InterviewTopic

### Community 25 - "PackSetting"
Cohesion: 0.07
Nodes (3): PackSetting, PrettierSettingReader, TsconfigSettingReader

### Community 27 - "SetupResume"
Cohesion: 0.07
Nodes (4): ResumeOutcome, SetupResume, ConfirmAnswer, ConfirmPrompt

### Community 28 - "AiToolScope"
Cohesion: 0.09
Nodes (5): AiToolConfig, AiToolId, AiToolScope, AiToolStep, InterviewSkillInstall

### Community 29 - "FragmentTopic"
Cohesion: 0.08
Nodes (3): Fragment, FragmentTopic, FragmentFile

### Community 30 - "SkeletonFile"
Cohesion: 0.07
Nodes (4): RelativePath, SkeletonFile, ManagedFileKind, TypeScriptSkeleton

### Community 35 - "SEInvalidInterviewAnswerException"
Cohesion: 0.09
Nodes (16): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy, SEInterviewAnswerInvalidQuestion (+8 more)

### Community 36 - "Registry"
Cohesion: 0.07
Nodes (3): WelcomeScreen, SetupWizard, Registry

### Community 37 - "Topic"
Cohesion: 0.11
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 39 - "GitHostStep"
Cohesion: 0.10
Nodes (3): GitHost, GitConfig, GitHostStep

### Community 40 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 51 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 61 - "InterviewModel"
Cohesion: 0.09
Nodes (3): Coverage, InterviewModel, CoverageFile

### Community 65 - "ExitCode"
Cohesion: 0.11
Nodes (4): ExitCode, SERepositoryInitError, SERepositoryInitGitFailed, ErrorReport

### Community 73 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 75 - "SummaryConfirmation"
Cohesion: 0.16
Nodes (4): SummaryChoice, SummaryGroupKind, SummaryStep, SummaryConfirmation

### Community 76 - "setup_errors.py"
Cohesion: 0.14
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 77 - "GeminiAdapter"
Cohesion: 0.12
Nodes (3): GeminiAdapter, AgentTier, AgentTool

### Community 78 - "FileKind"
Cohesion: 0.14
Nodes (3): CodexAdapter, AdapterCapability, FileKind

### Community 84 - "SEInvalidModelException"
Cohesion: 0.13
Nodes (6): SEError, SEException, SEInvalidModelException, SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 86 - "SEInvalidTopicException"
Cohesion: 0.15
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 90 - "SEInvalidSetupStepException"
Cohesion: 0.15
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 93 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 98 - "SEInvalidInterviewRecordException"
Cohesion: 0.17
Nodes (8): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted, SEInterviewRecordInvalidStatus, SEInterviewRecordInvalidTopics, SEInvalidInterviewRecordException

### Community 101 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 107 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 112 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 113 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 116 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 117 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 119 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 120 - "SEInvalidTopicQuestionException"
Cohesion: 0.19
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 121 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 122 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 123 - "SEInvalidSetupStateException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 124 - "SEInvalidSetupSummaryException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 125 - "lifecycle_errors.py"
Cohesion: 0.19
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 126 - "setup/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 127 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 136 - "hscaffold_exceptions"
Cohesion: 0.19
Nodes (5): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 140 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 142 - "SEInvalidCatalogException"
Cohesion: 0.22
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 143 - "SEInvalidCoverageRowException"
Cohesion: 0.22
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 144 - "SEInvalidProjectFactsException"
Cohesion: 0.22
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 145 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 146 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 147 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 148 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 155 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 156 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 157 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 158 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 159 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 160 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 161 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 162 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 163 - "SEInvalidFragmentTopicException"
Cohesion: 0.25
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 165 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 166 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 167 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 168 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 169 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 170 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 171 - "SEInvalidCheckResultException"
Cohesion: 0.25
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 173 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.25
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 175 - "setup_state_file_errors.py"
Cohesion: 0.25
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 176 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 184 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 185 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 187 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 188 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 189 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 190 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 191 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 192 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 193 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 194 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 195 - "SEInvalidCoverageException"
Cohesion: 0.31
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 196 - "SEInvalidTopicOptionException"
Cohesion: 0.31
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 197 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 198 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 200 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 201 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 202 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 203 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 204 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 205 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 206 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 207 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 208 - "SEInvalidLanguageChoiceException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 210 - "SEInvalidSummaryClashException"
Cohesion: 0.31
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 211 - "SEInvalidWizardAnswersException"
Cohesion: 0.31
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 212 - "setup_resume_errors.py"
Cohesion: 0.31
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 213 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 219 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 221 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 222 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 223 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 224 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 225 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 226 - "atomic_write_errors.py"
Cohesion: 0.38
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 227 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 228 - "pack_set_errors.py"
Cohesion: 0.38
Nodes (3): SEPackSetError, SEPackSetPackInvalid, SEPackSetPackUnknown

### Community 229 - "setup_sequence_errors.py"
Cohesion: 0.38
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 230 - "step_writer_errors.py"
Cohesion: 0.38
Nodes (3): SEStepWriterError, SEStepWriterUnmanagedFile, SEStepWriterUnwritable

### Community 238 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **401 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `hscaffold_exceptions`, `SEInvalidFileSpecException`, `SEInvalidCatalogException`, `SEInvalidCoverageRowException`, `SEInvalidProjectFactsException`, `SEInvalidQuestionOptionException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidFragmentTopicException`, `SEInvalidInterviewAnswerException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidPackSettingException`, `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidCheckResultException`, `SEInvalidSummaryFileGroupException`, `SEInvalidInterviewQuestionException`, `InterviewAnswers`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `ExitCode`, `SEInvalidCoverageException`, `SEInvalidTopicOptionException`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidPackRuleException`, `SEInvalidInterviewTopicException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`, `SEInvalidLanguageChoiceException`, `SEInvalidSummaryClashException`, `SEInvalidWizardAnswersException`, `SEInvalidTopicException`, `SEInvalidSetupStepException`, `SEInvalidManagedFileException`, `SEInvalidPackRecognitionException`, `SEInvalidScopeRootsException`, `SEInvalidInterviewRecordException`, `SEInvalidChangePreviewException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidTopicQuestionException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidSetupStateException`, `SEInvalidSetupSummaryException`?**
  _High betweenness centrality (0.129) - this node is a cross-community bridge._
- **Are the 77 inferred relationships involving `ExitCode` (e.g. with `LifecycleCommand` and `SEError`) actually correct?**
  _`ExitCode` has 77 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.03414948453608247 - nodes in this community are weakly interconnected._
- **Why does `ExitCode` connect `ExitCode` to `LineKind`, `DriftReport`, `Toolset`, `Interview`, `Doctor`, `Diagnostic`, `Upgrade`, `CompletionScreen`, `generation_errors.py`, `Registry`, `language_pack_errors.py`, `setup_state_file_errors.py`, `registry_errors.py`, `Uninstall`, `LifecycleCommand`, `setup_errors.py`, `SEInvalidModelException`, `setup_resume_errors.py`, `terminal_errors.py`, `atomic_write_errors.py`, `pack_set_errors.py`, `setup_sequence_errors.py`, `step_writer_errors.py`, `setup_verification_errors.py`, `adapter_errors.py`, `lifecycle_errors.py`, `setup/exceptions/interview_errors.py`, `interviews/exceptions/interview_errors.py`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `HarnessConfig` (e.g. with `AiToolAdapter` and `HarnessConfigFile`) actually correct?**
  _`HarnessConfig` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold_models_config_ai_tools_enums` be split into smaller, more focused modules?**
  _Cohesion score 0.06327006327006326 - nodes in this community are weakly interconnected._
- **Why does `TerminalConsole` connect `TerminalConsole` to `LineKind`, `Toolset`, `Interview`, `LanguageStep`, `WizardAnswers`, `Doctor`, `ManagementToolStep`, `Upgrade`, `SummaryTable`, `CompletionScreen`, `SetupResume`, `AiToolScope`, `Registry`, `GitHostStep`, `Prompt`, `hscaffold.py`, `LineWrapper`, `MultipleChoicePrompt`, `Uninstall`, `ProjectStep`, `ModeProbe`, `SummaryConfirmation`, `ChoicePrompt`, `LifecycleFlow`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._