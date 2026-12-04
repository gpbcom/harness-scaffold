# Graph Report - hscaffold

## Corpus Check
- 125 files · ~17,104 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 819 nodes · 1166 edges · 106 communities (14 shown, 92 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 62 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEInvalidHarnessConfigException
- HarnessConfig
- HscaffoldCommand
- AsyncRunnable
- HarnessSection
- SecretMask
- TerminalConsole
- RegistryKind
- enum
- LineKind
- StepState
- GitConfig
- ModeProbe
- RegistryEntry
- RegistryContract
- SEException
- AiToolConfig
- SEInvalidRegistryEntryException
- Prompt
- runnable_factory.py
- ThemePalette
- SummaryTable
- SEHarnessFileError
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- EntryPointScanner
- ExitCode
- hscaffold_exceptions
- terminal_errors.py
- ChoicePrompt
- TextPrompt

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 34 edges
2. `RegistryEntry` - 23 edges
3. `RegistryKind` - 20 edges
4. `Registry` - 18 edges
5. `LineKind` - 18 edges
6. `Prompt` - 17 edges
7. `HarnessConfig` - 15 edges
8. `ProgressTracker` - 15 edges
9. `SEInvalidHarnessConfigException` - 14 edges
10. `HarnessSection` - 14 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `ErrorReport`  [INFERRED]
  commands/hscaffold_command.py → terminal/error_report.py
- `HscaffoldCommand` --uses--> `LogSetup`  [INFERRED]
  commands/hscaffold_command.py → terminal/log_setup.py
- `HscaffoldCommand` --uses--> `SecretMask`  [INFERRED]
  commands/hscaffold_command.py → terminal/secret_mask.py
- `SERegistryUnknownNameError` --uses--> `ExitCode`  [INFERRED]
  registry/exceptions/registry_errors.py → exceptions/enums.py
- `SETerminalNonInteractiveError` --uses--> `ExitCode`  [INFERRED]
  terminal/exceptions/terminal_errors.py → exceptions/enums.py

## Import Cycles
- None detected.

## Communities (106 total, 92 thin omitted)

### Community 1 - "SEInvalidHarnessConfigException"
Cohesion: 0.05
Nodes (24): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException (+16 more)

### Community 2 - "HarnessConfig"
Cohesion: 0.08
Nodes (3): HarnessConfigLoader, HarnessConfig, ModulesConfig

### Community 3 - "HscaffoldCommand"
Cohesion: 0.07
Nodes (3): HscaffoldCommand, PackageVersion, VersionFlag

### Community 4 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 5 - "HarnessSection"
Cohesion: 0.09
Nodes (3): HarnessConfigWriter, HarnessSection, ProjectConfig

### Community 10 - "enum"
Cohesion: 0.09
Nodes (3): ProjectManagementTool, ProjectManagementConfig, ConfirmAnswer

### Community 11 - "LineKind"
Cohesion: 0.12
Nodes (4): ProgressTracker, LineKind, ThemeRole, ThemeIcons

### Community 17 - "SEException"
Cohesion: 0.16
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 18 - "AiToolConfig"
Cohesion: 0.18
Nodes (3): AiToolConfig, AiToolId, AiToolScope

### Community 19 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 25 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 26 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 31 - "hscaffold_exceptions"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 32 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **92 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `ChoicePrompt`, `TextPrompt`, `LineKind`, `ModeProbe`, `Prompt`, `ThemePalette`, `SummaryTable`, `LineWrapper`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.06060606060606061 - nodes in this community are weakly interconnected._
- **Why does `RegistryEntry` connect `RegistryEntry` to `typing`, `RegistryKind`, `EntryPointScanner`, `RegistryContract`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RegistryEntry` (e.g. with `RegistryKind` and `ContractVerifier`) actually correct?**
  _`RegistryEntry` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.05117845117845118 - nodes in this community are weakly interconnected._
- **Why does `ProgressTracker` connect `LineKind` to `typing`, `TerminalConsole`, `StepState`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._