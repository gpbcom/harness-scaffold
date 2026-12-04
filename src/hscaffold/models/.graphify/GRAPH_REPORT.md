# Graph Report - models

## Corpus Check
- 30 files · ~3,183 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 189 nodes · 243 edges · 27 communities (6 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEInvalidHarnessConfigException
- HarnessConfig
- AiToolId
- GitConfig
- SEInvalidGitConfigException
- ProjectManagementConfig
- HarnessSection
- SEInvalidProjectManagementConfigException
- AiToolConfig
- ProjectConfig
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHarnessConfigException` - 14 edges
2. `HarnessConfig` - 12 edges
3. `HarnessSection` - 11 edges
4. `GitConfig` - 9 edges
5. `AiToolConfig` - 8 edges
6. `SEInvalidGitConfigException` - 7 edges
7. `ProjectManagementConfig` - 7 edges
8. `ModulesConfig` - 6 edges
9. `ProjectConfig` - 6 edges
10. `SEInvalidProjectManagementConfigException` - 6 edges

## Surprising Connections (you probably didn't know these)
- `AiToolConfig` --uses--> `AiToolId`  [INFERRED]
  config/ai_tools/ai_tool_config.py → config/ai_tools/enums.py
- `AiToolConfig` --uses--> `AiToolScope`  [INFERRED]
  config/ai_tools/ai_tool_config.py → config/ai_tools/enums.py
- `HarnessConfig` --uses--> `AiToolConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/ai_tools/ai_tool_config.py
- `HarnessConfig` --uses--> `GitConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/git/git_config.py
- `HarnessConfig` --uses--> `ProjectManagementConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/project_management/project_management_config.py

## Import Cycles
- None detected.

## Communities (27 total, 21 thin omitted)

### Community 1 - "SEInvalidHarnessConfigException"
Cohesion: 0.12
Nodes (9): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException, SEInvalidModulesConfigException (+1 more)

### Community 3 - "AiToolId"
Cohesion: 0.12
Nodes (4): AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 5 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 8 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 11 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 12 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessConfig` connect `HarnessConfig` to `harness_config.py`, `GitConfig`, `ProjectManagementConfig`, `HarnessSection`, `AiToolConfig`, `ProjectConfig`?**
  _High betweenness centrality (0.289) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HarnessConfig` (e.g. with `AiToolConfig` and `GitConfig`) actually correct?**
  _`HarnessConfig` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `harness_config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12 - nodes in this community are weakly interconnected._
- **Why does `HarnessSection` connect `HarnessSection` to `harness_config.py`, `HarnessConfig`, `GitConfig`, `ProjectManagementConfig`, `AiToolConfig`, `ProjectConfig`?**
  _High betweenness centrality (0.235) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `AiToolConfig` (e.g. with `AiToolId` and `AiToolScope`) actually correct?**
  _`AiToolConfig` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `AiToolConfig` connect `AiToolConfig` to `harness_config.py`, `HarnessConfig`, `AiToolId`, `HarnessSection`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._