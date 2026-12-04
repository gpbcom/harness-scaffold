# Graph Report - models

## Corpus Check
- 87 files · ~10,306 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 603 nodes · 786 edges · 74 communities (18 shown, 56 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEInvalidHarnessConfigException
- HarnessConfig
- AgentRequest
- hscaffold_exceptions
- AiToolScope
- RegistryEntry
- AdapterCapability
- adapter_errors.py
- RegistryKind
- SEInvalidAgentRequestException
- SEInvalidRegistryEntryException
- FileSpec
- GitConfig
- ToolAvailability
- SEInvalidFileSpecException
- ScopeSpec
- AdapterDescription
- HeadlessCommand
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidScopeSpecException
- Template
- AgentOutput
- SEInvalidGitConfigException
- RenderedFile
- SEInvalidLackException
- ProjectManagementConfig
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidRegistryContractException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHarnessConfigException` - 14 edges
2. `HarnessConfig` - 12 edges
3. `AgentRequest` - 11 edges
4. `HarnessSection` - 11 edges
5. `RegistryEntry` - 10 edges
6. `SEInvalidAgentRequestException` - 9 edges
7. `SEAdapterError` - 9 edges
8. `GitConfig` - 9 edges
9. `SEInvalidRegistryEntryException` - 9 edges
10. `SEInvalidFileSpecException` - 8 edges

## Surprising Connections (you probably didn't know these)
- `HarnessConfig` --uses--> `GitConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/git/git_config.py
- `HarnessConfig` --uses--> `ProjectManagementConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/project_management/project_management_config.py
- `AgentRequest` --uses--> `AgentTier`  [INFERRED]
  agent_runs/requests/request.py → agent_runs/enums.py
- `AgentRequest` --uses--> `AgentTool`  [INFERRED]
  agent_runs/requests/request.py → agent_runs/enums.py
- `HarnessConfig` --uses--> `AiToolConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/ai_tools/ai_tool_config.py

## Import Cycles
- None detected.

## Communities (74 total, 56 thin omitted)

### Community 1 - "SEInvalidHarnessConfigException"
Cohesion: 0.06
Nodes (19): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey (+11 more)

### Community 2 - "HarnessConfig"
Cohesion: 0.06
Nodes (5): AiToolConfig, HarnessConfig, HarnessSection, ModulesConfig, ProjectConfig

### Community 3 - "AgentRequest"
Cohesion: 0.14
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 4 - "hscaffold_exceptions"
Cohesion: 0.11
Nodes (9): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException, SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder (+1 more)

### Community 5 - "AiToolScope"
Cohesion: 0.12
Nodes (4): AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 7 - "AdapterCapability"
Cohesion: 0.15
Nodes (3): AdapterCapability, FileKind, Lack

### Community 8 - "adapter_errors.py"
Cohesion: 0.15
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 10 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 11 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 15 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 19 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 20 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 21 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 24 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 26 - "SEInvalidLackException"
Cohesion: 0.27
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 28 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 29 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 30 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

## Knowledge Gaps
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AgentRequest` connect `AgentRequest` to `pydantic`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HarnessConfig` (e.g. with `AiToolConfig` and `GitConfig`) actually correct?**
  _`HarnessConfig` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.058069381598793365 - nodes in this community are weakly interconnected._
- **Why does `RegistryEntry` connect `RegistryEntry` to `pydantic`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.05990338164251208 - nodes in this community are weakly interconnected._
- **Why does `GitConfig` connect `GitConfig` to `pydantic`, `HarnessConfig`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Should `HarnessConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.05757575757575758 - nodes in this community are weakly interconnected._