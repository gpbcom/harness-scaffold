# Graph Report - core

## Corpus Check
- 79 files · ~19,024 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 735 nodes · 1079 edges · 68 communities (10 shown, 58 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 32 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TerminalConsole
- CredentialStore
- GitCommand
- HarnessConfigFile
- Theme
- Prompt
- AsyncRunnable
- ProgressTracker
- ProgressReportPrinter
- ModeProbe
- CreditLock
- IdAllocationLock
- ConfirmPrompt
- SEException
- LogSetup
- harness_file_errors.py
- ExitCode
- RunnableFactory
- LineWrapper
- SummaryTable
- ContentDigest
- RuleText
- TextFile
- AtomicWrite
- credential_errors.py
- SpecWriteTransaction
- terminal_errors.py
- hscaffold_core_exception
- VersionFlag
- atomic_write_errors.py
- PackageVersion

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 37 edges
2. `ExitCode` - 18 edges
3. `HarnessConfigFile` - 17 edges
4. `CredentialStore` - 17 edges
5. `Prompt` - 16 edges
6. `SecretMask` - 14 edges
7. `ModeProbe` - 14 edges
8. `Theme` - 14 edges
9. `ProgressReportPrinter` - 14 edges
10. `GitCommand` - 13 edges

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

## Communities (68 total, 58 thin omitted)

### Community 1 - "TerminalConsole"
Cohesion: 0.05
Nodes (4): TerminalConsole, TerminalView, ChoicePrompt, TextPrompt

### Community 3 - "GitCommand"
Cohesion: 0.07
Nodes (3): GitCommand, GitCommandFactory, GitProcess

### Community 5 - "Theme"
Cohesion: 0.07
Nodes (3): LineKind, ThemeRole, Theme

### Community 7 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 14 - "SEException"
Cohesion: 0.16
Nodes (3): SEError, SEException, SEInvalidModelException

### Community 16 - "harness_file_errors.py"
Cohesion: 0.22
Nodes (6): SEHarnessFileError, SEHarnessFileKeyInvalid, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 25 - "credential_errors.py"
Cohesion: 0.25
Nodes (5): SECredentialEmptyError, SECredentialError, SECredentialKeyringError, SECredentialMissingError, SECredentialUnusableError

### Community 28 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 29 - "hscaffold_core_exception"
Cohesion: 0.32
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 31 - "atomic_write_errors.py"
Cohesion: 0.38
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

## Knowledge Gaps
- **58 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `CredentialStore`, `Theme`, `Prompt`, `ProgressTracker`, `ProgressReportPrinter`, `ModeProbe`, `ConfirmPrompt`, `LineWrapper`, `SummaryTable`?**
  _High betweenness centrality (0.216) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `TerminalConsole` (e.g. with `CredentialStore` and `LineWrapper`) actually correct?**
  _`TerminalConsole` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.051189400782896716 - nodes in this community are weakly interconnected._
- **Why does `CredentialStore` connect `CredentialStore` to `typing`, `TerminalConsole`, `LogSetup`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `ExitCode` (e.g. with `SEHarnessFileKeyInvalid` and `SECredentialEmptyError`) actually correct?**
  _`ExitCode` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `TerminalConsole` be split into smaller, more focused modules?**
  _Cohesion score 0.0517120894479385 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfigFile` connect `HarnessConfigFile` to `file.py`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._