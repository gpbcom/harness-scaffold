# Graph Report - config

## Corpus Check
- 47 files · ~6,407 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 336 nodes · 448 edges · 40 communities (9 shown, 31 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiToolConfig
- SEInvalidHarnessConfigException
- HarnessSection
- GitConfig
- HarnessConfig
- hscaffold_model_core_config_harness_config_exception
- SEInvalidGitConfigException
- LanguageConfig
- RulesConfig
- SEInvalidRulesConfigException
- OrchestratorConfig
- SEInvalidOrchestratorConfigException
- ProjectManagementConfig
- RuleHooksConfig
- SEInvalidRuleHooksConfigException
- SEInvalidProjectConfigException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHarnessConfigException` - 18 edges
2. `HarnessSection` - 15 edges
3. `HarnessConfig` - 13 edges
4. `GitConfig` - 12 edges
5. `SEInvalidGitConfigException` - 10 edges
6. `RulesConfig` - 10 edges
7. `SEInvalidRulesConfigException` - 9 edges
8. `AiToolConfig` - 8 edges
9. `LanguageConfig` - 8 edges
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

## Communities (40 total, 31 thin omitted)

### Community 1 - "AiToolConfig"
Cohesion: 0.09
Nodes (5): AiToolConfig, AiToolId, AiToolScope, GitHost, ProjectManagementTool

### Community 2 - "SEInvalidHarnessConfigException"
Cohesion: 0.10
Nodes (11): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException, SEInvalidLanguageConfigException (+3 more)

### Community 3 - "HarnessSection"
Cohesion: 0.09
Nodes (3): HarnessSection, ModulesConfig, ProjectConfig

### Community 6 - "hscaffold_model_core_config_harness_config_exception"
Cohesion: 0.12
Nodes (9): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEInvalidModulesConfigException, SEModulesConfigInvalidFlag, SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite (+1 more)

### Community 7 - "SEInvalidGitConfigException"
Cohesion: 0.17
Nodes (8): SEGitConfigInvalidAutomergeLabel, SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigInvalidRepository, SEGitConfigInvalidSite, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 10 - "SEInvalidRulesConfigException"
Cohesion: 0.19
Nodes (7): SEInvalidRulesConfigException, SERulesConfigInvalidHooks, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

### Community 12 - "SEInvalidOrchestratorConfigException"
Cohesion: 0.25
Nodes (5): SEInvalidOrchestratorConfigException, SEOrchestratorConfigInvalidMaxAgents, SEOrchestratorConfigInvalidMaxCpuPercent, SEOrchestratorConfigInvalidMaxMemoryPercent, SEOrchestratorConfigInvalidReportInterval

### Community 15 - "SEInvalidRuleHooksConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidRuleHooksConfigException, SERuleHooksConfigInvalidCheck, SERuleHooksConfigInvalidFixRounds, SERuleHooksConfigInvalidFormat

### Community 16 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessSection` connect `HarnessSection` to `config/config.py`, `AiToolConfig`, `GitConfig`, `HarnessConfig`, `LanguageConfig`, `RulesConfig`, `OrchestratorConfig`, `ProjectManagementConfig`, `RuleHooksConfig`?**
  _High betweenness centrality (0.445) - this node is a cross-community bridge._
- **Should `config/config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0873015873015873 - nodes in this community are weakly interconnected._
- **Why does `GitConfig` connect `GitConfig` to `config/config.py`, `HarnessSection`?**
  _High betweenness centrality (0.136) - this node is a cross-community bridge._
- **Should `AiToolConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.09230769230769231 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `config/config.py`, `AiToolConfig`, `HarnessSection`?**
  _High betweenness centrality (0.133) - this node is a cross-community bridge._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.10461538461538461 - nodes in this community are weakly interconnected._
- **Should `HarnessSection` be split into smaller, more focused modules?**
  _Cohesion score 0.09420289855072464 - nodes in this community are weakly interconnected._