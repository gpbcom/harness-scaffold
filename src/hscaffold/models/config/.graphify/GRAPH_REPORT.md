# Graph Report - config

## Corpus Check
- 37 files · ~4,752 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 263 nodes · 347 edges · 32 communities (8 shown, 24 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- HarnessConfig
- AiToolConfig
- HarnessSection
- SEInvalidHarnessConfigException
- LanguageConfig
- GitConfig
- RulesConfig
- hscaffold_models_config_harness_config_exceptions
- SEInvalidRulesConfigException
- SEInvalidGitConfigException
- ProjectManagementConfig
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
- SEInvalidProjectConfigException

## God Nodes (most connected - your core abstractions)
1. `HarnessConfig` - 19 edges
2. `SEInvalidHarnessConfigException` - 16 edges
3. `HarnessSection` - 13 edges
4. `RulesConfig` - 10 edges
5. `GitConfig` - 9 edges
6. `LanguageConfig` - 9 edges
7. `AiToolConfig` - 8 edges
8. `SEInvalidRulesConfigException` - 8 edges
9. `SEInvalidGitConfigException` - 7 edges
10. `ProjectManagementConfig` - 7 edges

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

## Communities (32 total, 24 thin omitted)

### Community 2 - "AiToolConfig"
Cohesion: 0.09
Nodes (5): AiToolConfig, AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 4 - "SEInvalidHarnessConfigException"
Cohesion: 0.16
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 8 - "hscaffold_models_config_harness_config_exceptions"
Cohesion: 0.19
Nodes (5): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEInvalidModulesConfigException, SEModulesConfigInvalidFlag

### Community 9 - "SEInvalidRulesConfigException"
Cohesion: 0.22
Nodes (6): SEInvalidRulesConfigException, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

### Community 10 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 12 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 13 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 14 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessConfig` connect `HarnessConfig` to `harness_config.py`, `AiToolConfig`, `HarnessSection`, `LanguageConfig`, `GitConfig`, `RulesConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.338) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `HarnessConfig` (e.g. with `AiToolConfig` and `GitConfig`) actually correct?**
  _`HarnessConfig` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `harness_config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._
- **Why does `HarnessSection` connect `HarnessSection` to `harness_config.py`, `HarnessConfig`, `AiToolConfig`, `LanguageConfig`, `GitConfig`, `RulesConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.231) - this node is a cross-community bridge._
- **Should `HarnessConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.08505747126436781 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidHarnessConfigException` connect `SEInvalidHarnessConfigException` to `hscaffold_models_config_harness_config_exceptions`, `SEInvalidRulesConfigException`, `SEInvalidGitConfigException`, `SEInvalidLanguageConfigException`, `SEInvalidProjectManagementConfigException`, `SEInvalidProjectConfigException`?**
  _High betweenness centrality (0.133) - this node is a cross-community bridge._
- **Should `AiToolConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.09230769230769231 - nodes in this community are weakly interconnected._