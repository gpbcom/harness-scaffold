# Graph Report - hscaffold

## Corpus Check
- 139 files · ~19,238 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 914 nodes · 1299 edges · 123 communities (12 shown, 111 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 65 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEInvalidHarnessConfigException
- TemplateRenderer
- SEInvalidModelException
- ModeProbe
- HscaffoldCommand
- AsyncRunnable
- SecretMask
- TerminalConsole
- enum
- RegistryKind
- ProgressTracker
- LineKind
- RegistryEntry
- HarnessConfigFile
- Prompt
- RegistryContract
- GitConfig
- HarnessConfig
- SEException
- runnable_factory.py
- SummaryTable
- SEHarnessFileError
- registry_errors.py
- MultipleChoicePrompt
- EntryPointScanner
- ExitCode
- ProjectManagementConfig
- SETemplateError
- HarnessSection
- terminal_errors.py
- ChoicePrompt
- TextPrompt
- hscaffold_exceptions
- AiToolConfig
- ProjectConfig
- ConfirmPrompt

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 33 edges
2. `RegistryEntry` - 23 edges
3. `RegistryKind` - 20 edges
4. `HarnessConfig` - 18 edges
5. `Registry` - 18 edges
6. `LineKind` - 18 edges
7. `Prompt` - 17 edges
8. `Theme` - 16 edges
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
- `HarnessConfigFile` --uses--> `HarnessConfig`  [INFERRED]
  config/harness_config_file.py → models/config/harness_config/harness_config.py

## Import Cycles
- None detected.

## Communities (123 total, 111 thin omitted)

### Community 0 - "SEInvalidHarnessConfigException"
Cohesion: 0.05
Nodes (24): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException, SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException (+16 more)

### Community 1 - "TemplateRenderer"
Cohesion: 0.05
Nodes (4): TemplateRenderer, TextFile, RenderedFile, Template

### Community 2 - "SEInvalidModelException"
Cohesion: 0.06
Nodes (20): SEInvalidModelException, SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText, SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath (+12 more)

### Community 4 - "HscaffoldCommand"
Cohesion: 0.07
Nodes (3): HscaffoldCommand, PackageVersion, VersionFlag

### Community 5 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 8 - "enum"
Cohesion: 0.07
Nodes (5): AiToolId, AiToolScope, GitHost, ProjectManagementTool, ConfirmAnswer

### Community 11 - "LineKind"
Cohesion: 0.11
Nodes (3): LineKind, ThemeRole, Theme

### Community 26 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 28 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 33 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 35 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 38 - "hscaffold_exceptions"
Cohesion: 0.32
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

## Knowledge Gaps
- **111 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `ModeProbe`, `ChoicePrompt`, `TextPrompt`, `ProgressTracker`, `LineKind`, `ConfirmPrompt`, `Prompt`, `SummaryTable`, `console.py`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidHarnessConfigException` be split into smaller, more focused modules?**
  _Cohesion score 0.05 - nodes in this community are weakly interconnected._
- **Why does `ModeProbe` connect `ModeProbe` to `hscaffold_command.py`, `HscaffoldCommand`, `TerminalConsole`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RegistryEntry` (e.g. with `RegistryKind` and `ContractVerifier`) actually correct?**
  _`RegistryEntry` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `TemplateRenderer` be split into smaller, more focused modules?**
  _Cohesion score 0.05429864253393665 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `HarnessConfig` to `ProjectManagementConfig`, `TemplateRenderer`, `HarnessSection`, `AiToolConfig`, `ProjectConfig`, `pydantic`, `HarnessConfigFile`, `GitConfig`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._