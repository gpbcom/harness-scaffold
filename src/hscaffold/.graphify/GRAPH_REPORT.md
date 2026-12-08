# Graph Report - hscaffold

## Corpus Check
- 423 files · ~88,383 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3523 nodes · 5823 edges · 381 communities (70 shown, 311 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 439 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- ManagedFile
- AiToolScope
- SEInvalidAdapterDescriptionException
- AiToolAdapter
- Doctor
- ScopeRoots
- HscaffoldCommand
- InterviewAnswer
- InterviewTopic
- PythonPack
- Manifest
- SEInvalidInterviewAnswerException
- InterviewRecord
- RegistryKind
- AsyncRunnable
- AgentRequest
- InterviewRecordFile
- LineKind
- FileChange
- Generation
- SecretMask
- TemplateRenderer
- SEInvalidInterviewQuestionException
- ToolchainCommand
- Diagnostic
- Uninstall
- TypeScriptCodeItemScanner
- ProgressTracker
- TerminalConsole
- TextFile
- InterviewQuestion
- AgentOutputReader
- ChangePreview
- ClaudeCodeAdapter
- ScanFinding
- SkeletonFile
- TypeScriptPack
- ModeProbe
- HeadlessCommand
- Prompt
- ExitCode
- QuestionOption
- SEInvalidInterviewTopicException
- ScopeSpec
- FileKind
- DiagnosticPrinter
- OverrideFolder
- SettingsFile
- Lack
- SEInvalidModelException
- ContentDigest
- RegistryEntry
- LanguagePack
- HarnessConfigFile
- enum
- SettingsMerge
- SEInvalidManagedFileException
- ToolFolder
- GitConfig
- SEInvalidInterviewRecordException
- CiStep
- PackDescription
- PackRule
- SEInvalidChangePreviewException
- RegistryContract
- EslintSettingReader
- SettingReader
- TypeScriptToolchain
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- .uninstall
- OverrideReport
- UpgradeDiff
- ConfirmPrompt
- UpgradeCommand
- Template
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- SEInvalidHarnessConfigException
- CodeItem
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- interview_errors.py
- CodexOutputReader
- DoctorCommand
- ToolAvailability
- PackRecognition
- TsconfigSettingReader
- LineWrapper
- AgentOutput
- LifecycleCommand
- hscaffold_exceptions
- runnable_factory.py
- DriftReport
- AdapterDescription
- SEInvalidFileSpecException
- SEInvalidQuestionOptionException
- SEInvalidPackDescriptionException
- PackSetting
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- DriftFinding
- Upgrade
- SummaryTable
- TypeScriptSkeleton
- CursorAdapter
- SEHarnessFileError
- DriftState
- generation_errors.py
- SEManifestFileError
- SEInvalidToolAvailabilityException
- SEInvalidHeadlessCommandException
- SEInvalidGitConfigException
- ScanMarker
- SEInvalidCiStepException
- language_pack_errors.py
- SEInvalidToolchainCommandException
- SEInvalidOverrideReportException
- QuestionScreen
- registry_errors.py
- MultipleChoicePrompt
- AntigravityRuleCheck
- EntryPointScanner
- ProjectManagementConfig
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
- HarnessSection
- SEInvalidProjectManagementConfigException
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
- QuestionSource
- ErrorReport
- terminal_errors.py
- ChoicePrompt
- TextPrompt
- ProjectConfig
- BackupFolder
- VersionFlag
- SEInvalidAiToolConfigException
- ModulesConfig
- SEInvalidProjectConfigException
- CostClass
- SEInvalidPackRecognitionException
- SEInvalidPackOwnershipException
- SEInvalidModulesConfigException
- markers

## God Nodes (most connected - your core abstractions)
1. `AiToolScope` - 63 edges
2. `AiToolAdapter` - 60 edges
3. `HarnessConfig` - 54 edges
4. `TerminalConsole` - 53 edges
5. `ExitCode` - 48 edges
6. `SEInvalidModelException` - 44 edges
7. `Manifest` - 43 edges
8. `InterviewRecord` - 37 edges
9. `TypeScriptPack` - 37 edges
10. `Uninstall` - 34 edges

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

## Communities (381 total, 311 thin omitted)

### Community 0 - "OverrideMerge"
Cohesion: 0.06
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 3 - "ManagedFile"
Cohesion: 0.06
Nodes (3): PackClaim, ManagedFile, PackOwnership

### Community 4 - "AiToolScope"
Cohesion: 0.07
Nodes (8): AiToolConfig, AiToolId, AiToolScope, HarnessConfig, Toolset, ScopeRender, Interview, InterviewSkillInstall

### Community 7 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.06
Nodes (20): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException, SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName (+12 more)

### Community 9 - "Doctor"
Cohesion: 0.08
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Doctor

### Community 12 - "HscaffoldCommand"
Cohesion: 0.06
Nodes (3): HscaffoldCommand, InterviewCommand, PackageVersion

### Community 14 - "InterviewTopic"
Cohesion: 0.08
Nodes (3): InterviewPart, TopicState, InterviewTopic

### Community 18 - "SEInvalidInterviewAnswerException"
Cohesion: 0.09
Nodes (16): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy, SEInterviewAnswerInvalidQuestion (+8 more)

### Community 22 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 23 - "AgentRequest"
Cohesion: 0.10
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 25 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 26 - "FileChange"
Cohesion: 0.09
Nodes (3): FileChange, ChangeKind, PreviewScreen

### Community 30 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 49 - "ExitCode"
Cohesion: 0.15
Nodes (8): ExitCode, SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 51 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 53 - "FileKind"
Cohesion: 0.14
Nodes (3): CodexAdapter, AdapterCapability, FileKind

### Community 54 - "DiagnosticPrinter"
Cohesion: 0.10
Nodes (3): DriftReportPrinter, DiagnosticPrinter, TerminalView

### Community 58 - "SEInvalidModelException"
Cohesion: 0.13
Nodes (6): SEError, SEException, SEInvalidModelException, SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 63 - "enum"
Cohesion: 0.11
Nodes (3): ProjectManagementTool, AnswerState, RecordStatus

### Community 65 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 68 - "SEInvalidInterviewRecordException"
Cohesion: 0.17
Nodes (8): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted, SEInterviewRecordInvalidStatus, SEInterviewRecordInvalidTopics, SEInvalidInterviewRecordException

### Community 72 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 77 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 86 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 87 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 89 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 92 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 93 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 94 - "interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 103 - "hscaffold_exceptions"
Cohesion: 0.19
Nodes (5): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 107 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 108 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 109 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 111 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 112 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 119 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 121 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 122 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 123 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 124 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 125 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 127 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 128 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 129 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 130 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 132 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 139 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 141 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 143 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 144 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 145 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 146 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 147 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 149 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 150 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 151 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 152 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 153 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 154 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 155 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 156 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 157 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 158 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 159 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 162 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 170 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 172 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 174 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 175 - "SEInvalidPackOwnershipException"
Cohesion: 0.38
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 179 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **311 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidAdapterDescriptionException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidInterviewAnswerException`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidInterviewQuestionException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`, `SEInvalidPackRecognitionException`, `SEInvalidPackOwnershipException`, `ExitCode`, `SEInvalidInterviewTopicException`, `SEInvalidManagedFileException`, `SEInvalidInterviewRecordException`, `SEInvalidChangePreviewException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `hscaffold_exceptions`, `SEInvalidFileSpecException`, `SEInvalidQuestionOptionException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `SEInvalidToolAvailabilityException`, `SEInvalidHeadlessCommandException`, `SEInvalidCiStepException`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `AiToolScope` (e.g. with `AiToolAdapter` and `AntigravityAdapter`) actually correct?**
  _`AiToolScope` has 26 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.06077694235588972 - nodes in this community are weakly interconnected._
- **Why does `ExitCode` connect `ExitCode` to `language_pack_errors.py`, `Diagnostic`, `Uninstall`, `ErrorReport`, `AiToolScope`, `registry_errors.py`, `LifecycleCommand`, `terminal_errors.py`, `DriftReport`, `Doctor`, `Upgrade`, `._leave`, `adapter_errors.py`, `generation_errors.py`, `SEInvalidModelException`, `interview_errors.py`, `enum`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentTool`) actually correct?**
  _`AiToolAdapter` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold_models_config_ai_tools_enums` be split into smaller, more focused modules?**
  _Cohesion score 0.06894049346879536 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `AiToolScope` to `AiToolAdapter`, `ProjectManagementConfig`, `Doctor`, `ScopeRoots`, `PythonPack`, `HarnessSection`, `TemplateRenderer`, `.validate_modules`, `ProjectConfig`, `hscaffold_models_config_harness_config_exceptions`, `ModulesConfig`, `SkeletonFile`, `TypeScriptPack`, `ScopeSpec`, `.validate_ai_tool_ids`, `LanguagePack`, `HarnessConfigFile`, `GitConfig`, `CiStep`, `TypeScriptToolchain`, `Upgrade`?**
  _High betweenness centrality (0.129) - this node is a cross-community bridge._