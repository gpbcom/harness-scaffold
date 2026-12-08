# Graph Report - config

## Corpus Check
- 33 files · ~3,909 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 227 nodes · 292 edges · 28 communities (7 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- HarnessConfig
- AiToolConfig
- HarnessSection
- SEInvalidHarnessConfigException
- LanguageConfig
- GitConfig
- hscaffold_models_config_harness_config_exceptions
- SEInvalidGitConfigException
- ProjectManagementConfig
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
- SEInvalidProjectConfigException

## God Nodes (most connected - your core abstractions)
1. `HarnessConfig` - 17 edges
2. `SEInvalidHarnessConfigException` - 15 edges
3. `HarnessSection` - 12 edges
4. `GitConfig` - 9 edges
5. `LanguageConfig` - 9 edges
6. `AiToolConfig` - 8 edges
7. `SEInvalidGitConfigException` - 7 edges
8. `ProjectManagementConfig` - 7 edges
9. `SEInvalidLanguageConfigException` - 6 edges
10. `ModulesConfig` - 6 edges

## Surprising Connections (you probably didn't know these)
- `HarnessConfig` --uses--> `AiToolConfig`  [INFERRED]
  harness_config/harness_config.py → ai_tools/ai_tool_config.py
- `HarnessConfig` --uses--> `GitConfig`  [INFERRED]
  harness_config/harness_config.py → git/git_config.py
- `HarnessConfig` --uses--> `LanguageConfig`  [INFERRED]
  harness_config/harness_config.py → languages/language_config.py
- `HarnessConfig` --uses--> `ProjectManagementConfig`  [INFERRED]
  harness_config/harness_config.py → project_management/project_management_config.py
- `HarnessConfig` --uses--> `ProjectConfig`  [INFERRED]
  harness_config/harness_config.py → project/project_config.py

## Import Cycles
- None detected.

## Communities (28 total, 21 thin omitted)

### Community 2 - "AiToolConfig"
Cohesion: 0.09
Nodes (5): AiToolConfig, AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 4 - "SEInvalidHarnessConfigException"
Cohesion: 0.16
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 7 - "hscaffold_models_config_harness_config_exceptions"
Cohesion: 0.18
Nodes (5): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEInvalidModulesConfigException, SEModulesConfigInvalidFlag

### Community 8 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 10 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 11 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 12 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessConfig` connect `HarnessConfig` to `harness_config.py`, `AiToolConfig`, `HarnessSection`, `LanguageConfig`, `GitConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.339) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HarnessConfig` (e.g. with `AiToolConfig` and `GitConfig`) actually correct?**
  _`HarnessConfig` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `HarnessConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.0873015873015873 - nodes in this community are weakly interconnected._
- **Why does `HarnessSection` connect `HarnessSection` to `HarnessConfig`, `AiToolConfig`, `LanguageConfig`, `GitConfig`, `hscaffold_models_config_harness_config_exceptions`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.231) - this node is a cross-community bridge._
- **Should `harness_config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11384615384615385 - nodes in this community are weakly interconnected._
- **Why does `AiToolConfig` connect `AiToolConfig` to `HarnessConfig`, `harness_config.py`, `HarnessSection`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Should `AiToolConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.09230769230769231 - nodes in this community are weakly interconnected._