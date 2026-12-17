# Graph Report - terminal

## Corpus Check
- 38 files · ~9,439 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 362 nodes · 538 edges · 32 communities (3 shown, 29 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 29 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- SecretMask
- TerminalConsole
- LineKind
- ProgressTracker
- Prompt
- ModeProbe
- ProgressReportPrinter
- ConfirmPrompt
- LineWrapper
- SummaryTable
- TerminalView
- MultipleChoicePrompt
- SETerminalError
- VersionFlag
- PackageVersion

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 37 edges
2. `LineKind` - 19 edges
3. `Prompt` - 17 edges
4. `Theme` - 16 edges
5. `ProgressReportPrinter` - 16 edges
6. `ModeProbe` - 14 edges
7. `ProgressTracker` - 14 edges
8. `ThemeRole` - 13 edges
9. `SecretMask` - 11 edges
10. `SummaryTable` - 9 edges

## Surprising Connections (you probably didn't know these)
- `ProgressTracker` --uses--> `TerminalConsole`  [INFERRED]
  progress/progress.py → output/console/console.py
- `ProgressReportPrinter` --uses--> `TerminalConsole`  [INFERRED]
  progress/report.py → output/console/console.py
- `ChoicePrompt` --uses--> `TerminalConsole`  [INFERRED]
  prompt/choice/choice.py → output/console/console.py
- `MultipleChoicePrompt` --uses--> `TerminalConsole`  [INFERRED]
  prompt/choice/multiple.py → output/console/console.py
- `ConfirmPrompt` --uses--> `TerminalConsole`  [INFERRED]
  prompt/confirm.py → output/console/console.py

## Import Cycles
- None detected.

## Communities (32 total, 29 thin omitted)

### Community 1 - "SecretMask"
Cohesion: 0.06
Nodes (3): ErrorReport, SecretMask, LogSetup

### Community 3 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 13 - "SETerminalError"
Cohesion: 0.22
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `LineKind`, `ProgressTracker`, `Prompt`, `ModeProbe`, `ProgressReportPrinter`, `ConfirmPrompt`, `LineWrapper`, `SummaryTable`, `TerminalView`, `MultipleChoicePrompt`?**
  _High betweenness centrality (0.379) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.06428571428571428 - nodes in this community are weakly interconnected._
- **Why does `ProgressTracker` connect `ProgressTracker` to `typing`, `TerminalConsole`, `LineKind`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LineKind` (e.g. with `TerminalConsole` and `Theme`) actually correct?**
  _`LineKind` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `SecretMask` be split into smaller, more focused modules?**
  _Cohesion score 0.06342780026990553 - nodes in this community are weakly interconnected._
- **Why does `ProgressReportPrinter` connect `ProgressReportPrinter` to `typing`, `TerminalConsole`, `LineKind`, `ModeProbe`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._