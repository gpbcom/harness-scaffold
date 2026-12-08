# Graph Report - hscaffold

## Corpus Check
- 547 files · ~134,550 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4593 nodes · 7692 edges · 483 communities (104 shown, 379 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 622 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolAdapter
- HarnessConfig
- Manifest
- LineKind
- OverrideMerge
- HscaffoldCommand
- TerminalConsole
- Upgrade
- RegistryEntry
- LanguagePack
- CodeItem
- Diagnostic
- WizardAnswers
- ManagementToolStep
- FragmentTopic
- InterviewAnswer
- InterviewTopic
- ScopeRoots
- GitHostStep
- ToolchainCommand
- Registry
- SEInvalidInterviewAnswerException
- HarnessSection
- Topic
- InterviewQuestion
- InterviewRecord
- PythonPack
- HarnessConfigFile
- AsyncRunnable
- Prompt
- InterviewRecordFile
- ProjectFacts
- SecretMask
- SEInvalidInterviewQuestionException
- Template
- SEInvalidFileSpecException
- AgentOutputReader
- InterviewModel
- TopicQuestion
- ProposalScan
- PackSetting
- SetupSummary
- SkeletonFile
- TypeScriptPack
- ModeProbe
- SEInvalidModelException
- ExitCode
- QuestionOption
- SEInvalidInterviewTopicException
- SummaryConfirmation
- setup_errors.py
- ManifestFile
- SettingsFile
- RecordStatus
- EslintSettingReader
- CoverageRow
- SEInvalidTopicException
- PackDescription
- SetupWizard
- FileSpec
- SettingsMerge
- DriftFinding
- SEInvalidManagedFileException
- InterviewAnswers
- SummaryBuilder
- Lack
- InterviewFile
- ToolFolder
- SEInvalidInterviewRecordException
- CiStep
- RelativePath
- PackRule
- SEInvalidChangePreviewException
- PackOwnership
- CheckResult
- SettingReader
- TypeScriptToolchain
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- LanguageConfig
- Catalog
- topics
- topics
- ConfirmPrompt
- TextFile
- SEInvalidAgentRequestException
- adapter_errors.py
- SEInvalidHarnessConfigException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- SEInvalidSetupSummaryException
- SummaryFileGroup
- lifecycle_errors.py
- interviews/exceptions/interview_errors.py
- CodexOutputReader
- GitIgnoreFile
- ToolAvailability
- PackRecognition
- Uninstall
- TsconfigSettingReader
- AgentOutput
- hscaffold_exceptions
- RenderedFile
- runnable_factory.py
- DriftReport
- AdapterDescription
- TopicCondition
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- SEInvalidQuestionOptionException
- SEInvalidPackDescriptionException
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SummaryTable
- ContentDigest
- OverrideFolder
- TopicOption
- SEHarnessFileError
- generation_errors.py
- SEManifestFileError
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
- PreviewScreen
- CatalogFile
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- AntigravityRuleCheck
- DriftCheck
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
- SEInvalidWizardAnswersException
- QuestionSource
- ErrorReport
- terminal_errors.py
- ChoicePrompt
- BackupFolder
- FolderCheck
- topics
- VersionFlag
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidFragmentException
- SEInvalidPackRecognitionException
- SEInvalidPackOwnershipException
- rows
- SEInvalidModulesConfigException
- AnswerState
- CheckStatus
- markers

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 77 edges
2. `HarnessConfig` - 70 edges
3. `AiToolAdapter` - 68 edges
4. `ExitCode` - 67 edges
5. `AiToolScope` - 66 edges
6. `SEInvalidModelException` - 60 edges
7. `Manifest` - 43 edges
8. `LanguagePack` - 41 edges
9. `WizardAnswers` - 40 edges
10. `InterviewRecord` - 37 edges

## Surprising Connections (you probably didn't know these)
- `AgentOutputReader` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/agent_output.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `ToolAvailability`  [INFERRED]
  adapters/ai/ai_tool.py → models/ai_adapters/availabilities/availability.py
- `AiToolAdapter` --uses--> `AdapterDescription`  [INFERRED]
  adapters/ai/ai_tool.py → models/ai_adapters/descriptions/description.py
- `AiToolAdapter` --uses--> `FileSpec`  [INFERRED]
  adapters/ai/ai_tool.py → models/ai_adapters/file_specs/file_spec.py

## Import Cycles
- None detected.

## Communities (483 total, 379 thin omitted)

### Community 0 - "AiToolAdapter"
Cohesion: 0.03
Nodes (13): AiToolAdapter, AntigravityAdapter, ClaudeCodeAdapter, CodexAdapter, CursorAdapter, GeminiAdapter, AgentTier, AgentTool (+5 more)

### Community 1 - "HarnessConfig"
Cohesion: 0.03
Nodes (14): DoctorCommand, InterviewCommand, AiToolConfig, AiToolId, AiToolScope, HarnessConfig, ScanFinding, DoctorCheck (+6 more)

### Community 2 - "Manifest"
Cohesion: 0.04
Nodes (7): Generation, PackClaim, ManagedFile, ManifestEntry, Manifest, OverrideReport, UpgradeDiff

### Community 4 - "LineKind"
Cohesion: 0.04
Nodes (5): StepState, ProgressTracker, LineKind, ThemeRole, Theme

### Community 5 - "OverrideMerge"
Cohesion: 0.05
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 6 - "HscaffoldCommand"
Cohesion: 0.04
Nodes (6): HscaffoldCommand, InitCommand, LifecycleCommand, UninstallCommand, UpgradeCommand, PackageVersion

### Community 7 - "TerminalConsole"
Cohesion: 0.05
Nodes (6): DriftReportPrinter, DiagnosticPrinter, QuestionScreen, SummaryScreen, TerminalConsole, TerminalView

### Community 10 - "Upgrade"
Cohesion: 0.06
Nodes (4): FileChange, ChangeKind, ChangePreview, Upgrade

### Community 12 - "RegistryEntry"
Cohesion: 0.06
Nodes (4): RegistryContract, RegistryEntry, ContractVerifier, EntryPointScanner

### Community 13 - "LanguagePack"
Cohesion: 0.05
Nodes (4): LanguageChoice, LanguageStep, ToolchainQuestion, LanguagePack

### Community 16 - "Diagnostic"
Cohesion: 0.06
Nodes (3): CheckSection, CheckStatus, Diagnostic

### Community 18 - "WizardAnswers"
Cohesion: 0.07
Nodes (3): WizardAnswers, ModuleStep, WizardStep

### Community 19 - "ManagementToolStep"
Cohesion: 0.07
Nodes (4): ProjectManagementTool, ProjectManagementConfig, ManagementToolStep, TokenCheck

### Community 22 - "FragmentTopic"
Cohesion: 0.08
Nodes (3): Fragment, FragmentTopic, FragmentFile

### Community 24 - "InterviewTopic"
Cohesion: 0.08
Nodes (3): InterviewPart, TopicState, InterviewTopic

### Community 26 - "GitHostStep"
Cohesion: 0.09
Nodes (3): GitHost, GitConfig, GitHostStep

### Community 27 - "ToolchainCommand"
Cohesion: 0.07
Nodes (3): CodeItemKind, CostClass, ToolchainCommand

### Community 29 - "SEInvalidInterviewAnswerException"
Cohesion: 0.09
Nodes (16): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy, SEInterviewAnswerInvalidQuestion (+8 more)

### Community 30 - "HarnessSection"
Cohesion: 0.07
Nodes (4): HarnessSection, ModulesConfig, ProjectConfig, ProjectStep

### Community 31 - "Topic"
Cohesion: 0.11
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 37 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 42 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 44 - "SEInvalidFileSpecException"
Cohesion: 0.10
Nodes (12): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException, SECatalogDuplicateId, SECatalogDuplicateTitle (+4 more)

### Community 46 - "InterviewModel"
Cohesion: 0.09
Nodes (3): Coverage, InterviewModel, CoverageFile

### Community 54 - "SEInvalidModelException"
Cohesion: 0.12
Nodes (7): SEError, SEException, SEInvalidModelException, SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 55 - "ExitCode"
Cohesion: 0.15
Nodes (8): ExitCode, SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 57 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 58 - "SummaryConfirmation"
Cohesion: 0.16
Nodes (4): SummaryChoice, SummaryGroupKind, SummaryStep, SummaryConfirmation

### Community 59 - "setup_errors.py"
Cohesion: 0.14
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 65 - "SEInvalidTopicException"
Cohesion: 0.15
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 71 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 77 - "SEInvalidInterviewRecordException"
Cohesion: 0.17
Nodes (8): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted, SEInterviewRecordInvalidStatus, SEInterviewRecordInvalidTopics, SEInvalidInterviewRecordException

### Community 81 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 86 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 91 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 92 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 95 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 96 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 97 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 98 - "SEInvalidTopicQuestionException"
Cohesion: 0.19
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 99 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 100 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 101 - "SEInvalidSetupSummaryException"
Cohesion: 0.19
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 103 - "lifecycle_errors.py"
Cohesion: 0.19
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 104 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 112 - "hscaffold_exceptions"
Cohesion: 0.19
Nodes (5): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 118 - "SEInvalidCoverageRowException"
Cohesion: 0.22
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 119 - "SEInvalidProjectFactsException"
Cohesion: 0.22
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 120 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 121 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 122 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 123 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 132 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 133 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 134 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 135 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 136 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 137 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 138 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 139 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 140 - "SEInvalidFragmentTopicException"
Cohesion: 0.25
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 141 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 142 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 143 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 144 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 145 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 146 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 147 - "SEInvalidCheckResultException"
Cohesion: 0.25
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 149 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.25
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 152 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 160 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 161 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 163 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 164 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 166 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 167 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 168 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 169 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 170 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 171 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 172 - "SEInvalidCoverageException"
Cohesion: 0.31
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 173 - "SEInvalidTopicOptionException"
Cohesion: 0.31
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 174 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 175 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 176 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 177 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 178 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 179 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 180 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 181 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 182 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 184 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 185 - "SEInvalidLanguageChoiceException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 186 - "SEInvalidWizardAnswersException"
Cohesion: 0.31
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 189 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 197 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 201 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 202 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 203 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 204 - "SEInvalidFragmentException"
Cohesion: 0.38
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 205 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 206 - "SEInvalidPackOwnershipException"
Cohesion: 0.38
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 207 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 219 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **379 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidFragmentTopicException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidPackSettingException`, `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidCheckResultException`, `SEInvalidSummaryFileGroupException`, `SEInvalidInterviewAnswerException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidInterviewQuestionException`, `SEInvalidFileSpecException`, `SEInvalidCoverageException`, `SEInvalidTopicOptionException`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `ExitCode`, `SEInvalidTemplateException`, `SEInvalidInterviewTopicException`, `SEInvalidRegistryContractException`, `SEInvalidLanguageChoiceException`, `SEInvalidWizardAnswersException`, `SEInvalidTopicException`, `SEInvalidManagedFileException`, `InterviewAnswers`, `SEInvalidFragmentException`, `SEInvalidInterviewRecordException`, `SEInvalidPackRecognitionException`, `SEInvalidPackOwnershipException`, `SEInvalidChangePreviewException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidTopicQuestionException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidSetupSummaryException`, `hscaffold_exceptions`, `SEInvalidCoverageRowException`, `SEInvalidProjectFactsException`, `SEInvalidQuestionOptionException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`?**
  _High betweenness centrality (0.136) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `TerminalConsole` (e.g. with `DriftReportPrinter` and `DiagnosticPrinter`) actually correct?**
  _`TerminalConsole` has 34 INFERRED edges - model-reasoned connections that need verification._
- **Should `AiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.03400093153237075 - nodes in this community are weakly interconnected._
- **Why does `ExitCode` connect `ExitCode` to `HarnessConfig`, `LineKind`, `generation_errors.py`, `HscaffoldCommand`, `Upgrade`, `language_pack_errors.py`, `Diagnostic`, `registry_errors.py`, `SEInvalidModelException`, `setup_errors.py`, `ErrorReport`, `terminal_errors.py`, `SetupWizard`, `adapter_errors.py`, `._leave`, `lifecycle_errors.py`, `interviews/exceptions/interview_errors.py`, `Uninstall`, `DriftReport`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._
- **Should `HarnessConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.03234501347708895 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `AiToolAdapter`, `Upgrade`, `LanguagePack`, `language_step.py`, `ManagementToolStep`, `ScopeRoots`, `GitHostStep`, `HarnessSection`, `PythonPack`, `HarnessConfigFile`, `Template`, `SkeletonFile`, `TypeScriptPack`, `SummaryConfirmation`, `.validate_modules`, `FileSpec`, `SummaryBuilder`, `CiStep`, `TypeScriptToolchain`, `.validate_ai_tool_ids`, `LanguageConfig`, `SummaryFileGroup`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Should `Manifest` be split into smaller, more focused modules?**
  _Cohesion score 0.04495504495504495 - nodes in this community are weakly interconnected._