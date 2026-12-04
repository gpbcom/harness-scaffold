# Graph Report - models

## Corpus Check
- 40 files · ~4,639 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 264 nodes · 347 edges · 33 communities (7 shown, 26 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEInvalidHarnessConfigException
- AiToolConfig
- HarnessConfig
- RegistryEntry
- HarnessSection
- RegistryKind
- SEInvalidRegistryEntryException
- GitConfig
- SEInvalidGitConfigException
- SEInvalidRegistryContractException
- ProjectManagementConfig
- SEInvalidProjectManagementConfigException
- SEInvalidAiToolConfigException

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

## Communities (33 total, 26 thin omitted)

### Community 1 - "SEInvalidHarnessConfigException"
Cohesion: 0.10
Nodes (12): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException, SEInvalidModulesConfigException (+4 more)

### Community 2 - "AiToolConfig"
Cohesion: 0.09
Nodes (5): AiToolConfig, AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 7 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 9 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 10 - "SEInvalidRegistryContractException"
Cohesion: 0.24
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 12 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 13 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

## Knowledge Gaps
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidHarnessConfigException` connect `SEInvalidHarnessConfigException` to `SEInvalidGitConfigException`, `SEInvalidProjectManagementConfigException`, `SEInvalidAiToolConfigException`?**
  _High betweenness centrality (0.250) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HarnessConfig` (e.g. with `AiToolConfig` and `GitConfig`) actually correct?**
  _`HarnessConfig` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `harness_config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10114942528735632 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `harness_config.py`, `AiToolConfig`, `HarnessSection`, `GitConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.195) - this node is a cross-community bridge._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._
- **Why does `HarnessSection` connect `HarnessSection` to `harness_config.py`, `AiToolConfig`, `HarnessConfig`, `GitConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.162) - this node is a cross-community bridge._
- **Should `AiToolConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.08831908831908832 - nodes in this community are weakly interconnected._