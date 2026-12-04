# Graph Report - hscaffold

## Corpus Check
- 100 files · ~10,302 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 566 nodes · 767 edges · 78 communities (11 shown, 67 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 35 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RegistryEntry
- ExitCode
- HarnessConfig
- SEInvalidHarnessConfigException
- SecretMask
- AsyncRunnable
- HarnessSection
- RegistryContract
- HscaffoldCommand
- AiToolConfig
- GitConfig
- SEHarnessFileError
- SEInvalidRegistryEntryException
- runnable_factory.py
- SEInvalidGitConfigException
- ProjectManagementConfig
- SEInvalidProjectManagementConfigException

## God Nodes (most connected - your core abstractions)
1. `RegistryEntry` - 23 edges
2. `RegistryKind` - 20 edges
3. `Registry` - 18 edges
4. `HarnessConfig` - 15 edges
5. `SEInvalidHarnessConfigException` - 14 edges
6. `HarnessSection` - 14 edges
7. `RegistryContract` - 13 edges
8. `ExitCode` - 12 edges
9. `SecretMask` - 12 edges
10. `HscaffoldCommand` - 11 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `ErrorReport`  [INFERRED]
  commands/hscaffold_command.py → terminal/error_report.py
- `HscaffoldCommand` --uses--> `LogSetup`  [INFERRED]
  commands/hscaffold_command.py → terminal/log_setup.py
- `HscaffoldCommand` --uses--> `SecretMask`  [INFERRED]
  commands/hscaffold_command.py → terminal/secret_mask.py
- `HscaffoldCommand` --uses--> `VersionFlag`  [INFERRED]
  commands/hscaffold_command.py → terminal/version_flag.py
- `Registry` --uses--> `RegistryContract`  [INFERRED]
  registry/registry.py → models/registry/contracts/contract.py

## Import Cycles
- None detected.

## Communities (78 total, 67 thin omitted)

### Community 1 - "RegistryEntry"
Cohesion: 0.06
Nodes (4): RegistryEntry, RegistryKind, EntryPointScanner, Registry

### Community 2 - "ExitCode"
Cohesion: 0.06
Nodes (14): SEError, SEException, SEInvalidModelException, ExitCode, SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations (+6 more)

### Community 3 - "HarnessConfig"
Cohesion: 0.08
Nodes (3): HarnessConfigLoader, HarnessConfig, ModulesConfig

### Community 4 - "SEInvalidHarnessConfigException"
Cohesion: 0.08
Nodes (15): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey (+7 more)

### Community 6 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 7 - "HarnessSection"
Cohesion: 0.09
Nodes (3): HarnessConfigWriter, HarnessSection, ProjectConfig

### Community 10 - "AiToolConfig"
Cohesion: 0.11
Nodes (4): AiToolConfig, AiToolId, AiToolScope, ProjectManagementTool

### Community 12 - "SEHarnessFileError"
Cohesion: 0.12
Nodes (6): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable, VersionFlag

### Community 13 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 15 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 17 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

## Knowledge Gaps
- **67 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RegistryEntry` connect `RegistryEntry` to `typing`, `RegistryContract`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RegistryEntry` (e.g. with `RegistryKind` and `ContractVerifier`) actually correct?**
  _`RegistryEntry` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.058469945355191254 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `typing`, `HarnessSection`, `AiToolConfig`, `GitConfig`, `ProjectManagementConfig`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RegistryKind` (e.g. with `RegistryContract` and `RegistryEntry`) actually correct?**
  _`RegistryKind` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `RegistryEntry` be split into smaller, more focused modules?**
  _Cohesion score 0.06265664160401002 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidModelException` connect `ExitCode` to `SEInvalidHarnessConfigException`, `SEInvalidRegistryEntryException`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._