# Graph Report - hscaffold

## Corpus Check
- 123 files · ~17,139 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 805 nodes · 1147 edges · 116 communities (10 shown, 106 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 61 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2ab7c9c0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- SEInvalidHarnessConfigException
- TerminalConsole
- AsyncRunnable
- SecretMask
- enum
- RegistryKind
- LineKind
- HscaffoldCommand
- StepState
- ModeProbe
- Prompt
- RegistryEntry
- HarnessConfigFile
- RegistryContract
- SEException
- GitConfig
- HarnessConfig
- SEInvalidRegistryEntryException
- LineWrapper
- runnable_factory.py
- SummaryTable
- SEHarnessFileError
- registry_errors.py
- MultipleChoicePrompt
- EntryPointScanner
- ExitCode
- hscaffold_exceptions
- ProjectManagementConfig
- HarnessSection
- terminal_errors.py
- ChoicePrompt
- TextPrompt
- VersionFlag
- AiToolConfig
- ProjectConfig
- ConfirmPrompt

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 33 edges
2. `RegistryEntry` - 23 edges
3. `RegistryKind` - 20 edges
4. `Registry` - 18 edges
5. `LineKind` - 18 edges
6. `Prompt` - 17 edges
7. `Theme` - 16 edges
8. `HarnessConfig` - 15 edges
9. `ModeProbe` - 15 edges
10. `ProgressTracker` - 15 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `ErrorReport`  [INFERRED]
  commands/hscaffold_command.py → terminal/error_report.py
- `HscaffoldCommand` --uses--> `LogSetup`  [INFERRED]
  commands/hscaffold_command.py → terminal/log_setup.py
- `HscaffoldCommand` --uses--> `ModeProbe`  [INFERRED]
  commands/hscaffold_command.py → terminal/modes/mode_probe.py
- `HscaffoldCommand` --uses--> `SecretMask`  [INFERRED]
  commands/hscaffold_command.py → terminal/secret_mask.py
- `HscaffoldCommand` --uses--> `VersionFlag`  [INFERRED]
  commands/hscaffold_command.py → terminal/version_flag.py

## Import Cycles
- None detected.

## Communities (116 total, 106 thin omitted)

### Community 0 - "SEInvalidHarnessConfigException"
Cohesion: 0.05
Nodes (24): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException (+16 more)

### Community 2 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 4 - "enum"
Cohesion: 0.07
Nodes (5): AiToolId, AiToolScope, GitHost, ProjectManagementTool, ConfirmAnswer

### Community 7 - "LineKind"
Cohesion: 0.11
Nodes (3): LineKind, ThemeRole, Theme

### Community 16 - "SEException"
Cohesion: 0.16
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 19 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 24 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 26 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 31 - "hscaffold_exceptions"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 34 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **106 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `ChoicePrompt`, `TextPrompt`, `LineKind`, `ConfirmPrompt`, `ModeProbe`, `Prompt`, `LineWrapper`, `SummaryTable`, `console.py`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.05117845117845118 - nodes in this community are weakly interconnected._
- **Why does `ModeProbe` connect `ModeProbe` to `HscaffoldCommand`, `TerminalConsole`, `hscaffold_command.py`, `LineWrapper`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RegistryEntry` (e.g. with `RegistryKind` and `ContractVerifier`) actually correct?**
  _`RegistryEntry` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `TerminalConsole` be split into smaller, more focused modules?**
  _Cohesion score 0.1053763440860215 - nodes in this community are weakly interconnected._
- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `SecretMask`, `VersionFlag`, `ModeProbe`, `hscaffold_command.py`, `ExitCode`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._