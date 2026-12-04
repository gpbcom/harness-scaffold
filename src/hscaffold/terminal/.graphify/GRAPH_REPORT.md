# Graph Report - terminal

## Corpus Check
- 29 files · ~8,093 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 307 nodes · 448 edges · 25 communities (2 shown, 23 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 13 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- Theme
- TerminalConsole
- SecretMask
- ProgressTracker
- ModeProbe
- Prompt
- ConfirmPrompt
- LineWrapper
- error_report.py
- SummaryTable
- ErrorReport
- MultipleChoicePrompt
- ChoicePrompt
- VersionFlag

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 31 edges
2. `Prompt` - 16 edges
3. `Theme` - 14 edges
4. `ModeProbe` - 13 edges
5. `ProgressTracker` - 13 edges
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
- `TerminalConsole` --uses--> `Theme`  [INFERRED]
  consoles/console.py → themes/theme.py
- `ProgressTracker` --uses--> `TerminalConsole`  [INFERRED]
  progress/progress_tracker.py → consoles/console.py
- `ChoicePrompt` --uses--> `TerminalConsole`  [INFERRED]
  prompts/choices/prompt_choice.py → consoles/console.py

## Import Cycles
- None detected.

## Communities (25 total, 23 thin omitted)

### Community 1 - "Theme"
Cohesion: 0.08
Nodes (3): LineKind, ThemeRole, Theme

### Community 9 - "error_report.py"
Cohesion: 0.21
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `Theme`, `ProgressTracker`, `ModeProbe`, `Prompt`, `ConfirmPrompt`, `LineWrapper`, `SummaryTable`, `MultipleChoicePrompt`, `ChoicePrompt`?**
  _High betweenness centrality (0.464) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.08416389811738649 - nodes in this community are weakly interconnected._
- **Why does `ProgressTracker` connect `ProgressTracker` to `typing`, `TerminalConsole`?**
  _High betweenness centrality (0.149) - this node is a cross-community bridge._
- **Should `Theme` be split into smaller, more focused modules?**
  _Cohesion score 0.08143939393939394 - nodes in this community are weakly interconnected._
- **Why does `Theme` connect `Theme` to `LineWrapper`, `typing`, `TerminalConsole`?**
  _High betweenness centrality (0.141) - this node is a cross-community bridge._
- **Should `TerminalConsole` be split into smaller, more focused modules?**
  _Cohesion score 0.11330049261083744 - nodes in this community are weakly interconnected._