# Graph Report - hscaffold

## Corpus Check
- 227 files · ~36,721 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1684 nodes · 2539 edges · 224 communities (35 shown, 189 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 129 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6695581c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- DriftFinding
- ClaudeCodeAdapter
- AiToolAdapter
- AsyncRunnable
- AgentRequest
- SecretMask
- LineKind
- RegistryKind
- ProgressTracker
- TerminalConsole
- SEInvalidRegistryEntryException
- Generation
- Manifest
- Prompt
- ManifestFile
- OverrideMerge
- ExitCode
- ManagedFile
- RegistryEntry
- HarnessConfigFile
- SEInvalidManagedFileException
- Lack
- HeadlessCommand
- RegistryContract
- OverrideReport
- ConfirmPrompt
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- AiToolScope
- GitConfig
- SEInvalidHarnessConfigException
- HarnessConfig
- SEInvalidManifestException
- Template
- TemplateRenderer
- ToolAvailability
- ModeProbe
- AgentOutput
- enum
- SEError
- RenderedFile
- runnable_factory.py
- SEOverrideInvalid
- AdapterDescription
- SEInvalidFileSpecException
- SummaryTable
- OverrideFolder
- TextFile
- SEHarnessFileError
- SEInvalidModelException
- SEManifestFileError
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
- SEInvalidRegistryContractException
- ChoicePrompt
- TextPrompt
- ProjectConfig
- VersionFlag
- HscaffoldCommand
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- OverrideFormat
- hscaffold_exceptions
- DriftReportPrinter
- SEGenerationError
- SEInvalidModulesConfigException
- ManagedFileKind

## God Nodes (most connected - your core abstractions)
1. `AiToolAdapter` - 37 edges
2. `TerminalConsole` - 35 edges
3. `ClaudeCodeAdapter` - 34 edges
4. `Manifest` - 24 edges
5. `SEInvalidModelException` - 23 edges
6. `HarnessConfig` - 23 edges
7. `RegistryEntry` - 23 edges
8. `OverrideMerge` - 22 edges
9. `RegistryKind` - 20 edges
10. `AiToolScope` - 19 edges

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

## Communities (224 total, 189 thin omitted)

### Community 0 - "DriftFinding"
Cohesion: 0.05
Nodes (5): ContentDigest, DriftCheck, DriftFinding, DriftState, DriftReport

### Community 1 - "ClaudeCodeAdapter"
Cohesion: 0.07
Nodes (3): ClaudeCodeAdapter, AdapterCapability, FileKind

### Community 4 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 5 - "AgentRequest"
Cohesion: 0.10
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 7 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 11 - "SEInvalidRegistryEntryException"
Cohesion: 0.10
Nodes (12): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion, SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind (+4 more)

### Community 21 - "ExitCode"
Cohesion: 0.14
Nodes (3): SEException, ExitCode, ErrorReport

### Community 26 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 33 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 34 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 36 - "AiToolScope"
Cohesion: 0.18
Nodes (3): AiToolConfig, AiToolId, AiToolScope

### Community 38 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 40 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 47 - "SEError"
Cohesion: 0.21
Nodes (5): SEError, SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 52 - "SEInvalidFileSpecException"
Cohesion: 0.22
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 57 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 58 - "SEInvalidModelException"
Cohesion: 0.24
Nodes (5): SEInvalidModelException, SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 59 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 60 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 61 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 62 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 63 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 64 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 66 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 73 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 74 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 75 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 77 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 78 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 79 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 80 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 81 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 92 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 93 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 94 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **189 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidRegistryEntryException`, `ExitCode`, `SEInvalidManagedFileException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEError`, `SEInvalidFileSpecException`, `SEInvalidAdapterDescriptionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidOverrideReportException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidRegistryContractException`, `hscaffold_exceptions`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `AiToolAdapter` (e.g. with `AgentTier` and `AgentOutput`) actually correct?**
  _`AiToolAdapter` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `DriftFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.050072568940493466 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `AiToolAdapter`, `FileSpec`, `AiToolScope`, `AgentRequest`, `HarnessConfig`, `Template`, `claude_code_adapter.py`, `AgentOutput`, `Lack`, `HeadlessCommand`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `TerminalConsole` (e.g. with `DriftReportPrinter` and `LineWrapper`) actually correct?**
  _`TerminalConsole` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `ClaudeCodeAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06620209059233449 - nodes in this community are weakly interconnected._
- **Why does `OverrideMerge` connect `OverrideMerge` to `.merge_override`, `Override`, `SEOverrideInvalid`, `.parse`, `OverrideFolder`, `pathlib`, `OverrideFormat`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._