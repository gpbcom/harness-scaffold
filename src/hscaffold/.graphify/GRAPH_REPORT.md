# Graph Report - hscaffold

## Corpus Check
- 355 files · ~67,197 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2775 nodes · 4511 edges · 324 communities (62 shown, 262 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 339 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- Upgrade
- ManagedFile
- Doctor
- ContentDigest
- ClaudeCodeAdapter
- Manifest
- AiToolScope
- RegistryKind
- AsyncRunnable
- LineKind
- TerminalConsole
- PythonPack
- AiToolAdapter
- Diagnostic
- Uninstall
- ProgressTracker
- HarnessConfig
- AgentOutputReader
- ExitCode
- LanguagePack
- ScopeSpec
- SEInvalidHeadlessCommandException
- ToolchainCommand
- ModeProbe
- HeadlessCommand
- FileKind
- Prompt
- ScopeRoots
- DiagnosticPrinter
- SettingsFile
- Lack
- AgentRequest
- RegistryEntry
- HarnessConfigFile
- SkeletonFile
- SEInvalidManagedFileException
- ToolFolder
- CiStep
- CodeItem
- PackDescription
- SEInvalidChangePreviewException
- RegistryContract
- LifecycleFlow
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- LifecycleCommand
- .uninstall
- SecretMask
- OverrideReport
- UpgradeDiff
- ConfirmPrompt
- Template
- TextFile
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- GitConfig
- SEInvalidHarnessConfigException
- ModulesConfig
- PackRule
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- CodexOutputReader
- DoctorCommand
- HscaffoldCommand
- enum
- TemplateRenderer
- ToolAvailability
- PackRecognition
- LineWrapper
- AgentOutput
- PackageVersion
- RenderedFile
- runnable_factory.py
- DriftReport
- AdapterDescription
- SEInvalidFileSpecException
- SEInvalidPackDescriptionException
- PackSetting
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- DriftFinding
- SummaryTable
- UpgradeCommand
- SEInvalidModelException
- OverrideFolder
- CursorAdapter
- SEHarnessFileError
- LogSetup
- hscaffold_exceptions
- SEManifestFileError
- GitIgnoreFile
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidGitConfigException
- SEInvalidCiStepException
- SEInvalidCodeItemException
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- SEInvalidOverrideReportException
- registry_errors.py
- MultipleChoicePrompt
- AntigravityRuleCheck
- EntryPointScanner
- ProjectManagementConfig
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
- SEInvalidPackRuleException
- SEInvalidSkeletonFileException
- SEInvalidFileChangeException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidRegistryContractException
- ErrorReport
- terminal_errors.py
- ChoicePrompt
- TextPrompt
- ProjectConfig
- BackupFolder
- VersionFlag
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- SEInvalidModulesConfigException
- DriftState

## God Nodes (most connected - your core abstractions)
1. `AiToolScope` - 61 edges
2. `AiToolAdapter` - 58 edges
3. `TerminalConsole` - 49 edges
4. `HarnessConfig` - 41 edges
5. `Manifest` - 41 edges
6. `ExitCode` - 37 edges
7. `SEInvalidModelException` - 36 edges
8. `Uninstall` - 34 edges
9. `PythonPack` - 31 edges
10. `Doctor` - 30 edges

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

## Communities (324 total, 262 thin omitted)

### Community 0 - "OverrideMerge"
Cohesion: 0.05
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 3 - "Upgrade"
Cohesion: 0.06
Nodes (5): FileChange, ChangeKind, ChangePreview, PreviewScreen, Upgrade

### Community 4 - "ManagedFile"
Cohesion: 0.08
Nodes (3): Generation, ManagedFile, ManifestEntry

### Community 6 - "Doctor"
Cohesion: 0.08
Nodes (5): DriftCheck, DoctorCheck, CheckSection, CheckStatus, Doctor

### Community 9 - "ClaudeCodeAdapter"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, ClaudeCodeAdapter, AgentTier, AgentTool

### Community 11 - "AiToolScope"
Cohesion: 0.09
Nodes (3): AiToolConfig, AiToolId, AiToolScope

### Community 13 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 14 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 21 - "HarnessConfig"
Cohesion: 0.10
Nodes (3): HarnessConfig, Toolset, ScopeRender

### Community 24 - "ExitCode"
Cohesion: 0.13
Nodes (8): ExitCode, SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 28 - "SEInvalidHeadlessCommandException"
Cohesion: 0.12
Nodes (10): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException, SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName (+2 more)

### Community 29 - "ToolchainCommand"
Cohesion: 0.13
Nodes (3): CodeItemKind, CostClass, ToolchainCommand

### Community 32 - "FileKind"
Cohesion: 0.13
Nodes (3): CodexAdapter, AdapterCapability, FileKind

### Community 35 - "DiagnosticPrinter"
Cohesion: 0.10
Nodes (3): DriftReportPrinter, DiagnosticPrinter, TerminalView

### Community 42 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 47 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 50 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 60 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 61 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 64 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 67 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 68 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 84 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 85 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 87 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 88 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 92 - "SEInvalidModelException"
Cohesion: 0.21
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 96 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 98 - "hscaffold_exceptions"
Cohesion: 0.22
Nodes (4): SEGenerationError, SEGenerationFileUnwritable, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 99 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 101 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 102 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 103 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 104 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 105 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 106 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 107 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 108 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 109 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 110 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 116 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 118 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 120 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 121 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 122 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 123 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 124 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 126 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 127 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 128 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 129 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 130 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 131 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 132 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 133 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 134 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 136 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 145 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 146 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 147 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 148 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 149 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

## Knowledge Gaps
- **262 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ExitCode` connect `ExitCode` to `Upgrade`, `Doctor`, `ErrorReport`, `enum`, `terminal_errors.py`, `language_pack_errors.py`, `registry_errors.py`, `Diagnostic`, `DriftReport`, `LifecycleCommand`, `Uninstall`, `HarnessConfig`, `SEInvalidModelException`, `adapter_errors.py`?**
  _High betweenness centrality (0.125) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `AiToolScope` (e.g. with `AiToolAdapter` and `AntigravityAdapter`) actually correct?**
  _`AiToolScope` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.05096153846153846 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`, `SEInvalidPackRecognitionException`, `SEInvalidScopeRootsException`, `ExitCode`, `SEInvalidHeadlessCommandException`, `SEInvalidManagedFileException`, `SEInvalidChangePreviewException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidFileSpecException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `hscaffold_exceptions`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidPackSettingException`, `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidPackRuleException`?**
  _High betweenness centrality (0.112) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentTool`) actually correct?**
  _`AiToolAdapter` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05764411027568922 - nodes in this community are weakly interconnected._
- **Why does `AiToolScope` connect `AiToolScope` to `Upgrade`, `ManagedFile`, `Doctor`, `ClaudeCodeAdapter`, `Manifest`, `AiToolAdapter`, `Diagnostic`, `Uninstall`, `HarnessConfig`, `ScopeSpec`, `FileKind`, `ScopeRoots`, `DiagnosticPrinter`, `LifecycleFlow`, `.uninstall`, `UpgradeDiff`, `DoctorCommand`, `AdapterDescription`, `UpgradeCommand`, `.validate_scope`, `CursorAdapter`, `GeminiAdapter`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._