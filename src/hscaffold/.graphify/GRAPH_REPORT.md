# Graph Report - hscaffold

## Corpus Check
- 85 files · ~6,952 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 426 nodes · 531 edges · 73 communities (8 shown, 65 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- HarnessConfig
- SecretMask
- HscaffoldCommand
- SEInvalidHarnessConfigException
- ExitCode
- AiToolConfig
- HarnessSection
- GitConfig
- AsyncRunnable
- runnable_factory.py
- SEHarnessFileError
- Runnable
- SEInvalidGitConfigException
- ProjectManagementConfig
- SEInvalidProjectManagementConfigException
- ProjectConfig
- VersionFlag
- SEInvalidProjectConfigException

## God Nodes (most connected - your core abstractions)
1. `HarnessConfig` - 15 edges
2. `SEInvalidHarnessConfigException` - 14 edges
3. `HarnessSection` - 14 edges
4. `SecretMask` - 12 edges
5. `HscaffoldCommand` - 11 edges
6. `ExitCode` - 11 edges
7. `SEException` - 10 edges
8. `GitConfig` - 10 edges
9. `LogSetup` - 9 edges
10. `HarnessConfigLoader` - 8 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `ErrorReport`  [INFERRED]
  commands/hscaffold_command.py → terminal/error_report.py
- `HscaffoldCommand` --uses--> `LogSetup`  [INFERRED]
  commands/hscaffold_command.py → terminal/log_setup.py
- `HscaffoldCommand` --uses--> `SecretMask`  [INFERRED]
  commands/hscaffold_command.py → terminal/secret_mask.py
- `HscaffoldCommand` --uses--> `VersionFlag`  [INFERRED]
  commands/hscaffold_command.py → terminal/version_flag.py
- `SEHarnessFileError` --inherits--> `SEError`  [EXTRACTED]
  config/exceptions/harness_file_errors.py → exceptions/base_exceptions.py

## Import Cycles
- None detected.

## Communities (73 total, 65 thin omitted)

### Community 1 - "HarnessConfig"
Cohesion: 0.08
Nodes (3): HarnessConfigLoader, HarnessConfig, ModulesConfig

### Community 4 - "SEInvalidHarnessConfigException"
Cohesion: 0.10
Nodes (12): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey (+4 more)

### Community 5 - "ExitCode"
Cohesion: 0.11
Nodes (5): SEError, SEException, SEInvalidModelException, ExitCode, ErrorReport

### Community 6 - "AiToolConfig"
Cohesion: 0.11
Nodes (4): AiToolConfig, AiToolId, AiToolScope, ProjectManagementTool

### Community 11 - "SEHarnessFileError"
Cohesion: 0.23
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 13 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 15 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 18 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **65 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessConfig` connect `HarnessConfig` to `typing`, `AiToolConfig`, `HarnessSection`, `GitConfig`, `ProjectManagementConfig`, `ProjectConfig`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HarnessConfig` (e.g. with `HarnessConfigLoader` and `AiToolConfig`) actually correct?**
  _`HarnessConfig` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.07777777777777778 - nodes in this community are weakly interconnected._
- **Why does `HarnessSection` connect `HarnessSection` to `typing`, `HarnessConfig`, `AiToolConfig`, `GitConfig`, `ProjectManagementConfig`, `ProjectConfig`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SecretMask` (e.g. with `HscaffoldCommand` and `ErrorReport`) actually correct?**
  _`SecretMask` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `HarnessConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.07899159663865546 - nodes in this community are weakly interconnected._
- **Why does `GitConfig` connect `GitConfig` to `typing`, `HarnessConfig`, `HarnessSection`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._