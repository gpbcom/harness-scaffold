# Graph Report - terminal

## Corpus Check
- 34 files · ~9,236 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 347 nodes · 528 edges · 30 communities (2 shown, 28 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 28 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- TerminalConsole
- LineKind
- ProgressTracker
- SecretMask
- ModeProbe
- ProgressReportPrinter
- Prompt
- ConfirmPrompt
- LogSetup
- SummaryTable
- TerminalView
- MultipleChoicePrompt
- PackageVersion
- SETerminalError
- ChoicePrompt

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 39 edges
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

## Communities (30 total, 28 thin omitted)

### Community 2 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 14 - "SETerminalError"
Cohesion: 0.22
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `LineKind`, `ProgressTracker`, `ModeProbe`, `ProgressReportPrinter`, `Prompt`, `ConfirmPrompt`, `SummaryTable`, `TerminalView`, `MultipleChoicePrompt`, `ChoicePrompt`?**
  _High betweenness centrality (0.397) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `TerminalConsole` (e.g. with `ModeProbe` and `LineKind`) actually correct?**
  _`TerminalConsole` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.07039187227866474 - nodes in this community are weakly interconnected._
- **Why does `ProgressTracker` connect `ProgressTracker` to `typing`, `TerminalConsole`, `LineKind`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LineKind` (e.g. with `TerminalConsole` and `Theme`) actually correct?**
  _`LineKind` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `TerminalConsole` be split into smaller, more focused modules?**
  _Cohesion score 0.11491935483870967 - nodes in this community are weakly interconnected._
- **Why does `ProgressReportPrinter` connect `ProgressReportPrinter` to `typing`, `TerminalConsole`, `LineKind`, `ModeProbe`?**
  _High betweenness centrality (0.129) - this node is a cross-community bridge._