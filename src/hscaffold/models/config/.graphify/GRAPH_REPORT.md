# Graph Report - config

## Corpus Check
- 41 files · ~5,316 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 291 nodes · 381 edges · 35 communities (9 shown, 26 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolConfig
- HarnessSection
- HarnessConfig
- hscaffold_models_config_harness_config_exceptions
- SEInvalidHarnessConfigException
- LanguageConfig
- GitConfig
- RulesConfig
- SEInvalidRulesConfigException
- OrchestratorConfig
- SEInvalidGitConfigException
- SEInvalidOrchestratorConfigException
- ProjectManagementConfig
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHarnessConfigException` - 17 edges
2. `HarnessSection` - 14 edges
3. `HarnessConfig` - 13 edges
4. `RulesConfig` - 9 edges
5. `AiToolConfig` - 8 edges
6. `GitConfig` - 8 edges
7. `LanguageConfig` - 8 edges
8. `SEInvalidRulesConfigException` - 8 edges
9. `SEInvalidGitConfigException` - 7 edges
10. `OrchestratorConfig` - 7 edges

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

## Communities (35 total, 26 thin omitted)

### Community 1 - "AiToolConfig"
Cohesion: 0.09
Nodes (5): AiToolConfig, AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 2 - "HarnessSection"
Cohesion: 0.09
Nodes (3): HarnessSection, ModulesConfig, ProjectConfig

### Community 4 - "hscaffold_models_config_harness_config_exceptions"
Cohesion: 0.13
Nodes (8): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEInvalidModulesConfigException, SEModulesConfigInvalidFlag, SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 5 - "SEInvalidHarnessConfigException"
Cohesion: 0.16
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 9 - "SEInvalidRulesConfigException"
Cohesion: 0.22
Nodes (6): SEInvalidRulesConfigException, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

### Community 11 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 12 - "SEInvalidOrchestratorConfigException"
Cohesion: 0.25
Nodes (5): SEInvalidOrchestratorConfigException, SEOrchestratorConfigInvalidMaxAgents, SEOrchestratorConfigInvalidMaxCpuPercent, SEOrchestratorConfigInvalidMaxMemoryPercent, SEOrchestratorConfigInvalidReportInterval

### Community 14 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 15 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

## Knowledge Gaps
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessSection` connect `HarnessSection` to `harness_config.py`, `AiToolConfig`, `HarnessConfig`, `LanguageConfig`, `GitConfig`, `RulesConfig`, `OrchestratorConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.435) - this node is a cross-community bridge._
- **Should `harness_config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0928030303030303 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `harness_config.py`, `AiToolConfig`, `HarnessSection`?**
  _High betweenness centrality (0.153) - this node is a cross-community bridge._
- **Should `AiToolConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.09230769230769231 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidHarnessConfigException` connect `SEInvalidHarnessConfigException` to `hscaffold_models_config_harness_config_exceptions`, `SEInvalidRulesConfigException`, `SEInvalidGitConfigException`, `SEInvalidOrchestratorConfigException`, `SEInvalidLanguageConfigException`, `SEInvalidProjectManagementConfigException`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._
- **Should `HarnessSection` be split into smaller, more focused modules?**
  _Cohesion score 0.09420289855072464 - nodes in this community are weakly interconnected._
- **Should `HarnessConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.11462450592885376 - nodes in this community are weakly interconnected._