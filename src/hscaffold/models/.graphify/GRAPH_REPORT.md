# Graph Report - models

## Corpus Check
- 117 files · ~14,405 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 831 nodes · 1089 edges · 113 communities (26 shown, 87 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6695581c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- hscaffold_exceptions
- GitConfig
- AdapterDescription
- DriftFinding
- ManagedFile
- AgentRequest
- Manifest
- ScopeSpec
- SEInvalidManagedFileException
- RegistryEntry
- Override
- RegistryKind
- SEInvalidAgentRequestException
- adapter_errors.py
- SEInvalidHarnessConfigException
- SEInvalidManifestException
- OverrideReport
- SEInvalidRegistryEntryException
- FileSpec
- ToolAvailability
- SEInvalidFileSpecException
- HeadlessCommand
- RenderedFile
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidOverrideReportException
- Template
- AgentOutput
- SEInvalidGitConfigException
- HarnessConfig
- ProjectManagementConfig
- SEInvalidDriftFindingException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidRegistryContractException
- HarnessSection
- SEInvalidProjectManagementConfigException
- AiToolConfig
- ProjectConfig
- SEInvalidAiToolConfigException
- hscaffold_models_config_harness_config_exceptions
- ModulesConfig
- SEInvalidProjectConfigException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHarnessConfigException` - 14 edges
2. `HarnessConfig` - 12 edges
3. `Manifest` - 12 edges
4. `AgentRequest` - 11 edges
5. `HarnessSection` - 11 edges
6. `ManagedFile` - 11 edges
7. `RegistryEntry` - 10 edges
8. `SEInvalidAgentRequestException` - 9 edges
9. `SEAdapterError` - 9 edges
10. `GitConfig` - 9 edges

## Surprising Connections (you probably didn't know these)
- `HarnessConfig` --uses--> `AiToolConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/ai_tools/ai_tool_config.py
- `HarnessConfig` --uses--> `GitConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/git/git_config.py
- `HarnessConfig` --uses--> `ModulesConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/modules/modules_config.py
- `HarnessConfig` --uses--> `ProjectManagementConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/project_management/project_management_config.py
- `HarnessConfig` --uses--> `ProjectConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/project/project_config.py

## Import Cycles
- None detected.

## Communities (113 total, 87 thin omitted)

### Community 0 - "hscaffold_exceptions"
Cohesion: 0.07
Nodes (14): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException, SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement (+6 more)

### Community 1 - "GitConfig"
Cohesion: 0.07
Nodes (5): GitHost, GitConfig, ProjectManagementTool, DriftState, ManagedFileKind

### Community 2 - "AdapterDescription"
Cohesion: 0.09
Nodes (4): AdapterDescription, AdapterCapability, FileKind, Lack

### Community 5 - "AgentRequest"
Cohesion: 0.14
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 7 - "ScopeSpec"
Cohesion: 0.12
Nodes (3): ScopeSpec, AiToolId, AiToolScope

### Community 8 - "SEInvalidManagedFileException"
Cohesion: 0.13
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 10 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 12 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 13 - "adapter_errors.py"
Cohesion: 0.17
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 14 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 15 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 17 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 20 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 23 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 24 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 25 - "SEInvalidHeadlessCommandException"
Cohesion: 0.23
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 26 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 28 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 31 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 34 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 35 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 36 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 37 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 39 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 46 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 49 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **87 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AgentRequest` connect `AgentRequest` to `typing`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HarnessConfig` (e.g. with `AiToolConfig` and `GitConfig`) actually correct?**
  _`HarnessConfig` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold_exceptions` be split into smaller, more focused modules?**
  _Cohesion score 0.06906906906906907 - nodes in this community are weakly interconnected._
- **Why does `ManagedFile` connect `ManagedFile` to `managed_file.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `GitConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.06507936507936508 - nodes in this community are weakly interconnected._
- **Why does `Manifest` connect `Manifest` to `scope_spec.py`, `ManagedFile`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `AdapterDescription` be split into smaller, more focused modules?**
  _Cohesion score 0.09032258064516129 - nodes in this community are weakly interconnected._