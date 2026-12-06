# Graph Report - hscaffold

## Corpus Check
- 225 files · ~34,892 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1641 nodes · 2437 edges · 223 communities (38 shown, 185 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 116 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TemplateRenderer
- DriftFinding
- AgentRequest
- AsyncRunnable
- SecretMask
- LineKind
- RegistryKind
- ProgressTracker
- TerminalConsole
- Generation
- Manifest
- AiToolAdapter
- Prompt
- ManifestFile
- OverrideMerge
- GitConfig
- ExitCode
- ManagedFile
- RegistryEntry
- HarnessConfigFile
- SEInvalidManagedFileException
- RegistryContract
- OverrideReport
- ConfirmPrompt
- Lack
- enum
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- AiToolScope
- SEInvalidHarnessConfigException
- HarnessConfig
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- ToolAvailability
- ModeProbe
- AgentOutput
- SEError
- runnable_factory.py
- SEOverrideInvalid
- AdapterDescription
- SEInvalidFileSpecException
- SummaryTable
- OverrideFolder
- SEHarnessFileError
- SEManifestFileError
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidGitConfigException
- SEInvalidOverrideReportException
- Override
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- PackageVersion
- EntryPointScanner
- ProjectManagementConfig
- SETemplateError
- SEInvalidAgentOutputException
- SEInvalidLackException
- HarnessSection
- SEInvalidProjectManagementConfigException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidRegistryContractException
- ChoicePrompt
- TextPrompt
- ProjectConfig
- VersionFlag
- HscaffoldCommand
- SEInvalidModelException
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- OverrideFormat
- hscaffold_exceptions
- DriftReportPrinter
- SEInvalidModulesConfigException
- ManagedFileKind

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 36 edges
2. `TerminalConsole` - 35 edges
3. `Manifest` - 24 edges
4. `SEInvalidModelException` - 23 edges
5. `RegistryEntry` - 23 edges
6. `OverrideMerge` - 22 edges
7. `HarnessConfig` - 21 edges
8. `RegistryKind` - 20 edges
9. `LineKind` - 19 edges
10. `Registry` - 18 edges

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

## Communities (223 total, 185 thin omitted)

### Community 0 - "TemplateRenderer"
Cohesion: 0.05
Nodes (4): TemplateRenderer, TextFile, RenderedFile, Template

### Community 1 - "DriftFinding"
Cohesion: 0.05
Nodes (5): ContentDigest, DriftCheck, DriftFinding, DriftState, DriftReport

### Community 2 - "AgentRequest"
Cohesion: 0.07
Nodes (4): AgentTier, AgentTool, AgentRequest, HeadlessCommand

### Community 5 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 7 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 20 - "ExitCode"
Cohesion: 0.14
Nodes (3): SEException, ExitCode, ErrorReport

### Community 24 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 30 - "enum"
Cohesion: 0.15
Nodes (3): AdapterCapability, FileKind, ProjectManagementTool

### Community 31 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 32 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 34 - "AiToolScope"
Cohesion: 0.18
Nodes (3): AiToolConfig, AiToolId, AiToolScope

### Community 35 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 37 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 38 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 44 - "SEError"
Cohesion: 0.21
Nodes (5): SEError, SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 48 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 51 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 52 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 53 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 54 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 55 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 56 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 57 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 58 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 60 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 67 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 68 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 69 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 71 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 72 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 73 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 74 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 75 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 76 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 88 - "SEInvalidModelException"
Cohesion: 0.33
Nodes (3): SEInvalidModelException, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 89 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 90 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 91 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **185 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `ExitCode`, `SEInvalidManagedFileException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEError`, `SEInvalidFileSpecException`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidOverrideReportException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentOutput`) actually correct?**
  _`AiToolAdapter` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `TemplateRenderer` be split into smaller, more focused modules?**
  _Cohesion score 0.0517120894479385 - nodes in this community are weakly interconnected._
- **Why does `TerminalConsole` connect `TerminalConsole` to `DriftReportPrinter`, `LineKind`, `ModeProbe`, `ProgressTracker`, `.__init__`, `ChoicePrompt`, `TextPrompt`, `Prompt`, `SummaryTable`, `console.py`, `ConfirmPrompt`, `LineWrapper`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `TerminalConsole` (e.g. with `DriftReportPrinter` and `LineWrapper`) actually correct?**
  _`TerminalConsole` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `DriftFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.050072568940493466 - nodes in this community are weakly interconnected._
- **Why does `ModeProbe` connect `ModeProbe` to `TerminalConsole`, `.__init__`, `console.py`, `.is_plain`, `HscaffoldCommand`, `PackageVersion`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._