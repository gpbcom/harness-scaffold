# Graph Report - terminal

## Corpus Check
- 32 files · ~8,443 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 328 nodes · 474 edges · 27 communities (2 shown, 25 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- TerminalConsole
- Theme
- SecretMask
- ProgressTracker
- ModeProbe
- Prompt
- ConfirmPrompt
- LineWrapper
- SummaryTable
- terminal_errors.py
- LogSetup
- TerminalView
- ChoicePrompt
- VersionFlag
- PackageVersion

## God Nodes (most connected - your core abstractions)
1. `TerminalConsole` - 33 edges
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
  consoles/console.py → lines/line.py
- `TerminalConsole` --uses--> `ModeProbe`  [INFERRED]
  consoles/console.py → modes/mode.py
- `TerminalConsole` --uses--> `Theme`  [INFERRED]
  consoles/console.py → themes/theme.py
- `ProgressTracker` --uses--> `TerminalConsole`  [INFERRED]
  progress/progress.py → consoles/console.py
- `ChoicePrompt` --uses--> `TerminalConsole`  [INFERRED]
  prompts/choices/prompt_choice.py → consoles/console.py

## Import Cycles
- None detected.

## Communities (27 total, 25 thin omitted)

### Community 2 - "Theme"
Cohesion: 0.09
Nodes (3): LineKind, ThemeRole, Theme

### Community 10 - "terminal_errors.py"
Cohesion: 0.24
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

## Knowledge Gaps
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalConsole` connect `TerminalConsole` to `typing`, `Theme`, `ProgressTracker`, `ModeProbe`, `Prompt`, `ConfirmPrompt`, `LineWrapper`, `SummaryTable`, `TerminalView`, `ChoicePrompt`?**
  _High betweenness centrality (0.458) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `TerminalConsole` (e.g. with `LineWrapper` and `ModeProbe`) actually correct?**
  _`TerminalConsole` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.06363636363636363 - nodes in this community are weakly interconnected._
- **Why does `ProgressTracker` connect `ProgressTracker` to `typing`, `TerminalConsole`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Should `TerminalConsole` be split into smaller, more focused modules?**
  _Cohesion score 0.09879032258064516 - nodes in this community are weakly interconnected._
- **Why does `Theme` connect `Theme` to `LineWrapper`, `TerminalConsole`, `typing`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._
- **Should `Theme` be split into smaller, more focused modules?**
  _Cohesion score 0.09359605911330049 - nodes in this community are weakly interconnected._