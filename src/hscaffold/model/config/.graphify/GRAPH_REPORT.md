# Graph Report - config

## Corpus Check
- 43 files · ~5,829 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 307 nodes · 406 edges · 37 communities (9 shown, 28 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolConfig
- HarnessSection
- GitConfig
- HarnessConfig
- hscaffold_model_config_harness_config_exception
- SEInvalidGitConfigException
- SEInvalidHarnessConfigException
- LanguageConfig
- RulesConfig
- SEInvalidRulesConfigException
- OrchestratorConfig
- SEInvalidOrchestratorConfigException
- ProjectManagementConfig
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHarnessConfigException` - 17 edges
2. `HarnessSection` - 14 edges
3. `HarnessConfig` - 13 edges
4. `GitConfig` - 12 edges
5. `SEInvalidGitConfigException` - 10 edges
6. `RulesConfig` - 9 edges
7. `AiToolConfig` - 8 edges
8. `LanguageConfig` - 8 edges
9. `SEInvalidRulesConfigException` - 8 edges
10. `OrchestratorConfig` - 7 edges

## Surprising Connections (you probably didn't know these)
- `HarnessConfig` --uses--> `AiToolConfig`  [INFERRED]
  harness/config/config.py → ai/tool/config.py
- `AiToolConfig` --inherits--> `HarnessSection`  [EXTRACTED]
  ai/tool/config.py → harness_section.py
- `SEInvalidAiToolConfigException` --inherits--> `SEInvalidHarnessConfigException`  [EXTRACTED]
  ai/tool/exception/ai_tool_config_exceptions.py → harness/config/exception/harness_config_exceptions.py
- `GitConfig` --inherits--> `HarnessSection`  [EXTRACTED]
  git/config.py → harness_section.py
- `SEInvalidGitConfigException` --inherits--> `SEInvalidHarnessConfigException`  [EXTRACTED]
  git/exception/git_config_exceptions.py → harness/config/exception/harness_config_exceptions.py

## Import Cycles
- None detected.

## Communities (37 total, 28 thin omitted)

### Community 1 - "AiToolConfig"
Cohesion: 0.09
Nodes (5): AiToolConfig, AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 2 - "HarnessSection"
Cohesion: 0.09
Nodes (3): HarnessSection, ModulesConfig, ProjectConfig

### Community 5 - "hscaffold_model_config_harness_config_exception"
Cohesion: 0.13
Nodes (8): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEInvalidModulesConfigException, SEModulesConfigInvalidFlag, SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 6 - "SEInvalidGitConfigException"
Cohesion: 0.17
Nodes (8): SEGitConfigInvalidAutomergeLabel, SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigInvalidRepository, SEGitConfigInvalidSite, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 7 - "SEInvalidHarnessConfigException"
Cohesion: 0.16
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 10 - "SEInvalidRulesConfigException"
Cohesion: 0.22
Nodes (6): SEInvalidRulesConfigException, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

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
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessSection` connect `HarnessSection` to `config/config.py`, `AiToolConfig`, `GitConfig`, `HarnessConfig`, `LanguageConfig`, `RulesConfig`, `OrchestratorConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.441) - this node is a cross-community bridge._
- **Should `config/config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0946969696969697 - nodes in this community are weakly interconnected._
- **Why does `GitConfig` connect `GitConfig` to `config/config.py`, `HarnessSection`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Should `AiToolConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.09230769230769231 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `config/config.py`, `AiToolConfig`, `HarnessSection`?**
  _High betweenness centrality (0.145) - this node is a cross-community bridge._
- **Should `HarnessSection` be split into smaller, more focused modules?**
  _Cohesion score 0.09420289855072464 - nodes in this community are weakly interconnected._
- **Should `GitConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.1383399209486166 - nodes in this community are weakly interconnected._