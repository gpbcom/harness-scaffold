# Graph Report - models

## Corpus Check
- 49 files · ~5,409 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 319 nodes · 412 edges · 42 communities (9 shown, 33 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- hscaffold_models_config_harness_config_exceptions
- SEInvalidRenderedFileException
- HarnessConfig
- RegistryEntry
- RegistryKind
- HarnessSection
- SEInvalidHarnessConfigException
- SEInvalidRegistryEntryException
- AiToolConfig
- GitConfig
- Template
- SEInvalidGitConfigException
- RenderedFile
- RegistryContract
- ProjectManagementConfig
- SEInvalidRegistryContractException
- SEInvalidProjectManagementConfigException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHarnessConfigException` - 14 edges
2. `HarnessConfig` - 12 edges
3. `HarnessSection` - 11 edges
4. `RegistryEntry` - 10 edges
5. `GitConfig` - 9 edges
6. `SEInvalidRegistryEntryException` - 9 edges
7. `AiToolConfig` - 8 edges
8. `SEInvalidGitConfigException` - 7 edges
9. `ProjectManagementConfig` - 7 edges
10. `RegistryKind` - 7 edges

## Surprising Connections (you probably didn't know these)
- `HarnessConfig` --uses--> `AiToolConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/ai_tools/ai_tool_config.py
- `HarnessConfig` --uses--> `GitConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/git/git_config.py
- `HarnessConfig` --uses--> `ProjectManagementConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/project_management/project_management_config.py
- `HarnessConfig` --uses--> `ProjectConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/project/project_config.py
- `AiToolConfig` --uses--> `AiToolId`  [INFERRED]
  config/ai_tools/ai_tool_config.py → config/ai_tools/enums.py

## Import Cycles
- None detected.

## Communities (42 total, 33 thin omitted)

### Community 1 - "hscaffold_models_config_harness_config_exceptions"
Cohesion: 0.12
Nodes (8): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEInvalidModulesConfigException, SEModulesConfigInvalidFlag, SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 2 - "SEInvalidRenderedFileException"
Cohesion: 0.12
Nodes (8): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText, SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 5 - "RegistryKind"
Cohesion: 0.11
Nodes (3): GitHost, ProjectManagementTool, RegistryKind

### Community 7 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 8 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 9 - "AiToolConfig"
Cohesion: 0.18
Nodes (3): AiToolConfig, AiToolId, AiToolScope

### Community 12 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 16 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 17 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

## Knowledge Gaps
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidHarnessConfigException` connect `SEInvalidHarnessConfigException` to `hscaffold_models_config_harness_config_exceptions`, `SEInvalidGitConfigException`, `SEInvalidProjectManagementConfigException`?**
  _High betweenness centrality (0.283) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HarnessConfig` (e.g. with `AiToolConfig` and `GitConfig`) actually correct?**
  _`HarnessConfig` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.08712121212121213 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `pydantic`, `HarnessSection`, `AiToolConfig`, `GitConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.157) - this node is a cross-community bridge._
- **Should `hscaffold_models_config_harness_config_exceptions` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Why does `HarnessSection` connect `HarnessSection` to `hscaffold_models_config_harness_config_exceptions`, `HarnessConfig`, `AiToolConfig`, `GitConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Should `SEInvalidRenderedFileException` be split into smaller, more focused modules?**
  _Cohesion score 0.12380952380952381 - nodes in this community are weakly interconnected._