# Graph Report - hscaffold

## Corpus Check
- 524 files · ~129,610 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4386 nodes · 7337 edges · 463 communities (102 shown, 361 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 595 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AgentRequest
- TerminalConsole
- TemplateRenderer
- RegistryEntry
- OverrideMerge
- ManagedFile
- ChangePreview
- AiToolAdapter
- Manifest
- AiToolScope
- Doctor
- HscaffoldCommand
- LanguageStep
- FileKind
- InterviewTopic
- FragmentTopic
- InterviewQuestion
- InterviewAnswer
- SEInvalidInterviewAnswerException
- LineKind
- HarnessConfigFile
- Topic
- Registry
- AsyncRunnable
- HarnessConfig
- SkeletonFile
- Uninstall
- InterviewRecordFile
- ManagementToolStep
- ProjectFacts
- Toolset
- UpgradeDiff
- InterviewRecord
- enum
- SecretMask
- SEInvalidInterviewQuestionException
- ToolchainCommand
- Diagnostic
- LanguagePack
- TypeScriptCodeItemScanner
- ProgressTracker
- AnswerRecorder
- PythonPack
- TypeScriptPack
- InterviewModel
- TopicQuestion
- ScanFinding
- ProjectStep
- ModuleStep
- ModeProbe
- AgentOutputReader
- Prompt
- ExitCode
- QuestionOption
- SEInvalidInterviewTopicException
- CiStep
- ScopeRoots
- setup_errors.py
- OverrideFolder
- SettingsFile
- GitHostStep
- CoverageRow
- SEInvalidTopicException
- PackDescription
- SetupWizard
- ClaudeCodeAdapter
- SettingsMerge
- DriftFinding
- SEInvalidManagedFileException
- InterviewAnswers
- InterviewFile
- ToolFolder
- SEInvalidInterviewRecordException
- CodeItem
- PackRule
- SEInvalidChangePreviewException
- CheckResult
- LifecycleFlow
- EslintSettingReader
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- .uninstall
- Catalog
- OverrideReport
- topics
- topics
- WizardStep
- ConfirmPrompt
- Template
- UpgradeCommand
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- GitConfig
- SEInvalidHarnessConfigException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- lifecycle_errors.py
- setup/exceptions/interview_errors.py
- SettingReader
- TypeScriptToolchain
- CodexOutputReader
- ToolAvailability
- PackRecognition
- TsconfigSettingReader
- AgentOutput
- InterviewCommand
- LifecycleCommand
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
- PackSetting
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- WizardAnswers
- Upgrade
- SummaryTable
- SEInvalidModelException
- TopicOption
- SEHarnessFileError
- hscaffold_exceptions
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
- CatalogFile
- registry_errors.py
- LineWrapper
- AntigravityRuleCheck
- DriftCheck
- ProjectManagementConfig
- options
- PrettierSettingReader
- templates
- CursorOutputReader
- templates
- templates
- SESettingsFileError
- SETemplateError
- SEInvalidAgentOutputException
- SEInvalidLackException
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
- ProjectConfig
- BackupFolder
- FolderCheck
- topics
- VersionFlag
- CursorAdapter
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidFragmentException
- CostClass
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- SEInvalidPackOwnershipException
- rows
- SEInvalidModulesConfigException
- AnswerState
- CheckStatus
- markers

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 73 edges
2. `ExitCode` - 67 edges
3. `AiToolAdapter` - 66 edges
4. `AiToolScope` - 66 edges
5. `SEInvalidModelException` - 57 edges
6. `HarnessConfig` - 54 edges
7. `Manifest` - 43 edges
8. `WizardAnswers` - 40 edges
9. `LanguagePack` - 38 edges
10. `InterviewRecord` - 37 edges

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

## Communities (463 total, 361 thin omitted)

### Community 3 - "AgentRequest"
Cohesion: 0.06
Nodes (6): AntigravityAdapter, GeminiAdapter, AgentTier, AgentTool, AgentRequest, HeadlessCommand

### Community 4 - "TerminalConsole"
Cohesion: 0.05
Nodes (6): DriftReportPrinter, DiagnosticPrinter, PreviewScreen, QuestionScreen, TerminalConsole, TerminalView

### Community 5 - "TemplateRenderer"
Cohesion: 0.05
Nodes (4): GitIgnoreFile, TemplateRenderer, TextFile, RenderedFile

### Community 6 - "RegistryEntry"
Cohesion: 0.06
Nodes (4): RegistryContract, RegistryEntry, ContractVerifier, EntryPointScanner

### Community 7 - "OverrideMerge"
Cohesion: 0.07
Nodes (4): OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 8 - "ManagedFile"
Cohesion: 0.07
Nodes (5): Generation, PackClaim, ManagedFile, ManifestEntry, PackOwnership

### Community 9 - "ChangePreview"
Cohesion: 0.06
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 12 - "AiToolScope"
Cohesion: 0.08
Nodes (6): AiToolConfig, AiToolId, AiToolScope, ScopeRender, AiToolStep, InterviewSkillInstall

### Community 13 - "Doctor"
Cohesion: 0.09
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Doctor

### Community 14 - "HscaffoldCommand"
Cohesion: 0.06
Nodes (3): HscaffoldCommand, InitCommand, PackageVersion

### Community 15 - "LanguageStep"
Cohesion: 0.07
Nodes (3): LanguageChoice, LanguageStep, ToolchainQuestion

### Community 16 - "FileKind"
Cohesion: 0.08
Nodes (3): CodexAdapter, FileKind, ScopeSpec

### Community 17 - "InterviewTopic"
Cohesion: 0.08
Nodes (3): InterviewPart, TopicState, InterviewTopic

### Community 19 - "FragmentTopic"
Cohesion: 0.08
Nodes (3): Fragment, FragmentTopic, FragmentFile

### Community 24 - "SEInvalidInterviewAnswerException"
Cohesion: 0.09
Nodes (16): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy, SEInterviewAnswerInvalidQuestion (+8 more)

### Community 25 - "LineKind"
Cohesion: 0.09
Nodes (3): LineKind, ThemeRole, Theme

### Community 28 - "Topic"
Cohesion: 0.11
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 30 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 31 - "HarnessConfig"
Cohesion: 0.09
Nodes (3): HarnessConfig, ModulesConfig, Interview

### Community 32 - "SkeletonFile"
Cohesion: 0.08
Nodes (3): SkeletonFile, ManagedFileKind, TypeScriptSkeleton

### Community 36 - "ManagementToolStep"
Cohesion: 0.09
Nodes (3): ProjectManagementTool, ManagementToolStep, TokenCheck

### Community 43 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 53 - "InterviewModel"
Cohesion: 0.09
Nodes (3): Coverage, InterviewModel, CoverageFile

### Community 61 - "ExitCode"
Cohesion: 0.15
Nodes (8): ExitCode, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 63 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 66 - "setup_errors.py"
Cohesion: 0.14
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 71 - "SEInvalidTopicException"
Cohesion: 0.15
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 77 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 81 - "SEInvalidInterviewRecordException"
Cohesion: 0.17
Nodes (8): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted, SEInterviewRecordInvalidStatus, SEInterviewRecordInvalidTopics, SEInvalidInterviewRecordException

### Community 84 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 88 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 94 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 95 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 100 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 101 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 104 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 105 - "SEInvalidTopicQuestionException"
Cohesion: 0.19
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 106 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 107 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 108 - "lifecycle_errors.py"
Cohesion: 0.19
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 109 - "setup/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 122 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 124 - "SEInvalidCatalogException"
Cohesion: 0.22
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 125 - "SEInvalidCoverageRowException"
Cohesion: 0.22
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 126 - "SEInvalidProjectFactsException"
Cohesion: 0.22
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 127 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 128 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 130 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 131 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 135 - "SEInvalidModelException"
Cohesion: 0.21
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 138 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 139 - "hscaffold_exceptions"
Cohesion: 0.22
Nodes (4): SEOverrideError, SEOverrideInvalid, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 140 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 141 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 142 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 143 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 144 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 145 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 146 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 147 - "SEInvalidFragmentTopicException"
Cohesion: 0.25
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 149 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 150 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 151 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 152 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 153 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 154 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 155 - "SEInvalidCheckResultException"
Cohesion: 0.25
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 157 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 164 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 166 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 168 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 169 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 170 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 171 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 172 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 173 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 174 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 175 - "SEInvalidCoverageException"
Cohesion: 0.31
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 176 - "SEInvalidTopicOptionException"
Cohesion: 0.31
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 177 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 178 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 179 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 180 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 181 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 182 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 183 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 184 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 185 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 186 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 187 - "SEInvalidLanguageChoiceException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 188 - "SEInvalidWizardAnswersException"
Cohesion: 0.31
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 191 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 197 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 200 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 201 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 202 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 203 - "SEInvalidFragmentException"
Cohesion: 0.38
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 205 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 206 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 207 - "SEInvalidPackOwnershipException"
Cohesion: 0.38
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 208 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 215 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **361 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `hscaffold_exceptions`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidFragmentTopicException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidInterviewAnswerException`, `SEInvalidPackSettingException`, `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidCheckResultException`, `SEInvalidInterviewQuestionException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidCoverageException`, `SEInvalidTopicOptionException`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`, `SEInvalidLanguageChoiceException`, `SEInvalidWizardAnswersException`, `ExitCode`, `SEInvalidInterviewTopicException`, `SEInvalidTopicException`, `SEInvalidFragmentException`, `SEInvalidPackRecognitionException`, `SEInvalidScopeRootsException`, `SEInvalidManagedFileException`, `SEInvalidPackOwnershipException`, `SEInvalidInterviewRecordException`, `InterviewAnswers`, `SEInvalidChangePreviewException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidTopicQuestionException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidFileSpecException`, `SEInvalidCatalogException`, `SEInvalidCoverageRowException`, `SEInvalidProjectFactsException`, `SEInvalidQuestionOptionException`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Are the 32 inferred relationships involving `TerminalConsole` (e.g. with `DriftReportPrinter` and `DiagnosticPrinter`) actually correct?**
  _`TerminalConsole` has 32 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.03670411985018727 - nodes in this community are weakly interconnected._
- **Why does `ExitCode` connect `ExitCode` to `Upgrade`, `SEInvalidModelException`, `generation_errors.py`, `Doctor`, `language_pack_errors.py`, `registry_errors.py`, `HarnessConfig`, `Uninstall`, `enum`, `Diagnostic`, `ErrorReport`, `terminal_errors.py`, `setup_errors.py`, `SetupWizard`, `._leave`, `adapter_errors.py`, `lifecycle_errors.py`, `setup/exceptions/interview_errors.py`, `LifecycleCommand`, `DriftReport`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.06198198198198198 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `CiStep`, `ProjectConfig`, `ProjectManagementConfig`, `SkeletonFile`, `TemplateRenderer`, `Toolset`, `GitConfig`, `interview_answers.py`, `Upgrade`, `AiToolAdapter`, `AiToolScope`, `Doctor`, `LanguagePack`, `TypeScriptToolchain`, `PythonPack`, `TypeScriptPack`, `LifecycleFlow`, `HarnessConfigFile`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.0764423076923077 - nodes in this community are weakly interconnected._