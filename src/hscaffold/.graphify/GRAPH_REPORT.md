# Graph Report - hscaffold

## Corpus Check
- 315 files · ~60,981 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2444 nodes · 4007 edges · 295 communities (50 shown, 245 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 307 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Upgrade
- OverrideMerge
- AiToolScope
- AgentRequest
- LineKind
- AiToolAdapter
- RegistryKind
- AsyncRunnable
- ManagedFile
- Manifest
- Uninstall
- ProgressTracker
- TerminalConsole
- Generation
- ExitCode
- ModeProbe
- AgentOutputReader
- Prompt
- SecretMask
- ScopeSpec
- ClaudeCodeAdapter
- FileKind
- ScopeRoots
- OverrideFolder
- SettingsFile
- GitConfig
- Lack
- RegistryEntry
- HarnessConfigFile
- SettingsMerge
- SEInvalidManagedFileException
- HeadlessCommand
- ToolFolder
- SEInvalidChangePreviewException
- RegistryContract
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- .uninstall
- OverrideReport
- UpgradeDiff
- ConfirmPrompt
- Template
- ContentDigest
- Doctor
- TextFile
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- SEInvalidHarnessConfigException
- HarnessConfig
- DoctorCheck
- Diagnostic
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- PreviewScreen
- CodexOutputReader
- DoctorCommand
- LifecycleCommand
- SEInvalidModelException
- TemplateRenderer
- ToolAvailability
- LifecycleFlow
- AgentOutput
- enum
- RenderedFile
- runnable_factory.py
- DriftReport
- AdapterDescription
- SEInvalidFileSpecException
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- DriftFinding
- SummaryTable
- UpgradeCommand
- CursorAdapter
- SEHarnessFileError
- LogSetup
- hscaffold_exceptions
- SEManifestFileError
- GitIgnoreFile
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidGitConfigException
- SEInvalidOverrideReportException
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- AntigravityRuleCheck
- HscaffoldCommand
- PackageVersion
- EntryPointScanner
- DriftCheck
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
- SEInvalidFileChangeException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidRegistryContractException
- terminal_errors.py
- ChoicePrompt
- TextPrompt
- AiToolConfig
- ProjectConfig
- BackupFolder
- VersionFlag
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- CheckSection
- SEInvalidScopeRootsException
- SEInvalidModulesConfigException
- DriftState

## God Nodes (most connected - your core abstractions)
1. `AiToolScope` - 61 edges
2. `AiToolAdapter` - 58 edges
3. `TerminalConsole` - 49 edges
4. `Manifest` - 41 edges
5. `ExitCode` - 36 edges
6. `Uninstall` - 34 edges
7. `HarnessConfig` - 33 edges
8. `Doctor` - 30 edges
9. `Upgrade` - 30 edges
10. `SEInvalidModelException` - 28 edges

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

## Communities (295 total, 245 thin omitted)

### Community 0 - "Upgrade"
Cohesion: 0.05
Nodes (4): FileChange, ChangeKind, ChangePreview, Upgrade

### Community 1 - "OverrideMerge"
Cohesion: 0.06
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 6 - "AgentRequest"
Cohesion: 0.09
Nodes (4): AntigravityAdapter, AgentTier, AgentTool, AgentRequest

### Community 8 - "LineKind"
Cohesion: 0.09
Nodes (3): LineKind, ThemeRole, Theme

### Community 11 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 12 - "ManagedFile"
Cohesion: 0.12
Nodes (3): ManagedFileKind, ManagedFile, ScopeRender

### Community 19 - "ExitCode"
Cohesion: 0.14
Nodes (8): ExitCode, SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 27 - "FileKind"
Cohesion: 0.14
Nodes (3): CodexAdapter, AdapterCapability, FileKind

### Community 36 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 39 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 41 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 49 - "Doctor"
Cohesion: 0.13
Nodes (3): DriftReportPrinter, DiagnosticPrinter, Doctor

### Community 51 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 52 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 54 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 58 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 59 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 65 - "SEInvalidModelException"
Cohesion: 0.18
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 76 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 77 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 78 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 87 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 89 - "hscaffold_exceptions"
Cohesion: 0.22
Nodes (4): SEGenerationError, SEGenerationFileUnwritable, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 90 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 92 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 93 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 94 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 95 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 96 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 97 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 98 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 108 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 110 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 112 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 113 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 114 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 115 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 116 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 118 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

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

### Community 135 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 136 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 137 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 139 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

## Knowledge Gaps
- **245 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ExitCode` connect `ExitCode` to `LifecycleCommand`, `SEInvalidModelException`, `Upgrade`, `registry_errors.py`, `enum`, `DriftReport`, `Uninstall`, `Doctor`, `adapter_errors.py`, `SecretMask`, `Diagnostic`, `.diagnose`, `terminal_errors.py`?**
  _High betweenness centrality (0.130) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `AiToolScope` (e.g. with `AiToolAdapter` and `AntigravityAdapter`) actually correct?**
  _`AiToolScope` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `Upgrade` be split into smaller, more focused modules?**
  _Cohesion score 0.05023796932839767 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidScopeRootsException`, `ExitCode`, `SEInvalidManagedFileException`, `SEInvalidChangePreviewException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidFileSpecException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `hscaffold_exceptions`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidOverrideReportException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentTool`) actually correct?**
  _`AiToolAdapter` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.06077694235588972 - nodes in this community are weakly interconnected._
- **Why does `AiToolScope` connect `AiToolScope` to `AiToolConfig`, `Upgrade`, `AgentRequest`, `AiToolAdapter`, `ManagedFile`, `Manifest`, `Uninstall`, `Generation`, `ScopeSpec`, `ClaudeCodeAdapter`, `FileKind`, `ScopeRoots`, `.uninstall`, `UpgradeDiff`, `Doctor`, `Diagnostic`, `.diagnose`, `DoctorCommand`, `LifecycleFlow`, `enum`, `AdapterDescription`, `UpgradeCommand`, `.validate_scope`, `CursorAdapter`, `GeminiAdapter`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._