# Graph Report - hscaffold

## Corpus Check
- 291 files · ~55,118 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2267 nodes · 3751 edges · 265 communities (47 shown, 218 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 297 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- Diagnostic
- Upgrade
- DriftFinding
- AiToolScope
- CodexOutputReader
- AiToolAdapter
- Manifest
- LineKind
- ScopeSpec
- AgentOutput
- ManagedFile
- RegistryKind
- AsyncRunnable
- SecretMask
- ClaudeCodeAdapter
- AgentRequest
- ProgressTracker
- TerminalConsole
- ExitCode
- CodexAdapter
- Prompt
- ManagedFileKind
- AntigravityAdapter
- OverrideFolder
- FileSpec
- SEInvalidModelException
- Doctor
- RegistryEntry
- ModeProbe
- AntigravityOutputReader
- HarnessConfigFile
- SEInvalidManagedFileException
- SEInvalidChangePreviewException
- RegistryContract
- OverrideReport
- Uninstall
- UpgradeDiff
- ConfirmPrompt
- HeadlessCommand
- Lack
- SEInvalidAgentRequestException
- GitConfig
- SEInvalidHarnessConfigException
- HarnessConfig
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- Template
- .uninstall
- TemplateRenderer
- ToolAvailability
- HscaffoldCommand
- UpgradeCommand
- enum
- hscaffold_exceptions
- RenderedFile
- runnable_factory.py
- AdapterDescription
- SEInvalidFileSpecException
- ChangeKind
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SummaryTable
- DoctorCommand
- ContentDigest
- TextFile
- ScopeRoots
- FileKind
- SEHarnessFileError
- SEManifestFileError
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidGitConfigException
- SEInvalidOverrideReportException
- PreviewScreen
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- AntigravityRuleCheck
- EntryPointScanner
- ProjectManagementConfig
- templates
- templates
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
- ProjectConfig
- BackupFolder
- VersionFlag
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidScopeRootsException
- SEInvalidModulesConfigException
- DiagnosticPrinter

## God Nodes (most connected - your core abstractions)
1. `AiToolScope` - 54 edges
2. `TerminalConsole` - 45 edges
3. `AiToolAdapter` - 44 edges
4. `Manifest` - 41 edges
5. `HarnessConfig` - 40 edges
6. `ExitCode` - 34 edges
7. `Uninstall` - 34 edges
8. `Upgrade` - 32 edges
9. `ClaudeCodeAdapter` - 31 edges
10. `ScopeSpec` - 30 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `AgentTier`  [INFERRED]
  adapters/ai/ai_tool_adapter.py → models/agent_runs/enums.py
- `AiToolAdapter` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/ai_tool_adapter.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `AgentRequest`  [INFERRED]
  adapters/ai/ai_tool_adapter.py → models/agent_runs/requests/request.py
- `AiToolAdapter` --uses--> `ToolAvailability`  [INFERRED]
  adapters/ai/ai_tool_adapter.py → models/ai_adapters/availabilities/availability.py
- `AiToolAdapter` --uses--> `AdapterDescription`  [INFERRED]
  adapters/ai/ai_tool_adapter.py → models/ai_adapters/descriptions/description.py

## Import Cycles
- None detected.

## Communities (265 total, 218 thin omitted)

### Community 0 - "OverrideMerge"
Cohesion: 0.06
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 1 - "Diagnostic"
Cohesion: 0.06
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Diagnostic

### Community 4 - "Upgrade"
Cohesion: 0.07
Nodes (3): FileChange, ChangePreview, Upgrade

### Community 6 - "DriftFinding"
Cohesion: 0.07
Nodes (4): DriftCheck, DriftFinding, DriftState, DriftReport

### Community 7 - "AiToolScope"
Cohesion: 0.07
Nodes (5): AiToolConfig, AiToolId, AiToolScope, Toolset, ScopeRender

### Community 8 - "CodexOutputReader"
Cohesion: 0.09
Nodes (7): CodexOutputReader, SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 11 - "LineKind"
Cohesion: 0.09
Nodes (3): LineKind, ThemeRole, Theme

### Community 14 - "ManagedFile"
Cohesion: 0.11
Nodes (3): Generation, ManagedFile, ManifestEntry

### Community 16 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 19 - "AgentRequest"
Cohesion: 0.11
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 22 - "ExitCode"
Cohesion: 0.13
Nodes (9): ExitCode, SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing (+1 more)

### Community 31 - "SEInvalidModelException"
Cohesion: 0.13
Nodes (5): SEError, SEException, SEInvalidModelException, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 37 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 38 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 47 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 49 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 51 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 52 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 63 - "hscaffold_exceptions"
Cohesion: 0.19
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 67 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 69 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 70 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 79 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 80 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 81 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 82 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 83 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 84 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 85 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 86 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 88 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 94 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 95 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 96 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 97 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 98 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 100 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 101 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 102 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 103 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 104 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 105 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 106 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 107 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 115 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 116 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 117 - "SEInvalidScopeRootsException"
Cohesion: 0.38
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

## Knowledge Gaps
- **218 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ExitCode` connect `ExitCode` to `Doctor`, `Diagnostic`, `Upgrade`, `DriftFinding`, `CodexOutputReader`, `Uninstall`, `terminal_errors.py`, `registry_errors.py`, `enum`, `SEInvalidModelException`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `AiToolScope` (e.g. with `AiToolAdapter` and `AntigravityAdapter`) actually correct?**
  _`AiToolScope` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.06077694235588972 - nodes in this community are weakly interconnected._
- **Why does `AiToolScope` connect `AiToolScope` to `Diagnostic`, `Upgrade`, `AiToolAdapter`, `Manifest`, `ScopeSpec`, `ManagedFile`, `ClaudeCodeAdapter`, `CodexAdapter`, `AntigravityAdapter`, `FileSpec`, `Doctor`, `Uninstall`, `UpgradeDiff`, `.uninstall`, `UpgradeCommand`, `AdapterDescription`, `DoctorCommand`, `ScopeRoots`, `.validate_scope`, `FileKind`, `.doctor`, `DiagnosticPrinter`, `.__init__`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `TerminalConsole` (e.g. with `DriftReportPrinter` and `DiagnosticPrinter`) actually correct?**
  _`TerminalConsole` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `Diagnostic` be split into smaller, more focused modules?**
  _Cohesion score 0.06377551020408163 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `Doctor`, `HarnessSection`, `HarnessConfigFile`, `Upgrade`, `AiToolScope`, `AiToolAdapter`, `ScopeSpec`, `ProjectConfig`, `GitConfig`, `ClaudeCodeAdapter`, `CodexAdapter`, `hscaffold_models_config_harness_config_exceptions`, `TemplateRenderer`, `AntigravityAdapter`, `ProjectManagementConfig`, `FileSpec`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._