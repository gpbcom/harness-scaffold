# Graph Report - terminal

## Corpus Check
- 33 files · ~9,439 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 357 nodes · 525 edges · 29 communities (3 shown, 26 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SecretMask
- Theme
- TerminalConsole
- ProgressTracker
- ProgressReportPrinter
- ModeProbe
- Prompt
- ConfirmPrompt
- LineWrapper
- error_report.py
- SummaryTable
- MultipleChoicePrompt
- TerminalView
- ChoicePrompt
- TextPrompt
- VersionFlag
- PackageVersion

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 35 edges
2. `Prompt` - 16 edges
3. `ModeProbe` - 14 edges
4. `ProgressReportPrinter` - 14 edges
5. `Theme` - 14 edges
6. `ProgressTracker` - 13 edges
7. `SecretMask` - 11 edges
8. `LineKind` - 10 edges
9. `LineWrapper` - 8 edges
10. `LogSetup` - 8 edges

## Surprising Connections (you probably didn't know these)
- `TerminalConsole` --uses--> `LineWrapper`  [INFERRED]
  consoles/console.py → lines/line.py
- `TerminalConsole` --uses--> `ModeProbe`  [INFERRED]
  consoles/console.py → modes/mode.py
- `TerminalConsole` --uses--> `Theme`  [INFERRED]
  consoles/console.py → themes/theme.py
- `ProgressTracker` --uses--> `TerminalConsole`  [INFERRED]
  progress/progress.py → consoles/console.py
- `ProgressReportPrinter` --uses--> `TerminalConsole`  [INFERRED]
  progress/report.py → consoles/console.py

## Import Cycles
- None detected.

## Communities (29 total, 26 thin omitted)

### Community 1 - "SecretMask"
Cohesion: 0.07
Nodes (3): ErrorReport, LogSetup, SecretMask

### Community 2 - "Theme"
Cohesion: 0.09
Nodes (3): LineKind, ThemeRole, Theme

### Community 10 - "error_report.py"
Cohesion: 0.21
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `Theme`, `ProgressTracker`, `ProgressReportPrinter`, `ModeProbe`, `Prompt`, `ConfirmPrompt`, `LineWrapper`, `SummaryTable`, `MultipleChoicePrompt`, `TerminalView`, `ChoicePrompt`, `TextPrompt`?**
  _High betweenness centrality (0.471) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.09292929292929293 - nodes in this community are weakly interconnected._
- **Why does `ProgressTracker` connect `ProgressTracker` to `typing`, `TerminalConsole`?**
  _High betweenness centrality (0.130) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ModeProbe` (e.g. with `TerminalConsole` and `ProgressReportPrinter`) actually correct?**
  _`ModeProbe` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `SecretMask` be split into smaller, more focused modules?**
  _Cohesion score 0.06543385490753911 - nodes in this community are weakly interconnected._
- **Why does `Theme` connect `Theme` to `typing`, `LineWrapper`, `TerminalConsole`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._