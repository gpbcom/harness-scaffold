# Graph Report - hscaffold

## Corpus Check
- 354 files · ~66,002 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2733 nodes · 4421 edges · 316 communities (60 shown, 256 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 328 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- AiToolAdapter
- FileKind
- TextFile
- HscaffoldCommand
- Template
- AiToolScope
- Doctor
- SEInvalidAgentRequestException
- Manifest
- LineKind
- LifecycleCommand
- ChangePreview
- RegistryKind
- AsyncRunnable
- SecretMask
- enum
- Uninstall
- ProgressTracker
- TerminalConsole
- LanguagePack
- DiagnosticPrinter
- Generation
- ModeProbe
- AgentOutputReader
- ExitCode
- Prompt
- SettingsFile
- Lack
- SEInvalidModelException
- ToolchainCommand
- ManagedFile
- RegistryEntry
- ClaudeCodeAdapter
- HarnessConfigFile
- SkeletonFile
- FileChange
- SEInvalidManagedFileException
- ToolFolder
- PackDescription
- SEInvalidChangePreviewException
- RegistryContract
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- ContentDigest
- OverrideReport
- UpgradeDiff
- ConfirmPrompt
- adapter_errors.py
- FileSpec
- SEInvalidHarnessConfigException
- CiStep
- CodeItem
- DoctorCheck
- Diagnostic
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- CodexOutputReader
- ToolAvailability
- RelativePath
- AgentOutput
- runnable_factory.py
- DriftReport
- AdapterDescription
- SEInvalidPackDescriptionException
- PackRule
- PackSetting
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- DriftFinding
- Upgrade
- SummaryTable
- OverrideFolder
- SEHarnessFileError
- hscaffold_exceptions
- SEManifestFileError
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidGitConfigException
- SEInvalidCiStepException
- SEInvalidCodeItemException
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- SEInvalidOverrideReportException
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- AntigravityRuleCheck
- EntryPointScanner
- ProjectManagementConfig
- templates
- CursorOutputReader
- templates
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
- CheckSection
- SEInvalidScopeRootsException
- ErrorReport
- SEInvalidModulesConfigException
- DriftState

## God Nodes (most connected - your core abstractions)
1. `AiToolScope` - 61 edges
2. `AiToolAdapter` - 58 edges
3. `TerminalConsole` - 49 edges
4. `Manifest` - 41 edges
5. `ExitCode` - 37 edges
6. `SEInvalidModelException` - 36 edges
7. `HarnessConfig` - 36 edges
8. `Uninstall` - 34 edges
9. `Doctor` - 30 edges
10. `Upgrade` - 30 edges

## Surprising Connections (you probably didn't know these)
- `AgentOutputReader` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/agent_output.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `ToolAvailability`  [INFERRED]
  adapters/ai/ai_tool.py → models/ai_adapters/availabilities/availability.py
- `AiToolAdapter` --uses--> `AdapterDescription`  [INFERRED]
  adapters/ai/ai_tool.py → models/ai_adapters/descriptions/description.py
- `AiToolAdapter` --uses--> `AdapterCapability`  [INFERRED]
  adapters/ai/ai_tool.py → models/ai_adapters/enums.py

## Import Cycles
- None detected.

## Communities (316 total, 256 thin omitted)

### Community 2 - "OverrideMerge"
Cohesion: 0.05
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 3 - "AiToolAdapter"
Cohesion: 0.05
Nodes (7): AiToolAdapter, AntigravityAdapter, CursorAdapter, AgentTier, AgentTool, AgentRequest, HeadlessCommand

### Community 4 - "FileKind"
Cohesion: 0.06
Nodes (5): CodexAdapter, GeminiAdapter, AdapterCapability, FileKind, ScopeSpec

### Community 5 - "TextFile"
Cohesion: 0.06
Nodes (3): GitIgnoreFile, SettingsMerge, TextFile

### Community 6 - "HscaffoldCommand"
Cohesion: 0.05
Nodes (4): DoctorCommand, HscaffoldCommand, UpgradeCommand, PackageVersion

### Community 7 - "Template"
Cohesion: 0.06
Nodes (3): TemplateRenderer, RenderedFile, Template

### Community 8 - "AiToolScope"
Cohesion: 0.07
Nodes (6): AiToolConfig, AiToolId, AiToolScope, HarnessConfig, Toolset, ScopeRender

### Community 9 - "Doctor"
Cohesion: 0.06
Nodes (4): DriftCheck, ScopeRoots, Doctor, LifecycleFlow

### Community 10 - "SEInvalidAgentRequestException"
Cohesion: 0.07
Nodes (18): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException, SEFileSpecInvalidKind (+10 more)

### Community 13 - "LineKind"
Cohesion: 0.09
Nodes (3): LineKind, ThemeRole, Theme

### Community 18 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 20 - "enum"
Cohesion: 0.09
Nodes (3): GitHost, GitConfig, ProjectManagementTool

### Community 25 - "DiagnosticPrinter"
Cohesion: 0.08
Nodes (4): DriftReportPrinter, DiagnosticPrinter, PreviewScreen, TerminalView

### Community 30 - "ExitCode"
Cohesion: 0.15
Nodes (8): ExitCode, SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 34 - "SEInvalidModelException"
Cohesion: 0.13
Nodes (6): SEError, SEException, SEInvalidModelException, SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 42 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 45 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 47 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 53 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 55 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 60 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 61 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 72 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 75 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 76 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 86 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 87 - "hscaffold_exceptions"
Cohesion: 0.22
Nodes (4): SEGenerationError, SEGenerationFileUnwritable, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 88 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 89 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 90 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 91 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 92 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 93 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 94 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 95 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 96 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 97 - "SEInvalidToolchainCommandException"
Cohesion: 0.25
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 98 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 99 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 107 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 109 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 110 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 111 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 112 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 113 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 114 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 116 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 117 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 118 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 119 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 120 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 121 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 122 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 123 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 124 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 125 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 135 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 137 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 139 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 141 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

## Knowledge Gaps
- **256 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ExitCode` connect `ExitCode` to `SEInvalidModelException`, `registry_errors.py`, `DriftReport`, `Doctor`, `.diagnose`, `LifecycleCommand`, `Upgrade`, `ErrorReport`, `enum`, `adapter_errors.py`, `Uninstall`, `Diagnostic`, `terminal_errors.py`, `language_pack_errors.py`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `AiToolScope` (e.g. with `AiToolAdapter` and `AntigravityAdapter`) actually correct?**
  _`AiToolScope` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.048846675712347354 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidAgentRequestException`, `SEInvalidPackRecognitionException`, `SEInvalidScopeRootsException`, `ExitCode`, `SEInvalidManagedFileException`, `SEInvalidChangePreviewException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `hscaffold_exceptions`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidPackSettingException`, `SEInvalidToolchainCommandException`, `SEInvalidOverrideReportException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentTool`) actually correct?**
  _`AiToolAdapter` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.06057692307692308 - nodes in this community are weakly interconnected._
- **Why does `AiToolScope` connect `AiToolScope` to `AiToolAdapter`, `FileKind`, `ClaudeCodeAdapter`, `HscaffoldCommand`, `AdapterDescription`, `Doctor`, `Manifest`, `.diagnose`, `LifecycleCommand`, `ChangePreview`, `.files`, `Upgrade`, `UpgradeDiff`, `.validate_scope`, `Uninstall`, `DiagnosticPrinter`, `Generation`, `Diagnostic`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._