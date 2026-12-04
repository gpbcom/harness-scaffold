# Graph Report - hscaffold

## Corpus Check
- 178 files · ~25,538 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1244 nodes · 1797 edges · 175 communities (24 shown, 151 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 88 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEInvalidHarnessConfigException
- TemplateRenderer
- AsyncRunnable
- LineKind
- RegistryKind
- SecretMask
- ProgressTracker
- TerminalConsole
- enum
- AiToolAdapter
- Prompt
- FileSpec
- RegistryEntry
- HarnessConfigFile
- AgentRequest
- RegistryContract
- ToolAvailability
- AgentOutput
- SEInvalidAgentRequestException
- adapter_errors.py
- AiToolScope
- GitConfig
- HarnessConfig
- SEInvalidRegistryEntryException
- ModeProbe
- SEError
- ExitCode
- runnable_factory.py
- AdapterDescription
- SEInvalidFileSpecException
- HeadlessCommand
- SummaryTable
- ScopeSpec
- FileKind
- SEHarnessFileError
- SEInvalidModelException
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
- SEInvalidLackException
- HarnessSection
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidRegistryContractException
- terminal_errors.py
- ChoicePrompt
- TextPrompt
- hscaffold_exceptions
- ProjectConfig
- VersionFlag
- HscaffoldCommand
- AgentTier
- ConfirmPrompt

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 36 edges
2. `TerminalConsole` - 33 edges
3. `RegistryEntry` - 23 edges
4. `HarnessConfig` - 21 edges
5. `RegistryKind` - 20 edges
6. `Registry` - 18 edges
7. `LineKind` - 18 edges
8. `SEInvalidModelException` - 17 edges
9. `Prompt` - 17 edges
10. `Theme` - 16 edges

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

## Communities (175 total, 151 thin omitted)

### Community 0 - "SEInvalidHarnessConfigException"
Cohesion: 0.05
Nodes (24): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException (+16 more)

### Community 1 - "TemplateRenderer"
Cohesion: 0.05
Nodes (4): TemplateRenderer, TextFile, RenderedFile, Template

### Community 2 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 3 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 9 - "enum"
Cohesion: 0.09
Nodes (3): GitHost, ProjectManagementTool, ConfirmAnswer

### Community 23 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 24 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 25 - "AiToolScope"
Cohesion: 0.18
Nodes (3): AiToolConfig, AiToolId, AiToolScope

### Community 28 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 35 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 40 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 41 - "SEInvalidModelException"
Cohesion: 0.24
Nodes (5): SEInvalidModelException, SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 44 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 45 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 46 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 48 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 49 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 55 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 56 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 58 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 59 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 60 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 61 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 65 - "hscaffold_exceptions"
Cohesion: 0.32
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

## Knowledge Gaps
- **151 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `ExitCode`, `SEInvalidHarnessConfigException`, `SEInvalidFileSpecException`, `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidRegistryEntryException`, `SEInvalidScopeSpecException`, `SEInvalidAgentRequestException`, `SEInvalidLackException`, `SEInvalidRenderedFileException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`, `SEError`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentOutput`) actually correct?**
  _`AiToolAdapter` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.05 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `TemplateRenderer`, `ProjectConfig`, `pydantic`, `AiToolAdapter`, `FileSpec`, `HarnessConfigFile`, `ProjectManagementConfig`, `AiToolScope`, `GitConfig`, `HarnessSection`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `TemplateRenderer` be split into smaller, more focused modules?**
  _Cohesion score 0.05429864253393665 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `.headless_command`, `AdapterDescription`, `HeadlessCommand`, `ScopeSpec`, `FileKind`, `AgentTier`, `FileSpec`, `Lack`, `AgentRequest`, `ai_tool_adapter.py`, `ToolAvailability`, `AgentOutput`, `AiToolScope`, `HarnessConfig`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._