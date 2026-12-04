# Graph Report - terminal

## Corpus Check
- 30 files · ~8,002 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 313 nodes · 457 edges · 26 communities (2 shown, 24 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ThemeIcons
- SecretMask
- TerminalConsole
- ProgressTracker
- LineWrapper
- Prompt
- ModeProbe
- ConfirmPrompt
- SummaryTable
- MultipleChoicePrompt
- ErrorReport
- terminal_errors.py
- TextPrompt
- ChoicePrompt
- VersionFlag

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 32 edges
2. `Prompt` - 16 edges
3. `ProgressTracker` - 13 edges
4. `ModeProbe` - 12 edges
5. `ThemeIcons` - 12 edges
6. `SecretMask` - 11 edges
7. `LineKind` - 10 edges
8. `LineWrapper` - 8 edges
9. `LogSetup` - 8 edges
10. `MultipleChoicePrompt` - 8 edges

## Surprising Connections (you probably didn't know these)
- `TerminalConsole` --uses--> `LineWrapper`  [INFERRED]
  consoles/console.py → lines/line_wrapper.py
- `TerminalConsole` --uses--> `ModeProbe`  [INFERRED]
  consoles/console.py → modes/mode_probe.py
- `TerminalConsole` --uses--> `ThemeIcons`  [INFERRED]
  consoles/console.py → themes/theme_icons.py
- `TerminalConsole` --uses--> `ThemePalette`  [INFERRED]
  consoles/console.py → themes/theme_palette.py
- `ProgressTracker` --uses--> `TerminalConsole`  [INFERRED]
  progress/progress_tracker.py → consoles/console.py

## Import Cycles
- None detected.

## Communities (26 total, 24 thin omitted)

### Community 1 - "ThemeIcons"
Cohesion: 0.09
Nodes (3): LineKind, ThemeRole, ThemeIcons

### Community 12 - "terminal_errors.py"
Cohesion: 0.24
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `ThemeIcons`, `ProgressTracker`, `LineWrapper`, `Prompt`, `ModeProbe`, `ConfirmPrompt`, `SummaryTable`, `MultipleChoicePrompt`, `TextPrompt`, `ChoicePrompt`?**
  _High betweenness centrality (0.467) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.09487179487179487 - nodes in this community are weakly interconnected._
- **Why does `ProgressTracker` connect `ProgressTracker` to `typing`, `TerminalConsole`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ProgressTracker` (e.g. with `TerminalConsole` and `StepState`) actually correct?**
  _`ProgressTracker` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `ThemeIcons` be split into smaller, more focused modules?**
  _Cohesion score 0.09359605911330049 - nodes in this community are weakly interconnected._
- **Why does `ModeProbe` connect `ModeProbe` to `typing`, `TerminalConsole`, `LineWrapper`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._