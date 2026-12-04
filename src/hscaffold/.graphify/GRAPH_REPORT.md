# Graph Report - hscaffold

## Corpus Check
- 125 files · ~17,248 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 821 nodes · 1172 edges · 112 communities (17 shown, 95 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 63 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- HarnessConfig
- pydantic
- HscaffoldCommand
- enum
- AsyncRunnable
- HarnessSection
- SecretMask
- RegistryKind
- TerminalConsole
- LineKind
- StepState
- ModeProbe
- GitConfig
- RegistryEntry
- RegistryContract
- SEException
- SEInvalidHarnessConfigException
- SEInvalidRegistryEntryException
- Prompt
- runnable_factory.py
- ThemePalette
- SummaryTable
- SEHarnessFileError
- SEInvalidGitConfigException
- registry_errors.py
- LineWrapper
- MultipleChoicePrompt
- EntryPointScanner
- ExitCode
- hscaffold_exceptions
- SEInvalidProjectManagementConfigException
- terminal_errors.py
- ChoicePrompt
- TextPrompt
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidModulesConfigException

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 34 edges
2. `RegistryEntry` - 23 edges
3. `RegistryKind` - 20 edges
4. `Registry` - 18 edges
5. `LineKind` - 18 edges
6. `Prompt` - 17 edges
7. `HarnessConfig` - 15 edges
8. `ModeProbe` - 15 edges
9. `ProgressTracker` - 15 edges
10. `SEInvalidHarnessConfigException` - 14 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `ErrorReport`  [INFERRED]
  commands/hscaffold_command.py → terminal/error_report.py
- `HscaffoldCommand` --uses--> `LogSetup`  [INFERRED]
  commands/hscaffold_command.py → terminal/log_setup.py
- `HscaffoldCommand` --uses--> `ModeProbe`  [INFERRED]
  commands/hscaffold_command.py → terminal/modes/mode_probe.py
- `HscaffoldCommand` --uses--> `SecretMask`  [INFERRED]
  commands/hscaffold_command.py → terminal/secret_mask.py
- `SERegistryUnknownNameError` --uses--> `ExitCode`  [INFERRED]
  registry/exceptions/registry_errors.py → exceptions/enums.py

## Import Cycles
- None detected.

## Communities (112 total, 95 thin omitted)

### Community 1 - "HarnessConfig"
Cohesion: 0.08
Nodes (3): HarnessConfigLoader, HarnessConfig, ModulesConfig

### Community 3 - "HscaffoldCommand"
Cohesion: 0.07
Nodes (3): HscaffoldCommand, PackageVersion, VersionFlag

### Community 4 - "enum"
Cohesion: 0.07
Nodes (5): AiToolConfig, AiToolId, AiToolScope, ProjectManagementTool, ConfirmAnswer

### Community 5 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 6 - "HarnessSection"
Cohesion: 0.09
Nodes (3): HarnessConfigWriter, HarnessSection, ProjectConfig

### Community 10 - "LineKind"
Cohesion: 0.12
Nodes (4): ProgressTracker, LineKind, ThemeRole, ThemeIcons

### Community 16 - "SEException"
Cohesion: 0.16
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 17 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 18 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 24 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 25 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 26 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 31 - "hscaffold_exceptions"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 32 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 33 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 38 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 39 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **95 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `ChoicePrompt`, `TextPrompt`, `.__init__`, `LineKind`, `ModeProbe`, `Prompt`, `ThemePalette`, `SummaryTable`, `LineWrapper`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.061072261072261075 - nodes in this community are weakly interconnected._
- **Why does `ModeProbe` connect `ModeProbe` to `typing`, `TerminalConsole`, `HscaffoldCommand`, `ThemePalette`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RegistryEntry` (e.g. with `RegistryKind` and `ContractVerifier`) actually correct?**
  _`RegistryEntry` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `HarnessConfig` be split into smaller, more focused modules?**
  _Cohesion score 0.07899159663865546 - nodes in this community are weakly interconnected._
- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `typing`, `ModeProbe`, `ExitCode`, `SecretMask`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._