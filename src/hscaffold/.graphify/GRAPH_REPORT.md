# Graph Report - hscaffold

## Corpus Check
- 199 files · ~29,604 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1426 nodes · 2094 edges · 194 communities (27 shown, 167 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 98 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEInvalidHarnessConfigException
- TemplateRenderer
- AgentRequest
- SecretMask
- LineKind
- RegistryKind
- ProgressTracker
- TerminalConsole
- Generation
- ManifestFile
- enum
- Manifest
- AiToolAdapter
- Prompt
- GitConfig
- ExitCode
- SEInvalidManagedFileException
- ManagedFile
- RegistryEntry
- HarnessConfigFile
- SEInvalidLackException
- RegistryContract
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- AiToolScope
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
- AsyncRunnable
- Runnable
- FileKind
- SEHarnessFileError
- SEManifestFileError
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- Lack
- SEInvalidScopeSpecException
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- PackageVersion
- EntryPointScanner
- ProjectManagementConfig
- SETemplateError
- SEInvalidAgentOutputException
- HarnessSection
- SEInvalidTemplateException
- SEInvalidRegistryContractException
- ChoicePrompt
- TextPrompt
- ProjectConfig
- VersionFlag
- HscaffoldCommand
- ContentDigest
- SETextFileError
- BaseRunnable
- ConfirmPrompt
- hscaffold_exceptions
- SEInvalidModelException

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 36 edges
2. `TerminalConsole` - 33 edges
3. `Manifest` - 24 edges
4. `RegistryEntry` - 23 edges
5. `HarnessConfig` - 21 edges
6. `RegistryKind` - 20 edges
7. `SEInvalidModelException` - 19 edges
8. `Registry` - 18 edges
9. `LineKind` - 18 edges
10. `Generation` - 17 edges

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

## Communities (194 total, 167 thin omitted)

### Community 0 - "SEInvalidHarnessConfigException"
Cohesion: 0.05
Nodes (24): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException (+16 more)

### Community 1 - "TemplateRenderer"
Cohesion: 0.05
Nodes (4): TemplateRenderer, TextFile, RenderedFile, Template

### Community 2 - "AgentRequest"
Cohesion: 0.07
Nodes (4): AgentTier, AgentTool, AgentRequest, HeadlessCommand

### Community 4 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 12 - "enum"
Cohesion: 0.09
Nodes (3): ProjectManagementTool, ManagedFileKind, ConfirmAnswer

### Community 20 - "ExitCode"
Cohesion: 0.14
Nodes (3): SEException, ExitCode, ErrorReport

### Community 21 - "SEInvalidManagedFileException"
Cohesion: 0.14
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 26 - "SEInvalidLackException"
Cohesion: 0.14
Nodes (8): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement, SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 29 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 30 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 32 - "AiToolScope"
Cohesion: 0.18
Nodes (3): AiToolConfig, AiToolId, AiToolScope

### Community 34 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 35 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 39 - "SEError"
Cohesion: 0.21
Nodes (5): SEError, SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 42 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 47 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 48 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 49 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 50 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 51 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 53 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 54 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 60 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 61 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 63 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 64 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 75 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

## Knowledge Gaps
- **167 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidHarnessConfigException`, `SEInvalidRegistryContractException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `SEError`, `SEInvalidFileSpecException`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidAgentOutputException`, `ExitCode`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidManagedFileException`, `SEInvalidLackException`, `SEInvalidAgentRequestException`, `SEInvalidTemplateException`?**
  _High betweenness centrality (0.088) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentOutput`) actually correct?**
  _`AiToolAdapter` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.05 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `AiToolScope`, `HarnessConfig`, `AgentRequest`, `ToolAvailability`, `AgentOutput`, `AdapterDescription`, `.check_available`, `FileKind`, `.__init__`, `.instruction_files`, `Lack`, `ai_tool_adapter.py`, `FileSpec`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `TemplateRenderer` be split into smaller, more focused modules?**
  _Cohesion score 0.05429864253393665 - nodes in this community are weakly interconnected._
- **Why does `TerminalConsole` connect `TerminalConsole` to `ChoicePrompt`, `TextPrompt`, `LineKind`, `ModeProbe`, `ProgressTracker`, `SummaryTable`, `ConfirmPrompt`, `Prompt`, `console.py`, `LineWrapper`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._