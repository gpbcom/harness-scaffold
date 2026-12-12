# Graph Report - config

## Corpus Check
- 37 files · ~4,752 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 263 nodes · 341 edges · 33 communities (8 shown, 25 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolConfig
- HarnessConfig
- SEInvalidHarnessConfigException
- HarnessSection
- LanguageConfig
- GitConfig
- RulesConfig
- hscaffold_models_config_harness_config_exceptions
- SEInvalidRulesConfigException
- SEInvalidGitConfigException
- ProjectManagementConfig
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
- ProjectConfig
- SEInvalidProjectConfigException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHarnessConfigException` - 16 edges
2. `HarnessConfig` - 13 edges
3. `HarnessSection` - 13 edges
4. `RulesConfig` - 9 edges
5. `AiToolConfig` - 8 edges
6. `GitConfig` - 8 edges
7. `LanguageConfig` - 8 edges
8. `SEInvalidRulesConfigException` - 8 edges
9. `SEInvalidGitConfigException` - 7 edges
10. `SEInvalidLanguageConfigException` - 6 edges

## Surprising Connections (you probably didn't know these)
- `HarnessConfig` --uses--> `AiToolConfig`  [INFERRED]
  harness_config/harness_config.py → ai_tools/config.py
- `AiToolConfig` --inherits--> `HarnessSection`  [EXTRACTED]
  ai_tools/config.py → harness_section.py
- `SEInvalidAiToolConfigException` --inherits--> `SEInvalidHarnessConfigException`  [EXTRACTED]
  ai_tools/exceptions/ai_tool_config_exceptions.py → harness_config/exceptions/harness_config_exceptions.py
- `GitConfig` --inherits--> `HarnessSection`  [EXTRACTED]
  git/config.py → harness_section.py
- `SEInvalidGitConfigException` --inherits--> `SEInvalidHarnessConfigException`  [EXTRACTED]
  git/exceptions/git_config_exceptions.py → harness_config/exceptions/harness_config_exceptions.py

## Import Cycles
- None detected.

## Communities (33 total, 25 thin omitted)

### Community 1 - "AiToolConfig"
Cohesion: 0.09
Nodes (5): AiToolConfig, AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 3 - "SEInvalidHarnessConfigException"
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

### Community 15 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessSection` connect `HarnessSection` to `harness_config.py`, `AiToolConfig`, `HarnessConfig`, `LanguageConfig`, `GitConfig`, `RulesConfig`, `ProjectManagementConfig`, `ProjectConfig`?**
  _High betweenness centrality (0.422) - this node is a cross-community bridge._
- **Should `harness_config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `harness_config.py`, `AiToolConfig`, `HarnessSection`?**
  _High betweenness centrality (0.169) - this node is a cross-community bridge._
- **Should `AiToolConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.09230769230769231 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidHarnessConfigException` connect `SEInvalidHarnessConfigException` to `hscaffold_models_config_harness_config_exceptions`, `SEInvalidRulesConfigException`, `SEInvalidGitConfigException`, `SEInvalidLanguageConfigException`, `SEInvalidProjectManagementConfigException`, `SEInvalidProjectConfigException`?**
  _High betweenness centrality (0.133) - this node is a cross-community bridge._
- **Should `HarnessConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.11462450592885376 - nodes in this community are weakly interconnected._
- **Should `HarnessSection` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._