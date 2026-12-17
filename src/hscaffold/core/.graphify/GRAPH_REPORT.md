# Graph Report - core

## Corpus Check
- 72 files · ~18,166 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 694 nodes · 1038 edges · 66 communities (10 shown, 56 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 28 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TerminalConsole
- CredentialStore
- GitCommand
- HarnessConfigFile
- Theme
- TextFile
- AsyncRunnable
- Prompt
- ProgressTracker
- ProgressReportPrinter
- ModeProbe
- FileLock
- IdAllocationLock
- ConfirmPrompt
- SEError
- LogSetup
- harness_file_errors.py
- RunnableFactory
- SummaryTable
- credential_errors.py
- hscaffold_core_exception
- MultipleChoicePrompt
- ExitCode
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
- `CredentialStore` --uses--> `LogSetup`  [INFERRED]
  credential/store.py → terminal/log/setup.py
- `CredentialStore` --uses--> `TerminalConsole`  [INFERRED]
  credential/store.py → terminal/output/console/console.py

## Import Cycles
- None detected.

## Communities (66 total, 56 thin omitted)

### Community 0 - "TerminalConsole"
Cohesion: 0.06
Nodes (3): TerminalConsole, TerminalView, ChoicePrompt

### Community 2 - "GitCommand"
Cohesion: 0.07
Nodes (3): GitCommand, GitCommandFactory, GitProcess

### Community 4 - "Theme"
Cohesion: 0.08
Nodes (3): LineKind, ThemeRole, Theme

### Community 6 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 18 - "SEError"
Cohesion: 0.18
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 20 - "harness_file_errors.py"
Cohesion: 0.22
Nodes (6): SEHarnessFileError, SEHarnessFileKeyInvalid, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 23 - "credential_errors.py"
Cohesion: 0.23
Nodes (5): SECredentialEmptyError, SECredentialError, SECredentialKeyringError, SECredentialMissingError, SECredentialUnusableError

### Community 24 - "hscaffold_core_exception"
Cohesion: 0.22
Nodes (4): SELockError, SELockTimeoutError, SELockUnavailableError, SEGitError

### Community 29 - "SETextFileError"
Cohesion: 0.31
Nodes (4): SETextFileError, SETextFileLeftoverStuck, SETextFileUnreadable, SETextFileUnwritable

### Community 30 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `CredentialStore`, `Theme`, `Prompt`, `ProgressTracker`, `ProgressReportPrinter`, `ModeProbe`, `ConfirmPrompt`, `console.py`, `SummaryTable`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.238) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `TerminalConsole` (e.g. with `CredentialStore` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `TerminalConsole` be split into smaller, more focused modules?**
  _Cohesion score 0.0611764705882353 - nodes in this community are weakly interconnected._
- **Why does `CredentialStore` connect `CredentialStore` to `TerminalConsole`, `LogSetup`, `store.py`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `CredentialStore` (e.g. with `SecretMask` and `LogSetup`) actually correct?**
  _`CredentialStore` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `CredentialStore` be split into smaller, more focused modules?**
  _Cohesion score 0.06471631205673758 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfigFile` connect `HarnessConfigFile` to `file.py`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._