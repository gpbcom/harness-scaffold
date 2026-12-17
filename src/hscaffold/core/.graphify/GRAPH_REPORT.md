# Graph Report - core

## Corpus Check
- 74 files · ~18,473 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 710 nodes · 1060 edges · 66 communities (11 shown, 55 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 28 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CredentialStore
- TerminalConsole
- Prompt
- GitCommand
- HarnessConfigFile
- Theme
- TextFile
- AsyncRunnable
- ProgressTracker
- ProgressReportPrinter
- ModeProbe
- FileLock
- IdAllocationLock
- ConfirmPrompt
- harness_file_errors.py
- SEException
- SEError
- ExitCode
- RunnableFactory
- SummaryTable
- FileTree
- credential_errors.py
- PackageVersion
- SETextFileError
- terminal_errors.py

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 39 edges
2. `HarnessConfigFile` - 17 edges
3. `CredentialStore` - 17 edges
4. `TextFile` - 16 edges
5. `Prompt` - 16 edges
6. `ExitCode` - 15 edges
7. `SecretMask` - 14 edges
8. `ModeProbe` - 14 edges
9. `Theme` - 14 edges
10. `ProgressReportPrinter` - 14 edges

## Surprising Connections (you probably didn't know these)
- `SEHarnessFileKeyInvalid` --uses--> `ExitCode`  [INFERRED]
  config/exception/harness_file_errors.py → exception/enums.py
- `SECredentialEmptyError` --uses--> `ExitCode`  [INFERRED]
  credential/exception/credential_errors.py → exception/enums.py
- `SECredentialUnusableError` --uses--> `ExitCode`  [INFERRED]
  credential/exception/credential_errors.py → exception/enums.py
- `CredentialStore` --uses--> `TerminalConsole`  [INFERRED]
  credential/store.py → terminal/output/console/console.py
- `SETerminalNonInteractiveError` --uses--> `ExitCode`  [INFERRED]
  terminal/exception/terminal_errors.py → exception/enums.py

## Import Cycles
- None detected.

## Communities (66 total, 55 thin omitted)

### Community 0 - "CredentialStore"
Cohesion: 0.05
Nodes (3): CredentialStore, SecretMask, LogSetup

### Community 1 - "TerminalConsole"
Cohesion: 0.06
Nodes (3): TerminalConsole, TerminalView, TextPrompt

### Community 2 - "Prompt"
Cohesion: 0.06
Nodes (3): ChoicePrompt, MultipleChoicePrompt, Prompt

### Community 3 - "GitCommand"
Cohesion: 0.07
Nodes (3): GitCommand, GitCommandFactory, GitProcess

### Community 5 - "Theme"
Cohesion: 0.07
Nodes (3): LineKind, ThemeRole, Theme

### Community 7 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 17 - "harness_file_errors.py"
Cohesion: 0.22
Nodes (6): SEHarnessFileError, SEHarnessFileKeyInvalid, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 19 - "SEError"
Cohesion: 0.19
Nodes (5): SEError, SELockError, SELockTimeoutError, SELockUnavailableError, SEGitError

### Community 25 - "credential_errors.py"
Cohesion: 0.25
Nodes (5): SECredentialEmptyError, SECredentialError, SECredentialKeyringError, SECredentialMissingError, SECredentialUnusableError

### Community 29 - "SETextFileError"
Cohesion: 0.31
Nodes (4): SETextFileError, SETextFileLeftoverStuck, SETextFileUnreadable, SETextFileUnwritable

### Community 30 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **55 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `CredentialStore`, `Prompt`, `Theme`, `ProgressTracker`, `ProgressReportPrinter`, `ModeProbe`, `console.py`, `ConfirmPrompt`, `SummaryTable`?**
  _High betweenness centrality (0.231) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `TerminalConsole` (e.g. with `CredentialStore` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `CredentialStore` be split into smaller, more focused modules?**
  _Cohesion score 0.052600818234950324 - nodes in this community are weakly interconnected._
- **Why does `CredentialStore` connect `CredentialStore` to `TerminalConsole`, `store.py`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `CredentialStore` (e.g. with `SecretMask` and `LogSetup`) actually correct?**
  _`CredentialStore` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `TerminalConsole` be split into smaller, more focused modules?**
  _Cohesion score 0.0611764705882353 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfigFile` connect `HarnessConfigFile` to `file.py`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._