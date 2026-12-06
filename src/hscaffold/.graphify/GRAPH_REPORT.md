# Graph Report - hscaffold

## Corpus Check
- 212 files · ~33,038 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1557 nodes · 2309 edges · 206 communities (37 shown, 169 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 105 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TemplateRenderer
- OverrideMerge
- AgentRequest
- OverrideFolder
- LineKind
- AsyncRunnable
- SecretMask
- RegistryKind
- ProgressTracker
- TerminalConsole
- Generation
- Manifest
- AiToolAdapter
- Prompt
- ManifestFile
- GitConfig
- ExitCode
- ManagedFile
- RegistryEntry
- HarnessConfigFile
- SEInvalidManagedFileException
- RegistryContract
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
- AdapterDescription
- SEInvalidFileSpecException
- SummaryTable
- SEHarnessFileError
- SEInvalidModelException
- hscaffold_exceptions
- SEManifestFileError
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidGitConfigException
- SEInvalidOverrideReportException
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
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidRegistryContractException
- ChoicePrompt
- TextPrompt
- ProjectConfig
- VersionFlag
- HscaffoldCommand
- ContentDigest
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidModulesConfigException
- ManagedFileKind

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 36 edges
2. `TerminalConsole` - 33 edges
3. `Manifest` - 24 edges
4. `RegistryEntry` - 23 edges
5. `OverrideMerge` - 22 edges
6. `SEInvalidModelException` - 21 edges
7. `HarnessConfig` - 21 edges
8. `RegistryKind` - 20 edges
9. `Registry` - 18 edges
10. `LineKind` - 18 edges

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

## Communities (206 total, 169 thin omitted)

### Community 0 - "TemplateRenderer"
Cohesion: 0.05
Nodes (4): TemplateRenderer, TextFile, RenderedFile, Template

### Community 1 - "OverrideMerge"
Cohesion: 0.07
Nodes (4): OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 2 - "AgentRequest"
Cohesion: 0.07
Nodes (4): AgentTier, AgentTool, AgentRequest, HeadlessCommand

### Community 4 - "LineKind"
Cohesion: 0.09
Nodes (3): LineKind, ThemeRole, Theme

### Community 5 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 21 - "ExitCode"
Cohesion: 0.14
Nodes (3): SEException, ExitCode, ErrorReport

### Community 25 - "SEInvalidManagedFileException"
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

### Community 47 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 49 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 50 - "SEInvalidModelException"
Cohesion: 0.24
Nodes (5): SEInvalidModelException, SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 51 - "hscaffold_exceptions"
Cohesion: 0.22
Nodes (4): SEGenerationError, SEGenerationFileUnwritable, SEOverrideError, SEOverrideInvalid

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

### Community 59 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 65 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 66 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 67 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 69 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 70 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 71 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 72 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 83 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 84 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 85 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **169 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEInvalidOverrideException`, `SEInvalidOverrideReportException`, `SEInvalidRenderedFileException`, `SEInvalidRegistryContractException`, `SEInvalidRegistryEntryException`, `SEError`, `SEInvalidFileSpecException`, `SEInvalidToolAvailabilityException`, `ExitCode`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidManagedFileException`, `SEInvalidScopeSpecException`, `SEInvalidAgentRequestException`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentOutput`) actually correct?**
  _`AiToolAdapter` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `TemplateRenderer` be split into smaller, more focused modules?**
  _Cohesion score 0.0517120894479385 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `FileSpec`, `AgentRequest`, `AiToolScope`, `HarnessConfig`, `ToolAvailability`, `AgentOutput`, `ai_tool_adapter.py`, `.__init__`, `AdapterDescription`, `.check_available`, `Lack`, `.instruction_files`, `enum`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.06862745098039216 - nodes in this community are weakly interconnected._
- **Why does `TerminalConsole` connect `TerminalConsole` to `LineKind`, `ProgressTracker`, `ModeProbe`, `ChoicePrompt`, `TextPrompt`, `Prompt`, `console.py`, `SummaryTable`, `ConfirmPrompt`, `LineWrapper`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._