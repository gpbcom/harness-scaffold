# Graph Report - hscaffold

## Corpus Check
- 284 files · ~53,284 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2219 nodes · 3658 edges · 251 communities (47 shown, 204 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 284 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- CodexOutputReader
- DriftFinding
- ManagedFile
- AiToolScope
- AiToolAdapter
- Manifest
- ScopeSpec
- ClaudeCodeAdapter
- TerminalConsole
- RegistryKind
- AsyncRunnable
- SecretMask
- LineKind
- HscaffoldCommand
- Diagnostic
- Uninstall
- HarnessConfig
- AgentRequest
- ProgressTracker
- ExitCode
- HeadlessCommand
- DoctorCheck
- ModeProbe
- Prompt
- HarnessConfigFile
- OverrideFolder
- GitConfig
- ChangePreview
- RegistryEntry
- hscaffold_exceptions
- FileChange
- SEInvalidManagedFileException
- AgentOutput
- Lack
- SEInvalidChangePreviewException
- RegistryContract
- Doctor
- Upgrade
- CodexAdapter
- OverrideReport
- UpgradeDiff
- ConfirmPrompt
- SEInvalidAgentRequestException
- SEInvalidHarnessConfigException
- ModulesConfig
- ScopeRoots
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- Template
- .uninstall
- enum
- SEInvalidModelException
- TemplateRenderer
- ToolAvailability
- RenderedFile
- runnable_factory.py
- AdapterDescription
- SEInvalidFileSpecException
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SummaryTable
- TextFile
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
- DriftReportPrinter
- SEInvalidModulesConfigException

## God Nodes (most connected - your core abstractions)
1. `AiToolScope` - 53 edges
2. `TerminalConsole` - 45 edges
3. `AiToolAdapter` - 43 edges
4. `Manifest` - 41 edges
5. `HarnessConfig` - 38 edges
6. `ExitCode` - 34 edges
7. `Uninstall` - 34 edges
8. `Upgrade` - 32 edges
9. `ClaudeCodeAdapter` - 31 edges
10. `Doctor` - 29 edges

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

## Communities (251 total, 204 thin omitted)

### Community 1 - "OverrideMerge"
Cohesion: 0.06
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 2 - "CodexOutputReader"
Cohesion: 0.06
Nodes (8): AntigravityOutputReader, CodexOutputReader, SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 3 - "DriftFinding"
Cohesion: 0.05
Nodes (5): ContentDigest, DriftCheck, DriftFinding, DriftState, DriftReport

### Community 4 - "ManagedFile"
Cohesion: 0.07
Nodes (4): Generation, ManagedFileKind, ManagedFile, ManifestEntry

### Community 7 - "AiToolScope"
Cohesion: 0.07
Nodes (4): DoctorCommand, AiToolScope, Toolset, ScopeRender

### Community 11 - "ClaudeCodeAdapter"
Cohesion: 0.09
Nodes (3): ClaudeCodeAdapter, AdapterCapability, FileKind

### Community 14 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 16 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 18 - "HscaffoldCommand"
Cohesion: 0.08
Nodes (3): HscaffoldCommand, PackageVersion, UpgradeCommand

### Community 23 - "AgentRequest"
Cohesion: 0.11
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 25 - "ExitCode"
Cohesion: 0.13
Nodes (9): ExitCode, SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing (+1 more)

### Community 28 - "DoctorCheck"
Cohesion: 0.15
Nodes (3): DoctorCheck, CheckSection, CheckStatus

### Community 36 - "hscaffold_exceptions"
Cohesion: 0.14
Nodes (7): SEGenerationError, SEGenerationFileUnwritable, SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 38 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 41 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 50 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 51 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 54 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 55 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 59 - "SEInvalidModelException"
Cohesion: 0.18
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 65 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 66 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 67 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 71 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 72 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 73 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 74 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 75 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 76 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 77 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 78 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 80 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 86 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 87 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 88 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 89 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 91 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 92 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 93 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 94 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 95 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 96 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 97 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 98 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 107 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 108 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 109 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **204 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ExitCode` connect `ExitCode` to `CodexOutputReader`, `DriftFinding`, `terminal_errors.py`, `Doctor`, `Upgrade`, `registry_errors.py`, `Diagnostic`, `Uninstall`, `enum`, `SEInvalidModelException`?**
  _High betweenness centrality (0.145) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `AiToolScope` (e.g. with `AiToolAdapter` and `AntigravityAdapter`) actually correct?**
  _`AiToolScope` has 22 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.04918032786885246 - nodes in this community are weakly interconnected._
- **Why does `AiToolScope` connect `AiToolScope` to `ManagedFile`, `AiToolAdapter`, `Manifest`, `ScopeSpec`, `ClaudeCodeAdapter`, `HscaffoldCommand`, `Diagnostic`, `Uninstall`, `HarnessConfig`, `ChangePreview`, `Doctor`, `Upgrade`, `CodexAdapter`, `UpgradeDiff`, `ScopeRoots`, `.uninstall`, `enum`, `AdapterDescription`, `.validate_scope`, `AiToolConfig`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `TerminalConsole` (e.g. with `DriftReportPrinter` and `DiagnosticPrinter`) actually correct?**
  _`TerminalConsole` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.06077694235588972 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `ExitCode`, `hscaffold_exceptions`, `SEInvalidManagedFileException`, `SEInvalidChangePreviewException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEInvalidFileSpecException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidOverrideReportException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._