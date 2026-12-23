# 🎫 T0.09 plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T09-01](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)
- [📌 REQ-T09-02](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📌 REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📌 REQ-T09-04](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md)
- [📌 REQ-T09-05](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)
- [📌 REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)
- [📜 D32: A colourised terminal with icons](../../specs/06-decisions/product/d32-colourised-terminal-with-icons.md)
- [📜 D2: Python with rich and Typer](../../specs/06-decisions/vision/d2-python-with-rich-and-typer.md)
- [⚙️ T9 Terminal experience](../../specs/03-technical/t09-terminal-experience/README.md)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T0.09 builds the terminal kit of `src/hscaffold/terminal/` as entity sub-folders, because `terminal/` and `tests/terminal/` already hold 4 of their 5 Python files and no file is added to either directly. The sub-folders are: `exceptions/` (SETerminal* family; a non-interactive prompt exits with code 2), `modes/` (ModeProbe: TTY, NO_COLOR, TERM=dumb, CI, encoding, width), `themes/` (LineKind/ThemeRole enums, ThemePalette with the 16 base ANSI colours, ThemeIcons with the icons, words, markers and command icons of D32/REQ-T09-07), `lines/` (LineWrapper: no cut word, icons and wide characters take two columns), `consoles/` (TerminalConsole, the one writer every command uses: header, state lines, text, table that becomes `name: value` lines, read, encoding-safe write), `prompts/` (generic Prompt base, TextPrompt, ConfirmPrompt with the unattended outcome, and `choices/` for ChoicePrompt and MultipleChoicePrompt), `summaries/` (SummaryTable) and `progress/` (ProgressTracker: a rich bar in rich mode, one start line and one end line in plain mode).

Wave 1 holds eight test-writer tasks, one per behaviour. Their tests use only real streams (`io.StringIO` with `isatty` patched by monkeypatch), so no test helper is shared and the wave runs in parallel. The rich theme module comes first among the implementers and declares `rich` in `pyproject.toml`/`uv.lock`. The console comes after it, then prompts, summary and progress in parallel. A test-writer then generates and reviews the 42 snapshots (7 screens, rich and plain, 120/79/40 columns), and a doc-writer updates the terminal README, its graph and the prose of `src/hscaffold/README.md`. No command or `harness.yaml` key is added; the kit only takes `plain` and `non_interactive` flags so that later commands can wire `--plain` and `--non-interactive`.

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the criteria cite the technical requirements and decisions.
- Proposed items (roles, icons, markers, `--plain`, `--non-interactive`, `--yes`, CI variable, icons setting, exit code 130) are kept out of the criteria except the markers and the three degraded modes the roadmap names.
- Snapshots cover the kit's own screens (prompts, summary, progress, error lines), since F1 to F11 screens are built in later phases.
- The REQ-T09-01 measures (50 ms prompt, 10 redraws per second) are Proposed and left out.
- The rich library version is not stated in the specifications; the ticket picks none.
- No screen is touched: the ticket builds a command line kit and no front end.
- The `check_ticket.py` and `ticket_refs.py sync` were not run by this agent; PROGRESS.md has no specs block yet and tests-evidences holds a .gitkeep.
- Plain mode, with no colour, ASCII markers and no redrawn bar, is one mode, triggered by any of: stdout not a TTY, NO_COLOR non-empty, TERM=dumb, an output encoding that is not UTF-8, the `plain` flag, or non-interactive mode. This reads REQ-T09-03's statement and REQ-T09-07 criterion 6 together. Under NO_COLOR, "keeps its layout" means the same lines as the rich screen, without colour.
- Non-interactive mode is triggered by stdin not being a TTY, CI set to a non-empty value (Proposed in REQ-T09-02, kept as the option that never hangs a job), or the `non_interactive` flag of ModeProbe. No `--plain` or `--non-interactive` option is added to `hscaffold` yet, because no command prompts before P2. The commands that need them pass the flags to ModeProbe.
- A confirmation with nobody to answer returns ConfirmAnswer.UNATTENDED (REQ-T09-02 criterion 6). Every other prompt raises SETerminalNonInteractiveError, whose exit code is 2. `--yes`, Ctrl+C with exit code 130, and the personal `icons` setting are left out, as TICKET.md says.
- The theme and the icons are ClassVar constants of ThemePalette and ThemeIcons in `src/hscaffold/terminal/themes/`, not a YAML catalogue: the engine has no catalogue loader yet, and REQ-T09-07 wants them held only in the kit.
- The roles of the line kinds that REQ-T09-07 does not name are: waiting and skipped muted, refused warning, next step information.
- The ticket and board state icons of REQ-T09-07 criterion 5 are left to the F5 and F6 phases that print tickets and cards. This ticket ships the nine line kinds and the command icons.
- Width: ModeProbe.width() is None when stdout is not a TTY, when the width is unknown, or when it is below 40. The kit then adds no wrapping, and the rule is 80 long (REQ-T09-05 criterion 4, Proposed). Otherwise the width is read at each draw.
- Tables: a rich table in rich mode at 80 columns or more. Otherwise, and always in plain mode, one `name: value` line per row, so that a script reads one event per line (REQ-T09-03 criterion 7).
- When the input stream has no file descriptor (a scripted terminal such as io.StringIO), the console echoes the answer and a line break itself, as a terminal would, so that the snapshots stay readable and within the width.
- A text stream with no encoding (io.StringIO) counts as UTF-8. Characters the output encoding cannot hold are replaced by `?`.
- Snapshots: 7 screens of the kit (state lines with a header, text, choice, multiple-choice and confirm prompts, summary, progress) x rich and plain x 120, 79 and 40 columns = 42 files. ESC and CR are written escaped, so that git line-ending conversion cannot change them. The files are regenerated only with `HSCAFFOLD_UPDATE_SNAPSHOTS=1`.
- The rich progress bar redraws only on `begin_step` and `advance`, at most 10 times a second by an injectable clock, with no refresh thread. This keeps the snapshots deterministic and honours REQ-T09-01's Proposed redraw cap.
- `rich` is declared in `pyproject.toml` as a direct dependency with no version bound (TICKET.md picks no version). It is already installed through typer.
- Acceptance criterion 9 (the theme and the icons only in `src/hscaffold/terminal/`) is enforced by `tests/terminal/themes/test_theme_ownership.py`, not by a new rule of `tests/conventions`. A new rule would need a row in AGENT.md's table, which no task of this ticket owns.
- The multiple-choice prompt of REQ-T09-01 criterion 4 is built, since TICKET.md delivers the prompts as REQ-T09-01 states. It goes in the sub-folder `prompts/choices/` with the choice prompt, because `prompts/` would otherwise go past five Python files.
- `src/hscaffold/` is a container folder (no project marker), so K18 updates its README prose only, and integration redraws its graph (TKT-29).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K12](#k12) | 3 of 3 |
| 3 | [K11](#k11) | 1 of 1 |
| 4 | [K13](#k13) | 1 of 1 |
| 5 | [K14](#k14), [K15](#k15), [K16](#k16) | 3 of 3 |
| 6 | [K17](#k17) | 1 of 1 |
| 7 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: terminal error family and mode detection (ModeProbe) | 🧪 test-writer | none | [K09](#k09), [K10](#k10) |
| 1 | [K02](#k02) Tests: theme palette, icon set, their enums and the theme-ownership scan | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests: line wrapping for narrow terminals (LineWrapper) | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests: TerminalConsole, rich and plain writing, encodings and piped commands | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests: prompts with a default, a help line, choices, confirmation and non-interactive mode | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests: the summary shown before anything is written (SummaryTable) | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests: progress of long steps, rich bar and plain start and end lines (ProgressTracker) | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests: snapshot of each kit screen in rich and plain mode at 120, 79 and 40 columns | 🧪 test-writer | none | [K17](#k17) |
| 2 | [K09](#k09) Implement the terminal error family (SETerminal* exceptions) | 🐍 implementer | [K01](#k01) | [K11](#k11), [K14](#k14), [K16](#k16) |
| 2 | [K10](#k10) Implement mode detection: rich, plain, non-interactive and width (ModeProbe) | 🐍 implementer | [K01](#k01) | [K13](#k13) |
| 2 | [K12](#k12) Implement line wrapping for narrow terminals (LineWrapper) | 🐍 implementer | [K03](#k03) | [K13](#k13) |
| 3 | [K11](#k11) Implement the colour theme and the icon set, and declare rich | 🐍 implementer | [K02](#k02), [K09](#k09) | [K13](#k13) |
| 4 | [K13](#k13) Implement TerminalConsole, the one writer of the kit | 🐍 implementer | [K04](#k04), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K15](#k15), [K16](#k16) |
| 5 | [K14](#k14) Implement the prompts: text, confirm, choice, multiple choice and non-interactive mode | 🐍 implementer | [K05](#k05), [K09](#k09), [K13](#k13) | [K17](#k17), [K18](#k18) |
| 5 | [K15](#k15) Implement the summary shown before anything is written (SummaryTable) | 🐍 implementer | [K06](#k06), [K13](#k13) | [K17](#k17), [K18](#k18) |
| 5 | [K16](#k16) Implement the progress of long steps (ProgressTracker) | 🐍 implementer | [K07](#k07), [K09](#k09), [K13](#k13) | [K17](#k17), [K18](#k18) |
| 6 | [K17](#k17) Generate and review the 42 screen snapshots, rich and plain | 🐍 implementer | [K08](#k08), [K14](#k14), [K15](#k15), [K16](#k16) | [K18](#k18) |
| 7 | [K18](#k18) Update the terminal README, its graph and the package README | 📝 doc-writer | [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: terminal error family and mode detection (ModeProbe)"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: theme palette, icon set, their enums and the theme-ownership scan"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: line wrapping for narrow terminals (LineWrapper)"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: TerminalConsole, rich and plain writing, encodings and piped commands"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: prompts with a default, a help line, choices, confirmation and non-interactive mode"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the summary shown before anything is written (SummaryTable)"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: progress of long steps, rich bar and plain start and end lines (ProgressTracker)"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: snapshot of each kit screen in rich and plain mode at 120, 79 and 40 columns"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Implement the terminal error family (SETerminal* exceptions)"]:::implementer
    K10["K10 · 🐍 implementer<br/>Implement mode detection: rich, plain, non-interactive and width (ModeProbe)"]:::implementer
    K12["K12 · 🐍 implementer<br/>Implement line wrapping for narrow terminals (LineWrapper)"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Implement the colour theme and the icon set, and declare rich"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Implement TerminalConsole, the one writer of the kit"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Implement the prompts: text, confirm, choice, multiple choice and non-interactive mode"]:::implementer
    K15["K15 · 🐍 implementer<br/>Implement the summary shown before anything is written (SummaryTable)"]:::implementer
    K16["K16 · 🐍 implementer<br/>Implement the progress of long steps (ProgressTracker)"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Generate and review the 42 screen snapshots, rich and plain"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>Update the terminal README, its graph and the package README"]:::doc_writer
  end
  K01 --> K09
  K01 --> K10
  K03 --> K12
  K02 --> K11
  K09 --> K11
  K04 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K05 --> K14
  K09 --> K14
  K13 --> K14
  K06 --> K15
  K13 --> K15
  K07 --> K16
  K09 --> K16
  K13 --> K16
  K08 --> K17
  K14 --> K17
  K15 --> K17
  K16 --> K17
  K14 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: terminal error family and mode detection (ModeProbe)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/terminal/exceptions/test_terminal_errors.py`
- `tests/terminal/modes/test_mode_probe.py`

**Done when:** `uv run ruff check tests/terminal/exceptions tests/terminal/modes` and `uv run ruff format --check` on both files pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/exceptions tests/terminal/modes -n 2` fails only with ModuleNotFoundError for hscaffold.terminal.exceptions / hscaffold.terminal.modes.

**Brief:**

Write the tests, before the code, for the terminal kit's error family and for `ModeProbe`, the detection of rich, plain and non-interactive mode and of the width.

Specifications: REQ-T09-02 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 1, 2, 3, 10.

Files:
- `tests/terminal/exceptions/test_terminal_errors.py`, class `TestTerminalErrors`: each of the four exceptions subclasses `SETerminalError`, which subclasses `hscaffold.exceptions.SEError`. `SETerminalNonInteractiveError("cause.", "action.").exit_code == ExitCode.USAGE` (2). The other three keep `ExitCode.FAILURE`. `cause` and `action` are kept, and all four are importable from `hscaffold.terminal.exceptions`, whose `__all__` is sorted.
- `tests/terminal/modes/test_mode_probe.py`, class `TestModeProbe`. Always pass `environment` explicitly as a dict, so that the runner's `CI` or `NO_COLOR` never leaks in. Build a terminal stream as `stream = io.StringIO()` then `monkeypatch.setattr(stream, "isatty", lambda: True)`, and a non-UTF-8 one as `io.TextIOWrapper(io.BytesIO(), encoding="cp1252")` (or `"ascii"`), with `isatty` patched the same way where a terminal is needed. Cover:
  - rich mode: stdin and stdout terminals, UTF-8, `TERM=xterm-256color`, so `is_plain()` is False and `is_interactive()` is True;
  - `is_plain()` is True for each trigger: stdout not a terminal, `NO_COLOR="1"`, `TERM="dumb"` (and `" DUMB "`), `plain=True`, `non_interactive=True`, `CI="true"`, stdin not a terminal, and encodings cp1252 and ascii;
  - `NO_COLOR=""` and `CI=""` (empty) change nothing;
  - `is_interactive()` is False with `non_interactive=True`, with `CI` non-empty, with stdin not a terminal, and with a closed stdin;
  - `encoding()` gives `"utf-8"` for `io.StringIO` (no encoding) and for a `utf-8`/`UTF8` wrapper, and `"cp1252"` for cp1252;
  - `width()` is None when stdout is not a terminal (even with `COLUMNS="120"`), gives `COLUMNS` (120, 79, 40) on a terminal stream, is None for `COLUMNS="39"` and for `COLUMNS="abc"` on a StringIO terminal (fileno fails), and is read again at each call (change the dict between two calls: resize);
  - with stdout/stdin left None, `out_stream()` is `sys.stdout` at call time (use capsys: `out_stream() is sys.stdout`);
  - on Linux and macOS only (`pytest.mark.skipif(sys.platform == "win32", ...)`): a real pseudo-terminal from `pty.openpty()`, opened as text streams for stdin and stdout, makes `is_interactive()` True and `is_plain()` False with a clean environment `{"TERM": "xterm"}`. Close the descriptors.

Rules: AGENT.md, Tests: no `__init__.py`, one `Test<Subject>` class per file, sentence names, `pytest.mark.parametrize` for the cases of one behaviour, no `unittest.mock`, the specific exception in `pytest.raises`. The imports of `hscaffold.terminal.exceptions` and `hscaffold.terminal.modes.mode_probe` fail until K09 and K10 write them: that collection error is the one expected (TKT-4). Every other check must pass, and `tests/conventions` must stay green on your files.

Interface (the tests and the code meet on it): Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).
File `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):
- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).
- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).
- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.
- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.
All are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.

Module `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):
- `NO_COLOR_VARIABLE: ClassVar[str] = "NO_COLOR"`, `TERM_VARIABLE: ClassVar[str] = "TERM"`, `DUMB_TERM: ClassVar[str] = "dumb"`, `CI_VARIABLE: ClassVar[str] = "CI"`, `COLUMNS_VARIABLE: ClassVar[str] = "COLUMNS"`, `WIDTH_MIN: ClassVar[int] = 40`
- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.
- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.
- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.
- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`"utf-8"`, `"cp1252"`, `"ascii"`), and `"utf-8"` when the stream has none (`io.StringIO`) or the name is unknown.
- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.
- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `"dumb"`, or when `encoding() != "utf-8"`. Else False.
- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.

### <a id="k02"></a>K02: Tests: theme palette, icon set, their enums and the theme-ownership scan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/terminal/themes/test_theme_palette.py`
- `tests/terminal/themes/test_theme_icons.py`
- `tests/terminal/themes/test_enums.py`
- `tests/terminal/themes/test_theme_ownership.py`

**Done when:** `uv run ruff check tests/terminal/themes` and `uv run ruff format --check tests/terminal/themes` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/themes -n 2` fails only with ModuleNotFoundError for hscaffold.terminal.themes.

**Brief:**

Write the tests, before the code, for the colour theme and the icon set of the kit, and for the rule that they exist only in `src/hscaffold/terminal/`.

Specifications: REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), REQ-T09-03 criterion 10 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md), D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 8 and 9.

Files:
- `tests/terminal/themes/test_enums.py`, one class `TestEnums`: the members and values of `LineKind` and `ThemeRole` exactly as pinned, every value kebab-case (no underscore), and each enum `@unique`.
- `tests/terminal/themes/test_theme_palette.py`, class `TestThemePalette`:
  - `style()` of each role is the pinned style;
  - each style's colour words are among `BASE_COLOURS`, which holds exactly the 16 base ANSI names;
  - every role has a style;
  - the seven colours are distinct but for `bold` (no two roles share a colour);
  - `theme()` is a `rich.theme.Theme` whose `styles` hold one entry per role value.
- `tests/terminal/themes/test_theme_icons.py`, class `TestThemeIcons`:
  - for each `LineKind`, `icon`, `word`, `marker` and `role` give the pinned values, and every kind has all four;
  - `badge(kind, plain=False) == f"{icon} {word}"` and `badge(kind, plain=True) == f"{marker} {word}"`;
  - a plain badge is ASCII only;
  - a rich badge always holds its word;
  - every marker is distinct;
  - `command_icon` gives the 20 pinned command icons;
  - `command_icon("nope")` raises `SETerminalUnknownIconError` with exit code 1;
  - `every_icon()` holds every value of `ICONS` and `COMMAND_ICONS`, once each.
- `tests/terminal/themes/test_theme_ownership.py`, class `TestThemeOwnership`. Use `ast` on every `*.py` of `src/hscaffold/` except `src/hscaffold/terminal/`, and check that no string constant holds any of:
  - `"\x1b"` (also written `\033`, which is the same character once parsed);
  - any string of `ThemeIcons().every_icon()`;
  - any value of `ThemeIcons.MARKERS`;
  - a rich colour tag matching `\[/?(bold|dim|italic|underline|reverse|(bright_)?(black|red|green|yellow|blue|magenta|cyan|white))\b`.
  Also check that no module imports `rich` there (`import rich...` or `from rich...`). Keep the scan in a private method that takes a root folder, and add one test that runs it on a `tmp_path` tree holding a file with `"✅"` and a file with `import rich.console`, and finds both, so that the scan is proven to bite. The test must pass on today's repository: `commands/` uses Typer and imports no rich.

Rules: AGENT.md, Tests (no `__init__.py`, one class per file, sentence names, parametrize, no mocks, `encoding="utf-8"` when reading files). The imports of `hscaffold.terminal.themes...` fail until K11 writes them: that is the one expected collection error (TKT-4).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.themes.enums` (sorted by name, each `@unique`, members listed under `Attributes:`):
- `class LineKind(StrEnum)`: `DONE = "done"`, `FAILED = "failed"`, `INFORMATION = "information"`, `NEXT_STEP = "next-step"`, `REFUSED = "refused"`, `RUNNING = "running"`, `SKIPPED = "skipped"`, `WAITING = "waiting"`, `WARNING = "warning"`
- `class ThemeRole(StrEnum)`: `ACCENT = "accent"`, `ERROR = "error"`, `INFORMATION = "information"`, `MUTED = "muted"`, `RUNNING = "running"`, `SUCCESS = "success"`, `WARNING = "warning"`

Module `hscaffold.terminal.themes.theme_palette`, `class ThemePalette`:
- `STYLES: ClassVar[Dict[ThemeRole, str]] = {SUCCESS: "green", WARNING: "yellow", ERROR: "red", INFORMATION: "cyan", RUNNING: "blue", MUTED: "bright_black", ACCENT: "bold"}`
- `BASE_COLOURS: ClassVar[FrozenSet[str]]`: the 16 base ANSI colour names of rich: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white` and `bright_black` ... `bright_white`.
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def style(self, role: ThemeRole) -> str`
- `def theme(self) -> rich.theme.Theme`: one style per role, named by the role's value (`"success"`, `"muted"`...).

Module `hscaffold.terminal.themes.theme_icons`, `class ThemeIcons`:
- `ICONS: ClassVar[Dict[LineKind, str]]`: DONE `"✅"`, FAILED `"❌"`, WARNING `"⚠️"`, INFORMATION `"ℹ️"`, WAITING `"⏳"`, RUNNING `"🔄"`, SKIPPED `"⏭️"`, REFUSED `"🔒"`, NEXT_STEP `"💡"`
- `WORDS: ClassVar[Dict[LineKind, str]]`: DONE `"done"`, FAILED `"failed"`, WARNING `"warning"`, INFORMATION `"information"`, WAITING `"waiting"`, RUNNING `"running"`, SKIPPED `"skipped"`, REFUSED `"refused"`, NEXT_STEP `"next step"`
- `MARKERS: ClassVar[Dict[LineKind, str]]`: DONE `"[ok]"`, FAILED `"[x]"`, WARNING `"[!]"`, INFORMATION `"[i]"`, WAITING `"[..]"`, RUNNING `"[>]"`, SKIPPED `"[skip]"`, REFUSED `"[lock]"`, NEXT_STEP `"[next]"`
- `ROLES: ClassVar[Dict[LineKind, ThemeRole]]`: DONE SUCCESS, FAILED ERROR, WARNING WARNING, INFORMATION INFORMATION, WAITING MUTED, RUNNING RUNNING, SKIPPED MUTED, REFUSED WARNING, NEXT_STEP INFORMATION
- `COMMAND_ICONS: ClassVar[Dict[str, str]]`: `init` 🧰, `adopt` 🔍, `upgrade` ♻️, `doctor` 🩺, `uninstall` 🗑️, `interview` 🎤, `spec` 📚, `rule` 📏, `hook` 🪝, `ticket` 🎫, `board` 🗂️, `release` 🚀, `qa` 🕵️, `credentials` 🔐, `team` 👥, `config` ⚙️, `add` ♻️, `remove` ♻️, `override` ♻️, `unmanage` ♻️
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def icon(self, kind: LineKind) -> str`
- `def word(self, kind: LineKind) -> str`
- `def marker(self, kind: LineKind) -> str`
- `def role(self, kind: LineKind) -> ThemeRole`
- `def badge(self, kind: LineKind, plain: bool) -> str`: `"✅ done"` when `plain` is False, `"[ok] done"` when True.
- `def command_icon(self, command: str) -> str`: raises `SETerminalUnknownIconError` (from `hscaffold.terminal.exceptions`, a `SETerminalError(SEError)` with exit code 1) for a name not in `COMMAND_ICONS`.
- `def every_icon(self) -> List[str]`: the values of `ICONS` then of `COMMAND_ICONS`, each once, in that order.

### <a id="k03"></a>K03: Tests: line wrapping for narrow terminals (LineWrapper)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/terminal/lines/test_line_wrapper.py`

**Done when:** `uv run ruff check tests/terminal/lines` and `uv run ruff format --check tests/terminal/lines` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/lines -n 2` fails only with ModuleNotFoundError for hscaffold.terminal.lines.

**Brief:**

Write the tests, before the code, for `LineWrapper`, which wraps text for narrow terminals without cutting a word and counts icons and wide letters as two columns.

Specifications: REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 criterion 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criterion 5.

File `tests/terminal/lines/test_line_wrapper.py`, class `TestLineWrapper`. Cover:
- `cell_width`: `"abc"` is 3, `"✅"` is 2, `"⚠️"` (U+26A0 U+FE0F) is 2, `"ℹ️"` is 2, `"日本"` is 4, `""` is 0, and `"✅ done"` is 7;
- `wrap` of a fixed sentence of about 150 characters at widths 120, 79, 60 and 40 (parametrize): every line has `cell_width <= width`; joining the lines with single spaces (indents stripped) gives back the words in order, each whole; no line ends with a space;
- `indent=4`: the second and later lines start with 4 spaces and still fit the width;
- a path longer than the width (`/home/someone/projects/a-very-long-folder-name/with/many/parts/harness.yaml` at 40) comes out whole, on a line of its own;
- `width=None` returns the source lines unchanged, even a 200-character one;
- `""` gives `[""]`;
- `"a\n\nb"` keeps its empty line;
- a line holding an icon and its word (`"⚠️ warning Some text ..."`) wraps with the icon never alone at the end of a line, and with icons counted as two columns.

Rules: AGENT.md, Tests (no `__init__.py`, one class, sentence names, parametrize, no mocks). The import of `hscaffold.terminal.lines.line_wrapper` fails until K12 writes it: the one expected collection error (TKT-4).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.lines.line_wrapper`, `class LineWrapper` (no base class):
- `VARIATION_SELECTOR: ClassVar[str] = "️"`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def cell_width(self, text: str) -> int`: the columns the text takes. Each character counts as `rich.cells.cell_len` counts it (East Asian wide letters and wide emoji count 2), U+FE0F counts 0 and makes the character just before it count 2. No ANSI escape sequence is expected in the input.
- `def wrap(self, text: str, width: Optional[int], indent: int = 0) -> List[str]`:
  - splits `text` on `"\n"` first; each source line is wrapped on its own, and an empty source line stays `""`;
  - `width` None returns the source lines unchanged (no wrapping added);
  - otherwise greedy word wrap on spaces: no returned line has `cell_width > width`, but a word wider than the room left goes on a line of its own, whole, never cut (a path, a URL, a command);
  - the second and later lines of one source line start with `indent` spaces, counted in the width;
  - no line ends with a space;
  - never returns an empty list (`""` gives `[""]`).

### <a id="k04"></a>K04: Tests: TerminalConsole, rich and plain writing, encodings and piped commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/terminal/consoles/test_console.py`
- `tests/terminal/consoles/test_console_output.py`
- `tests/terminal/consoles/conftest.py`

**Done when:** `uv run ruff check tests/terminal/consoles` and `uv run ruff format --check tests/terminal/consoles` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/consoles -n 2` fails only with ModuleNotFoundError for the kit's modules (the --help/--version cases may already pass).

**Brief:**

Write the tests, before the code, for `TerminalConsole`, the one writer every command prints through, and for the bytes a piped command writes.

Specifications: REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2, 3, 5, 8 and 10.

Files:
- `tests/terminal/consoles/conftest.py`: fixtures that build a `TerminalConsole` on a `ModeProbe` with an explicit environment dict. A terminal stream is `io.StringIO()` with `monkeypatch.setattr(stream, "isatty", lambda: True)` for stdout and stdin. Provide a rich console at a given width (`{"TERM": "xterm-256color", "COLUMNS": "<w>"}`), a `NO_COLOR` console, and a piped one (stdout not a terminal).
- `tests/terminal/consoles/test_console.py`, class `TestConsole`:
  - rich `line(LineKind.DONE, ...)` holds `"✅ done"` and an ESC colour code;
  - every rich line kind holds its word right after its icon;
  - plain and `NO_COLOR` output holds `"[ok] done"`, no `\x1b`, no `\r`, and is ASCII only for ASCII text;
  - `NO_COLOR` keeps the same lines as piped plain output (layout kept);
  - `header("init", ...)`: rich starts with `"🧰 init: "` and a rule of `─`, while plain starts with `"init: "` and a rule of `-`. The rule is 80 long at 120 columns and 40 long at 40 columns;
  - at 40 columns every line of `header`, `line`, `text` and `table` output (ANSI stripped with `re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", out)`) has `LineWrapper().cell_width <= 40`, and no word is cut;
  - `table` at 120 columns in rich mode is a table, and at 79 and 40 columns or in plain mode is one `name: value` line per row;
  - `write` on `io.TextIOWrapper(io.BytesIO(), encoding="ascii")` of `"C:\\Users\\Zoë\\projet"` raises nothing and writes `"C:\\Users\\Zo?\\projet"`;
  - on cp1252, `"Zoë"` is kept, and an emoji becomes `"?"` (or is never written, since the console is plain there);
  - `read` returns the stripped line, returns None at end of input, writes the question then `"> "`, and echoes the answer and a newline when stdin is an `io.StringIO`;
  - a path with spaces and backslashes is printed as given.
- `tests/terminal/consoles/test_console_output.py`, class `TestConsoleOutput`: child processes with `subprocess.run([sys.executable, "-c", script], capture_output=True, timeout=60, env=...)`, the env being `os.environ` without `NO_COLOR`, `CI`, `TERM`, `PYTHONIOENCODING`, plus the case's variables. Cases:
  - (a) the script builds `TerminalConsole()` and writes a header, every `LineKind` line and a path holding `Zoë`; with stdout piped, then with `NO_COLOR=1`, then with `PYTHONIOENCODING=ascii` and `PYTHONIOENCODING=cp1252`: return code 0, no `b"\x1b"`, no `b"\r"` not followed by `b"\n"`, `b"[ok] done"` present, and with ascii every byte below 0x80;
  - (b) `[sys.executable, "-c", "from hscaffold.commands.hscaffold_command import HscaffoldCommand; HscaffoldCommand.main()", "--help"]` and `"--version"` with stdout piped, then with `NO_COLOR=1` and `TERM=dumb`: return code 0, no ESC byte and no lone CR on stdout.

Rules: AGENT.md, Tests (no `__init__.py`, one class per file, sentence names, parametrize, no `unittest.mock`; monkeypatch is fine). The imports of `hscaffold.terminal.consoles...` fail until K13 writes them: the one expected collection error (TKT-4).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.consoles.console`, `class TerminalConsole` (no base class):
- `RULE_MAX: ClassVar[int] = 80`, `TABLE_MIN_WIDTH: ClassVar[int] = 80`, `INPUT_MARKER: ClassVar[str] = "> "`, `RICH_RULE: ClassVar[str] = "─"`, `PLAIN_RULE: ClassVar[str] = "-"`
- Attributes: `probe` (ModeProbe), `palette` (ThemePalette), `icons` (ThemeIcons), `wrapper` (LineWrapper), `logger` (Logger).
- `def __init__(self, probe: Optional[ModeProbe] = None, palette: Optional[ThemePalette] = None, icons: Optional[ThemeIcons] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None) -> None`: each None means a default instance, built without passing a logger.
- `def renderer(self) -> rich.console.Console`: a rich Console on `probe.out_stream()`, built at each call:
  - `width = probe.width() or 80`;
  - `force_terminal = not plain`, `no_color = plain`, `color_system = "standard"` (None when plain);
  - `theme = palette.theme()`;
  - `highlight=False`, `markup=False`, `emoji=False`, `soft_wrap=True`;
  - `legacy_windows=False` unless the out stream is `sys.__stdout__` (then rich decides).
- `def write(self, text: str) -> None`: writes `text` and `"\n"` to `probe.out_stream()` and flushes. Each character the stream's encoding (`probe.encoding()`) cannot hold is replaced by `"?"`, so it never raises `UnicodeEncodeError`. In plain mode it never writes an ESC or a CR.
- `def header(self, command: str, title: str) -> None`:
  - rich: `f"{icons.command_icon(command)} {command}: {title}"` in the accent style, wrapped;
  - plain: `f"{command}: {title}"`, wrapped;
  - then a rule of `min(probe.width() or RULE_MAX, RULE_MAX)` characters: `RICH_RULE` in the muted style in rich mode, `PLAIN_RULE` in plain mode.
- `def line(self, kind: LineKind, text: str) -> None`: `f"{icons.badge(kind, plain)} {text}"`, wrapped to `probe.width()` with a continuation indent of the badge's cell width plus 1. In rich mode the badge is in the style of `icons.role(kind)` and the text is unstyled. Plain mode has no colour.
- `def text(self, text: str, role: Optional[ThemeRole] = None) -> None`: the text wrapped to the width, styled by `role` in rich mode.
- `def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None`: in rich mode with `probe.width()` of at least `TABLE_MIN_WIDTH`, a rich `Table` with the two headers (accent) and one row per pair. Otherwise (plain, width None or below 80), one `f"{name}: {value}"` line per row, wrapped with an indent of 2.
- `def read(self, question: str) -> Optional[str]`:
  - writes the question wrapped to the width (accent in rich mode), then `INPUT_MARKER` with no line break;
  - reads one line from `probe.in_stream()`, and returns None at the end of input (`readline() == ""`), else the line stripped of surrounding whitespace;
  - when the in stream has no file descriptor (`fileno()` raises, as for `io.StringIO`), writes the answer and `"\n"` itself, as a terminal's echo would.
It builds on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`is_plain()`, `is_interactive()`, `width() -> Optional[int]`, `encoding()`, `out_stream()`, `in_stream()`; its constructor is `ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`), on `hscaffold.terminal.themes.theme_palette.ThemePalette`, on `hscaffold.terminal.themes.theme_icons.ThemeIcons` (`badge(kind, plain)`, `role(kind)`, `command_icon(command)`), on `hscaffold.terminal.themes.enums.LineKind`/`ThemeRole`, and on `hscaffold.terminal.lines.line_wrapper.LineWrapper` (`cell_width`, `wrap(text, width, indent)`).

### <a id="k05"></a>K05: Tests: prompts with a default, a help line, choices, confirmation and non-interactive mode

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/terminal/prompts/conftest.py`
- `tests/terminal/prompts/test_prompt.py`
- `tests/terminal/prompts/test_prompt_text.py`
- `tests/terminal/prompts/test_prompt_confirm.py`
- `tests/terminal/prompts/test_enums.py`
- `tests/terminal/prompts/choices/conftest.py`
- `tests/terminal/prompts/choices/test_prompt_choice.py`
- `tests/terminal/prompts/choices/test_prompt_multiple_choice.py`

**Done when:** `uv run ruff check tests/terminal/prompts` and `uv run ruff format --check tests/terminal/prompts` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/prompts -n 2` fails only with ModuleNotFoundError for the kit's modules.

**Brief:**

Write the tests, before the code, for the prompts of the kit, driven by a scripted terminal (a StringIO stdin holding the keys, a StringIO stdout recording the screen).

Specifications: REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-02 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 1, 6 and 7.

Fixtures (`conftest.py` in `prompts/` and in `prompts/choices/`, each its own): a function that builds a `TerminalConsole(ModeProbe(environment={"TERM": "xterm-256color", "COLUMNS": "120"}, stdout=out, stdin=keys))`, where `out` and `keys` are `io.StringIO` (keys holding the typed lines joined by `"\n"`) with `isatty` patched to return True through monkeypatch. Also a non-interactive variant: stdin `isatty` False, or `non_interactive=True`, or `CI="1"`.

Tests:
- `test_enums.py`, class `TestEnums`: `ConfirmAnswer` members and values as pinned, `@unique`, kebab-case.
- `test_prompt.py`, class `TestPrompt` (the shared behaviour, through `TextPrompt`):
  - in non-interactive mode (each of the three triggers), `ask()` raises `SETerminalNonInteractiveError`, with `exit_code == ExitCode.USAGE`, `answer_from` verbatim in `action` (use `"--config harness.yaml"` and `"the harness.yaml key project.name"`) and the question in `cause`;
  - nothing is written to stdout and stdin is not read (`keys.tell() == 0`), well under the 10 s pytest timeout (`pytest.mark.timeout(10)`);
  - end of input while interactive raises the same error;
  - `"?"` with a help line shows the help as an information line (`"ℹ️ information"` in rich mode) and asks the same question again (the question text appears twice);
  - `"?"` with no help line is an ordinary answer.
- `test_prompt_text.py`, class `TestPromptText`:
  - the question line shows `[my-app]` and `(? for help)`;
  - Enter takes the default;
  - a typed value is returned stripped;
  - Enter with no default writes a warning line and asks again.
- `test_prompt_confirm.py`, class `TestPromptConfirm`:
  - `[Y/n]` with default True and `[y/N]` with default False;
  - `y`, `Y`, `yes`, `YES` give `YES`, and `n`, `No` give `NO`;
  - Enter takes the default;
  - `maybe` writes a warning line naming `y` and `n` and asks again;
  - non-interactive returns `ConfirmAnswer.UNATTENDED` with nothing written and nothing read.
- `choices/test_prompt_choice.py`, class `TestPromptChoice`:
  - the question shows `(github/gitlab/bitbucket)` and `[github]`;
  - Enter takes the default;
  - `GitLab` returns `"gitlab"`;
  - `svn` is refused with a warning line holding `svn` and the three allowed values, then the same question is asked again and the next valid answer is returned;
  - non-interactive raises `SETerminalNonInteractiveError`.
- `choices/test_prompt_multiple_choice.py`, class `TestPromptMultipleChoice`:
  - each choice is shown numbered, the default one with `[x]` and the others with `[ ]` (a symbol, never colour alone: check the plain `NO_COLOR` output too);
  - Enter returns the defaults;
  - `1,3` and `3 1` both return the first and third choices in offered order;
  - `7` and `a` are refused with a warning naming `1 to 4`, and the question is asked again.

Rules: AGENT.md, Tests (no `__init__.py`, one class per file, sentence names, parametrize, no `unittest.mock`). The kit's imports fail until K09, K13 and K14 write them: the one expected collection error (TKT-4).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.prompts.enums`: `@unique class ConfirmAnswer(StrEnum)`: `NO = "no"`, `UNATTENDED = "unattended"`, `YES = "yes"`.

Module `hscaffold.terminal.prompts.prompt`:
- `AnswerT = TypeVar("AnswerT")`
- `class Prompt(ABC, Generic[AnswerT])`:
  - `HELP_KEY: ClassVar[str] = "?"`, `HELP_HINT: ClassVar[str] = "(? for help)"`
  - Attributes: `console` (TerminalConsole), `question` (str), `answer_from` (str: the option or `harness.yaml` key that answers it without a terminal), `help_text` (Optional[str]), `logger`.
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
  - Internal, abstract: `def _question_line(self) -> str`, and `def _parse(self, raw: str) -> Optional[AnswerT]`. None means refused: the subclass has already written its refusal with `console.line(LineKind.WARNING, ...)`.
  - Internal: `def _unattended(self) -> AnswerT`, which by default logs at ERROR and raises `SETerminalNonInteractiveError`.
  - `def ask(self) -> AnswerT`:
    1. When `not console.probe.is_interactive()`, return `self._unattended()`, with nothing written to stdout and nothing read from stdin.
    2. Loop: `raw = console.read(self._question_line())`.
       - `raw` None (end of input) raises `SETerminalNonInteractiveError`.
       - `raw == HELP_KEY` with a `help_text` writes `console.line(LineKind.INFORMATION, help_text)` and asks again.
       - Otherwise `answer = self._parse(raw)`: None asks again, and any other value is returned.
  - `SETerminalNonInteractiveError(cause, action)`: `cause` is one sentence holding the question (such as `f"No terminal to answer the question: {question}"`, ending with a full stop), and `action` holds `answer_from` verbatim (such as `f"Give the answer with {answer_from}."`). Its `exit_code` is `ExitCode.USAGE` (2).

Module `hscaffold.terminal.prompts.prompt_text`, `class TextPrompt(Prompt[str])`:
- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- Question line: `question`, then `f" [{default}]"` when there is a default, then `" (? for help)"` when there is a help line.
- `""` gives the default when there is one, else a warning line ("An answer is needed.") and the question again. Any other answer is returned as typed (already stripped).

Module `hscaffold.terminal.prompts.prompt_confirm`, `class ConfirmPrompt(Prompt[ConfirmAnswer])`:
- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: bool = True, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- Question line: `f"{question} [Y/n]"` (default True) or `f"{question} [y/N]"`, then the help hint when there is a help line.
- `y` and `yes` give `YES`, and `n` and `no` give `NO`, in any case. `""` gives the default. Anything else writes a warning line naming `y` and `n` and asks again.
- `_unattended()` returns `ConfirmAnswer.UNATTENDED` and writes and reads nothing.

Module `hscaffold.terminal.prompts.choices.prompt_choice`, `class ChoicePrompt(Prompt[str])`:
- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- Question line: `f"{question} ({'/'.join(choices)})"`, then `f" [{default}]"` when there is a default, then the help hint.
- `""` gives the default when there is one. A value equal to a choice, ignoring case, gives that choice as offered. Anything else writes a warning line holding the value typed and every allowed value, and asks again.

Module `hscaffold.terminal.prompts.choices.prompt_multiple_choice`, `class MultipleChoicePrompt(Prompt[List[str]])`:
- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], defaults: Sequence[str] = (), help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- Before each question, `console.text` of one line per choice: `f"{n}. [x] {choice}"` when it is in `defaults`, else `f"{n}. [ ] {choice}"`, with n from 1.
- Question line: `f"{question} (numbers separated by commas)"`, then `f" [{numbers of the defaults joined by ','}]"` when there are defaults, then the help hint.
- `""` gives the defaults, in offered order. Numbers separated by commas and/or spaces, each from 1 to N, give the chosen choices in offered order, each once. Anything else writes a warning line naming `f"1 to {N}"` and asks again.

The prompts build on `hscaffold.terminal.consoles.console.TerminalConsole` (`probe`, `read(question) -> Optional[str]`, `line(kind, text)`, `text(text, role=None)`), on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, `is_interactive()`), on `hscaffold.terminal.themes.enums.LineKind`, and on `hscaffold.terminal.exceptions.SETerminalNonInteractiveError`.

### <a id="k06"></a>K06: Tests: the summary shown before anything is written (SummaryTable)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/terminal/summaries/test_summary_table.py`
- `tests/terminal/summaries/conftest.py`

**Done when:** `uv run ruff check tests/terminal/summaries` and `uv run ruff format --check tests/terminal/summaries` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/summaries -n 2` fails only with ModuleNotFoundError for the kit's modules.

**Brief:**

Write the tests, before the code, for `SummaryTable`, which lists every answer with its `harness.yaml` key and every file group that will be written.

Specifications: REQ-T09-01 criterion 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2, 3 and 5.

Files:
- `conftest.py`: a fixture that builds a `TerminalConsole(ModeProbe(environment=..., stdout=out, stdin=keys))` on `io.StringIO` streams with `isatty` patched to True by monkeypatch, for a given width (`COLUMNS`) and with or without `NO_COLOR="1"`.
- `test_summary_table.py`, class `TestSummaryTable`, with the answers `project.name = my-app`, `git.host = github` and `ai-tools = claude-code, gemini-cli`, and the groups `Claude Code (project)` (38) and `Rules` (1). Cover:
  - every key, every value and every group name is in the output in rich and in plain mode;
  - `1 file` and `38 files`;
  - the title, `Answers` and `Files to write` are present;
  - the answers keep the order they were added in;
  - at 120 columns in rich mode the answers are a table (the headers `Key` and `Answer` appear);
  - at 79 and 40 columns, and in plain mode at any width, each answer is a `key: value` line (`project.name: my-app`);
  - at 40 columns no line, ANSI stripped, is over 40 by `LineWrapper().cell_width` and no word is cut;
  - plain output holds no ESC;
  - `show()` reads nothing from stdin (`keys.tell() == 0`) and writes no file (the `tmp_path` working folder stays empty; use `monkeypatch.chdir(tmp_path)`).

Rules: AGENT.md, Tests (no `__init__.py`, one class, sentence names, parametrize, no mocks). The kit's imports fail until K13 and K15 write them: the one expected collection error (TKT-4).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.summaries.summary_table`, `class SummaryTable` (no base class):
- `ANSWERS_TITLE: ClassVar[str] = "Answers"`, `FILES_TITLE: ClassVar[str] = "Files to write"`, `KEY_HEADERS: ClassVar[Tuple[str, str]] = ("Key", "Answer")`, `FILE_HEADERS: ClassVar[Tuple[str, str]] = ("Group", "Files")`
- Attributes: `console` (TerminalConsole), `title` (str), `answers` (List[Tuple[str, str]]), `file_groups` (List[Tuple[str, int]]), `logger`.
- `def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger] = None) -> None`
- `def answer(self, key: str, value: str) -> None`: adds one answer with its `harness.yaml` key, kept in the order added.
- `def file_group(self, name: str, count: int) -> None`: adds one group of files to write, kept in the order added.
- `def show(self) -> None`:
  1. `console.text(title, ThemeRole.ACCENT)`;
  2. `console.text(ANSWERS_TITLE, ThemeRole.ACCENT)`, then `console.table(answers, KEY_HEADERS)`;
  3. `console.text(FILES_TITLE, ThemeRole.ACCENT)`, then `console.table([(name, "1 file" when count == 1 else f"{count} files")], FILE_HEADERS)`.
  It writes no file and asks nothing.
It builds on `hscaffold.terminal.consoles.console.TerminalConsole`:
- `TerminalConsole(probe=None, palette=None, icons=None, wrapper=None, logger=None)`;
- `text(text, role=None)`;
- `table(rows, headers)`: a rich table in rich mode at 80 columns or more, else one `name: value` line per row.
It also builds on `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, on `hscaffold.terminal.themes.enums.ThemeRole` and on `hscaffold.terminal.lines.line_wrapper.LineWrapper.cell_width`.

### <a id="k07"></a>K07: Tests: progress of long steps, rich bar and plain start and end lines (ProgressTracker)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/terminal/progress/test_progress_tracker.py`
- `tests/terminal/progress/test_enums.py`
- `tests/terminal/progress/conftest.py`

**Done when:** `uv run ruff check tests/terminal/progress` and `uv run ruff format --check tests/terminal/progress` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/progress -n 2` fails only with ModuleNotFoundError for the kit's modules.

**Brief:**

Write the tests, before the code, for `ProgressTracker`, the progress of a command's long steps.

Specifications: REQ-T09-01 criterion 6 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-03 criteria 1 and 5 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-05 criterion 2 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2 and 4.

Files:
- `conftest.py`: fixtures for a `TerminalConsole(ModeProbe(environment=..., stdout=out, stdin=keys))` on `io.StringIO` streams. Patch `isatty` to True by monkeypatch for a terminal, and leave it alone for a piped stdout. Add a fake clock that is a real callable: `itertools.count(0.0, 0.25).__next__`, or a list-backed function of a fixture.
- `test_enums.py`, class `TestEnums`: `StepState` members and values as pinned, `@unique`, kebab-case.
- `test_progress_tracker.py`, class `TestProgressTracker`:
  - plain (piped) output of `begin_step("Claude Code (project)", total=38)`, 38 `advance()` calls and `end_step()` is exactly two lines: `step 1/2 Claude Code (project): [>] running` and a line starting `step 1/2 Claude Code (project): [ok] done, 38 files, ` and ending with `s`. The time is a number with one decimal (regex `\d+\.\d s$`). No ESC and no `\r` appear, and `advance` writes nothing in plain mode;
  - `end_step(StepState.FAILED, detail="disk full")` gives `[x] failed` and `disk full`, and `SKIPPED` gives `[skip] skipped`;
  - a step with no `advance` has no count;
  - with a fixed clock, the time is the clock difference (`0.5 s` for begin at 0.0 and end at 0.5);
  - `NO_COLOR` in a terminal behaves as plain: start and end lines, no redraw, no ESC;
  - rich mode at 120 columns writes ESC codes and the final line holds `"✅ done"` and `38 files`;
  - rich mode at 79 and 40 columns shows the count as `n/38 files`, and the final line, ANSI stripped, fits 40 columns at 40;
  - every rich line holding an icon holds its word;
  - errors: `end_step()` with no step, `advance()` with no step, `begin_step` twice without an end, a third `begin_step` on `total_steps=2`, and `end_step(StepState.RUNNING)` or `end_step(StepState.PENDING)` each raise `SETerminalProgressError`.

Rules: AGENT.md, Tests (no `__init__.py`, one class per file, sentence names, parametrize, no `unittest.mock`). The kit's imports fail until K09, K13 and K16 write them: the one expected collection error (TKT-4).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.progress.enums`: `@unique class StepState(StrEnum)`: `DONE = "done"`, `FAILED = "failed"`, `PENDING = "pending"`, `RUNNING = "running"`, `SKIPPED = "skipped"`.

Module `hscaffold.terminal.progress.progress_tracker`, `class ProgressTracker` (no base class, no `start`, `stop` or `run` method):
- `REFRESH_PER_SECOND: ClassVar[int] = 10`
- `STATE_KINDS: ClassVar[Dict[StepState, LineKind]]`: DONE to `LineKind.DONE`, FAILED to `LineKind.FAILED`, PENDING to `LineKind.WAITING`, RUNNING to `LineKind.RUNNING`, SKIPPED to `LineKind.SKIPPED`.
- `def __init__(self, console: TerminalConsole, total_steps: int, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None`: `clock` None means `time.monotonic`.
- `def begin_step(self, name: str, total: Optional[int] = None, unit: str = "files") -> None`:
  - raises `SETerminalProgressError` when a step is running, or when `total_steps` steps have already begun;
  - plain mode writes `f"step {n}/{total_steps} {name}: {icons.badge(LineKind.RUNNING, True)}"`, which is `step 1/2 Claude Code (project): [>] running`;
  - rich mode shows a transient live line with the running badge, `step n/N name`, a bar with `f"{done}/{total} {unit}"` when `total` is known (the bar left out and the count kept when the width is below 80 or None), and the elapsed time;
  - the live line is redrawn only by `begin_step` and `advance` (no refresh thread, `auto_refresh=False`), at most `REFRESH_PER_SECOND` times a second by the clock.
- `def advance(self, amount: int = 1) -> None`: raises `SETerminalProgressError` when no step is running. Writes nothing in plain mode.
- `def end_step(self, state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`:
  - raises `SETerminalProgressError` when no step is running, or for `PENDING` and `RUNNING`;
  - removes the live line (rich mode), then writes one line, wrapped with an indent of 2: `f"step {n}/{N} {name}: {badge}"`, then `f", {count} {unit}"` when `advance` was called, then `f", {detail}"` when given, then `f", {seconds:.1f} s"` (seconds by the clock since `begin_step`);
  - the badge is `icons.badge(STATE_KINDS[state], plain)`: coloured by its role in rich mode, plain text in plain mode.
It builds on:
- `hscaffold.terminal.consoles.console.TerminalConsole`: `probe`, `icons`, `palette`, `wrapper`, `renderer() -> rich.console.Console`, `write(text)`;
- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`: `is_plain()`, `width() -> Optional[int]`;
- `hscaffold.terminal.themes.enums.LineKind`;
- `hscaffold.terminal.themes.theme_icons.ThemeIcons.badge(kind, plain)`;
- `hscaffold.terminal.exceptions.SETerminalProgressError`.

### <a id="k08"></a>K08: Tests: snapshot of each kit screen in rich and plain mode at 120, 79 and 40 columns

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/terminal/screens/test_screen_snapshots.py`
- `tests/terminal/screens/conftest.py`

**Done when:** `uv run ruff check tests/terminal/screens` and `uv run ruff format --check tests/terminal/screens` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/screens -n 2` fails only with ModuleNotFoundError for the kit's modules.

**Brief:**

Write the snapshot test of each screen of the kit, in rich and in plain mode, at 120, 79 and 40 columns. Snapshots are files compared byte for byte on Windows, macOS and Linux.

Specifications: REQ-T09-07 criterion 11 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), REQ-T09-04 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 5, 8 and 11.

File `tests/terminal/screens/test_screen_snapshots.py`, class `TestScreenSnapshots`, parametrized over screen x mode (`rich`, `plain`) x width (120, 79, 40): 42 cases. Build the console:
- stdout and stdin are `io.StringIO`, with `isatty` patched to True by monkeypatch (fixtures in `conftest.py`);
- `environment = {"TERM": "xterm-256color", "COLUMNS": str(width)}`, plus `"NO_COLOR": "1"` for plain;
- `TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))`.
The screens, each a private method of the class:
1. `lines`: `header("init", "Set up the harness of this project")`, then `line(kind, f"Wrote the managed files of the {kind.value} group in the project folder.")` for each `LineKind`.
2. `prompt-text`: `TextPrompt(console, "What is the name of the project?", "the harness.yaml key project.name", default="my-app", help_text="The name shown in the README and on the board.")`, keys `"?\n\n"`.
3. `prompt-choice`: `ChoicePrompt(console, "Which Git host do you use?", "the harness.yaml key git.host", choices=["github", "gitlab", "bitbucket"], default="github")`, keys `"svn\ngitlab\n"`.
4. `prompt-multiple-choice`: `MultipleChoicePrompt(console, "Which AI tools do you use?", "the harness.yaml key ai-tools", choices=["claude-code", "codex", "gemini-cli", "cursor"], defaults=["claude-code"])`, keys `"7\n1,3\n"`.
5. `prompt-confirm`: `ConfirmPrompt(console, "Write these files now?", "the option --yes")`, keys `"maybe\nYES\n"`.
6. `summary`: `SummaryTable(console, "Summary")` with `project.name=my-app`, `git.host=github`, `git.main-branch=master`, `ai-tools=claude-code, gemini-cli` and the groups `Claude Code (project)` 38, `Specifications` 12, `Rules` 1, then `show()`.
7. `progress`: `ProgressTracker(console, 3, clock=itertools.count(0.0, 0.25).__next__)`:
   - step `Claude Code (project)`, `total=38`, 38 `advance()` calls, `end_step()`;
   - step `Specifications`, `end_step(detail="12 pages")`;
   - step `Board`, `end_step(StepState.SKIPPED, detail="no board configured")`.
For each case:
- the output is stored escaped: `out.replace("\x1b", "\\x1b").replace("\r", "\\r")`;
- it is compared with `tests/terminal/screens/snapshots/<screen>-<mode>-<width>.txt`, read with `read_text(encoding="utf-8")`, with line endings normalised to `\n` on both sides;
- when `HSCAFFOLD_UPDATE_SNAPSHOTS=1` is set, the file is written (`write_text(..., encoding="utf-8", newline="\n")`) instead, and a missing file without it fails with a message naming that variable.
Independently of the files, assert on the raw output:
- plain: no `\x1b`, no `\r`, and ASCII only;
- every mode: at 79 and 40 columns, after stripping ANSI with `re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", ...)` and dropping `\r`, no line has `LineWrapper().cell_width` over the width, and every word of the screen's fixed texts appears whole among the output's whitespace-separated tokens (no cut word);
- rich: each icon of `ThemeIcons.ICONS` that appears is followed by a space and its word;
- plain: each marker that appears is followed by a space and its word.
Also add one test that the 42 snapshot files and no other exist in `snapshots/` (the 42 names listed in the class). It will fail until K17 generates them.

Rules: AGENT.md, Tests (no `__init__.py`, one class, sentence names, parametrize, no mocks, files opened with `encoding="utf-8"`). The kit's imports fail until K13 to K16 write them: the one expected collection error (TKT-4).

Interface (the tests and the code meet on it): The snapshot test drives these classes of the kit, pinned by their own tasks:
- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None)`.
- `hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, palette=None, icons=None, wrapper=None, logger=None)`, with `header(command: str, title: str) -> None` and `line(kind: LineKind, text: str) -> None`.
- `hscaffold.terminal.themes.enums.LineKind` (DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING).
- `hscaffold.terminal.themes.theme_icons.ThemeIcons`, with `ICONS`, `WORDS` and `MARKERS: ClassVar[Dict[LineKind, str]]`.
- `hscaffold.terminal.lines.line_wrapper.LineWrapper().cell_width(text: str) -> int`.
- `hscaffold.terminal.prompts.prompt_text.TextPrompt(console, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger=None).ask() -> str`.
- `hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default: bool = True, help_text=None, logger=None).ask() -> ConfirmAnswer`.
- `hscaffold.terminal.prompts.choices.prompt_choice.ChoicePrompt(console, question, answer_from, choices: Sequence[str], default: Optional[str] = None, help_text=None, logger=None).ask() -> str`.
- `hscaffold.terminal.prompts.choices.prompt_multiple_choice.MultipleChoicePrompt(console, question, answer_from, choices: Sequence[str], defaults: Sequence[str] = (), help_text=None, logger=None).ask() -> List[str]`.
- `hscaffold.terminal.summaries.summary_table.SummaryTable(console, title: str, logger=None)`, with `answer(key: str, value: str) -> None`, `file_group(name: str, count: int) -> None` and `show() -> None`.
- `hscaffold.terminal.progress.progress_tracker.ProgressTracker(console, total_steps: int, clock: Optional[Callable[[], float]] = None, logger=None)`, with `begin_step(name: str, total: Optional[int] = None, unit: str = "files") -> None`, `advance(amount: int = 1) -> None` and `end_step(state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`.
- `hscaffold.terminal.progress.enums.StepState` (DONE, FAILED, PENDING, RUNNING, SKIPPED).
Snapshot files: `tests/terminal/screens/snapshots/<screen>-<mode>-<width>.txt`, where screen is one of `lines`, `prompt-text`, `prompt-choice`, `prompt-multiple-choice`, `prompt-confirm`, `summary` and `progress`, mode is `rich` or `plain`, and width is `120`, `79` or `40`. ESC is stored as the four characters `\x1b` and CR as `\r`. They are regenerated only with `HSCAFFOLD_UPDATE_SNAPSHOTS=1`.

### <a id="k09"></a>K09: Implement the terminal error family (SETerminal* exceptions)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K14](#k14), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/exceptions/__init__.py`
- `src/hscaffold/terminal/exceptions/terminal_errors.py`

**Done when:** `uv run pytest tests/terminal/exceptions -n 2` passes; `uv run ruff check src/hscaffold/terminal/exceptions` and `uv run ruff format --check src/hscaffold/terminal/exceptions` pass; `uv run mypy src/hscaffold/terminal/exceptions` passes; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement the error family of the terminal kit, so that a prompt reached with nobody to answer it ends the command with exit code 2 through T0.08's `ErrorReport.guard`.

Specifications: REQ-T09-02 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-06 for the cause and action shape that T0.08 delivered (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criterion 1.

Write `src/hscaffold/terminal/exceptions/terminal_errors.py` with the four classes of the interface, base first and then the others sorted by name, and `src/hscaffold/terminal/exceptions/__init__.py` re-exporting them in a sorted `__all__`. Model them on `src/hscaffold/registry/exceptions/registry_errors.py`:
- each docstring follows AGENT.md's Exceptions table (`Base class for every error raised by the terminal kit.`, `Raised when ...`);
- `EXIT_CODE` is a `ClassVar` with an `Attributes:` entry where it is overridden.
Follow AGENT.md (one grouped errors file, `SE` names, `from __future__ import annotations`, import group comments, British English, no em dash). Do not touch `src/hscaffold/terminal/` outside `exceptions/`.

Interface (the tests and the code meet on it): Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).
File `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):
- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).
- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).
- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.
- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.
All are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.

Module `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):
- `NO_COLOR_VARIABLE: ClassVar[str] = "NO_COLOR"`, `TERM_VARIABLE: ClassVar[str] = "TERM"`, `DUMB_TERM: ClassVar[str] = "dumb"`, `CI_VARIABLE: ClassVar[str] = "CI"`, `COLUMNS_VARIABLE: ClassVar[str] = "COLUMNS"`, `WIDTH_MIN: ClassVar[int] = 40`
- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.
- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.
- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.
- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`"utf-8"`, `"cp1252"`, `"ascii"`), and `"utf-8"` when the stream has none (`io.StringIO`) or the name is unknown.
- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.
- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `"dumb"`, or when `encoding() != "utf-8"`. Else False.
- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.

### <a id="k10"></a>K10: Implement mode detection: rich, plain, non-interactive and width (ModeProbe)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/modes/__init__.py`
- `src/hscaffold/terminal/modes/mode_probe.py`

**Done when:** `uv run pytest tests/terminal/modes -n 2` passes (the pty case on Linux/macOS); `uv run ruff check src/hscaffold/terminal/modes` and `uv run ruff format --check src/hscaffold/terminal/modes` pass; `uv run mypy src/hscaffold/terminal/modes` passes; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement `ModeProbe`, which tells every part of the kit whether to draw rich or plain output, whether anyone can answer a prompt, and how wide the terminal is now.

Specifications: REQ-T09-02 criteria 1 to 3 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-03 criteria 1 to 4 and 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 criterion 5 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 criteria 4 and 5 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 criterion 6 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 1 to 3 and 10.

Write `src/hscaffold/terminal/modes/mode_probe.py` (and an empty `__init__.py`) exactly to the interface. Use the standard library only (`codecs`, `os`, `sys`, `io`). Read `sys.stdout`/`sys.stdin` at each call when none was given, and never cache the width (the terminal may be resized). Follow AGENT.md in full:
- constants as `ClassVar`, above the constructor;
- the logger as the last constructor argument, `self.logger = logger if logger else getLogger(__name__)`;
- a DEBUG log for each decision (which trigger made the output plain; never log a value of the environment beyond the variable's name);
- banners, with sync methods only;
- Google docstrings with `Args:`/`Returns:`;
- `Optional`/`Mapping` from `typing`, no `|`, no `Any`/`object`;
- import group comments, British English.
The folder is a new entity folder below the `terminal/` feature folder: every file's name starts with `mode`.

Interface (the tests and the code meet on it): Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).
File `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):
- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).
- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).
- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.
- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.
All are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.

Module `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):
- `NO_COLOR_VARIABLE: ClassVar[str] = "NO_COLOR"`, `TERM_VARIABLE: ClassVar[str] = "TERM"`, `DUMB_TERM: ClassVar[str] = "dumb"`, `CI_VARIABLE: ClassVar[str] = "CI"`, `COLUMNS_VARIABLE: ClassVar[str] = "COLUMNS"`, `WIDTH_MIN: ClassVar[int] = 40`
- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.
- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.
- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.
- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`"utf-8"`, `"cp1252"`, `"ascii"`), and `"utf-8"` when the stream has none (`io.StringIO`) or the name is unknown.
- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.
- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `"dumb"`, or when `encoding() != "utf-8"`. Else False.
- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.

### <a id="k12"></a>K12: Implement line wrapping for narrow terminals (LineWrapper)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/lines/__init__.py`
- `src/hscaffold/terminal/lines/line_wrapper.py`

**Done when:** `uv run pytest tests/terminal/lines -n 2` passes; `uv run ruff check src/hscaffold/terminal/lines` and `uv run ruff format --check src/hscaffold/terminal/lines` pass; `uv run mypy src/hscaffold/terminal/lines` passes; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement `LineWrapper`, which wraps the kit's text to the terminal width without cutting a word, and counts icons and wide letters as two columns.

Specifications: REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 criterion 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criterion 5.

Write `src/hscaffold/terminal/lines/line_wrapper.py` (and an empty `__init__.py`) exactly to the interface. Use `rich.cells.cell_len` for one character's width, then apply the U+FE0F rule (rich is installed through typer; K11 declares it). It is a greedy wrap on spaces, where a word longer than the room left goes on its own line, whole. Follow AGENT.md: `ClassVar` constant, logger last, banners, Google docstrings, `List`/`Optional` from `typing`, a DEBUG log of what was decided in `wrap` (the number of lines, never the text), and import group comments. Files below `lines/` start with `line`.

Interface (the tests and the code meet on it): Module `hscaffold.terminal.lines.line_wrapper`, `class LineWrapper` (no base class):
- `VARIATION_SELECTOR: ClassVar[str] = "️"`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def cell_width(self, text: str) -> int`: the columns the text takes. Each character counts as `rich.cells.cell_len` counts it (East Asian wide letters and wide emoji count 2), U+FE0F counts 0 and makes the character just before it count 2. No ANSI escape sequence is expected in the input.
- `def wrap(self, text: str, width: Optional[int], indent: int = 0) -> List[str]`:
  - splits `text` on `"\n"` first; each source line is wrapped on its own, and an empty source line stays `""`;
  - `width` None returns the source lines unchanged (no wrapping added);
  - otherwise greedy word wrap on spaces: no returned line has `cell_width > width`, but a word wider than the room left goes on a line of its own, whole, never cut (a path, a URL, a command);
  - the second and later lines of one source line start with `indent` spaces, counted in the width;
  - no line ends with a space;
  - never returns an empty list (`""` gives `[""]`).

### <a id="k11"></a>K11: Implement the colour theme and the icon set, and declare rich

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/themes/__init__.py`
- `src/hscaffold/terminal/themes/enums.py`
- `src/hscaffold/terminal/themes/theme_palette.py`
- `src/hscaffold/terminal/themes/theme_icons.py`
- `pyproject.toml`
- `uv.lock`

**Done when:** `uv run pytest tests/terminal/themes -n 2` passes (the ownership scan included); `uv run ruff check src/hscaffold/terminal/themes` and `uv run ruff format --check src/hscaffold/terminal/themes` pass; `uv run mypy src/hscaffold/terminal/themes` passes; `uv lock --check` passes; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement the one colour theme and the one icon set of `hscaffold`, held only in the kit, and declare `rich` as a direct dependency.

Specifications: REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), REQ-T09-03 criterion 10 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md), D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 8 and 9.

Work:
- `themes/enums.py`: `LineKind` and `ThemeRole`, sorted by name, each `@unique` with its members under `Attributes:`.
- `themes/theme_palette.py`: `ThemePalette`, whose `theme()` builds a `rich.theme.Theme` from `STYLES`, keyed by each role's value.
- `themes/theme_icons.py`: `ThemeIcons`, holding every icon, word, marker and role as `ClassVar` constants. `command_icon` logs at ERROR, then raises `SETerminalUnknownIconError` from `hscaffold.terminal.exceptions` with a cause naming the command and an action naming the commands that have one (use the `exception-and-log-messages` skill).
- Keep the emoji exactly as pinned, variation selectors included.
- `pyproject.toml`: add `"rich"` to `[project].dependencies` with no version bound (the ticket picks none; typer already brings it). Add any character ruff's RUF001 flags in the icons (`ℹ` for instance) to `allowed-confusables`. Then run `uv lock` so that `uv.lock` records the direct dependency.
Follow AGENT.md: one class per file, constants as `ClassVar` above the constructor, logger last, banners, Google docstrings, `Dict`/`List`/`FrozenSet`/`Optional` from `typing`, import group comments, British English. Files below `themes/` start with `theme` (`enums.py` is exempt).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.themes.enums` (sorted by name, each `@unique`, members listed under `Attributes:`):
- `class LineKind(StrEnum)`: `DONE = "done"`, `FAILED = "failed"`, `INFORMATION = "information"`, `NEXT_STEP = "next-step"`, `REFUSED = "refused"`, `RUNNING = "running"`, `SKIPPED = "skipped"`, `WAITING = "waiting"`, `WARNING = "warning"`
- `class ThemeRole(StrEnum)`: `ACCENT = "accent"`, `ERROR = "error"`, `INFORMATION = "information"`, `MUTED = "muted"`, `RUNNING = "running"`, `SUCCESS = "success"`, `WARNING = "warning"`

Module `hscaffold.terminal.themes.theme_palette`, `class ThemePalette`:
- `STYLES: ClassVar[Dict[ThemeRole, str]] = {SUCCESS: "green", WARNING: "yellow", ERROR: "red", INFORMATION: "cyan", RUNNING: "blue", MUTED: "bright_black", ACCENT: "bold"}`
- `BASE_COLOURS: ClassVar[FrozenSet[str]]`: the 16 base ANSI colour names of rich: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white` and `bright_black` ... `bright_white`.
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def style(self, role: ThemeRole) -> str`
- `def theme(self) -> rich.theme.Theme`: one style per role, named by the role's value (`"success"`, `"muted"`...).

Module `hscaffold.terminal.themes.theme_icons`, `class ThemeIcons`:
- `ICONS: ClassVar[Dict[LineKind, str]]`: DONE `"✅"`, FAILED `"❌"`, WARNING `"⚠️"`, INFORMATION `"ℹ️"`, WAITING `"⏳"`, RUNNING `"🔄"`, SKIPPED `"⏭️"`, REFUSED `"🔒"`, NEXT_STEP `"💡"`
- `WORDS: ClassVar[Dict[LineKind, str]]`: DONE `"done"`, FAILED `"failed"`, WARNING `"warning"`, INFORMATION `"information"`, WAITING `"waiting"`, RUNNING `"running"`, SKIPPED `"skipped"`, REFUSED `"refused"`, NEXT_STEP `"next step"`
- `MARKERS: ClassVar[Dict[LineKind, str]]`: DONE `"[ok]"`, FAILED `"[x]"`, WARNING `"[!]"`, INFORMATION `"[i]"`, WAITING `"[..]"`, RUNNING `"[>]"`, SKIPPED `"[skip]"`, REFUSED `"[lock]"`, NEXT_STEP `"[next]"`
- `ROLES: ClassVar[Dict[LineKind, ThemeRole]]`: DONE SUCCESS, FAILED ERROR, WARNING WARNING, INFORMATION INFORMATION, WAITING MUTED, RUNNING RUNNING, SKIPPED MUTED, REFUSED WARNING, NEXT_STEP INFORMATION
- `COMMAND_ICONS: ClassVar[Dict[str, str]]`: `init` 🧰, `adopt` 🔍, `upgrade` ♻️, `doctor` 🩺, `uninstall` 🗑️, `interview` 🎤, `spec` 📚, `rule` 📏, `hook` 🪝, `ticket` 🎫, `board` 🗂️, `release` 🚀, `qa` 🕵️, `credentials` 🔐, `team` 👥, `config` ⚙️, `add` ♻️, `remove` ♻️, `override` ♻️, `unmanage` ♻️
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def icon(self, kind: LineKind) -> str`
- `def word(self, kind: LineKind) -> str`
- `def marker(self, kind: LineKind) -> str`
- `def role(self, kind: LineKind) -> ThemeRole`
- `def badge(self, kind: LineKind, plain: bool) -> str`: `"✅ done"` when `plain` is False, `"[ok] done"` when True.
- `def command_icon(self, command: str) -> str`: raises `SETerminalUnknownIconError` (from `hscaffold.terminal.exceptions`, a `SETerminalError(SEError)` with exit code 1) for a name not in `COMMAND_ICONS`.
- `def every_icon(self) -> List[str]`: the values of `ICONS` then of `COMMAND_ICONS`, each once, in that order.

### <a id="k13"></a>K13: Implement TerminalConsole, the one writer of the kit

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/consoles/__init__.py`
- `src/hscaffold/terminal/consoles/console.py`

**Done when:** `uv run pytest tests/terminal/consoles -n 2` passes, the child-process cases included; `uv run ruff check src/hscaffold/terminal/consoles` and `uv run ruff format --check src/hscaffold/terminal/consoles` pass; `uv run mypy src/hscaffold/terminal/consoles` passes; `uv run pytest tests/conventions tests/terminal/themes -n 2` passes.

**Brief:**

Implement `TerminalConsole`, the one object through which every command prints. It draws rich output with the theme and the icons, or plain output with ASCII markers and no escape code, wraps to the width, and never raises an encoding error.

Specifications: REQ-T09-01 criteria 9 and 10 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 criteria 1, 5 and 6 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md), D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2, 3, 5, 8 and 10.

Write `src/hscaffold/terminal/consoles/console.py` (and an empty `__init__.py`) exactly to the interface:
- In plain mode write with `write()` only, never through rich, so that no ESC or CR can appear.
- In rich mode print `rich.text.Text` objects through `renderer()`, styled by the theme's role names. Wrap with `LineWrapper` yourself, so that the line breaks are the same in both modes (`soft_wrap=True`, so that rich adds none).
- The encoding fallback is `text.encode(encoding, errors="replace").decode(encoding)` with `probe.encoding()`. In rich mode the out stream is UTF-8 by definition of `ModeProbe.is_plain`.
- `legacy_windows=False` keeps the snapshots the same on Windows when the stream is not the real console.
Follow AGENT.md in full:
- constants as `ClassVar`, logger last, and default collaborators built without a logger;
- banners, private helpers starting with `_`, sync methods only;
- Google docstrings with `Args:`/`Returns:`;
- DEBUG logs for the decisions (plain or rich, table or lines), never the printed text;
- no `print`, `Optional`/`Sequence`/`Tuple` from `typing`, import group comments, British English.
Files below `consoles/` start with `console`.

Interface (the tests and the code meet on it): Module `hscaffold.terminal.consoles.console`, `class TerminalConsole` (no base class):
- `RULE_MAX: ClassVar[int] = 80`, `TABLE_MIN_WIDTH: ClassVar[int] = 80`, `INPUT_MARKER: ClassVar[str] = "> "`, `RICH_RULE: ClassVar[str] = "─"`, `PLAIN_RULE: ClassVar[str] = "-"`
- Attributes: `probe` (ModeProbe), `palette` (ThemePalette), `icons` (ThemeIcons), `wrapper` (LineWrapper), `logger` (Logger).
- `def __init__(self, probe: Optional[ModeProbe] = None, palette: Optional[ThemePalette] = None, icons: Optional[ThemeIcons] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None) -> None`: each None means a default instance, built without passing a logger.
- `def renderer(self) -> rich.console.Console`: a rich Console on `probe.out_stream()`, built at each call:
  - `width = probe.width() or 80`;
  - `force_terminal = not plain`, `no_color = plain`, `color_system = "standard"` (None when plain);
  - `theme = palette.theme()`;
  - `highlight=False`, `markup=False`, `emoji=False`, `soft_wrap=True`;
  - `legacy_windows=False` unless the out stream is `sys.__stdout__` (then rich decides).
- `def write(self, text: str) -> None`: writes `text` and `"\n"` to `probe.out_stream()` and flushes. Each character the stream's encoding (`probe.encoding()`) cannot hold is replaced by `"?"`, so it never raises `UnicodeEncodeError`. In plain mode it never writes an ESC or a CR.
- `def header(self, command: str, title: str) -> None`:
  - rich: `f"{icons.command_icon(command)} {command}: {title}"` in the accent style, wrapped;
  - plain: `f"{command}: {title}"`, wrapped;
  - then a rule of `min(probe.width() or RULE_MAX, RULE_MAX)` characters: `RICH_RULE` in the muted style in rich mode, `PLAIN_RULE` in plain mode.
- `def line(self, kind: LineKind, text: str) -> None`: `f"{icons.badge(kind, plain)} {text}"`, wrapped to `probe.width()` with a continuation indent of the badge's cell width plus 1. In rich mode the badge is in the style of `icons.role(kind)` and the text is unstyled. Plain mode has no colour.
- `def text(self, text: str, role: Optional[ThemeRole] = None) -> None`: the text wrapped to the width, styled by `role` in rich mode.
- `def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None`: in rich mode with `probe.width()` of at least `TABLE_MIN_WIDTH`, a rich `Table` with the two headers (accent) and one row per pair. Otherwise (plain, width None or below 80), one `f"{name}: {value}"` line per row, wrapped with an indent of 2.
- `def read(self, question: str) -> Optional[str]`:
  - writes the question wrapped to the width (accent in rich mode), then `INPUT_MARKER` with no line break;
  - reads one line from `probe.in_stream()`, and returns None at the end of input (`readline() == ""`), else the line stripped of surrounding whitespace;
  - when the in stream has no file descriptor (`fileno()` raises, as for `io.StringIO`), writes the answer and `"\n"` itself, as a terminal's echo would.
It builds on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`is_plain()`, `is_interactive()`, `width() -> Optional[int]`, `encoding()`, `out_stream()`, `in_stream()`; its constructor is `ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`), on `hscaffold.terminal.themes.theme_palette.ThemePalette`, on `hscaffold.terminal.themes.theme_icons.ThemeIcons` (`badge(kind, plain)`, `role(kind)`, `command_icon(command)`), on `hscaffold.terminal.themes.enums.LineKind`/`ThemeRole`, and on `hscaffold.terminal.lines.line_wrapper.LineWrapper` (`cell_width`, `wrap(text, width, indent)`).

### <a id="k14"></a>K14: Implement the prompts: text, confirm, choice, multiple choice and non-interactive mode

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K09](#k09), [K13](#k13) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/prompts/__init__.py`
- `src/hscaffold/terminal/prompts/enums.py`
- `src/hscaffold/terminal/prompts/prompt.py`
- `src/hscaffold/terminal/prompts/prompt_text.py`
- `src/hscaffold/terminal/prompts/prompt_confirm.py`
- `src/hscaffold/terminal/prompts/choices/__init__.py`
- `src/hscaffold/terminal/prompts/choices/prompt_choice.py`
- `src/hscaffold/terminal/prompts/choices/prompt_multiple_choice.py`

**Done when:** `uv run pytest tests/terminal/prompts -n 2` passes; `uv run ruff check src/hscaffold/terminal/prompts` and `uv run ruff format --check src/hscaffold/terminal/prompts` pass; `uv run mypy src/hscaffold/terminal/prompts` passes; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement the prompts of the kit. Each has a default and a help line, refuses a value it does not offer and asks again, and in non-interactive mode never waits: it raises an error that names the option or `harness.yaml` key that answers it (exit code 2), and a confirmation returns the unattended outcome.

Specifications: REQ-T09-01 criteria 1 to 5, 9 and 10 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-02 criteria 1 to 3, 6 and 7 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 1, 6 and 7.

Write the files exactly to the interface:
- `Prompt` is a generic abstract base (`AnswerT = TypeVar("AnswerT")` at module level, the one module-level assignment allowed) whose `ask` holds the shared loop.
- `ask` is the template: the subclasses implement `_question_line` and `_parse` and never re-implement `ask`. `ConfirmPrompt` overrides `_unattended`.
- `ChoicePrompt` and `MultipleChoicePrompt` live in the sub-folder `choices/`, because `prompts/` holds five Python files (four modules and `enums.py`).
- Every refusal and help line goes through `console.line`, so that the icon and its word come from the kit.
- Log at ERROR just before each `raise`, and at INFO the outcome of `ask` (the question's `answer_from`, never the answer typed, since it may be a secret).
- Messages: use the `exception-and-log-messages` skill, one sentence per source line, with `# noqa: E501` on the first.
Follow AGENT.md in full:
- the abstract methods under "Internal Helpers Methods", starting with `_`;
- the logger last in every constructor, `Sequence`/`List`/`Optional` from `typing`, no `|`, no `Any`/`object`;
- Google docstrings with `Args:`/`Returns:`/`Raises:`;
- `ConfirmAnswer` in `prompts/enums.py`, `@unique`, members under `Attributes:`;
- `match`/`case` where you branch on it.
Every file below `prompts/` starts with `prompt` (`enums.py` exempt).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.prompts.enums`: `@unique class ConfirmAnswer(StrEnum)`: `NO = "no"`, `UNATTENDED = "unattended"`, `YES = "yes"`.

Module `hscaffold.terminal.prompts.prompt`:
- `AnswerT = TypeVar("AnswerT")`
- `class Prompt(ABC, Generic[AnswerT])`:
  - `HELP_KEY: ClassVar[str] = "?"`, `HELP_HINT: ClassVar[str] = "(? for help)"`
  - Attributes: `console` (TerminalConsole), `question` (str), `answer_from` (str: the option or `harness.yaml` key that answers it without a terminal), `help_text` (Optional[str]), `logger`.
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
  - Internal, abstract: `def _question_line(self) -> str`, and `def _parse(self, raw: str) -> Optional[AnswerT]`. None means refused: the subclass has already written its refusal with `console.line(LineKind.WARNING, ...)`.
  - Internal: `def _unattended(self) -> AnswerT`, which by default logs at ERROR and raises `SETerminalNonInteractiveError`.
  - `def ask(self) -> AnswerT`:
    1. When `not console.probe.is_interactive()`, return `self._unattended()`, with nothing written to stdout and nothing read from stdin.
    2. Loop: `raw = console.read(self._question_line())`.
       - `raw` None (end of input) raises `SETerminalNonInteractiveError`.
       - `raw == HELP_KEY` with a `help_text` writes `console.line(LineKind.INFORMATION, help_text)` and asks again.
       - Otherwise `answer = self._parse(raw)`: None asks again, and any other value is returned.
  - `SETerminalNonInteractiveError(cause, action)`: `cause` is one sentence holding the question (such as `f"No terminal to answer the question: {question}"`, ending with a full stop), and `action` holds `answer_from` verbatim (such as `f"Give the answer with {answer_from}."`). Its `exit_code` is `ExitCode.USAGE` (2).

Module `hscaffold.terminal.prompts.prompt_text`, `class TextPrompt(Prompt[str])`:
- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- Question line: `question`, then `f" [{default}]"` when there is a default, then `" (? for help)"` when there is a help line.
- `""` gives the default when there is one, else a warning line ("An answer is needed.") and the question again. Any other answer is returned as typed (already stripped).

Module `hscaffold.terminal.prompts.prompt_confirm`, `class ConfirmPrompt(Prompt[ConfirmAnswer])`:
- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: bool = True, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- Question line: `f"{question} [Y/n]"` (default True) or `f"{question} [y/N]"`, then the help hint when there is a help line.
- `y` and `yes` give `YES`, and `n` and `no` give `NO`, in any case. `""` gives the default. Anything else writes a warning line naming `y` and `n` and asks again.
- `_unattended()` returns `ConfirmAnswer.UNATTENDED` and writes and reads nothing.

Module `hscaffold.terminal.prompts.choices.prompt_choice`, `class ChoicePrompt(Prompt[str])`:
- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- Question line: `f"{question} ({'/'.join(choices)})"`, then `f" [{default}]"` when there is a default, then the help hint.
- `""` gives the default when there is one. A value equal to a choice, ignoring case, gives that choice as offered. Anything else writes a warning line holding the value typed and every allowed value, and asks again.

Module `hscaffold.terminal.prompts.choices.prompt_multiple_choice`, `class MultipleChoicePrompt(Prompt[List[str]])`:
- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], defaults: Sequence[str] = (), help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- Before each question, `console.text` of one line per choice: `f"{n}. [x] {choice}"` when it is in `defaults`, else `f"{n}. [ ] {choice}"`, with n from 1.
- Question line: `f"{question} (numbers separated by commas)"`, then `f" [{numbers of the defaults joined by ','}]"` when there are defaults, then the help hint.
- `""` gives the defaults, in offered order. Numbers separated by commas and/or spaces, each from 1 to N, give the chosen choices in offered order, each once. Anything else writes a warning line naming `f"1 to {N}"` and asks again.

The prompts build on `hscaffold.terminal.consoles.console.TerminalConsole` (`probe`, `read(question) -> Optional[str]`, `line(kind, text)`, `text(text, role=None)`), on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, `is_interactive()`), on `hscaffold.terminal.themes.enums.LineKind`, and on `hscaffold.terminal.exceptions.SETerminalNonInteractiveError`.

### <a id="k15"></a>K15: Implement the summary shown before anything is written (SummaryTable)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K13](#k13) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/summaries/__init__.py`
- `src/hscaffold/terminal/summaries/summary_table.py`

**Done when:** `uv run pytest tests/terminal/summaries -n 2` passes; `uv run ruff check src/hscaffold/terminal/summaries` and `uv run ruff format --check src/hscaffold/terminal/summaries` pass; `uv run mypy src/hscaffold/terminal/summaries` passes; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement `SummaryTable`, which lists every answer with its `harness.yaml` key and every group of files that will be written. It is a table on a wide rich terminal and a list of `name: value` lines on a narrow or plain one.

Specifications: REQ-T09-01 criterion 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-05 criteria 2 and 3 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-03 criterion 9 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2, 3 and 5.

Write `src/hscaffold/terminal/summaries/summary_table.py` (and an empty `__init__.py`) exactly to the interface. Draw only through `TerminalConsole.text` and `TerminalConsole.table`, so that the console decides between the table and the lines, and never import rich here. It writes no file and asks nothing: confirming is the command's `ConfirmPrompt`. Follow AGENT.md: constants as `ClassVar`, logger last, banners, Google docstrings, an INFO log of what `show` drew (counts only, never the values), `List`/`Tuple`/`Optional` from `typing`, import group comments. Files below `summaries/` start with `summary`.

Interface (the tests and the code meet on it): Module `hscaffold.terminal.summaries.summary_table`, `class SummaryTable` (no base class):
- `ANSWERS_TITLE: ClassVar[str] = "Answers"`, `FILES_TITLE: ClassVar[str] = "Files to write"`, `KEY_HEADERS: ClassVar[Tuple[str, str]] = ("Key", "Answer")`, `FILE_HEADERS: ClassVar[Tuple[str, str]] = ("Group", "Files")`
- Attributes: `console` (TerminalConsole), `title` (str), `answers` (List[Tuple[str, str]]), `file_groups` (List[Tuple[str, int]]), `logger`.
- `def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger] = None) -> None`
- `def answer(self, key: str, value: str) -> None`: adds one answer with its `harness.yaml` key, kept in the order added.
- `def file_group(self, name: str, count: int) -> None`: adds one group of files to write, kept in the order added.
- `def show(self) -> None`:
  1. `console.text(title, ThemeRole.ACCENT)`;
  2. `console.text(ANSWERS_TITLE, ThemeRole.ACCENT)`, then `console.table(answers, KEY_HEADERS)`;
  3. `console.text(FILES_TITLE, ThemeRole.ACCENT)`, then `console.table([(name, "1 file" when count == 1 else f"{count} files")], FILE_HEADERS)`.
  It writes no file and asks nothing.
It builds on `hscaffold.terminal.consoles.console.TerminalConsole`:
- `TerminalConsole(probe=None, palette=None, icons=None, wrapper=None, logger=None)`;
- `text(text, role=None)`;
- `table(rows, headers)`: a rich table in rich mode at 80 columns or more, else one `name: value` line per row.
It also builds on `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, on `hscaffold.terminal.themes.enums.ThemeRole` and on `hscaffold.terminal.lines.line_wrapper.LineWrapper.cell_width`.

### <a id="k16"></a>K16: Implement the progress of long steps (ProgressTracker)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K09](#k09), [K13](#k13) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/progress/__init__.py`
- `src/hscaffold/terminal/progress/enums.py`
- `src/hscaffold/terminal/progress/progress_tracker.py`

**Done when:** `uv run pytest tests/terminal/progress -n 2` passes; `uv run ruff check src/hscaffold/terminal/progress` and `uv run ruff format --check src/hscaffold/terminal/progress` pass; `uv run mypy src/hscaffold/terminal/progress` passes; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement `ProgressTracker`. In rich mode it shows each long step with its state word, a bar with a count when the total is known, and its time. In plain mode it writes one line when a step starts and one when it ends, and redraws nothing.

Specifications: REQ-T09-01 criterion 6 and its measure (at most 10 redraws a second, Proposed) (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-03 criteria 1, 5 and 6 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-05 criterion 2 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2 and 4.

Write the files exactly to the interface:
- In rich mode use `rich.progress.Progress` (or `rich.live.Live`) on `console.renderer()` with `transient=True` and `auto_refresh=False`. Refresh in `begin_step` and in `advance` only when at least 1/`REFRESH_PER_SECOND` s has passed by the injected clock, so that a scripted run is deterministic and its snapshot is stable.
- Leave the bar out and keep the `n/total unit` count when `probe.width()` is None or below 80.
- In plain mode write through `console.write` only.
- Do not name a method `start`, `stop` or `run` (the `runnable-lifecycle` convention).
- Log at ERROR before each `raise` of `SETerminalProgressError`, with a cause and an action (the `exception-and-log-messages` skill). Log at INFO the end of each step (its number and state).
Follow AGENT.md: `StepState` in `progress/enums.py`, `@unique`, members under `Attributes:`; `match`/`case` on it; constants as `ClassVar`; logger last; banners; Google docstrings with `Raises:`; `Callable`/`Dict`/`Optional` from `typing`; import group comments. Files below `progress/` start with `progress` (`enums.py` exempt).

Interface (the tests and the code meet on it): Module `hscaffold.terminal.progress.enums`: `@unique class StepState(StrEnum)`: `DONE = "done"`, `FAILED = "failed"`, `PENDING = "pending"`, `RUNNING = "running"`, `SKIPPED = "skipped"`.

Module `hscaffold.terminal.progress.progress_tracker`, `class ProgressTracker` (no base class, no `start`, `stop` or `run` method):
- `REFRESH_PER_SECOND: ClassVar[int] = 10`
- `STATE_KINDS: ClassVar[Dict[StepState, LineKind]]`: DONE to `LineKind.DONE`, FAILED to `LineKind.FAILED`, PENDING to `LineKind.WAITING`, RUNNING to `LineKind.RUNNING`, SKIPPED to `LineKind.SKIPPED`.
- `def __init__(self, console: TerminalConsole, total_steps: int, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None`: `clock` None means `time.monotonic`.
- `def begin_step(self, name: str, total: Optional[int] = None, unit: str = "files") -> None`:
  - raises `SETerminalProgressError` when a step is running, or when `total_steps` steps have already begun;
  - plain mode writes `f"step {n}/{total_steps} {name}: {icons.badge(LineKind.RUNNING, True)}"`, which is `step 1/2 Claude Code (project): [>] running`;
  - rich mode shows a transient live line with the running badge, `step n/N name`, a bar with `f"{done}/{total} {unit}"` when `total` is known (the bar left out and the count kept when the width is below 80 or None), and the elapsed time;
  - the live line is redrawn only by `begin_step` and `advance` (no refresh thread, `auto_refresh=False`), at most `REFRESH_PER_SECOND` times a second by the clock.
- `def advance(self, amount: int = 1) -> None`: raises `SETerminalProgressError` when no step is running. Writes nothing in plain mode.
- `def end_step(self, state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`:
  - raises `SETerminalProgressError` when no step is running, or for `PENDING` and `RUNNING`;
  - removes the live line (rich mode), then writes one line, wrapped with an indent of 2: `f"step {n}/{N} {name}: {badge}"`, then `f", {count} {unit}"` when `advance` was called, then `f", {detail}"` when given, then `f", {seconds:.1f} s"` (seconds by the clock since `begin_step`);
  - the badge is `icons.badge(STATE_KINDS[state], plain)`: coloured by its role in rich mode, plain text in plain mode.
It builds on:
- `hscaffold.terminal.consoles.console.TerminalConsole`: `probe`, `icons`, `palette`, `wrapper`, `renderer() -> rich.console.Console`, `write(text)`;
- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`: `is_plain()`, `width() -> Optional[int]`;
- `hscaffold.terminal.themes.enums.LineKind`;
- `hscaffold.terminal.themes.theme_icons.ThemeIcons.badge(kind, plain)`;
- `hscaffold.terminal.exceptions.SETerminalProgressError`.

### <a id="k17"></a>K17: Generate and review the 42 screen snapshots, rich and plain

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K14](#k14), [K15](#k15), [K16](#k16) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/terminal/screens/test_screen_snapshots.py`
- `tests/terminal/screens/snapshots/lines-rich-120.txt`
- `tests/terminal/screens/snapshots/lines-rich-79.txt`
- `tests/terminal/screens/snapshots/lines-rich-40.txt`
- `tests/terminal/screens/snapshots/lines-plain-120.txt`
- `tests/terminal/screens/snapshots/lines-plain-79.txt`
- `tests/terminal/screens/snapshots/lines-plain-40.txt`
- `tests/terminal/screens/snapshots/prompt-text-rich-120.txt`
- `tests/terminal/screens/snapshots/prompt-text-rich-79.txt`
- `tests/terminal/screens/snapshots/prompt-text-rich-40.txt`
- `tests/terminal/screens/snapshots/prompt-text-plain-120.txt`
- `tests/terminal/screens/snapshots/prompt-text-plain-79.txt`
- `tests/terminal/screens/snapshots/prompt-text-plain-40.txt`
- `tests/terminal/screens/snapshots/prompt-choice-rich-120.txt`
- `tests/terminal/screens/snapshots/prompt-choice-rich-79.txt`
- `tests/terminal/screens/snapshots/prompt-choice-rich-40.txt`
- `tests/terminal/screens/snapshots/prompt-choice-plain-120.txt`
- `tests/terminal/screens/snapshots/prompt-choice-plain-79.txt`
- `tests/terminal/screens/snapshots/prompt-choice-plain-40.txt`
- `tests/terminal/screens/snapshots/prompt-multiple-choice-rich-120.txt`
- `tests/terminal/screens/snapshots/prompt-multiple-choice-rich-79.txt`
- `tests/terminal/screens/snapshots/prompt-multiple-choice-rich-40.txt`
- `tests/terminal/screens/snapshots/prompt-multiple-choice-plain-120.txt`
- `tests/terminal/screens/snapshots/prompt-multiple-choice-plain-79.txt`
- `tests/terminal/screens/snapshots/prompt-multiple-choice-plain-40.txt`
- `tests/terminal/screens/snapshots/prompt-confirm-rich-120.txt`
- `tests/terminal/screens/snapshots/prompt-confirm-rich-79.txt`
- `tests/terminal/screens/snapshots/prompt-confirm-rich-40.txt`
- `tests/terminal/screens/snapshots/prompt-confirm-plain-120.txt`
- `tests/terminal/screens/snapshots/prompt-confirm-plain-79.txt`
- `tests/terminal/screens/snapshots/prompt-confirm-plain-40.txt`
- `tests/terminal/screens/snapshots/summary-rich-120.txt`
- `tests/terminal/screens/snapshots/summary-rich-79.txt`
- `tests/terminal/screens/snapshots/summary-rich-40.txt`
- `tests/terminal/screens/snapshots/summary-plain-120.txt`
- `tests/terminal/screens/snapshots/summary-plain-79.txt`
- `tests/terminal/screens/snapshots/summary-plain-40.txt`
- `tests/terminal/screens/snapshots/progress-rich-120.txt`
- `tests/terminal/screens/snapshots/progress-rich-79.txt`
- `tests/terminal/screens/snapshots/progress-rich-40.txt`
- `tests/terminal/screens/snapshots/progress-plain-120.txt`
- `tests/terminal/screens/snapshots/progress-plain-79.txt`
- `tests/terminal/screens/snapshots/progress-plain-40.txt`

**Done when:** The 42 files exist; `uv run pytest tests/terminal/screens -n 2` passes twice in a row without HSCAFFOLD_UPDATE_SNAPSHOTS; `uv run pytest tests/terminal -n 2` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Generate the 42 snapshot files of the kit's screens from the implemented kit, review each one, and leave the snapshot test green.

Specifications: REQ-T09-07 criterion 11 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), REQ-T09-04 criterion 7 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 5, 8 and 11.

Steps:
1. Run `HSCAFFOLD_UPDATE_SNAPSHOTS=1 uv run pytest tests/terminal/screens -n 2` to write the 42 files of `tests/terminal/screens/snapshots/`.
2. Read every file and check it against the screen pages' intent:
   - plain files hold no `\x1b` text and only ASCII;
   - each rich icon is followed by its word;
   - at 79 and 40 columns each line fits and no word is cut;
   - at 40 columns the summary is `name: value` lines;
   - the progress plain file is three start lines and three end lines (`[ok] done, 38 files, ...`, `[skip] skipped, no board configured, ...`);
   - the prompt files show the question, the help line, the refusal with the allowed values and the question asked again.
3. Run `uv run pytest tests/terminal/screens -n 2` again without the variable: it must pass twice in a row (deterministic).
If a snapshot shows a defect of the kit, do not edit the snapshot by hand and do not change `src/`: report it in `blocked_by`, naming the file of `src/hscaffold/terminal/` and its task (TKT-19). You may fix `tests/terminal/screens/test_screen_snapshots.py` itself if it is wrong. Snapshot names are kebab-case (D38); write them with `newline="\n"`.

Interface (the tests and the code meet on it): The snapshot test drives these classes of the kit, pinned by their own tasks:
- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None)`.
- `hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, palette=None, icons=None, wrapper=None, logger=None)`, with `header(command: str, title: str) -> None` and `line(kind: LineKind, text: str) -> None`.
- `hscaffold.terminal.themes.enums.LineKind` (DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING).
- `hscaffold.terminal.themes.theme_icons.ThemeIcons`, with `ICONS`, `WORDS` and `MARKERS: ClassVar[Dict[LineKind, str]]`.
- `hscaffold.terminal.lines.line_wrapper.LineWrapper().cell_width(text: str) -> int`.
- `hscaffold.terminal.prompts.prompt_text.TextPrompt(console, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger=None).ask() -> str`.
- `hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default: bool = True, help_text=None, logger=None).ask() -> ConfirmAnswer`.
- `hscaffold.terminal.prompts.choices.prompt_choice.ChoicePrompt(console, question, answer_from, choices: Sequence[str], default: Optional[str] = None, help_text=None, logger=None).ask() -> str`.
- `hscaffold.terminal.prompts.choices.prompt_multiple_choice.MultipleChoicePrompt(console, question, answer_from, choices: Sequence[str], defaults: Sequence[str] = (), help_text=None, logger=None).ask() -> List[str]`.
- `hscaffold.terminal.summaries.summary_table.SummaryTable(console, title: str, logger=None)`, with `answer(key: str, value: str) -> None`, `file_group(name: str, count: int) -> None` and `show() -> None`.
- `hscaffold.terminal.progress.progress_tracker.ProgressTracker(console, total_steps: int, clock: Optional[Callable[[], float]] = None, logger=None)`, with `begin_step(name: str, total: Optional[int] = None, unit: str = "files") -> None`, `advance(amount: int = 1) -> None` and `end_step(state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`.
- `hscaffold.terminal.progress.enums.StepState` (DONE, FAILED, PENDING, RUNNING, SKIPPED).
Snapshot files: `tests/terminal/screens/snapshots/<screen>-<mode>-<width>.txt`, where screen is one of `lines`, `prompt-text`, `prompt-choice`, `prompt-multiple-choice`, `prompt-confirm`, `summary` and `progress`, mode is `rich` or `plain`, and width is `120`, `79` or `40`. ESC is stored as the four characters `\x1b` and CR as `\r`. They are regenerated only with `HSCAFFOLD_UPDATE_SNAPSHOTS=1`.

### <a id="k18"></a>K18: Update the terminal README, its graph and the package README

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/README.md`
- `src/hscaffold/terminal/.graphify/graph.svg`
- `src/hscaffold/terminal/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/terminal` prints nothing; the graph files of src/hscaffold/terminal/.graphify/ are redrawn from the new code.

**Brief:**

Document the terminal kit that T0.09 adds, in the README of `src/hscaffold/terminal/`, and redraw its graph. Then update the prose of the package README above it, but not that README's graph: `src/hscaffold/` is a container folder, whose graph `ticket_tree.py integrate` redraws (TKT-29).

Specifications: REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-02 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md), D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md), the T9 capability (docs/specs/03-technical/t09-terminal-experience/README.md) and the repository layout (docs/specs/03-technical/repository-layout.md).

Work:
- `src/hscaffold/terminal/README.md`: keep the shape of the `readme` skill (`.claude/skills/readme/`) and of the current page.
  - Update the Status note: T0.09 delivered the kit.
  - Add the Overview rows and the Business logic bullets: rich or plain mode and what triggers plain, non-interactive mode and exit code 2, one theme and one icon set with their ASCII markers, narrow terminals down to 40 columns, the ASCII fallback for a non-UTF-8 encoding.
  - Extend the Mermaid diagram with ModeProbe, TerminalConsole, ThemePalette/ThemeIcons, LineWrapper, the prompts, SummaryTable and ProgressTracker.
  - Add the How it works steps, and the Structure tree of the new sub-folders: `exceptions/`, `modes/`, `themes/`, `lines/`, `consoles/`, `prompts/` with `choices/`, `summaries/` and `progress/`.
  - In Usage, add a short Python example of a command using the console, a prompt and the tracker.
  - In Testing, cover `tests/terminal` and how to regenerate the snapshots (`HSCAFFOLD_UPDATE_SNAPSHOTS=1`).
  - Add the related specifications.
  - Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/terminal` and update the Code graph prose.
- `src/hscaffold/README.md`: update the Status note, the `terminal/` line of the Structure tree and the mention of the kit, with its prose only. Do not touch `src/hscaffold/.graphify/`.
Write plain British English, no em dash, and state only what the code and the specifications state (TKT-8).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: terminal error family and mode detection (ModeProbe)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/exceptions/test_terminal_errors.py",
      "tests/terminal/modes/test_mode_probe.py"
    ],
    "brief": "Write the tests, before the code, for the terminal kit's error family and for `ModeProbe`, the detection of rich, plain and non-interactive mode and of the width.\n\nSpecifications: REQ-T09-02 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 1, 2, 3, 10.\n\nFiles:\n- `tests/terminal/exceptions/test_terminal_errors.py`, class `TestTerminalErrors`: each of the four exceptions subclasses `SETerminalError`, which subclasses `hscaffold.exceptions.SEError`. `SETerminalNonInteractiveError(\"cause.\", \"action.\").exit_code == ExitCode.USAGE` (2). The other three keep `ExitCode.FAILURE`. `cause` and `action` are kept, and all four are importable from `hscaffold.terminal.exceptions`, whose `__all__` is sorted.\n- `tests/terminal/modes/test_mode_probe.py`, class `TestModeProbe`. Always pass `environment` explicitly as a dict, so that the runner's `CI` or `NO_COLOR` never leaks in. Build a terminal stream as `stream = io.StringIO()` then `monkeypatch.setattr(stream, \"isatty\", lambda: True)`, and a non-UTF-8 one as `io.TextIOWrapper(io.BytesIO(), encoding=\"cp1252\")` (or `\"ascii\"`), with `isatty` patched the same way where a terminal is needed. Cover:\n  - rich mode: stdin and stdout terminals, UTF-8, `TERM=xterm-256color`, so `is_plain()` is False and `is_interactive()` is True;\n  - `is_plain()` is True for each trigger: stdout not a terminal, `NO_COLOR=\"1\"`, `TERM=\"dumb\"` (and `\" DUMB \"`), `plain=True`, `non_interactive=True`, `CI=\"true\"`, stdin not a terminal, and encodings cp1252 and ascii;\n  - `NO_COLOR=\"\"` and `CI=\"\"` (empty) change nothing;\n  - `is_interactive()` is False with `non_interactive=True`, with `CI` non-empty, with stdin not a terminal, and with a closed stdin;\n  - `encoding()` gives `\"utf-8\"` for `io.StringIO` (no encoding) and for a `utf-8`/`UTF8` wrapper, and `\"cp1252\"` for cp1252;\n  - `width()` is None when stdout is not a terminal (even with `COLUMNS=\"120\"`), gives `COLUMNS` (120, 79, 40) on a terminal stream, is None for `COLUMNS=\"39\"` and for `COLUMNS=\"abc\"` on a StringIO terminal (fileno fails), and is read again at each call (change the dict between two calls: resize);\n  - with stdout/stdin left None, `out_stream()` is `sys.stdout` at call time (use capsys: `out_stream() is sys.stdout`);\n  - on Linux and macOS only (`pytest.mark.skipif(sys.platform == \"win32\", ...)`): a real pseudo-terminal from `pty.openpty()`, opened as text streams for stdin and stdout, makes `is_interactive()` True and `is_plain()` False with a clean environment `{\"TERM\": \"xterm\"}`. Close the descriptors.\n\nRules: AGENT.md, Tests: no `__init__.py`, one `Test<Subject>` class per file, sentence names, `pytest.mark.parametrize` for the cases of one behaviour, no `unittest.mock`, the specific exception in `pytest.raises`. The imports of `hscaffold.terminal.exceptions` and `hscaffold.terminal.modes.mode_probe` fail until K09 and K10 write them: that collection error is the one expected (TKT-4). Every other check must pass, and `tests/conventions` must stay green on your files.\n\nInterface (the tests and the code meet on it): Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).\nFile `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):\n- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).\n- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.\n- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.\nAll are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.\n\nModule `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):\n- `NO_COLOR_VARIABLE: ClassVar[str] = \"NO_COLOR\"`, `TERM_VARIABLE: ClassVar[str] = \"TERM\"`, `DUMB_TERM: ClassVar[str] = \"dumb\"`, `CI_VARIABLE: ClassVar[str] = \"CI\"`, `COLUMNS_VARIABLE: ClassVar[str] = \"COLUMNS\"`, `WIDTH_MIN: ClassVar[int] = 40`\n- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.\n- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.\n- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.\n- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`\"utf-8\"`, `\"cp1252\"`, `\"ascii\"`), and `\"utf-8\"` when the stream has none (`io.StringIO`) or the name is unknown.\n- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.\n- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `\"dumb\"`, or when `encoding() != \"utf-8\"`. Else False.\n- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.",
    "done_when": "`uv run ruff check tests/terminal/exceptions tests/terminal/modes` and `uv run ruff format --check` on both files pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/exceptions tests/terminal/modes -n 2` fails only with ModuleNotFoundError for hscaffold.terminal.exceptions / hscaffold.terminal.modes.",
    "interface": "Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).\nFile `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):\n- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).\n- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.\n- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.\nAll are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.\n\nModule `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):\n- `NO_COLOR_VARIABLE: ClassVar[str] = \"NO_COLOR\"`, `TERM_VARIABLE: ClassVar[str] = \"TERM\"`, `DUMB_TERM: ClassVar[str] = \"dumb\"`, `CI_VARIABLE: ClassVar[str] = \"CI\"`, `COLUMNS_VARIABLE: ClassVar[str] = \"COLUMNS\"`, `WIDTH_MIN: ClassVar[int] = 40`\n- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.\n- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.\n- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.\n- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`\"utf-8\"`, `\"cp1252\"`, `\"ascii\"`), and `\"utf-8\"` when the stream has none (`io.StringIO`) or the name is unknown.\n- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.\n- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `\"dumb\"`, or when `encoding() != \"utf-8\"`. Else False.\n- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: theme palette, icon set, their enums and the theme-ownership scan",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/themes/test_theme_palette.py",
      "tests/terminal/themes/test_theme_icons.py",
      "tests/terminal/themes/test_enums.py",
      "tests/terminal/themes/test_theme_ownership.py"
    ],
    "brief": "Write the tests, before the code, for the colour theme and the icon set of the kit, and for the rule that they exist only in `src/hscaffold/terminal/`.\n\nSpecifications: REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), REQ-T09-03 criterion 10 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md), D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 8 and 9.\n\nFiles:\n- `tests/terminal/themes/test_enums.py`, one class `TestEnums`: the members and values of `LineKind` and `ThemeRole` exactly as pinned, every value kebab-case (no underscore), and each enum `@unique`.\n- `tests/terminal/themes/test_theme_palette.py`, class `TestThemePalette`:\n  - `style()` of each role is the pinned style;\n  - each style's colour words are among `BASE_COLOURS`, which holds exactly the 16 base ANSI names;\n  - every role has a style;\n  - the seven colours are distinct but for `bold` (no two roles share a colour);\n  - `theme()` is a `rich.theme.Theme` whose `styles` hold one entry per role value.\n- `tests/terminal/themes/test_theme_icons.py`, class `TestThemeIcons`:\n  - for each `LineKind`, `icon`, `word`, `marker` and `role` give the pinned values, and every kind has all four;\n  - `badge(kind, plain=False) == f\"{icon} {word}\"` and `badge(kind, plain=True) == f\"{marker} {word}\"`;\n  - a plain badge is ASCII only;\n  - a rich badge always holds its word;\n  - every marker is distinct;\n  - `command_icon` gives the 20 pinned command icons;\n  - `command_icon(\"nope\")` raises `SETerminalUnknownIconError` with exit code 1;\n  - `every_icon()` holds every value of `ICONS` and `COMMAND_ICONS`, once each.\n- `tests/terminal/themes/test_theme_ownership.py`, class `TestThemeOwnership`. Use `ast` on every `*.py` of `src/hscaffold/` except `src/hscaffold/terminal/`, and check that no string constant holds any of:\n  - `\"\\x1b\"` (also written `\\033`, which is the same character once parsed);\n  - any string of `ThemeIcons().every_icon()`;\n  - any value of `ThemeIcons.MARKERS`;\n  - a rich colour tag matching `\\[/?(bold|dim|italic|underline|reverse|(bright_)?(black|red|green|yellow|blue|magenta|cyan|white))\\b`.\n  Also check that no module imports `rich` there (`import rich...` or `from rich...`). Keep the scan in a private method that takes a root folder, and add one test that runs it on a `tmp_path` tree holding a file with `\"✅\"` and a file with `import rich.console`, and finds both, so that the scan is proven to bite. The test must pass on today's repository: `commands/` uses Typer and imports no rich.\n\nRules: AGENT.md, Tests (no `__init__.py`, one class per file, sentence names, parametrize, no mocks, `encoding=\"utf-8\"` when reading files). The imports of `hscaffold.terminal.themes...` fail until K11 writes them: that is the one expected collection error (TKT-4).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.themes.enums` (sorted by name, each `@unique`, members listed under `Attributes:`):\n- `class LineKind(StrEnum)`: `DONE = \"done\"`, `FAILED = \"failed\"`, `INFORMATION = \"information\"`, `NEXT_STEP = \"next-step\"`, `REFUSED = \"refused\"`, `RUNNING = \"running\"`, `SKIPPED = \"skipped\"`, `WAITING = \"waiting\"`, `WARNING = \"warning\"`\n- `class ThemeRole(StrEnum)`: `ACCENT = \"accent\"`, `ERROR = \"error\"`, `INFORMATION = \"information\"`, `MUTED = \"muted\"`, `RUNNING = \"running\"`, `SUCCESS = \"success\"`, `WARNING = \"warning\"`\n\nModule `hscaffold.terminal.themes.theme_palette`, `class ThemePalette`:\n- `STYLES: ClassVar[Dict[ThemeRole, str]] = {SUCCESS: \"green\", WARNING: \"yellow\", ERROR: \"red\", INFORMATION: \"cyan\", RUNNING: \"blue\", MUTED: \"bright_black\", ACCENT: \"bold\"}`\n- `BASE_COLOURS: ClassVar[FrozenSet[str]]`: the 16 base ANSI colour names of rich: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white` and `bright_black` ... `bright_white`.\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def style(self, role: ThemeRole) -> str`\n- `def theme(self) -> rich.theme.Theme`: one style per role, named by the role's value (`\"success\"`, `\"muted\"`...).\n\nModule `hscaffold.terminal.themes.theme_icons`, `class ThemeIcons`:\n- `ICONS: ClassVar[Dict[LineKind, str]]`: DONE `\"✅\"`, FAILED `\"❌\"`, WARNING `\"⚠️\"`, INFORMATION `\"ℹ️\"`, WAITING `\"⏳\"`, RUNNING `\"🔄\"`, SKIPPED `\"⏭️\"`, REFUSED `\"🔒\"`, NEXT_STEP `\"💡\"`\n- `WORDS: ClassVar[Dict[LineKind, str]]`: DONE `\"done\"`, FAILED `\"failed\"`, WARNING `\"warning\"`, INFORMATION `\"information\"`, WAITING `\"waiting\"`, RUNNING `\"running\"`, SKIPPED `\"skipped\"`, REFUSED `\"refused\"`, NEXT_STEP `\"next step\"`\n- `MARKERS: ClassVar[Dict[LineKind, str]]`: DONE `\"[ok]\"`, FAILED `\"[x]\"`, WARNING `\"[!]\"`, INFORMATION `\"[i]\"`, WAITING `\"[..]\"`, RUNNING `\"[>]\"`, SKIPPED `\"[skip]\"`, REFUSED `\"[lock]\"`, NEXT_STEP `\"[next]\"`\n- `ROLES: ClassVar[Dict[LineKind, ThemeRole]]`: DONE SUCCESS, FAILED ERROR, WARNING WARNING, INFORMATION INFORMATION, WAITING MUTED, RUNNING RUNNING, SKIPPED MUTED, REFUSED WARNING, NEXT_STEP INFORMATION\n- `COMMAND_ICONS: ClassVar[Dict[str, str]]`: `init` 🧰, `adopt` 🔍, `upgrade` ♻️, `doctor` 🩺, `uninstall` 🗑️, `interview` 🎤, `spec` 📚, `rule` 📏, `hook` 🪝, `ticket` 🎫, `board` 🗂️, `release` 🚀, `qa` 🕵️, `credentials` 🔐, `team` 👥, `config` ⚙️, `add` ♻️, `remove` ♻️, `override` ♻️, `unmanage` ♻️\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def icon(self, kind: LineKind) -> str`\n- `def word(self, kind: LineKind) -> str`\n- `def marker(self, kind: LineKind) -> str`\n- `def role(self, kind: LineKind) -> ThemeRole`\n- `def badge(self, kind: LineKind, plain: bool) -> str`: `\"✅ done\"` when `plain` is False, `\"[ok] done\"` when True.\n- `def command_icon(self, command: str) -> str`: raises `SETerminalUnknownIconError` (from `hscaffold.terminal.exceptions`, a `SETerminalError(SEError)` with exit code 1) for a name not in `COMMAND_ICONS`.\n- `def every_icon(self) -> List[str]`: the values of `ICONS` then of `COMMAND_ICONS`, each once, in that order.",
    "done_when": "`uv run ruff check tests/terminal/themes` and `uv run ruff format --check tests/terminal/themes` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/themes -n 2` fails only with ModuleNotFoundError for hscaffold.terminal.themes.",
    "interface": "Module `hscaffold.terminal.themes.enums` (sorted by name, each `@unique`, members listed under `Attributes:`):\n- `class LineKind(StrEnum)`: `DONE = \"done\"`, `FAILED = \"failed\"`, `INFORMATION = \"information\"`, `NEXT_STEP = \"next-step\"`, `REFUSED = \"refused\"`, `RUNNING = \"running\"`, `SKIPPED = \"skipped\"`, `WAITING = \"waiting\"`, `WARNING = \"warning\"`\n- `class ThemeRole(StrEnum)`: `ACCENT = \"accent\"`, `ERROR = \"error\"`, `INFORMATION = \"information\"`, `MUTED = \"muted\"`, `RUNNING = \"running\"`, `SUCCESS = \"success\"`, `WARNING = \"warning\"`\n\nModule `hscaffold.terminal.themes.theme_palette`, `class ThemePalette`:\n- `STYLES: ClassVar[Dict[ThemeRole, str]] = {SUCCESS: \"green\", WARNING: \"yellow\", ERROR: \"red\", INFORMATION: \"cyan\", RUNNING: \"blue\", MUTED: \"bright_black\", ACCENT: \"bold\"}`\n- `BASE_COLOURS: ClassVar[FrozenSet[str]]`: the 16 base ANSI colour names of rich: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white` and `bright_black` ... `bright_white`.\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def style(self, role: ThemeRole) -> str`\n- `def theme(self) -> rich.theme.Theme`: one style per role, named by the role's value (`\"success\"`, `\"muted\"`...).\n\nModule `hscaffold.terminal.themes.theme_icons`, `class ThemeIcons`:\n- `ICONS: ClassVar[Dict[LineKind, str]]`: DONE `\"✅\"`, FAILED `\"❌\"`, WARNING `\"⚠️\"`, INFORMATION `\"ℹ️\"`, WAITING `\"⏳\"`, RUNNING `\"🔄\"`, SKIPPED `\"⏭️\"`, REFUSED `\"🔒\"`, NEXT_STEP `\"💡\"`\n- `WORDS: ClassVar[Dict[LineKind, str]]`: DONE `\"done\"`, FAILED `\"failed\"`, WARNING `\"warning\"`, INFORMATION `\"information\"`, WAITING `\"waiting\"`, RUNNING `\"running\"`, SKIPPED `\"skipped\"`, REFUSED `\"refused\"`, NEXT_STEP `\"next step\"`\n- `MARKERS: ClassVar[Dict[LineKind, str]]`: DONE `\"[ok]\"`, FAILED `\"[x]\"`, WARNING `\"[!]\"`, INFORMATION `\"[i]\"`, WAITING `\"[..]\"`, RUNNING `\"[>]\"`, SKIPPED `\"[skip]\"`, REFUSED `\"[lock]\"`, NEXT_STEP `\"[next]\"`\n- `ROLES: ClassVar[Dict[LineKind, ThemeRole]]`: DONE SUCCESS, FAILED ERROR, WARNING WARNING, INFORMATION INFORMATION, WAITING MUTED, RUNNING RUNNING, SKIPPED MUTED, REFUSED WARNING, NEXT_STEP INFORMATION\n- `COMMAND_ICONS: ClassVar[Dict[str, str]]`: `init` 🧰, `adopt` 🔍, `upgrade` ♻️, `doctor` 🩺, `uninstall` 🗑️, `interview` 🎤, `spec` 📚, `rule` 📏, `hook` 🪝, `ticket` 🎫, `board` 🗂️, `release` 🚀, `qa` 🕵️, `credentials` 🔐, `team` 👥, `config` ⚙️, `add` ♻️, `remove` ♻️, `override` ♻️, `unmanage` ♻️\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def icon(self, kind: LineKind) -> str`\n- `def word(self, kind: LineKind) -> str`\n- `def marker(self, kind: LineKind) -> str`\n- `def role(self, kind: LineKind) -> ThemeRole`\n- `def badge(self, kind: LineKind, plain: bool) -> str`: `\"✅ done\"` when `plain` is False, `\"[ok] done\"` when True.\n- `def command_icon(self, command: str) -> str`: raises `SETerminalUnknownIconError` (from `hscaffold.terminal.exceptions`, a `SETerminalError(SEError)` with exit code 1) for a name not in `COMMAND_ICONS`.\n- `def every_icon(self) -> List[str]`: the values of `ICONS` then of `COMMAND_ICONS`, each once, in that order.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: line wrapping for narrow terminals (LineWrapper)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/lines/test_line_wrapper.py"
    ],
    "brief": "Write the tests, before the code, for `LineWrapper`, which wraps text for narrow terminals without cutting a word and counts icons and wide letters as two columns.\n\nSpecifications: REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 criterion 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criterion 5.\n\nFile `tests/terminal/lines/test_line_wrapper.py`, class `TestLineWrapper`. Cover:\n- `cell_width`: `\"abc\"` is 3, `\"✅\"` is 2, `\"⚠️\"` (U+26A0 U+FE0F) is 2, `\"ℹ️\"` is 2, `\"日本\"` is 4, `\"\"` is 0, and `\"✅ done\"` is 7;\n- `wrap` of a fixed sentence of about 150 characters at widths 120, 79, 60 and 40 (parametrize): every line has `cell_width <= width`; joining the lines with single spaces (indents stripped) gives back the words in order, each whole; no line ends with a space;\n- `indent=4`: the second and later lines start with 4 spaces and still fit the width;\n- a path longer than the width (`/home/someone/projects/a-very-long-folder-name/with/many/parts/harness.yaml` at 40) comes out whole, on a line of its own;\n- `width=None` returns the source lines unchanged, even a 200-character one;\n- `\"\"` gives `[\"\"]`;\n- `\"a\\n\\nb\"` keeps its empty line;\n- a line holding an icon and its word (`\"⚠️ warning Some text ...\"`) wraps with the icon never alone at the end of a line, and with icons counted as two columns.\n\nRules: AGENT.md, Tests (no `__init__.py`, one class, sentence names, parametrize, no mocks). The import of `hscaffold.terminal.lines.line_wrapper` fails until K12 writes it: the one expected collection error (TKT-4).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.lines.line_wrapper`, `class LineWrapper` (no base class):\n- `VARIATION_SELECTOR: ClassVar[str] = \"️\"`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def cell_width(self, text: str) -> int`: the columns the text takes. Each character counts as `rich.cells.cell_len` counts it (East Asian wide letters and wide emoji count 2), U+FE0F counts 0 and makes the character just before it count 2. No ANSI escape sequence is expected in the input.\n- `def wrap(self, text: str, width: Optional[int], indent: int = 0) -> List[str]`:\n  - splits `text` on `\"\\n\"` first; each source line is wrapped on its own, and an empty source line stays `\"\"`;\n  - `width` None returns the source lines unchanged (no wrapping added);\n  - otherwise greedy word wrap on spaces: no returned line has `cell_width > width`, but a word wider than the room left goes on a line of its own, whole, never cut (a path, a URL, a command);\n  - the second and later lines of one source line start with `indent` spaces, counted in the width;\n  - no line ends with a space;\n  - never returns an empty list (`\"\"` gives `[\"\"]`).",
    "done_when": "`uv run ruff check tests/terminal/lines` and `uv run ruff format --check tests/terminal/lines` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/lines -n 2` fails only with ModuleNotFoundError for hscaffold.terminal.lines.",
    "interface": "Module `hscaffold.terminal.lines.line_wrapper`, `class LineWrapper` (no base class):\n- `VARIATION_SELECTOR: ClassVar[str] = \"️\"`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def cell_width(self, text: str) -> int`: the columns the text takes. Each character counts as `rich.cells.cell_len` counts it (East Asian wide letters and wide emoji count 2), U+FE0F counts 0 and makes the character just before it count 2. No ANSI escape sequence is expected in the input.\n- `def wrap(self, text: str, width: Optional[int], indent: int = 0) -> List[str]`:\n  - splits `text` on `\"\\n\"` first; each source line is wrapped on its own, and an empty source line stays `\"\"`;\n  - `width` None returns the source lines unchanged (no wrapping added);\n  - otherwise greedy word wrap on spaces: no returned line has `cell_width > width`, but a word wider than the room left goes on a line of its own, whole, never cut (a path, a URL, a command);\n  - the second and later lines of one source line start with `indent` spaces, counted in the width;\n  - no line ends with a space;\n  - never returns an empty list (`\"\"` gives `[\"\"]`).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: TerminalConsole, rich and plain writing, encodings and piped commands",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/consoles/test_console.py",
      "tests/terminal/consoles/test_console_output.py",
      "tests/terminal/consoles/conftest.py"
    ],
    "brief": "Write the tests, before the code, for `TerminalConsole`, the one writer every command prints through, and for the bytes a piped command writes.\n\nSpecifications: REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2, 3, 5, 8 and 10.\n\nFiles:\n- `tests/terminal/consoles/conftest.py`: fixtures that build a `TerminalConsole` on a `ModeProbe` with an explicit environment dict. A terminal stream is `io.StringIO()` with `monkeypatch.setattr(stream, \"isatty\", lambda: True)` for stdout and stdin. Provide a rich console at a given width (`{\"TERM\": \"xterm-256color\", \"COLUMNS\": \"<w>\"}`), a `NO_COLOR` console, and a piped one (stdout not a terminal).\n- `tests/terminal/consoles/test_console.py`, class `TestConsole`:\n  - rich `line(LineKind.DONE, ...)` holds `\"✅ done\"` and an ESC colour code;\n  - every rich line kind holds its word right after its icon;\n  - plain and `NO_COLOR` output holds `\"[ok] done\"`, no `\\x1b`, no `\\r`, and is ASCII only for ASCII text;\n  - `NO_COLOR` keeps the same lines as piped plain output (layout kept);\n  - `header(\"init\", ...)`: rich starts with `\"🧰 init: \"` and a rule of `─`, while plain starts with `\"init: \"` and a rule of `-`. The rule is 80 long at 120 columns and 40 long at 40 columns;\n  - at 40 columns every line of `header`, `line`, `text` and `table` output (ANSI stripped with `re.sub(r\"\\x1b\\[[0-9;?]*[A-Za-z]\", \"\", out)`) has `LineWrapper().cell_width <= 40`, and no word is cut;\n  - `table` at 120 columns in rich mode is a table, and at 79 and 40 columns or in plain mode is one `name: value` line per row;\n  - `write` on `io.TextIOWrapper(io.BytesIO(), encoding=\"ascii\")` of `\"C:\\\\Users\\\\Zoë\\\\projet\"` raises nothing and writes `\"C:\\\\Users\\\\Zo?\\\\projet\"`;\n  - on cp1252, `\"Zoë\"` is kept, and an emoji becomes `\"?\"` (or is never written, since the console is plain there);\n  - `read` returns the stripped line, returns None at end of input, writes the question then `\"> \"`, and echoes the answer and a newline when stdin is an `io.StringIO`;\n  - a path with spaces and backslashes is printed as given.\n- `tests/terminal/consoles/test_console_output.py`, class `TestConsoleOutput`: child processes with `subprocess.run([sys.executable, \"-c\", script], capture_output=True, timeout=60, env=...)`, the env being `os.environ` without `NO_COLOR`, `CI`, `TERM`, `PYTHONIOENCODING`, plus the case's variables. Cases:\n  - (a) the script builds `TerminalConsole()` and writes a header, every `LineKind` line and a path holding `Zoë`; with stdout piped, then with `NO_COLOR=1`, then with `PYTHONIOENCODING=ascii` and `PYTHONIOENCODING=cp1252`: return code 0, no `b\"\\x1b\"`, no `b\"\\r\"` not followed by `b\"\\n\"`, `b\"[ok] done\"` present, and with ascii every byte below 0x80;\n  - (b) `[sys.executable, \"-c\", \"from hscaffold.commands.hscaffold_command import HscaffoldCommand; HscaffoldCommand.main()\", \"--help\"]` and `\"--version\"` with stdout piped, then with `NO_COLOR=1` and `TERM=dumb`: return code 0, no ESC byte and no lone CR on stdout.\n\nRules: AGENT.md, Tests (no `__init__.py`, one class per file, sentence names, parametrize, no `unittest.mock`; monkeypatch is fine). The imports of `hscaffold.terminal.consoles...` fail until K13 writes them: the one expected collection error (TKT-4).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.consoles.console`, `class TerminalConsole` (no base class):\n- `RULE_MAX: ClassVar[int] = 80`, `TABLE_MIN_WIDTH: ClassVar[int] = 80`, `INPUT_MARKER: ClassVar[str] = \"> \"`, `RICH_RULE: ClassVar[str] = \"─\"`, `PLAIN_RULE: ClassVar[str] = \"-\"`\n- Attributes: `probe` (ModeProbe), `palette` (ThemePalette), `icons` (ThemeIcons), `wrapper` (LineWrapper), `logger` (Logger).\n- `def __init__(self, probe: Optional[ModeProbe] = None, palette: Optional[ThemePalette] = None, icons: Optional[ThemeIcons] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None) -> None`: each None means a default instance, built without passing a logger.\n- `def renderer(self) -> rich.console.Console`: a rich Console on `probe.out_stream()`, built at each call:\n  - `width = probe.width() or 80`;\n  - `force_terminal = not plain`, `no_color = plain`, `color_system = \"standard\"` (None when plain);\n  - `theme = palette.theme()`;\n  - `highlight=False`, `markup=False`, `emoji=False`, `soft_wrap=True`;\n  - `legacy_windows=False` unless the out stream is `sys.__stdout__` (then rich decides).\n- `def write(self, text: str) -> None`: writes `text` and `\"\\n\"` to `probe.out_stream()` and flushes. Each character the stream's encoding (`probe.encoding()`) cannot hold is replaced by `\"?\"`, so it never raises `UnicodeEncodeError`. In plain mode it never writes an ESC or a CR.\n- `def header(self, command: str, title: str) -> None`:\n  - rich: `f\"{icons.command_icon(command)} {command}: {title}\"` in the accent style, wrapped;\n  - plain: `f\"{command}: {title}\"`, wrapped;\n  - then a rule of `min(probe.width() or RULE_MAX, RULE_MAX)` characters: `RICH_RULE` in the muted style in rich mode, `PLAIN_RULE` in plain mode.\n- `def line(self, kind: LineKind, text: str) -> None`: `f\"{icons.badge(kind, plain)} {text}\"`, wrapped to `probe.width()` with a continuation indent of the badge's cell width plus 1. In rich mode the badge is in the style of `icons.role(kind)` and the text is unstyled. Plain mode has no colour.\n- `def text(self, text: str, role: Optional[ThemeRole] = None) -> None`: the text wrapped to the width, styled by `role` in rich mode.\n- `def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None`: in rich mode with `probe.width()` of at least `TABLE_MIN_WIDTH`, a rich `Table` with the two headers (accent) and one row per pair. Otherwise (plain, width None or below 80), one `f\"{name}: {value}\"` line per row, wrapped with an indent of 2.\n- `def read(self, question: str) -> Optional[str]`:\n  - writes the question wrapped to the width (accent in rich mode), then `INPUT_MARKER` with no line break;\n  - reads one line from `probe.in_stream()`, and returns None at the end of input (`readline() == \"\"`), else the line stripped of surrounding whitespace;\n  - when the in stream has no file descriptor (`fileno()` raises, as for `io.StringIO`), writes the answer and `\"\\n\"` itself, as a terminal's echo would.\nIt builds on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`is_plain()`, `is_interactive()`, `width() -> Optional[int]`, `encoding()`, `out_stream()`, `in_stream()`; its constructor is `ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`), on `hscaffold.terminal.themes.theme_palette.ThemePalette`, on `hscaffold.terminal.themes.theme_icons.ThemeIcons` (`badge(kind, plain)`, `role(kind)`, `command_icon(command)`), on `hscaffold.terminal.themes.enums.LineKind`/`ThemeRole`, and on `hscaffold.terminal.lines.line_wrapper.LineWrapper` (`cell_width`, `wrap(text, width, indent)`).",
    "done_when": "`uv run ruff check tests/terminal/consoles` and `uv run ruff format --check tests/terminal/consoles` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/consoles -n 2` fails only with ModuleNotFoundError for the kit's modules (the --help/--version cases may already pass).",
    "interface": "Module `hscaffold.terminal.consoles.console`, `class TerminalConsole` (no base class):\n- `RULE_MAX: ClassVar[int] = 80`, `TABLE_MIN_WIDTH: ClassVar[int] = 80`, `INPUT_MARKER: ClassVar[str] = \"> \"`, `RICH_RULE: ClassVar[str] = \"─\"`, `PLAIN_RULE: ClassVar[str] = \"-\"`\n- Attributes: `probe` (ModeProbe), `palette` (ThemePalette), `icons` (ThemeIcons), `wrapper` (LineWrapper), `logger` (Logger).\n- `def __init__(self, probe: Optional[ModeProbe] = None, palette: Optional[ThemePalette] = None, icons: Optional[ThemeIcons] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None) -> None`: each None means a default instance, built without passing a logger.\n- `def renderer(self) -> rich.console.Console`: a rich Console on `probe.out_stream()`, built at each call:\n  - `width = probe.width() or 80`;\n  - `force_terminal = not plain`, `no_color = plain`, `color_system = \"standard\"` (None when plain);\n  - `theme = palette.theme()`;\n  - `highlight=False`, `markup=False`, `emoji=False`, `soft_wrap=True`;\n  - `legacy_windows=False` unless the out stream is `sys.__stdout__` (then rich decides).\n- `def write(self, text: str) -> None`: writes `text` and `\"\\n\"` to `probe.out_stream()` and flushes. Each character the stream's encoding (`probe.encoding()`) cannot hold is replaced by `\"?\"`, so it never raises `UnicodeEncodeError`. In plain mode it never writes an ESC or a CR.\n- `def header(self, command: str, title: str) -> None`:\n  - rich: `f\"{icons.command_icon(command)} {command}: {title}\"` in the accent style, wrapped;\n  - plain: `f\"{command}: {title}\"`, wrapped;\n  - then a rule of `min(probe.width() or RULE_MAX, RULE_MAX)` characters: `RICH_RULE` in the muted style in rich mode, `PLAIN_RULE` in plain mode.\n- `def line(self, kind: LineKind, text: str) -> None`: `f\"{icons.badge(kind, plain)} {text}\"`, wrapped to `probe.width()` with a continuation indent of the badge's cell width plus 1. In rich mode the badge is in the style of `icons.role(kind)` and the text is unstyled. Plain mode has no colour.\n- `def text(self, text: str, role: Optional[ThemeRole] = None) -> None`: the text wrapped to the width, styled by `role` in rich mode.\n- `def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None`: in rich mode with `probe.width()` of at least `TABLE_MIN_WIDTH`, a rich `Table` with the two headers (accent) and one row per pair. Otherwise (plain, width None or below 80), one `f\"{name}: {value}\"` line per row, wrapped with an indent of 2.\n- `def read(self, question: str) -> Optional[str]`:\n  - writes the question wrapped to the width (accent in rich mode), then `INPUT_MARKER` with no line break;\n  - reads one line from `probe.in_stream()`, and returns None at the end of input (`readline() == \"\"`), else the line stripped of surrounding whitespace;\n  - when the in stream has no file descriptor (`fileno()` raises, as for `io.StringIO`), writes the answer and `\"\\n\"` itself, as a terminal's echo would.\nIt builds on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`is_plain()`, `is_interactive()`, `width() -> Optional[int]`, `encoding()`, `out_stream()`, `in_stream()`; its constructor is `ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`), on `hscaffold.terminal.themes.theme_palette.ThemePalette`, on `hscaffold.terminal.themes.theme_icons.ThemeIcons` (`badge(kind, plain)`, `role(kind)`, `command_icon(command)`), on `hscaffold.terminal.themes.enums.LineKind`/`ThemeRole`, and on `hscaffold.terminal.lines.line_wrapper.LineWrapper` (`cell_width`, `wrap(text, width, indent)`).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: prompts with a default, a help line, choices, confirmation and non-interactive mode",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/prompts/conftest.py",
      "tests/terminal/prompts/test_prompt.py",
      "tests/terminal/prompts/test_prompt_text.py",
      "tests/terminal/prompts/test_prompt_confirm.py",
      "tests/terminal/prompts/test_enums.py",
      "tests/terminal/prompts/choices/conftest.py",
      "tests/terminal/prompts/choices/test_prompt_choice.py",
      "tests/terminal/prompts/choices/test_prompt_multiple_choice.py"
    ],
    "brief": "Write the tests, before the code, for the prompts of the kit, driven by a scripted terminal (a StringIO stdin holding the keys, a StringIO stdout recording the screen).\n\nSpecifications: REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-02 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 1, 6 and 7.\n\nFixtures (`conftest.py` in `prompts/` and in `prompts/choices/`, each its own): a function that builds a `TerminalConsole(ModeProbe(environment={\"TERM\": \"xterm-256color\", \"COLUMNS\": \"120\"}, stdout=out, stdin=keys))`, where `out` and `keys` are `io.StringIO` (keys holding the typed lines joined by `\"\\n\"`) with `isatty` patched to return True through monkeypatch. Also a non-interactive variant: stdin `isatty` False, or `non_interactive=True`, or `CI=\"1\"`.\n\nTests:\n- `test_enums.py`, class `TestEnums`: `ConfirmAnswer` members and values as pinned, `@unique`, kebab-case.\n- `test_prompt.py`, class `TestPrompt` (the shared behaviour, through `TextPrompt`):\n  - in non-interactive mode (each of the three triggers), `ask()` raises `SETerminalNonInteractiveError`, with `exit_code == ExitCode.USAGE`, `answer_from` verbatim in `action` (use `\"--config harness.yaml\"` and `\"the harness.yaml key project.name\"`) and the question in `cause`;\n  - nothing is written to stdout and stdin is not read (`keys.tell() == 0`), well under the 10 s pytest timeout (`pytest.mark.timeout(10)`);\n  - end of input while interactive raises the same error;\n  - `\"?\"` with a help line shows the help as an information line (`\"ℹ️ information\"` in rich mode) and asks the same question again (the question text appears twice);\n  - `\"?\"` with no help line is an ordinary answer.\n- `test_prompt_text.py`, class `TestPromptText`:\n  - the question line shows `[my-app]` and `(? for help)`;\n  - Enter takes the default;\n  - a typed value is returned stripped;\n  - Enter with no default writes a warning line and asks again.\n- `test_prompt_confirm.py`, class `TestPromptConfirm`:\n  - `[Y/n]` with default True and `[y/N]` with default False;\n  - `y`, `Y`, `yes`, `YES` give `YES`, and `n`, `No` give `NO`;\n  - Enter takes the default;\n  - `maybe` writes a warning line naming `y` and `n` and asks again;\n  - non-interactive returns `ConfirmAnswer.UNATTENDED` with nothing written and nothing read.\n- `choices/test_prompt_choice.py`, class `TestPromptChoice`:\n  - the question shows `(github/gitlab/bitbucket)` and `[github]`;\n  - Enter takes the default;\n  - `GitLab` returns `\"gitlab\"`;\n  - `svn` is refused with a warning line holding `svn` and the three allowed values, then the same question is asked again and the next valid answer is returned;\n  - non-interactive raises `SETerminalNonInteractiveError`.\n- `choices/test_prompt_multiple_choice.py`, class `TestPromptMultipleChoice`:\n  - each choice is shown numbered, the default one with `[x]` and the others with `[ ]` (a symbol, never colour alone: check the plain `NO_COLOR` output too);\n  - Enter returns the defaults;\n  - `1,3` and `3 1` both return the first and third choices in offered order;\n  - `7` and `a` are refused with a warning naming `1 to 4`, and the question is asked again.\n\nRules: AGENT.md, Tests (no `__init__.py`, one class per file, sentence names, parametrize, no `unittest.mock`). The kit's imports fail until K09, K13 and K14 write them: the one expected collection error (TKT-4).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.prompts.enums`: `@unique class ConfirmAnswer(StrEnum)`: `NO = \"no\"`, `UNATTENDED = \"unattended\"`, `YES = \"yes\"`.\n\nModule `hscaffold.terminal.prompts.prompt`:\n- `AnswerT = TypeVar(\"AnswerT\")`\n- `class Prompt(ABC, Generic[AnswerT])`:\n  - `HELP_KEY: ClassVar[str] = \"?\"`, `HELP_HINT: ClassVar[str] = \"(? for help)\"`\n  - Attributes: `console` (TerminalConsole), `question` (str), `answer_from` (str: the option or `harness.yaml` key that answers it without a terminal), `help_text` (Optional[str]), `logger`.\n  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n  - Internal, abstract: `def _question_line(self) -> str`, and `def _parse(self, raw: str) -> Optional[AnswerT]`. None means refused: the subclass has already written its refusal with `console.line(LineKind.WARNING, ...)`.\n  - Internal: `def _unattended(self) -> AnswerT`, which by default logs at ERROR and raises `SETerminalNonInteractiveError`.\n  - `def ask(self) -> AnswerT`:\n    1. When `not console.probe.is_interactive()`, return `self._unattended()`, with nothing written to stdout and nothing read from stdin.\n    2. Loop: `raw = console.read(self._question_line())`.\n       - `raw` None (end of input) raises `SETerminalNonInteractiveError`.\n       - `raw == HELP_KEY` with a `help_text` writes `console.line(LineKind.INFORMATION, help_text)` and asks again.\n       - Otherwise `answer = self._parse(raw)`: None asks again, and any other value is returned.\n  - `SETerminalNonInteractiveError(cause, action)`: `cause` is one sentence holding the question (such as `f\"No terminal to answer the question: {question}\"`, ending with a full stop), and `action` holds `answer_from` verbatim (such as `f\"Give the answer with {answer_from}.\"`). Its `exit_code` is `ExitCode.USAGE` (2).\n\nModule `hscaffold.terminal.prompts.prompt_text`, `class TextPrompt(Prompt[str])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `question`, then `f\" [{default}]\"` when there is a default, then `\" (? for help)\"` when there is a help line.\n- `\"\"` gives the default when there is one, else a warning line (\"An answer is needed.\") and the question again. Any other answer is returned as typed (already stripped).\n\nModule `hscaffold.terminal.prompts.prompt_confirm`, `class ConfirmPrompt(Prompt[ConfirmAnswer])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: bool = True, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `f\"{question} [Y/n]\"` (default True) or `f\"{question} [y/N]\"`, then the help hint when there is a help line.\n- `y` and `yes` give `YES`, and `n` and `no` give `NO`, in any case. `\"\"` gives the default. Anything else writes a warning line naming `y` and `n` and asks again.\n- `_unattended()` returns `ConfirmAnswer.UNATTENDED` and writes and reads nothing.\n\nModule `hscaffold.terminal.prompts.choices.prompt_choice`, `class ChoicePrompt(Prompt[str])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `f\"{question} ({'/'.join(choices)})\"`, then `f\" [{default}]\"` when there is a default, then the help hint.\n- `\"\"` gives the default when there is one. A value equal to a choice, ignoring case, gives that choice as offered. Anything else writes a warning line holding the value typed and every allowed value, and asks again.\n\nModule `hscaffold.terminal.prompts.choices.prompt_multiple_choice`, `class MultipleChoicePrompt(Prompt[List[str]])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], defaults: Sequence[str] = (), help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Before each question, `console.text` of one line per choice: `f\"{n}. [x] {choice}\"` when it is in `defaults`, else `f\"{n}. [ ] {choice}\"`, with n from 1.\n- Question line: `f\"{question} (numbers separated by commas)\"`, then `f\" [{numbers of the defaults joined by ','}]\"` when there are defaults, then the help hint.\n- `\"\"` gives the defaults, in offered order. Numbers separated by commas and/or spaces, each from 1 to N, give the chosen choices in offered order, each once. Anything else writes a warning line naming `f\"1 to {N}\"` and asks again.\n\nThe prompts build on `hscaffold.terminal.consoles.console.TerminalConsole` (`probe`, `read(question) -> Optional[str]`, `line(kind, text)`, `text(text, role=None)`), on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, `is_interactive()`), on `hscaffold.terminal.themes.enums.LineKind`, and on `hscaffold.terminal.exceptions.SETerminalNonInteractiveError`.",
    "done_when": "`uv run ruff check tests/terminal/prompts` and `uv run ruff format --check tests/terminal/prompts` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/prompts -n 2` fails only with ModuleNotFoundError for the kit's modules.",
    "interface": "Module `hscaffold.terminal.prompts.enums`: `@unique class ConfirmAnswer(StrEnum)`: `NO = \"no\"`, `UNATTENDED = \"unattended\"`, `YES = \"yes\"`.\n\nModule `hscaffold.terminal.prompts.prompt`:\n- `AnswerT = TypeVar(\"AnswerT\")`\n- `class Prompt(ABC, Generic[AnswerT])`:\n  - `HELP_KEY: ClassVar[str] = \"?\"`, `HELP_HINT: ClassVar[str] = \"(? for help)\"`\n  - Attributes: `console` (TerminalConsole), `question` (str), `answer_from` (str: the option or `harness.yaml` key that answers it without a terminal), `help_text` (Optional[str]), `logger`.\n  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n  - Internal, abstract: `def _question_line(self) -> str`, and `def _parse(self, raw: str) -> Optional[AnswerT]`. None means refused: the subclass has already written its refusal with `console.line(LineKind.WARNING, ...)`.\n  - Internal: `def _unattended(self) -> AnswerT`, which by default logs at ERROR and raises `SETerminalNonInteractiveError`.\n  - `def ask(self) -> AnswerT`:\n    1. When `not console.probe.is_interactive()`, return `self._unattended()`, with nothing written to stdout and nothing read from stdin.\n    2. Loop: `raw = console.read(self._question_line())`.\n       - `raw` None (end of input) raises `SETerminalNonInteractiveError`.\n       - `raw == HELP_KEY` with a `help_text` writes `console.line(LineKind.INFORMATION, help_text)` and asks again.\n       - Otherwise `answer = self._parse(raw)`: None asks again, and any other value is returned.\n  - `SETerminalNonInteractiveError(cause, action)`: `cause` is one sentence holding the question (such as `f\"No terminal to answer the question: {question}\"`, ending with a full stop), and `action` holds `answer_from` verbatim (such as `f\"Give the answer with {answer_from}.\"`). Its `exit_code` is `ExitCode.USAGE` (2).\n\nModule `hscaffold.terminal.prompts.prompt_text`, `class TextPrompt(Prompt[str])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `question`, then `f\" [{default}]\"` when there is a default, then `\" (? for help)\"` when there is a help line.\n- `\"\"` gives the default when there is one, else a warning line (\"An answer is needed.\") and the question again. Any other answer is returned as typed (already stripped).\n\nModule `hscaffold.terminal.prompts.prompt_confirm`, `class ConfirmPrompt(Prompt[ConfirmAnswer])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: bool = True, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `f\"{question} [Y/n]\"` (default True) or `f\"{question} [y/N]\"`, then the help hint when there is a help line.\n- `y` and `yes` give `YES`, and `n` and `no` give `NO`, in any case. `\"\"` gives the default. Anything else writes a warning line naming `y` and `n` and asks again.\n- `_unattended()` returns `ConfirmAnswer.UNATTENDED` and writes and reads nothing.\n\nModule `hscaffold.terminal.prompts.choices.prompt_choice`, `class ChoicePrompt(Prompt[str])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `f\"{question} ({'/'.join(choices)})\"`, then `f\" [{default}]\"` when there is a default, then the help hint.\n- `\"\"` gives the default when there is one. A value equal to a choice, ignoring case, gives that choice as offered. Anything else writes a warning line holding the value typed and every allowed value, and asks again.\n\nModule `hscaffold.terminal.prompts.choices.prompt_multiple_choice`, `class MultipleChoicePrompt(Prompt[List[str]])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], defaults: Sequence[str] = (), help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Before each question, `console.text` of one line per choice: `f\"{n}. [x] {choice}\"` when it is in `defaults`, else `f\"{n}. [ ] {choice}\"`, with n from 1.\n- Question line: `f\"{question} (numbers separated by commas)\"`, then `f\" [{numbers of the defaults joined by ','}]\"` when there are defaults, then the help hint.\n- `\"\"` gives the defaults, in offered order. Numbers separated by commas and/or spaces, each from 1 to N, give the chosen choices in offered order, each once. Anything else writes a warning line naming `f\"1 to {N}\"` and asks again.\n\nThe prompts build on `hscaffold.terminal.consoles.console.TerminalConsole` (`probe`, `read(question) -> Optional[str]`, `line(kind, text)`, `text(text, role=None)`), on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, `is_interactive()`), on `hscaffold.terminal.themes.enums.LineKind`, and on `hscaffold.terminal.exceptions.SETerminalNonInteractiveError`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the summary shown before anything is written (SummaryTable)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/summaries/test_summary_table.py",
      "tests/terminal/summaries/conftest.py"
    ],
    "brief": "Write the tests, before the code, for `SummaryTable`, which lists every answer with its `harness.yaml` key and every file group that will be written.\n\nSpecifications: REQ-T09-01 criterion 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2, 3 and 5.\n\nFiles:\n- `conftest.py`: a fixture that builds a `TerminalConsole(ModeProbe(environment=..., stdout=out, stdin=keys))` on `io.StringIO` streams with `isatty` patched to True by monkeypatch, for a given width (`COLUMNS`) and with or without `NO_COLOR=\"1\"`.\n- `test_summary_table.py`, class `TestSummaryTable`, with the answers `project.name = my-app`, `git.host = github` and `ai-tools = claude-code, gemini-cli`, and the groups `Claude Code (project)` (38) and `Rules` (1). Cover:\n  - every key, every value and every group name is in the output in rich and in plain mode;\n  - `1 file` and `38 files`;\n  - the title, `Answers` and `Files to write` are present;\n  - the answers keep the order they were added in;\n  - at 120 columns in rich mode the answers are a table (the headers `Key` and `Answer` appear);\n  - at 79 and 40 columns, and in plain mode at any width, each answer is a `key: value` line (`project.name: my-app`);\n  - at 40 columns no line, ANSI stripped, is over 40 by `LineWrapper().cell_width` and no word is cut;\n  - plain output holds no ESC;\n  - `show()` reads nothing from stdin (`keys.tell() == 0`) and writes no file (the `tmp_path` working folder stays empty; use `monkeypatch.chdir(tmp_path)`).\n\nRules: AGENT.md, Tests (no `__init__.py`, one class, sentence names, parametrize, no mocks). The kit's imports fail until K13 and K15 write them: the one expected collection error (TKT-4).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.summaries.summary_table`, `class SummaryTable` (no base class):\n- `ANSWERS_TITLE: ClassVar[str] = \"Answers\"`, `FILES_TITLE: ClassVar[str] = \"Files to write\"`, `KEY_HEADERS: ClassVar[Tuple[str, str]] = (\"Key\", \"Answer\")`, `FILE_HEADERS: ClassVar[Tuple[str, str]] = (\"Group\", \"Files\")`\n- Attributes: `console` (TerminalConsole), `title` (str), `answers` (List[Tuple[str, str]]), `file_groups` (List[Tuple[str, int]]), `logger`.\n- `def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger] = None) -> None`\n- `def answer(self, key: str, value: str) -> None`: adds one answer with its `harness.yaml` key, kept in the order added.\n- `def file_group(self, name: str, count: int) -> None`: adds one group of files to write, kept in the order added.\n- `def show(self) -> None`:\n  1. `console.text(title, ThemeRole.ACCENT)`;\n  2. `console.text(ANSWERS_TITLE, ThemeRole.ACCENT)`, then `console.table(answers, KEY_HEADERS)`;\n  3. `console.text(FILES_TITLE, ThemeRole.ACCENT)`, then `console.table([(name, \"1 file\" when count == 1 else f\"{count} files\")], FILE_HEADERS)`.\n  It writes no file and asks nothing.\nIt builds on `hscaffold.terminal.consoles.console.TerminalConsole`:\n- `TerminalConsole(probe=None, palette=None, icons=None, wrapper=None, logger=None)`;\n- `text(text, role=None)`;\n- `table(rows, headers)`: a rich table in rich mode at 80 columns or more, else one `name: value` line per row.\nIt also builds on `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, on `hscaffold.terminal.themes.enums.ThemeRole` and on `hscaffold.terminal.lines.line_wrapper.LineWrapper.cell_width`.",
    "done_when": "`uv run ruff check tests/terminal/summaries` and `uv run ruff format --check tests/terminal/summaries` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/summaries -n 2` fails only with ModuleNotFoundError for the kit's modules.",
    "interface": "Module `hscaffold.terminal.summaries.summary_table`, `class SummaryTable` (no base class):\n- `ANSWERS_TITLE: ClassVar[str] = \"Answers\"`, `FILES_TITLE: ClassVar[str] = \"Files to write\"`, `KEY_HEADERS: ClassVar[Tuple[str, str]] = (\"Key\", \"Answer\")`, `FILE_HEADERS: ClassVar[Tuple[str, str]] = (\"Group\", \"Files\")`\n- Attributes: `console` (TerminalConsole), `title` (str), `answers` (List[Tuple[str, str]]), `file_groups` (List[Tuple[str, int]]), `logger`.\n- `def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger] = None) -> None`\n- `def answer(self, key: str, value: str) -> None`: adds one answer with its `harness.yaml` key, kept in the order added.\n- `def file_group(self, name: str, count: int) -> None`: adds one group of files to write, kept in the order added.\n- `def show(self) -> None`:\n  1. `console.text(title, ThemeRole.ACCENT)`;\n  2. `console.text(ANSWERS_TITLE, ThemeRole.ACCENT)`, then `console.table(answers, KEY_HEADERS)`;\n  3. `console.text(FILES_TITLE, ThemeRole.ACCENT)`, then `console.table([(name, \"1 file\" when count == 1 else f\"{count} files\")], FILE_HEADERS)`.\n  It writes no file and asks nothing.\nIt builds on `hscaffold.terminal.consoles.console.TerminalConsole`:\n- `TerminalConsole(probe=None, palette=None, icons=None, wrapper=None, logger=None)`;\n- `text(text, role=None)`;\n- `table(rows, headers)`: a rich table in rich mode at 80 columns or more, else one `name: value` line per row.\nIt also builds on `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, on `hscaffold.terminal.themes.enums.ThemeRole` and on `hscaffold.terminal.lines.line_wrapper.LineWrapper.cell_width`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: progress of long steps, rich bar and plain start and end lines (ProgressTracker)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/progress/test_progress_tracker.py",
      "tests/terminal/progress/test_enums.py",
      "tests/terminal/progress/conftest.py"
    ],
    "brief": "Write the tests, before the code, for `ProgressTracker`, the progress of a command's long steps.\n\nSpecifications: REQ-T09-01 criterion 6 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-03 criteria 1 and 5 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-05 criterion 2 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2 and 4.\n\nFiles:\n- `conftest.py`: fixtures for a `TerminalConsole(ModeProbe(environment=..., stdout=out, stdin=keys))` on `io.StringIO` streams. Patch `isatty` to True by monkeypatch for a terminal, and leave it alone for a piped stdout. Add a fake clock that is a real callable: `itertools.count(0.0, 0.25).__next__`, or a list-backed function of a fixture.\n- `test_enums.py`, class `TestEnums`: `StepState` members and values as pinned, `@unique`, kebab-case.\n- `test_progress_tracker.py`, class `TestProgressTracker`:\n  - plain (piped) output of `begin_step(\"Claude Code (project)\", total=38)`, 38 `advance()` calls and `end_step()` is exactly two lines: `step 1/2 Claude Code (project): [>] running` and a line starting `step 1/2 Claude Code (project): [ok] done, 38 files, ` and ending with `s`. The time is a number with one decimal (regex `\\d+\\.\\d s$`). No ESC and no `\\r` appear, and `advance` writes nothing in plain mode;\n  - `end_step(StepState.FAILED, detail=\"disk full\")` gives `[x] failed` and `disk full`, and `SKIPPED` gives `[skip] skipped`;\n  - a step with no `advance` has no count;\n  - with a fixed clock, the time is the clock difference (`0.5 s` for begin at 0.0 and end at 0.5);\n  - `NO_COLOR` in a terminal behaves as plain: start and end lines, no redraw, no ESC;\n  - rich mode at 120 columns writes ESC codes and the final line holds `\"✅ done\"` and `38 files`;\n  - rich mode at 79 and 40 columns shows the count as `n/38 files`, and the final line, ANSI stripped, fits 40 columns at 40;\n  - every rich line holding an icon holds its word;\n  - errors: `end_step()` with no step, `advance()` with no step, `begin_step` twice without an end, a third `begin_step` on `total_steps=2`, and `end_step(StepState.RUNNING)` or `end_step(StepState.PENDING)` each raise `SETerminalProgressError`.\n\nRules: AGENT.md, Tests (no `__init__.py`, one class per file, sentence names, parametrize, no `unittest.mock`). The kit's imports fail until K09, K13 and K16 write them: the one expected collection error (TKT-4).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.progress.enums`: `@unique class StepState(StrEnum)`: `DONE = \"done\"`, `FAILED = \"failed\"`, `PENDING = \"pending\"`, `RUNNING = \"running\"`, `SKIPPED = \"skipped\"`.\n\nModule `hscaffold.terminal.progress.progress_tracker`, `class ProgressTracker` (no base class, no `start`, `stop` or `run` method):\n- `REFRESH_PER_SECOND: ClassVar[int] = 10`\n- `STATE_KINDS: ClassVar[Dict[StepState, LineKind]]`: DONE to `LineKind.DONE`, FAILED to `LineKind.FAILED`, PENDING to `LineKind.WAITING`, RUNNING to `LineKind.RUNNING`, SKIPPED to `LineKind.SKIPPED`.\n- `def __init__(self, console: TerminalConsole, total_steps: int, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None`: `clock` None means `time.monotonic`.\n- `def begin_step(self, name: str, total: Optional[int] = None, unit: str = \"files\") -> None`:\n  - raises `SETerminalProgressError` when a step is running, or when `total_steps` steps have already begun;\n  - plain mode writes `f\"step {n}/{total_steps} {name}: {icons.badge(LineKind.RUNNING, True)}\"`, which is `step 1/2 Claude Code (project): [>] running`;\n  - rich mode shows a transient live line with the running badge, `step n/N name`, a bar with `f\"{done}/{total} {unit}\"` when `total` is known (the bar left out and the count kept when the width is below 80 or None), and the elapsed time;\n  - the live line is redrawn only by `begin_step` and `advance` (no refresh thread, `auto_refresh=False`), at most `REFRESH_PER_SECOND` times a second by the clock.\n- `def advance(self, amount: int = 1) -> None`: raises `SETerminalProgressError` when no step is running. Writes nothing in plain mode.\n- `def end_step(self, state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`:\n  - raises `SETerminalProgressError` when no step is running, or for `PENDING` and `RUNNING`;\n  - removes the live line (rich mode), then writes one line, wrapped with an indent of 2: `f\"step {n}/{N} {name}: {badge}\"`, then `f\", {count} {unit}\"` when `advance` was called, then `f\", {detail}\"` when given, then `f\", {seconds:.1f} s\"` (seconds by the clock since `begin_step`);\n  - the badge is `icons.badge(STATE_KINDS[state], plain)`: coloured by its role in rich mode, plain text in plain mode.\nIt builds on:\n- `hscaffold.terminal.consoles.console.TerminalConsole`: `probe`, `icons`, `palette`, `wrapper`, `renderer() -> rich.console.Console`, `write(text)`;\n- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`: `is_plain()`, `width() -> Optional[int]`;\n- `hscaffold.terminal.themes.enums.LineKind`;\n- `hscaffold.terminal.themes.theme_icons.ThemeIcons.badge(kind, plain)`;\n- `hscaffold.terminal.exceptions.SETerminalProgressError`.",
    "done_when": "`uv run ruff check tests/terminal/progress` and `uv run ruff format --check tests/terminal/progress` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/progress -n 2` fails only with ModuleNotFoundError for the kit's modules.",
    "interface": "Module `hscaffold.terminal.progress.enums`: `@unique class StepState(StrEnum)`: `DONE = \"done\"`, `FAILED = \"failed\"`, `PENDING = \"pending\"`, `RUNNING = \"running\"`, `SKIPPED = \"skipped\"`.\n\nModule `hscaffold.terminal.progress.progress_tracker`, `class ProgressTracker` (no base class, no `start`, `stop` or `run` method):\n- `REFRESH_PER_SECOND: ClassVar[int] = 10`\n- `STATE_KINDS: ClassVar[Dict[StepState, LineKind]]`: DONE to `LineKind.DONE`, FAILED to `LineKind.FAILED`, PENDING to `LineKind.WAITING`, RUNNING to `LineKind.RUNNING`, SKIPPED to `LineKind.SKIPPED`.\n- `def __init__(self, console: TerminalConsole, total_steps: int, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None`: `clock` None means `time.monotonic`.\n- `def begin_step(self, name: str, total: Optional[int] = None, unit: str = \"files\") -> None`:\n  - raises `SETerminalProgressError` when a step is running, or when `total_steps` steps have already begun;\n  - plain mode writes `f\"step {n}/{total_steps} {name}: {icons.badge(LineKind.RUNNING, True)}\"`, which is `step 1/2 Claude Code (project): [>] running`;\n  - rich mode shows a transient live line with the running badge, `step n/N name`, a bar with `f\"{done}/{total} {unit}\"` when `total` is known (the bar left out and the count kept when the width is below 80 or None), and the elapsed time;\n  - the live line is redrawn only by `begin_step` and `advance` (no refresh thread, `auto_refresh=False`), at most `REFRESH_PER_SECOND` times a second by the clock.\n- `def advance(self, amount: int = 1) -> None`: raises `SETerminalProgressError` when no step is running. Writes nothing in plain mode.\n- `def end_step(self, state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`:\n  - raises `SETerminalProgressError` when no step is running, or for `PENDING` and `RUNNING`;\n  - removes the live line (rich mode), then writes one line, wrapped with an indent of 2: `f\"step {n}/{N} {name}: {badge}\"`, then `f\", {count} {unit}\"` when `advance` was called, then `f\", {detail}\"` when given, then `f\", {seconds:.1f} s\"` (seconds by the clock since `begin_step`);\n  - the badge is `icons.badge(STATE_KINDS[state], plain)`: coloured by its role in rich mode, plain text in plain mode.\nIt builds on:\n- `hscaffold.terminal.consoles.console.TerminalConsole`: `probe`, `icons`, `palette`, `wrapper`, `renderer() -> rich.console.Console`, `write(text)`;\n- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`: `is_plain()`, `width() -> Optional[int]`;\n- `hscaffold.terminal.themes.enums.LineKind`;\n- `hscaffold.terminal.themes.theme_icons.ThemeIcons.badge(kind, plain)`;\n- `hscaffold.terminal.exceptions.SETerminalProgressError`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: snapshot of each kit screen in rich and plain mode at 120, 79 and 40 columns",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/screens/test_screen_snapshots.py",
      "tests/terminal/screens/conftest.py"
    ],
    "brief": "Write the snapshot test of each screen of the kit, in rich and in plain mode, at 120, 79 and 40 columns. Snapshots are files compared byte for byte on Windows, macOS and Linux.\n\nSpecifications: REQ-T09-07 criterion 11 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), REQ-T09-04 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 5, 8 and 11.\n\nFile `tests/terminal/screens/test_screen_snapshots.py`, class `TestScreenSnapshots`, parametrized over screen x mode (`rich`, `plain`) x width (120, 79, 40): 42 cases. Build the console:\n- stdout and stdin are `io.StringIO`, with `isatty` patched to True by monkeypatch (fixtures in `conftest.py`);\n- `environment = {\"TERM\": \"xterm-256color\", \"COLUMNS\": str(width)}`, plus `\"NO_COLOR\": \"1\"` for plain;\n- `TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))`.\nThe screens, each a private method of the class:\n1. `lines`: `header(\"init\", \"Set up the harness of this project\")`, then `line(kind, f\"Wrote the managed files of the {kind.value} group in the project folder.\")` for each `LineKind`.\n2. `prompt-text`: `TextPrompt(console, \"What is the name of the project?\", \"the harness.yaml key project.name\", default=\"my-app\", help_text=\"The name shown in the README and on the board.\")`, keys `\"?\\n\\n\"`.\n3. `prompt-choice`: `ChoicePrompt(console, \"Which Git host do you use?\", \"the harness.yaml key git.host\", choices=[\"github\", \"gitlab\", \"bitbucket\"], default=\"github\")`, keys `\"svn\\ngitlab\\n\"`.\n4. `prompt-multiple-choice`: `MultipleChoicePrompt(console, \"Which AI tools do you use?\", \"the harness.yaml key ai-tools\", choices=[\"claude-code\", \"codex\", \"gemini-cli\", \"cursor\"], defaults=[\"claude-code\"])`, keys `\"7\\n1,3\\n\"`.\n5. `prompt-confirm`: `ConfirmPrompt(console, \"Write these files now?\", \"the option --yes\")`, keys `\"maybe\\nYES\\n\"`.\n6. `summary`: `SummaryTable(console, \"Summary\")` with `project.name=my-app`, `git.host=github`, `git.main-branch=master`, `ai-tools=claude-code, gemini-cli` and the groups `Claude Code (project)` 38, `Specifications` 12, `Rules` 1, then `show()`.\n7. `progress`: `ProgressTracker(console, 3, clock=itertools.count(0.0, 0.25).__next__)`:\n   - step `Claude Code (project)`, `total=38`, 38 `advance()` calls, `end_step()`;\n   - step `Specifications`, `end_step(detail=\"12 pages\")`;\n   - step `Board`, `end_step(StepState.SKIPPED, detail=\"no board configured\")`.\nFor each case:\n- the output is stored escaped: `out.replace(\"\\x1b\", \"\\\\x1b\").replace(\"\\r\", \"\\\\r\")`;\n- it is compared with `tests/terminal/screens/snapshots/<screen>-<mode>-<width>.txt`, read with `read_text(encoding=\"utf-8\")`, with line endings normalised to `\\n` on both sides;\n- when `HSCAFFOLD_UPDATE_SNAPSHOTS=1` is set, the file is written (`write_text(..., encoding=\"utf-8\", newline=\"\\n\")`) instead, and a missing file without it fails with a message naming that variable.\nIndependently of the files, assert on the raw output:\n- plain: no `\\x1b`, no `\\r`, and ASCII only;\n- every mode: at 79 and 40 columns, after stripping ANSI with `re.sub(r\"\\x1b\\[[0-9;?]*[A-Za-z]\", \"\", ...)` and dropping `\\r`, no line has `LineWrapper().cell_width` over the width, and every word of the screen's fixed texts appears whole among the output's whitespace-separated tokens (no cut word);\n- rich: each icon of `ThemeIcons.ICONS` that appears is followed by a space and its word;\n- plain: each marker that appears is followed by a space and its word.\nAlso add one test that the 42 snapshot files and no other exist in `snapshots/` (the 42 names listed in the class). It will fail until K17 generates them.\n\nRules: AGENT.md, Tests (no `__init__.py`, one class, sentence names, parametrize, no mocks, files opened with `encoding=\"utf-8\"`). The kit's imports fail until K13 to K16 write them: the one expected collection error (TKT-4).\n\nInterface (the tests and the code meet on it): The snapshot test drives these classes of the kit, pinned by their own tasks:\n- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None)`.\n- `hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, palette=None, icons=None, wrapper=None, logger=None)`, with `header(command: str, title: str) -> None` and `line(kind: LineKind, text: str) -> None`.\n- `hscaffold.terminal.themes.enums.LineKind` (DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING).\n- `hscaffold.terminal.themes.theme_icons.ThemeIcons`, with `ICONS`, `WORDS` and `MARKERS: ClassVar[Dict[LineKind, str]]`.\n- `hscaffold.terminal.lines.line_wrapper.LineWrapper().cell_width(text: str) -> int`.\n- `hscaffold.terminal.prompts.prompt_text.TextPrompt(console, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger=None).ask() -> str`.\n- `hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default: bool = True, help_text=None, logger=None).ask() -> ConfirmAnswer`.\n- `hscaffold.terminal.prompts.choices.prompt_choice.ChoicePrompt(console, question, answer_from, choices: Sequence[str], default: Optional[str] = None, help_text=None, logger=None).ask() -> str`.\n- `hscaffold.terminal.prompts.choices.prompt_multiple_choice.MultipleChoicePrompt(console, question, answer_from, choices: Sequence[str], defaults: Sequence[str] = (), help_text=None, logger=None).ask() -> List[str]`.\n- `hscaffold.terminal.summaries.summary_table.SummaryTable(console, title: str, logger=None)`, with `answer(key: str, value: str) -> None`, `file_group(name: str, count: int) -> None` and `show() -> None`.\n- `hscaffold.terminal.progress.progress_tracker.ProgressTracker(console, total_steps: int, clock: Optional[Callable[[], float]] = None, logger=None)`, with `begin_step(name: str, total: Optional[int] = None, unit: str = \"files\") -> None`, `advance(amount: int = 1) -> None` and `end_step(state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`.\n- `hscaffold.terminal.progress.enums.StepState` (DONE, FAILED, PENDING, RUNNING, SKIPPED).\nSnapshot files: `tests/terminal/screens/snapshots/<screen>-<mode>-<width>.txt`, where screen is one of `lines`, `prompt-text`, `prompt-choice`, `prompt-multiple-choice`, `prompt-confirm`, `summary` and `progress`, mode is `rich` or `plain`, and width is `120`, `79` or `40`. ESC is stored as the four characters `\\x1b` and CR as `\\r`. They are regenerated only with `HSCAFFOLD_UPDATE_SNAPSHOTS=1`.",
    "done_when": "`uv run ruff check tests/terminal/screens` and `uv run ruff format --check tests/terminal/screens` pass; `uv run pytest tests/conventions -n 2` passes; `uv run pytest tests/terminal/screens -n 2` fails only with ModuleNotFoundError for the kit's modules.",
    "interface": "The snapshot test drives these classes of the kit, pinned by their own tasks:\n- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None)`.\n- `hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, palette=None, icons=None, wrapper=None, logger=None)`, with `header(command: str, title: str) -> None` and `line(kind: LineKind, text: str) -> None`.\n- `hscaffold.terminal.themes.enums.LineKind` (DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING).\n- `hscaffold.terminal.themes.theme_icons.ThemeIcons`, with `ICONS`, `WORDS` and `MARKERS: ClassVar[Dict[LineKind, str]]`.\n- `hscaffold.terminal.lines.line_wrapper.LineWrapper().cell_width(text: str) -> int`.\n- `hscaffold.terminal.prompts.prompt_text.TextPrompt(console, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger=None).ask() -> str`.\n- `hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default: bool = True, help_text=None, logger=None).ask() -> ConfirmAnswer`.\n- `hscaffold.terminal.prompts.choices.prompt_choice.ChoicePrompt(console, question, answer_from, choices: Sequence[str], default: Optional[str] = None, help_text=None, logger=None).ask() -> str`.\n- `hscaffold.terminal.prompts.choices.prompt_multiple_choice.MultipleChoicePrompt(console, question, answer_from, choices: Sequence[str], defaults: Sequence[str] = (), help_text=None, logger=None).ask() -> List[str]`.\n- `hscaffold.terminal.summaries.summary_table.SummaryTable(console, title: str, logger=None)`, with `answer(key: str, value: str) -> None`, `file_group(name: str, count: int) -> None` and `show() -> None`.\n- `hscaffold.terminal.progress.progress_tracker.ProgressTracker(console, total_steps: int, clock: Optional[Callable[[], float]] = None, logger=None)`, with `begin_step(name: str, total: Optional[int] = None, unit: str = \"files\") -> None`, `advance(amount: int = 1) -> None` and `end_step(state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`.\n- `hscaffold.terminal.progress.enums.StepState` (DONE, FAILED, PENDING, RUNNING, SKIPPED).\nSnapshot files: `tests/terminal/screens/snapshots/<screen>-<mode>-<width>.txt`, where screen is one of `lines`, `prompt-text`, `prompt-choice`, `prompt-multiple-choice`, `prompt-confirm`, `summary` and `progress`, mode is `rich` or `plain`, and width is `120`, `79` or `40`. ESC is stored as the four characters `\\x1b` and CR as `\\r`. They are regenerated only with `HSCAFFOLD_UPDATE_SNAPSHOTS=1`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Implement the terminal error family (SETerminal* exceptions)",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/terminal/exceptions/__init__.py",
      "src/hscaffold/terminal/exceptions/terminal_errors.py"
    ],
    "brief": "Implement the error family of the terminal kit, so that a prompt reached with nobody to answer it ends the command with exit code 2 through T0.08's `ErrorReport.guard`.\n\nSpecifications: REQ-T09-02 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-06 for the cause and action shape that T0.08 delivered (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criterion 1.\n\nWrite `src/hscaffold/terminal/exceptions/terminal_errors.py` with the four classes of the interface, base first and then the others sorted by name, and `src/hscaffold/terminal/exceptions/__init__.py` re-exporting them in a sorted `__all__`. Model them on `src/hscaffold/registry/exceptions/registry_errors.py`:\n- each docstring follows AGENT.md's Exceptions table (`Base class for every error raised by the terminal kit.`, `Raised when ...`);\n- `EXIT_CODE` is a `ClassVar` with an `Attributes:` entry where it is overridden.\nFollow AGENT.md (one grouped errors file, `SE` names, `from __future__ import annotations`, import group comments, British English, no em dash). Do not touch `src/hscaffold/terminal/` outside `exceptions/`.\n\nInterface (the tests and the code meet on it): Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).\nFile `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):\n- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).\n- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.\n- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.\nAll are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.\n\nModule `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):\n- `NO_COLOR_VARIABLE: ClassVar[str] = \"NO_COLOR\"`, `TERM_VARIABLE: ClassVar[str] = \"TERM\"`, `DUMB_TERM: ClassVar[str] = \"dumb\"`, `CI_VARIABLE: ClassVar[str] = \"CI\"`, `COLUMNS_VARIABLE: ClassVar[str] = \"COLUMNS\"`, `WIDTH_MIN: ClassVar[int] = 40`\n- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.\n- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.\n- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.\n- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`\"utf-8\"`, `\"cp1252\"`, `\"ascii\"`), and `\"utf-8\"` when the stream has none (`io.StringIO`) or the name is unknown.\n- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.\n- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `\"dumb\"`, or when `encoding() != \"utf-8\"`. Else False.\n- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.",
    "done_when": "`uv run pytest tests/terminal/exceptions -n 2` passes; `uv run ruff check src/hscaffold/terminal/exceptions` and `uv run ruff format --check src/hscaffold/terminal/exceptions` pass; `uv run mypy src/hscaffold/terminal/exceptions` passes; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).\nFile `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):\n- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).\n- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.\n- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.\nAll are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.\n\nModule `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):\n- `NO_COLOR_VARIABLE: ClassVar[str] = \"NO_COLOR\"`, `TERM_VARIABLE: ClassVar[str] = \"TERM\"`, `DUMB_TERM: ClassVar[str] = \"dumb\"`, `CI_VARIABLE: ClassVar[str] = \"CI\"`, `COLUMNS_VARIABLE: ClassVar[str] = \"COLUMNS\"`, `WIDTH_MIN: ClassVar[int] = 40`\n- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.\n- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.\n- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.\n- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`\"utf-8\"`, `\"cp1252\"`, `\"ascii\"`), and `\"utf-8\"` when the stream has none (`io.StringIO`) or the name is unknown.\n- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.\n- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `\"dumb\"`, or when `encoding() != \"utf-8\"`. Else False.\n- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Implement mode detection: rich, plain, non-interactive and width (ModeProbe)",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/terminal/modes/__init__.py",
      "src/hscaffold/terminal/modes/mode_probe.py"
    ],
    "brief": "Implement `ModeProbe`, which tells every part of the kit whether to draw rich or plain output, whether anyone can answer a prompt, and how wide the terminal is now.\n\nSpecifications: REQ-T09-02 criteria 1 to 3 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-03 criteria 1 to 4 and 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 criterion 5 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 criteria 4 and 5 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 criterion 6 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 1 to 3 and 10.\n\nWrite `src/hscaffold/terminal/modes/mode_probe.py` (and an empty `__init__.py`) exactly to the interface. Use the standard library only (`codecs`, `os`, `sys`, `io`). Read `sys.stdout`/`sys.stdin` at each call when none was given, and never cache the width (the terminal may be resized). Follow AGENT.md in full:\n- constants as `ClassVar`, above the constructor;\n- the logger as the last constructor argument, `self.logger = logger if logger else getLogger(__name__)`;\n- a DEBUG log for each decision (which trigger made the output plain; never log a value of the environment beyond the variable's name);\n- banners, with sync methods only;\n- Google docstrings with `Args:`/`Returns:`;\n- `Optional`/`Mapping` from `typing`, no `|`, no `Any`/`object`;\n- import group comments, British English.\nThe folder is a new entity folder below the `terminal/` feature folder: every file's name starts with `mode`.\n\nInterface (the tests and the code meet on it): Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).\nFile `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):\n- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).\n- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.\n- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.\nAll are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.\n\nModule `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):\n- `NO_COLOR_VARIABLE: ClassVar[str] = \"NO_COLOR\"`, `TERM_VARIABLE: ClassVar[str] = \"TERM\"`, `DUMB_TERM: ClassVar[str] = \"dumb\"`, `CI_VARIABLE: ClassVar[str] = \"CI\"`, `COLUMNS_VARIABLE: ClassVar[str] = \"COLUMNS\"`, `WIDTH_MIN: ClassVar[int] = 40`\n- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.\n- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.\n- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.\n- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`\"utf-8\"`, `\"cp1252\"`, `\"ascii\"`), and `\"utf-8\"` when the stream has none (`io.StringIO`) or the name is unknown.\n- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.\n- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `\"dumb\"`, or when `encoding() != \"utf-8\"`. Else False.\n- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.",
    "done_when": "`uv run pytest tests/terminal/modes -n 2` passes (the pty case on Linux/macOS); `uv run ruff check src/hscaffold/terminal/modes` and `uv run ruff format --check src/hscaffold/terminal/modes` pass; `uv run mypy src/hscaffold/terminal/modes` passes; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package `hscaffold.terminal.exceptions` (`src/hscaffold/terminal/exceptions/__init__.py` re-exports, in a sorted `__all__`: `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`).\nFile `src/hscaffold/terminal/exceptions/terminal_errors.py` (base class first, the others sorted by name):\n- `class SETerminalError(hscaffold.exceptions.SEError)`: base of every error of the terminal kit; `EXIT_CODE` inherited (`ExitCode.FAILURE`).\n- `class SETerminalNonInteractiveError(SETerminalError)`: a prompt reached with nobody to answer it; `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n- `class SETerminalProgressError(SETerminalError)`: a progress step misused (ended with none running, begun while one runs or past the step count, ended in state pending or running); `EXIT_CODE` FAILURE.\n- `class SETerminalUnknownIconError(SETerminalError)`: an icon asked for a command the icon set does not hold; `EXIT_CODE` FAILURE.\nAll are built as `SEException(cause: str, action: str)` and expose `cause`, `action`, `exit_code` and `message` (T0.08). `ExitCode` is in `hscaffold.exceptions.enums`.\n\nModule `hscaffold.terminal.modes.mode_probe`, `class ModeProbe` (no base class):\n- `NO_COLOR_VARIABLE: ClassVar[str] = \"NO_COLOR\"`, `TERM_VARIABLE: ClassVar[str] = \"TERM\"`, `DUMB_TERM: ClassVar[str] = \"dumb\"`, `CI_VARIABLE: ClassVar[str] = \"CI\"`, `COLUMNS_VARIABLE: ClassVar[str] = \"COLUMNS\"`, `WIDTH_MIN: ClassVar[int] = 40`\n- `def __init__(self, environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None) -> None`: `environment` None means `os.environ`. `stdout`/`stdin` None means `sys.stdout`/`sys.stdin` read at each call, never stored.\n- `def out_stream(self) -> TextIO`: the given stdout, else `sys.stdout` now.\n- `def in_stream(self) -> TextIO`: the given stdin, else `sys.stdin` now.\n- `def encoding(self) -> str`: the out stream's encoding normalised by `codecs.lookup(name).name` (`\"utf-8\"`, `\"cp1252\"`, `\"ascii\"`), and `\"utf-8\"` when the stream has none (`io.StringIO`) or the name is unknown.\n- `def is_interactive(self) -> bool`: False when `non_interactive`, when `CI` is set to a non-empty value, when stdin is closed, or when `stdin.isatty()` is False or raises `ValueError`. Else True.\n- `def is_plain(self) -> bool`: True when `plain`, when `not self.is_interactive()`, when the out stream is not a TTY (`isatty()` False or raising `ValueError`), when `NO_COLOR` is non-empty, when `TERM` stripped and lower-cased is `\"dumb\"`, or when `encoding() != \"utf-8\"`. Else False.\n- `def width(self) -> Optional[int]`: read at each call. None when the out stream is not a TTY. Else `COLUMNS` of the environment when it is a positive integer, else `os.get_terminal_size(out_stream.fileno()).columns` (None on `OSError`, `ValueError` or `io.UnsupportedOperation`). None when the result is below `WIDTH_MIN`: no wrapping is added, as for an unknown width.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Implement line wrapping for narrow terminals (LineWrapper)",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/terminal/lines/__init__.py",
      "src/hscaffold/terminal/lines/line_wrapper.py"
    ],
    "brief": "Implement `LineWrapper`, which wraps the kit's text to the terminal width without cutting a word, and counts icons and wide letters as two columns.\n\nSpecifications: REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 criterion 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criterion 5.\n\nWrite `src/hscaffold/terminal/lines/line_wrapper.py` (and an empty `__init__.py`) exactly to the interface. Use `rich.cells.cell_len` for one character's width, then apply the U+FE0F rule (rich is installed through typer; K11 declares it). It is a greedy wrap on spaces, where a word longer than the room left goes on its own line, whole. Follow AGENT.md: `ClassVar` constant, logger last, banners, Google docstrings, `List`/`Optional` from `typing`, a DEBUG log of what was decided in `wrap` (the number of lines, never the text), and import group comments. Files below `lines/` start with `line`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.lines.line_wrapper`, `class LineWrapper` (no base class):\n- `VARIATION_SELECTOR: ClassVar[str] = \"️\"`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def cell_width(self, text: str) -> int`: the columns the text takes. Each character counts as `rich.cells.cell_len` counts it (East Asian wide letters and wide emoji count 2), U+FE0F counts 0 and makes the character just before it count 2. No ANSI escape sequence is expected in the input.\n- `def wrap(self, text: str, width: Optional[int], indent: int = 0) -> List[str]`:\n  - splits `text` on `\"\\n\"` first; each source line is wrapped on its own, and an empty source line stays `\"\"`;\n  - `width` None returns the source lines unchanged (no wrapping added);\n  - otherwise greedy word wrap on spaces: no returned line has `cell_width > width`, but a word wider than the room left goes on a line of its own, whole, never cut (a path, a URL, a command);\n  - the second and later lines of one source line start with `indent` spaces, counted in the width;\n  - no line ends with a space;\n  - never returns an empty list (`\"\"` gives `[\"\"]`).",
    "done_when": "`uv run pytest tests/terminal/lines -n 2` passes; `uv run ruff check src/hscaffold/terminal/lines` and `uv run ruff format --check src/hscaffold/terminal/lines` pass; `uv run mypy src/hscaffold/terminal/lines` passes; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `hscaffold.terminal.lines.line_wrapper`, `class LineWrapper` (no base class):\n- `VARIATION_SELECTOR: ClassVar[str] = \"️\"`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def cell_width(self, text: str) -> int`: the columns the text takes. Each character counts as `rich.cells.cell_len` counts it (East Asian wide letters and wide emoji count 2), U+FE0F counts 0 and makes the character just before it count 2. No ANSI escape sequence is expected in the input.\n- `def wrap(self, text: str, width: Optional[int], indent: int = 0) -> List[str]`:\n  - splits `text` on `\"\\n\"` first; each source line is wrapped on its own, and an empty source line stays `\"\"`;\n  - `width` None returns the source lines unchanged (no wrapping added);\n  - otherwise greedy word wrap on spaces: no returned line has `cell_width > width`, but a word wider than the room left goes on a line of its own, whole, never cut (a path, a URL, a command);\n  - the second and later lines of one source line start with `indent` spaces, counted in the width;\n  - no line ends with a space;\n  - never returns an empty list (`\"\"` gives `[\"\"]`).",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Implement the colour theme and the icon set, and declare rich",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/terminal/themes/__init__.py",
      "src/hscaffold/terminal/themes/enums.py",
      "src/hscaffold/terminal/themes/theme_palette.py",
      "src/hscaffold/terminal/themes/theme_icons.py",
      "pyproject.toml",
      "uv.lock"
    ],
    "brief": "Implement the one colour theme and the one icon set of `hscaffold`, held only in the kit, and declare `rich` as a direct dependency.\n\nSpecifications: REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), REQ-T09-03 criterion 10 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md), D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 8 and 9.\n\nWork:\n- `themes/enums.py`: `LineKind` and `ThemeRole`, sorted by name, each `@unique` with its members under `Attributes:`.\n- `themes/theme_palette.py`: `ThemePalette`, whose `theme()` builds a `rich.theme.Theme` from `STYLES`, keyed by each role's value.\n- `themes/theme_icons.py`: `ThemeIcons`, holding every icon, word, marker and role as `ClassVar` constants. `command_icon` logs at ERROR, then raises `SETerminalUnknownIconError` from `hscaffold.terminal.exceptions` with a cause naming the command and an action naming the commands that have one (use the `exception-and-log-messages` skill).\n- Keep the emoji exactly as pinned, variation selectors included.\n- `pyproject.toml`: add `\"rich\"` to `[project].dependencies` with no version bound (the ticket picks none; typer already brings it). Add any character ruff's RUF001 flags in the icons (`ℹ` for instance) to `allowed-confusables`. Then run `uv lock` so that `uv.lock` records the direct dependency.\nFollow AGENT.md: one class per file, constants as `ClassVar` above the constructor, logger last, banners, Google docstrings, `Dict`/`List`/`FrozenSet`/`Optional` from `typing`, import group comments, British English. Files below `themes/` start with `theme` (`enums.py` is exempt).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.themes.enums` (sorted by name, each `@unique`, members listed under `Attributes:`):\n- `class LineKind(StrEnum)`: `DONE = \"done\"`, `FAILED = \"failed\"`, `INFORMATION = \"information\"`, `NEXT_STEP = \"next-step\"`, `REFUSED = \"refused\"`, `RUNNING = \"running\"`, `SKIPPED = \"skipped\"`, `WAITING = \"waiting\"`, `WARNING = \"warning\"`\n- `class ThemeRole(StrEnum)`: `ACCENT = \"accent\"`, `ERROR = \"error\"`, `INFORMATION = \"information\"`, `MUTED = \"muted\"`, `RUNNING = \"running\"`, `SUCCESS = \"success\"`, `WARNING = \"warning\"`\n\nModule `hscaffold.terminal.themes.theme_palette`, `class ThemePalette`:\n- `STYLES: ClassVar[Dict[ThemeRole, str]] = {SUCCESS: \"green\", WARNING: \"yellow\", ERROR: \"red\", INFORMATION: \"cyan\", RUNNING: \"blue\", MUTED: \"bright_black\", ACCENT: \"bold\"}`\n- `BASE_COLOURS: ClassVar[FrozenSet[str]]`: the 16 base ANSI colour names of rich: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white` and `bright_black` ... `bright_white`.\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def style(self, role: ThemeRole) -> str`\n- `def theme(self) -> rich.theme.Theme`: one style per role, named by the role's value (`\"success\"`, `\"muted\"`...).\n\nModule `hscaffold.terminal.themes.theme_icons`, `class ThemeIcons`:\n- `ICONS: ClassVar[Dict[LineKind, str]]`: DONE `\"✅\"`, FAILED `\"❌\"`, WARNING `\"⚠️\"`, INFORMATION `\"ℹ️\"`, WAITING `\"⏳\"`, RUNNING `\"🔄\"`, SKIPPED `\"⏭️\"`, REFUSED `\"🔒\"`, NEXT_STEP `\"💡\"`\n- `WORDS: ClassVar[Dict[LineKind, str]]`: DONE `\"done\"`, FAILED `\"failed\"`, WARNING `\"warning\"`, INFORMATION `\"information\"`, WAITING `\"waiting\"`, RUNNING `\"running\"`, SKIPPED `\"skipped\"`, REFUSED `\"refused\"`, NEXT_STEP `\"next step\"`\n- `MARKERS: ClassVar[Dict[LineKind, str]]`: DONE `\"[ok]\"`, FAILED `\"[x]\"`, WARNING `\"[!]\"`, INFORMATION `\"[i]\"`, WAITING `\"[..]\"`, RUNNING `\"[>]\"`, SKIPPED `\"[skip]\"`, REFUSED `\"[lock]\"`, NEXT_STEP `\"[next]\"`\n- `ROLES: ClassVar[Dict[LineKind, ThemeRole]]`: DONE SUCCESS, FAILED ERROR, WARNING WARNING, INFORMATION INFORMATION, WAITING MUTED, RUNNING RUNNING, SKIPPED MUTED, REFUSED WARNING, NEXT_STEP INFORMATION\n- `COMMAND_ICONS: ClassVar[Dict[str, str]]`: `init` 🧰, `adopt` 🔍, `upgrade` ♻️, `doctor` 🩺, `uninstall` 🗑️, `interview` 🎤, `spec` 📚, `rule` 📏, `hook` 🪝, `ticket` 🎫, `board` 🗂️, `release` 🚀, `qa` 🕵️, `credentials` 🔐, `team` 👥, `config` ⚙️, `add` ♻️, `remove` ♻️, `override` ♻️, `unmanage` ♻️\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def icon(self, kind: LineKind) -> str`\n- `def word(self, kind: LineKind) -> str`\n- `def marker(self, kind: LineKind) -> str`\n- `def role(self, kind: LineKind) -> ThemeRole`\n- `def badge(self, kind: LineKind, plain: bool) -> str`: `\"✅ done\"` when `plain` is False, `\"[ok] done\"` when True.\n- `def command_icon(self, command: str) -> str`: raises `SETerminalUnknownIconError` (from `hscaffold.terminal.exceptions`, a `SETerminalError(SEError)` with exit code 1) for a name not in `COMMAND_ICONS`.\n- `def every_icon(self) -> List[str]`: the values of `ICONS` then of `COMMAND_ICONS`, each once, in that order.",
    "done_when": "`uv run pytest tests/terminal/themes -n 2` passes (the ownership scan included); `uv run ruff check src/hscaffold/terminal/themes` and `uv run ruff format --check src/hscaffold/terminal/themes` pass; `uv run mypy src/hscaffold/terminal/themes` passes; `uv lock --check` passes; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `hscaffold.terminal.themes.enums` (sorted by name, each `@unique`, members listed under `Attributes:`):\n- `class LineKind(StrEnum)`: `DONE = \"done\"`, `FAILED = \"failed\"`, `INFORMATION = \"information\"`, `NEXT_STEP = \"next-step\"`, `REFUSED = \"refused\"`, `RUNNING = \"running\"`, `SKIPPED = \"skipped\"`, `WAITING = \"waiting\"`, `WARNING = \"warning\"`\n- `class ThemeRole(StrEnum)`: `ACCENT = \"accent\"`, `ERROR = \"error\"`, `INFORMATION = \"information\"`, `MUTED = \"muted\"`, `RUNNING = \"running\"`, `SUCCESS = \"success\"`, `WARNING = \"warning\"`\n\nModule `hscaffold.terminal.themes.theme_palette`, `class ThemePalette`:\n- `STYLES: ClassVar[Dict[ThemeRole, str]] = {SUCCESS: \"green\", WARNING: \"yellow\", ERROR: \"red\", INFORMATION: \"cyan\", RUNNING: \"blue\", MUTED: \"bright_black\", ACCENT: \"bold\"}`\n- `BASE_COLOURS: ClassVar[FrozenSet[str]]`: the 16 base ANSI colour names of rich: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white` and `bright_black` ... `bright_white`.\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def style(self, role: ThemeRole) -> str`\n- `def theme(self) -> rich.theme.Theme`: one style per role, named by the role's value (`\"success\"`, `\"muted\"`...).\n\nModule `hscaffold.terminal.themes.theme_icons`, `class ThemeIcons`:\n- `ICONS: ClassVar[Dict[LineKind, str]]`: DONE `\"✅\"`, FAILED `\"❌\"`, WARNING `\"⚠️\"`, INFORMATION `\"ℹ️\"`, WAITING `\"⏳\"`, RUNNING `\"🔄\"`, SKIPPED `\"⏭️\"`, REFUSED `\"🔒\"`, NEXT_STEP `\"💡\"`\n- `WORDS: ClassVar[Dict[LineKind, str]]`: DONE `\"done\"`, FAILED `\"failed\"`, WARNING `\"warning\"`, INFORMATION `\"information\"`, WAITING `\"waiting\"`, RUNNING `\"running\"`, SKIPPED `\"skipped\"`, REFUSED `\"refused\"`, NEXT_STEP `\"next step\"`\n- `MARKERS: ClassVar[Dict[LineKind, str]]`: DONE `\"[ok]\"`, FAILED `\"[x]\"`, WARNING `\"[!]\"`, INFORMATION `\"[i]\"`, WAITING `\"[..]\"`, RUNNING `\"[>]\"`, SKIPPED `\"[skip]\"`, REFUSED `\"[lock]\"`, NEXT_STEP `\"[next]\"`\n- `ROLES: ClassVar[Dict[LineKind, ThemeRole]]`: DONE SUCCESS, FAILED ERROR, WARNING WARNING, INFORMATION INFORMATION, WAITING MUTED, RUNNING RUNNING, SKIPPED MUTED, REFUSED WARNING, NEXT_STEP INFORMATION\n- `COMMAND_ICONS: ClassVar[Dict[str, str]]`: `init` 🧰, `adopt` 🔍, `upgrade` ♻️, `doctor` 🩺, `uninstall` 🗑️, `interview` 🎤, `spec` 📚, `rule` 📏, `hook` 🪝, `ticket` 🎫, `board` 🗂️, `release` 🚀, `qa` 🕵️, `credentials` 🔐, `team` 👥, `config` ⚙️, `add` ♻️, `remove` ♻️, `override` ♻️, `unmanage` ♻️\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def icon(self, kind: LineKind) -> str`\n- `def word(self, kind: LineKind) -> str`\n- `def marker(self, kind: LineKind) -> str`\n- `def role(self, kind: LineKind) -> ThemeRole`\n- `def badge(self, kind: LineKind, plain: bool) -> str`: `\"✅ done\"` when `plain` is False, `\"[ok] done\"` when True.\n- `def command_icon(self, command: str) -> str`: raises `SETerminalUnknownIconError` (from `hscaffold.terminal.exceptions`, a `SETerminalError(SEError)` with exit code 1) for a name not in `COMMAND_ICONS`.\n- `def every_icon(self) -> List[str]`: the values of `ICONS` then of `COMMAND_ICONS`, each once, in that order.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Implement TerminalConsole, the one writer of the kit",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/terminal/consoles/__init__.py",
      "src/hscaffold/terminal/consoles/console.py"
    ],
    "brief": "Implement `TerminalConsole`, the one object through which every command prints. It draws rich output with the theme and the icons, or plain output with ASCII markers and no escape code, wraps to the width, and never raises an encoding error.\n\nSpecifications: REQ-T09-01 criteria 9 and 10 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 criteria 1, 5 and 6 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md), D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2, 3, 5, 8 and 10.\n\nWrite `src/hscaffold/terminal/consoles/console.py` (and an empty `__init__.py`) exactly to the interface:\n- In plain mode write with `write()` only, never through rich, so that no ESC or CR can appear.\n- In rich mode print `rich.text.Text` objects through `renderer()`, styled by the theme's role names. Wrap with `LineWrapper` yourself, so that the line breaks are the same in both modes (`soft_wrap=True`, so that rich adds none).\n- The encoding fallback is `text.encode(encoding, errors=\"replace\").decode(encoding)` with `probe.encoding()`. In rich mode the out stream is UTF-8 by definition of `ModeProbe.is_plain`.\n- `legacy_windows=False` keeps the snapshots the same on Windows when the stream is not the real console.\nFollow AGENT.md in full:\n- constants as `ClassVar`, logger last, and default collaborators built without a logger;\n- banners, private helpers starting with `_`, sync methods only;\n- Google docstrings with `Args:`/`Returns:`;\n- DEBUG logs for the decisions (plain or rich, table or lines), never the printed text;\n- no `print`, `Optional`/`Sequence`/`Tuple` from `typing`, import group comments, British English.\nFiles below `consoles/` start with `console`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.consoles.console`, `class TerminalConsole` (no base class):\n- `RULE_MAX: ClassVar[int] = 80`, `TABLE_MIN_WIDTH: ClassVar[int] = 80`, `INPUT_MARKER: ClassVar[str] = \"> \"`, `RICH_RULE: ClassVar[str] = \"─\"`, `PLAIN_RULE: ClassVar[str] = \"-\"`\n- Attributes: `probe` (ModeProbe), `palette` (ThemePalette), `icons` (ThemeIcons), `wrapper` (LineWrapper), `logger` (Logger).\n- `def __init__(self, probe: Optional[ModeProbe] = None, palette: Optional[ThemePalette] = None, icons: Optional[ThemeIcons] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None) -> None`: each None means a default instance, built without passing a logger.\n- `def renderer(self) -> rich.console.Console`: a rich Console on `probe.out_stream()`, built at each call:\n  - `width = probe.width() or 80`;\n  - `force_terminal = not plain`, `no_color = plain`, `color_system = \"standard\"` (None when plain);\n  - `theme = palette.theme()`;\n  - `highlight=False`, `markup=False`, `emoji=False`, `soft_wrap=True`;\n  - `legacy_windows=False` unless the out stream is `sys.__stdout__` (then rich decides).\n- `def write(self, text: str) -> None`: writes `text` and `\"\\n\"` to `probe.out_stream()` and flushes. Each character the stream's encoding (`probe.encoding()`) cannot hold is replaced by `\"?\"`, so it never raises `UnicodeEncodeError`. In plain mode it never writes an ESC or a CR.\n- `def header(self, command: str, title: str) -> None`:\n  - rich: `f\"{icons.command_icon(command)} {command}: {title}\"` in the accent style, wrapped;\n  - plain: `f\"{command}: {title}\"`, wrapped;\n  - then a rule of `min(probe.width() or RULE_MAX, RULE_MAX)` characters: `RICH_RULE` in the muted style in rich mode, `PLAIN_RULE` in plain mode.\n- `def line(self, kind: LineKind, text: str) -> None`: `f\"{icons.badge(kind, plain)} {text}\"`, wrapped to `probe.width()` with a continuation indent of the badge's cell width plus 1. In rich mode the badge is in the style of `icons.role(kind)` and the text is unstyled. Plain mode has no colour.\n- `def text(self, text: str, role: Optional[ThemeRole] = None) -> None`: the text wrapped to the width, styled by `role` in rich mode.\n- `def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None`: in rich mode with `probe.width()` of at least `TABLE_MIN_WIDTH`, a rich `Table` with the two headers (accent) and one row per pair. Otherwise (plain, width None or below 80), one `f\"{name}: {value}\"` line per row, wrapped with an indent of 2.\n- `def read(self, question: str) -> Optional[str]`:\n  - writes the question wrapped to the width (accent in rich mode), then `INPUT_MARKER` with no line break;\n  - reads one line from `probe.in_stream()`, and returns None at the end of input (`readline() == \"\"`), else the line stripped of surrounding whitespace;\n  - when the in stream has no file descriptor (`fileno()` raises, as for `io.StringIO`), writes the answer and `\"\\n\"` itself, as a terminal's echo would.\nIt builds on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`is_plain()`, `is_interactive()`, `width() -> Optional[int]`, `encoding()`, `out_stream()`, `in_stream()`; its constructor is `ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`), on `hscaffold.terminal.themes.theme_palette.ThemePalette`, on `hscaffold.terminal.themes.theme_icons.ThemeIcons` (`badge(kind, plain)`, `role(kind)`, `command_icon(command)`), on `hscaffold.terminal.themes.enums.LineKind`/`ThemeRole`, and on `hscaffold.terminal.lines.line_wrapper.LineWrapper` (`cell_width`, `wrap(text, width, indent)`).",
    "done_when": "`uv run pytest tests/terminal/consoles -n 2` passes, the child-process cases included; `uv run ruff check src/hscaffold/terminal/consoles` and `uv run ruff format --check src/hscaffold/terminal/consoles` pass; `uv run mypy src/hscaffold/terminal/consoles` passes; `uv run pytest tests/conventions tests/terminal/themes -n 2` passes.",
    "interface": "Module `hscaffold.terminal.consoles.console`, `class TerminalConsole` (no base class):\n- `RULE_MAX: ClassVar[int] = 80`, `TABLE_MIN_WIDTH: ClassVar[int] = 80`, `INPUT_MARKER: ClassVar[str] = \"> \"`, `RICH_RULE: ClassVar[str] = \"─\"`, `PLAIN_RULE: ClassVar[str] = \"-\"`\n- Attributes: `probe` (ModeProbe), `palette` (ThemePalette), `icons` (ThemeIcons), `wrapper` (LineWrapper), `logger` (Logger).\n- `def __init__(self, probe: Optional[ModeProbe] = None, palette: Optional[ThemePalette] = None, icons: Optional[ThemeIcons] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None) -> None`: each None means a default instance, built without passing a logger.\n- `def renderer(self) -> rich.console.Console`: a rich Console on `probe.out_stream()`, built at each call:\n  - `width = probe.width() or 80`;\n  - `force_terminal = not plain`, `no_color = plain`, `color_system = \"standard\"` (None when plain);\n  - `theme = palette.theme()`;\n  - `highlight=False`, `markup=False`, `emoji=False`, `soft_wrap=True`;\n  - `legacy_windows=False` unless the out stream is `sys.__stdout__` (then rich decides).\n- `def write(self, text: str) -> None`: writes `text` and `\"\\n\"` to `probe.out_stream()` and flushes. Each character the stream's encoding (`probe.encoding()`) cannot hold is replaced by `\"?\"`, so it never raises `UnicodeEncodeError`. In plain mode it never writes an ESC or a CR.\n- `def header(self, command: str, title: str) -> None`:\n  - rich: `f\"{icons.command_icon(command)} {command}: {title}\"` in the accent style, wrapped;\n  - plain: `f\"{command}: {title}\"`, wrapped;\n  - then a rule of `min(probe.width() or RULE_MAX, RULE_MAX)` characters: `RICH_RULE` in the muted style in rich mode, `PLAIN_RULE` in plain mode.\n- `def line(self, kind: LineKind, text: str) -> None`: `f\"{icons.badge(kind, plain)} {text}\"`, wrapped to `probe.width()` with a continuation indent of the badge's cell width plus 1. In rich mode the badge is in the style of `icons.role(kind)` and the text is unstyled. Plain mode has no colour.\n- `def text(self, text: str, role: Optional[ThemeRole] = None) -> None`: the text wrapped to the width, styled by `role` in rich mode.\n- `def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None`: in rich mode with `probe.width()` of at least `TABLE_MIN_WIDTH`, a rich `Table` with the two headers (accent) and one row per pair. Otherwise (plain, width None or below 80), one `f\"{name}: {value}\"` line per row, wrapped with an indent of 2.\n- `def read(self, question: str) -> Optional[str]`:\n  - writes the question wrapped to the width (accent in rich mode), then `INPUT_MARKER` with no line break;\n  - reads one line from `probe.in_stream()`, and returns None at the end of input (`readline() == \"\"`), else the line stripped of surrounding whitespace;\n  - when the in stream has no file descriptor (`fileno()` raises, as for `io.StringIO`), writes the answer and `\"\\n\"` itself, as a terminal's echo would.\nIt builds on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`is_plain()`, `is_interactive()`, `width() -> Optional[int]`, `encoding()`, `out_stream()`, `in_stream()`; its constructor is `ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`), on `hscaffold.terminal.themes.theme_palette.ThemePalette`, on `hscaffold.terminal.themes.theme_icons.ThemeIcons` (`badge(kind, plain)`, `role(kind)`, `command_icon(command)`), on `hscaffold.terminal.themes.enums.LineKind`/`ThemeRole`, and on `hscaffold.terminal.lines.line_wrapper.LineWrapper` (`cell_width`, `wrap(text, width, indent)`).",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Implement the prompts: text, confirm, choice, multiple choice and non-interactive mode",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K13"
    ],
    "files": [
      "src/hscaffold/terminal/prompts/__init__.py",
      "src/hscaffold/terminal/prompts/enums.py",
      "src/hscaffold/terminal/prompts/prompt.py",
      "src/hscaffold/terminal/prompts/prompt_text.py",
      "src/hscaffold/terminal/prompts/prompt_confirm.py",
      "src/hscaffold/terminal/prompts/choices/__init__.py",
      "src/hscaffold/terminal/prompts/choices/prompt_choice.py",
      "src/hscaffold/terminal/prompts/choices/prompt_multiple_choice.py"
    ],
    "brief": "Implement the prompts of the kit. Each has a default and a help line, refuses a value it does not offer and asks again, and in non-interactive mode never waits: it raises an error that names the option or `harness.yaml` key that answers it (exit code 2), and a confirmation returns the unattended outcome.\n\nSpecifications: REQ-T09-01 criteria 1 to 5, 9 and 10 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-02 criteria 1 to 3, 6 and 7 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 1, 6 and 7.\n\nWrite the files exactly to the interface:\n- `Prompt` is a generic abstract base (`AnswerT = TypeVar(\"AnswerT\")` at module level, the one module-level assignment allowed) whose `ask` holds the shared loop.\n- `ask` is the template: the subclasses implement `_question_line` and `_parse` and never re-implement `ask`. `ConfirmPrompt` overrides `_unattended`.\n- `ChoicePrompt` and `MultipleChoicePrompt` live in the sub-folder `choices/`, because `prompts/` holds five Python files (four modules and `enums.py`).\n- Every refusal and help line goes through `console.line`, so that the icon and its word come from the kit.\n- Log at ERROR just before each `raise`, and at INFO the outcome of `ask` (the question's `answer_from`, never the answer typed, since it may be a secret).\n- Messages: use the `exception-and-log-messages` skill, one sentence per source line, with `# noqa: E501` on the first.\nFollow AGENT.md in full:\n- the abstract methods under \"Internal Helpers Methods\", starting with `_`;\n- the logger last in every constructor, `Sequence`/`List`/`Optional` from `typing`, no `|`, no `Any`/`object`;\n- Google docstrings with `Args:`/`Returns:`/`Raises:`;\n- `ConfirmAnswer` in `prompts/enums.py`, `@unique`, members under `Attributes:`;\n- `match`/`case` where you branch on it.\nEvery file below `prompts/` starts with `prompt` (`enums.py` exempt).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.prompts.enums`: `@unique class ConfirmAnswer(StrEnum)`: `NO = \"no\"`, `UNATTENDED = \"unattended\"`, `YES = \"yes\"`.\n\nModule `hscaffold.terminal.prompts.prompt`:\n- `AnswerT = TypeVar(\"AnswerT\")`\n- `class Prompt(ABC, Generic[AnswerT])`:\n  - `HELP_KEY: ClassVar[str] = \"?\"`, `HELP_HINT: ClassVar[str] = \"(? for help)\"`\n  - Attributes: `console` (TerminalConsole), `question` (str), `answer_from` (str: the option or `harness.yaml` key that answers it without a terminal), `help_text` (Optional[str]), `logger`.\n  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n  - Internal, abstract: `def _question_line(self) -> str`, and `def _parse(self, raw: str) -> Optional[AnswerT]`. None means refused: the subclass has already written its refusal with `console.line(LineKind.WARNING, ...)`.\n  - Internal: `def _unattended(self) -> AnswerT`, which by default logs at ERROR and raises `SETerminalNonInteractiveError`.\n  - `def ask(self) -> AnswerT`:\n    1. When `not console.probe.is_interactive()`, return `self._unattended()`, with nothing written to stdout and nothing read from stdin.\n    2. Loop: `raw = console.read(self._question_line())`.\n       - `raw` None (end of input) raises `SETerminalNonInteractiveError`.\n       - `raw == HELP_KEY` with a `help_text` writes `console.line(LineKind.INFORMATION, help_text)` and asks again.\n       - Otherwise `answer = self._parse(raw)`: None asks again, and any other value is returned.\n  - `SETerminalNonInteractiveError(cause, action)`: `cause` is one sentence holding the question (such as `f\"No terminal to answer the question: {question}\"`, ending with a full stop), and `action` holds `answer_from` verbatim (such as `f\"Give the answer with {answer_from}.\"`). Its `exit_code` is `ExitCode.USAGE` (2).\n\nModule `hscaffold.terminal.prompts.prompt_text`, `class TextPrompt(Prompt[str])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `question`, then `f\" [{default}]\"` when there is a default, then `\" (? for help)\"` when there is a help line.\n- `\"\"` gives the default when there is one, else a warning line (\"An answer is needed.\") and the question again. Any other answer is returned as typed (already stripped).\n\nModule `hscaffold.terminal.prompts.prompt_confirm`, `class ConfirmPrompt(Prompt[ConfirmAnswer])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: bool = True, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `f\"{question} [Y/n]\"` (default True) or `f\"{question} [y/N]\"`, then the help hint when there is a help line.\n- `y` and `yes` give `YES`, and `n` and `no` give `NO`, in any case. `\"\"` gives the default. Anything else writes a warning line naming `y` and `n` and asks again.\n- `_unattended()` returns `ConfirmAnswer.UNATTENDED` and writes and reads nothing.\n\nModule `hscaffold.terminal.prompts.choices.prompt_choice`, `class ChoicePrompt(Prompt[str])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `f\"{question} ({'/'.join(choices)})\"`, then `f\" [{default}]\"` when there is a default, then the help hint.\n- `\"\"` gives the default when there is one. A value equal to a choice, ignoring case, gives that choice as offered. Anything else writes a warning line holding the value typed and every allowed value, and asks again.\n\nModule `hscaffold.terminal.prompts.choices.prompt_multiple_choice`, `class MultipleChoicePrompt(Prompt[List[str]])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], defaults: Sequence[str] = (), help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Before each question, `console.text` of one line per choice: `f\"{n}. [x] {choice}\"` when it is in `defaults`, else `f\"{n}. [ ] {choice}\"`, with n from 1.\n- Question line: `f\"{question} (numbers separated by commas)\"`, then `f\" [{numbers of the defaults joined by ','}]\"` when there are defaults, then the help hint.\n- `\"\"` gives the defaults, in offered order. Numbers separated by commas and/or spaces, each from 1 to N, give the chosen choices in offered order, each once. Anything else writes a warning line naming `f\"1 to {N}\"` and asks again.\n\nThe prompts build on `hscaffold.terminal.consoles.console.TerminalConsole` (`probe`, `read(question) -> Optional[str]`, `line(kind, text)`, `text(text, role=None)`), on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, `is_interactive()`), on `hscaffold.terminal.themes.enums.LineKind`, and on `hscaffold.terminal.exceptions.SETerminalNonInteractiveError`.",
    "done_when": "`uv run pytest tests/terminal/prompts -n 2` passes; `uv run ruff check src/hscaffold/terminal/prompts` and `uv run ruff format --check src/hscaffold/terminal/prompts` pass; `uv run mypy src/hscaffold/terminal/prompts` passes; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `hscaffold.terminal.prompts.enums`: `@unique class ConfirmAnswer(StrEnum)`: `NO = \"no\"`, `UNATTENDED = \"unattended\"`, `YES = \"yes\"`.\n\nModule `hscaffold.terminal.prompts.prompt`:\n- `AnswerT = TypeVar(\"AnswerT\")`\n- `class Prompt(ABC, Generic[AnswerT])`:\n  - `HELP_KEY: ClassVar[str] = \"?\"`, `HELP_HINT: ClassVar[str] = \"(? for help)\"`\n  - Attributes: `console` (TerminalConsole), `question` (str), `answer_from` (str: the option or `harness.yaml` key that answers it without a terminal), `help_text` (Optional[str]), `logger`.\n  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n  - Internal, abstract: `def _question_line(self) -> str`, and `def _parse(self, raw: str) -> Optional[AnswerT]`. None means refused: the subclass has already written its refusal with `console.line(LineKind.WARNING, ...)`.\n  - Internal: `def _unattended(self) -> AnswerT`, which by default logs at ERROR and raises `SETerminalNonInteractiveError`.\n  - `def ask(self) -> AnswerT`:\n    1. When `not console.probe.is_interactive()`, return `self._unattended()`, with nothing written to stdout and nothing read from stdin.\n    2. Loop: `raw = console.read(self._question_line())`.\n       - `raw` None (end of input) raises `SETerminalNonInteractiveError`.\n       - `raw == HELP_KEY` with a `help_text` writes `console.line(LineKind.INFORMATION, help_text)` and asks again.\n       - Otherwise `answer = self._parse(raw)`: None asks again, and any other value is returned.\n  - `SETerminalNonInteractiveError(cause, action)`: `cause` is one sentence holding the question (such as `f\"No terminal to answer the question: {question}\"`, ending with a full stop), and `action` holds `answer_from` verbatim (such as `f\"Give the answer with {answer_from}.\"`). Its `exit_code` is `ExitCode.USAGE` (2).\n\nModule `hscaffold.terminal.prompts.prompt_text`, `class TextPrompt(Prompt[str])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `question`, then `f\" [{default}]\"` when there is a default, then `\" (? for help)\"` when there is a help line.\n- `\"\"` gives the default when there is one, else a warning line (\"An answer is needed.\") and the question again. Any other answer is returned as typed (already stripped).\n\nModule `hscaffold.terminal.prompts.prompt_confirm`, `class ConfirmPrompt(Prompt[ConfirmAnswer])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: bool = True, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `f\"{question} [Y/n]\"` (default True) or `f\"{question} [y/N]\"`, then the help hint when there is a help line.\n- `y` and `yes` give `YES`, and `n` and `no` give `NO`, in any case. `\"\"` gives the default. Anything else writes a warning line naming `y` and `n` and asks again.\n- `_unattended()` returns `ConfirmAnswer.UNATTENDED` and writes and reads nothing.\n\nModule `hscaffold.terminal.prompts.choices.prompt_choice`, `class ChoicePrompt(Prompt[str])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], default: Optional[str] = None, help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Question line: `f\"{question} ({'/'.join(choices)})\"`, then `f\" [{default}]\"` when there is a default, then the help hint.\n- `\"\"` gives the default when there is one. A value equal to a choice, ignoring case, gives that choice as offered. Anything else writes a warning line holding the value typed and every allowed value, and asks again.\n\nModule `hscaffold.terminal.prompts.choices.prompt_multiple_choice`, `class MultipleChoicePrompt(Prompt[List[str]])`:\n- `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], defaults: Sequence[str] = (), help_text: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- Before each question, `console.text` of one line per choice: `f\"{n}. [x] {choice}\"` when it is in `defaults`, else `f\"{n}. [ ] {choice}\"`, with n from 1.\n- Question line: `f\"{question} (numbers separated by commas)\"`, then `f\" [{numbers of the defaults joined by ','}]\"` when there are defaults, then the help hint.\n- `\"\"` gives the defaults, in offered order. Numbers separated by commas and/or spaces, each from 1 to N, give the chosen choices in offered order, each once. Anything else writes a warning line naming `f\"1 to {N}\"` and asks again.\n\nThe prompts build on `hscaffold.terminal.consoles.console.TerminalConsole` (`probe`, `read(question) -> Optional[str]`, `line(kind, text)`, `text(text, role=None)`), on `hscaffold.terminal.modes.mode_probe.ModeProbe` (`ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, `is_interactive()`), on `hscaffold.terminal.themes.enums.LineKind`, and on `hscaffold.terminal.exceptions.SETerminalNonInteractiveError`.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "Implement the summary shown before anything is written (SummaryTable)",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13"
    ],
    "files": [
      "src/hscaffold/terminal/summaries/__init__.py",
      "src/hscaffold/terminal/summaries/summary_table.py"
    ],
    "brief": "Implement `SummaryTable`, which lists every answer with its `harness.yaml` key and every group of files that will be written. It is a table on a wide rich terminal and a list of `name: value` lines on a narrow or plain one.\n\nSpecifications: REQ-T09-01 criterion 8 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-05 criteria 2 and 3 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-03 criterion 9 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2, 3 and 5.\n\nWrite `src/hscaffold/terminal/summaries/summary_table.py` (and an empty `__init__.py`) exactly to the interface. Draw only through `TerminalConsole.text` and `TerminalConsole.table`, so that the console decides between the table and the lines, and never import rich here. It writes no file and asks nothing: confirming is the command's `ConfirmPrompt`. Follow AGENT.md: constants as `ClassVar`, logger last, banners, Google docstrings, an INFO log of what `show` drew (counts only, never the values), `List`/`Tuple`/`Optional` from `typing`, import group comments. Files below `summaries/` start with `summary`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.summaries.summary_table`, `class SummaryTable` (no base class):\n- `ANSWERS_TITLE: ClassVar[str] = \"Answers\"`, `FILES_TITLE: ClassVar[str] = \"Files to write\"`, `KEY_HEADERS: ClassVar[Tuple[str, str]] = (\"Key\", \"Answer\")`, `FILE_HEADERS: ClassVar[Tuple[str, str]] = (\"Group\", \"Files\")`\n- Attributes: `console` (TerminalConsole), `title` (str), `answers` (List[Tuple[str, str]]), `file_groups` (List[Tuple[str, int]]), `logger`.\n- `def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger] = None) -> None`\n- `def answer(self, key: str, value: str) -> None`: adds one answer with its `harness.yaml` key, kept in the order added.\n- `def file_group(self, name: str, count: int) -> None`: adds one group of files to write, kept in the order added.\n- `def show(self) -> None`:\n  1. `console.text(title, ThemeRole.ACCENT)`;\n  2. `console.text(ANSWERS_TITLE, ThemeRole.ACCENT)`, then `console.table(answers, KEY_HEADERS)`;\n  3. `console.text(FILES_TITLE, ThemeRole.ACCENT)`, then `console.table([(name, \"1 file\" when count == 1 else f\"{count} files\")], FILE_HEADERS)`.\n  It writes no file and asks nothing.\nIt builds on `hscaffold.terminal.consoles.console.TerminalConsole`:\n- `TerminalConsole(probe=None, palette=None, icons=None, wrapper=None, logger=None)`;\n- `text(text, role=None)`;\n- `table(rows, headers)`: a rich table in rich mode at 80 columns or more, else one `name: value` line per row.\nIt also builds on `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, on `hscaffold.terminal.themes.enums.ThemeRole` and on `hscaffold.terminal.lines.line_wrapper.LineWrapper.cell_width`.",
    "done_when": "`uv run pytest tests/terminal/summaries -n 2` passes; `uv run ruff check src/hscaffold/terminal/summaries` and `uv run ruff format --check src/hscaffold/terminal/summaries` pass; `uv run mypy src/hscaffold/terminal/summaries` passes; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `hscaffold.terminal.summaries.summary_table`, `class SummaryTable` (no base class):\n- `ANSWERS_TITLE: ClassVar[str] = \"Answers\"`, `FILES_TITLE: ClassVar[str] = \"Files to write\"`, `KEY_HEADERS: ClassVar[Tuple[str, str]] = (\"Key\", \"Answer\")`, `FILE_HEADERS: ClassVar[Tuple[str, str]] = (\"Group\", \"Files\")`\n- Attributes: `console` (TerminalConsole), `title` (str), `answers` (List[Tuple[str, str]]), `file_groups` (List[Tuple[str, int]]), `logger`.\n- `def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger] = None) -> None`\n- `def answer(self, key: str, value: str) -> None`: adds one answer with its `harness.yaml` key, kept in the order added.\n- `def file_group(self, name: str, count: int) -> None`: adds one group of files to write, kept in the order added.\n- `def show(self) -> None`:\n  1. `console.text(title, ThemeRole.ACCENT)`;\n  2. `console.text(ANSWERS_TITLE, ThemeRole.ACCENT)`, then `console.table(answers, KEY_HEADERS)`;\n  3. `console.text(FILES_TITLE, ThemeRole.ACCENT)`, then `console.table([(name, \"1 file\" when count == 1 else f\"{count} files\")], FILE_HEADERS)`.\n  It writes no file and asks nothing.\nIt builds on `hscaffold.terminal.consoles.console.TerminalConsole`:\n- `TerminalConsole(probe=None, palette=None, icons=None, wrapper=None, logger=None)`;\n- `text(text, role=None)`;\n- `table(rows, headers)`: a rich table in rich mode at 80 columns or more, else one `name: value` line per row.\nIt also builds on `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`, on `hscaffold.terminal.themes.enums.ThemeRole` and on `hscaffold.terminal.lines.line_wrapper.LineWrapper.cell_width`.",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "Implement the progress of long steps (ProgressTracker)",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K09",
      "K13"
    ],
    "files": [
      "src/hscaffold/terminal/progress/__init__.py",
      "src/hscaffold/terminal/progress/enums.py",
      "src/hscaffold/terminal/progress/progress_tracker.py"
    ],
    "brief": "Implement `ProgressTracker`. In rich mode it shows each long step with its state word, a bar with a count when the total is known, and its time. In plain mode it writes one line when a step starts and one when it ends, and redraws nothing.\n\nSpecifications: REQ-T09-01 criterion 6 and its measure (at most 10 redraws a second, Proposed) (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-03 criteria 1, 5 and 6 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-05 criterion 2 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 2 and 4.\n\nWrite the files exactly to the interface:\n- In rich mode use `rich.progress.Progress` (or `rich.live.Live`) on `console.renderer()` with `transient=True` and `auto_refresh=False`. Refresh in `begin_step` and in `advance` only when at least 1/`REFRESH_PER_SECOND` s has passed by the injected clock, so that a scripted run is deterministic and its snapshot is stable.\n- Leave the bar out and keep the `n/total unit` count when `probe.width()` is None or below 80.\n- In plain mode write through `console.write` only.\n- Do not name a method `start`, `stop` or `run` (the `runnable-lifecycle` convention).\n- Log at ERROR before each `raise` of `SETerminalProgressError`, with a cause and an action (the `exception-and-log-messages` skill). Log at INFO the end of each step (its number and state).\nFollow AGENT.md: `StepState` in `progress/enums.py`, `@unique`, members under `Attributes:`; `match`/`case` on it; constants as `ClassVar`; logger last; banners; Google docstrings with `Raises:`; `Callable`/`Dict`/`Optional` from `typing`; import group comments. Files below `progress/` start with `progress` (`enums.py` exempt).\n\nInterface (the tests and the code meet on it): Module `hscaffold.terminal.progress.enums`: `@unique class StepState(StrEnum)`: `DONE = \"done\"`, `FAILED = \"failed\"`, `PENDING = \"pending\"`, `RUNNING = \"running\"`, `SKIPPED = \"skipped\"`.\n\nModule `hscaffold.terminal.progress.progress_tracker`, `class ProgressTracker` (no base class, no `start`, `stop` or `run` method):\n- `REFRESH_PER_SECOND: ClassVar[int] = 10`\n- `STATE_KINDS: ClassVar[Dict[StepState, LineKind]]`: DONE to `LineKind.DONE`, FAILED to `LineKind.FAILED`, PENDING to `LineKind.WAITING`, RUNNING to `LineKind.RUNNING`, SKIPPED to `LineKind.SKIPPED`.\n- `def __init__(self, console: TerminalConsole, total_steps: int, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None`: `clock` None means `time.monotonic`.\n- `def begin_step(self, name: str, total: Optional[int] = None, unit: str = \"files\") -> None`:\n  - raises `SETerminalProgressError` when a step is running, or when `total_steps` steps have already begun;\n  - plain mode writes `f\"step {n}/{total_steps} {name}: {icons.badge(LineKind.RUNNING, True)}\"`, which is `step 1/2 Claude Code (project): [>] running`;\n  - rich mode shows a transient live line with the running badge, `step n/N name`, a bar with `f\"{done}/{total} {unit}\"` when `total` is known (the bar left out and the count kept when the width is below 80 or None), and the elapsed time;\n  - the live line is redrawn only by `begin_step` and `advance` (no refresh thread, `auto_refresh=False`), at most `REFRESH_PER_SECOND` times a second by the clock.\n- `def advance(self, amount: int = 1) -> None`: raises `SETerminalProgressError` when no step is running. Writes nothing in plain mode.\n- `def end_step(self, state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`:\n  - raises `SETerminalProgressError` when no step is running, or for `PENDING` and `RUNNING`;\n  - removes the live line (rich mode), then writes one line, wrapped with an indent of 2: `f\"step {n}/{N} {name}: {badge}\"`, then `f\", {count} {unit}\"` when `advance` was called, then `f\", {detail}\"` when given, then `f\", {seconds:.1f} s\"` (seconds by the clock since `begin_step`);\n  - the badge is `icons.badge(STATE_KINDS[state], plain)`: coloured by its role in rich mode, plain text in plain mode.\nIt builds on:\n- `hscaffold.terminal.consoles.console.TerminalConsole`: `probe`, `icons`, `palette`, `wrapper`, `renderer() -> rich.console.Console`, `write(text)`;\n- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`: `is_plain()`, `width() -> Optional[int]`;\n- `hscaffold.terminal.themes.enums.LineKind`;\n- `hscaffold.terminal.themes.theme_icons.ThemeIcons.badge(kind, plain)`;\n- `hscaffold.terminal.exceptions.SETerminalProgressError`.",
    "done_when": "`uv run pytest tests/terminal/progress -n 2` passes; `uv run ruff check src/hscaffold/terminal/progress` and `uv run ruff format --check src/hscaffold/terminal/progress` pass; `uv run mypy src/hscaffold/terminal/progress` passes; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `hscaffold.terminal.progress.enums`: `@unique class StepState(StrEnum)`: `DONE = \"done\"`, `FAILED = \"failed\"`, `PENDING = \"pending\"`, `RUNNING = \"running\"`, `SKIPPED = \"skipped\"`.\n\nModule `hscaffold.terminal.progress.progress_tracker`, `class ProgressTracker` (no base class, no `start`, `stop` or `run` method):\n- `REFRESH_PER_SECOND: ClassVar[int] = 10`\n- `STATE_KINDS: ClassVar[Dict[StepState, LineKind]]`: DONE to `LineKind.DONE`, FAILED to `LineKind.FAILED`, PENDING to `LineKind.WAITING`, RUNNING to `LineKind.RUNNING`, SKIPPED to `LineKind.SKIPPED`.\n- `def __init__(self, console: TerminalConsole, total_steps: int, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None`: `clock` None means `time.monotonic`.\n- `def begin_step(self, name: str, total: Optional[int] = None, unit: str = \"files\") -> None`:\n  - raises `SETerminalProgressError` when a step is running, or when `total_steps` steps have already begun;\n  - plain mode writes `f\"step {n}/{total_steps} {name}: {icons.badge(LineKind.RUNNING, True)}\"`, which is `step 1/2 Claude Code (project): [>] running`;\n  - rich mode shows a transient live line with the running badge, `step n/N name`, a bar with `f\"{done}/{total} {unit}\"` when `total` is known (the bar left out and the count kept when the width is below 80 or None), and the elapsed time;\n  - the live line is redrawn only by `begin_step` and `advance` (no refresh thread, `auto_refresh=False`), at most `REFRESH_PER_SECOND` times a second by the clock.\n- `def advance(self, amount: int = 1) -> None`: raises `SETerminalProgressError` when no step is running. Writes nothing in plain mode.\n- `def end_step(self, state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`:\n  - raises `SETerminalProgressError` when no step is running, or for `PENDING` and `RUNNING`;\n  - removes the live line (rich mode), then writes one line, wrapped with an indent of 2: `f\"step {n}/{N} {name}: {badge}\"`, then `f\", {count} {unit}\"` when `advance` was called, then `f\", {detail}\"` when given, then `f\", {seconds:.1f} s\"` (seconds by the clock since `begin_step`);\n  - the badge is `icons.badge(STATE_KINDS[state], plain)`: coloured by its role in rich mode, plain text in plain mode.\nIt builds on:\n- `hscaffold.terminal.consoles.console.TerminalConsole`: `probe`, `icons`, `palette`, `wrapper`, `renderer() -> rich.console.Console`, `write(text)`;\n- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False, logger=None)`: `is_plain()`, `width() -> Optional[int]`;\n- `hscaffold.terminal.themes.enums.LineKind`;\n- `hscaffold.terminal.themes.theme_icons.ThemeIcons.badge(kind, plain)`;\n- `hscaffold.terminal.exceptions.SETerminalProgressError`.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "Generate and review the 42 screen snapshots, rich and plain",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "tests/terminal/screens/test_screen_snapshots.py",
      "tests/terminal/screens/snapshots/lines-rich-120.txt",
      "tests/terminal/screens/snapshots/lines-rich-79.txt",
      "tests/terminal/screens/snapshots/lines-rich-40.txt",
      "tests/terminal/screens/snapshots/lines-plain-120.txt",
      "tests/terminal/screens/snapshots/lines-plain-79.txt",
      "tests/terminal/screens/snapshots/lines-plain-40.txt",
      "tests/terminal/screens/snapshots/prompt-text-rich-120.txt",
      "tests/terminal/screens/snapshots/prompt-text-rich-79.txt",
      "tests/terminal/screens/snapshots/prompt-text-rich-40.txt",
      "tests/terminal/screens/snapshots/prompt-text-plain-120.txt",
      "tests/terminal/screens/snapshots/prompt-text-plain-79.txt",
      "tests/terminal/screens/snapshots/prompt-text-plain-40.txt",
      "tests/terminal/screens/snapshots/prompt-choice-rich-120.txt",
      "tests/terminal/screens/snapshots/prompt-choice-rich-79.txt",
      "tests/terminal/screens/snapshots/prompt-choice-rich-40.txt",
      "tests/terminal/screens/snapshots/prompt-choice-plain-120.txt",
      "tests/terminal/screens/snapshots/prompt-choice-plain-79.txt",
      "tests/terminal/screens/snapshots/prompt-choice-plain-40.txt",
      "tests/terminal/screens/snapshots/prompt-multiple-choice-rich-120.txt",
      "tests/terminal/screens/snapshots/prompt-multiple-choice-rich-79.txt",
      "tests/terminal/screens/snapshots/prompt-multiple-choice-rich-40.txt",
      "tests/terminal/screens/snapshots/prompt-multiple-choice-plain-120.txt",
      "tests/terminal/screens/snapshots/prompt-multiple-choice-plain-79.txt",
      "tests/terminal/screens/snapshots/prompt-multiple-choice-plain-40.txt",
      "tests/terminal/screens/snapshots/prompt-confirm-rich-120.txt",
      "tests/terminal/screens/snapshots/prompt-confirm-rich-79.txt",
      "tests/terminal/screens/snapshots/prompt-confirm-rich-40.txt",
      "tests/terminal/screens/snapshots/prompt-confirm-plain-120.txt",
      "tests/terminal/screens/snapshots/prompt-confirm-plain-79.txt",
      "tests/terminal/screens/snapshots/prompt-confirm-plain-40.txt",
      "tests/terminal/screens/snapshots/summary-rich-120.txt",
      "tests/terminal/screens/snapshots/summary-rich-79.txt",
      "tests/terminal/screens/snapshots/summary-rich-40.txt",
      "tests/terminal/screens/snapshots/summary-plain-120.txt",
      "tests/terminal/screens/snapshots/summary-plain-79.txt",
      "tests/terminal/screens/snapshots/summary-plain-40.txt",
      "tests/terminal/screens/snapshots/progress-rich-120.txt",
      "tests/terminal/screens/snapshots/progress-rich-79.txt",
      "tests/terminal/screens/snapshots/progress-rich-40.txt",
      "tests/terminal/screens/snapshots/progress-plain-120.txt",
      "tests/terminal/screens/snapshots/progress-plain-79.txt",
      "tests/terminal/screens/snapshots/progress-plain-40.txt"
    ],
    "brief": "Generate the 42 snapshot files of the kit's screens from the implemented kit, review each one, and leave the snapshot test green.\n\nSpecifications: REQ-T09-07 criterion 11 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), REQ-T09-04 criterion 7 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md). Ticket: docs/tickets/T0.09/TICKET.md, acceptance criteria 5, 8 and 11.\n\nSteps:\n1. Run `HSCAFFOLD_UPDATE_SNAPSHOTS=1 uv run pytest tests/terminal/screens -n 2` to write the 42 files of `tests/terminal/screens/snapshots/`.\n2. Read every file and check it against the screen pages' intent:\n   - plain files hold no `\\x1b` text and only ASCII;\n   - each rich icon is followed by its word;\n   - at 79 and 40 columns each line fits and no word is cut;\n   - at 40 columns the summary is `name: value` lines;\n   - the progress plain file is three start lines and three end lines (`[ok] done, 38 files, ...`, `[skip] skipped, no board configured, ...`);\n   - the prompt files show the question, the help line, the refusal with the allowed values and the question asked again.\n3. Run `uv run pytest tests/terminal/screens -n 2` again without the variable: it must pass twice in a row (deterministic).\nIf a snapshot shows a defect of the kit, do not edit the snapshot by hand and do not change `src/`: report it in `blocked_by`, naming the file of `src/hscaffold/terminal/` and its task (TKT-19). You may fix `tests/terminal/screens/test_screen_snapshots.py` itself if it is wrong. Snapshot names are kebab-case (D38); write them with `newline=\"\\n\"`.\n\nInterface (the tests and the code meet on it): The snapshot test drives these classes of the kit, pinned by their own tasks:\n- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None)`.\n- `hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, palette=None, icons=None, wrapper=None, logger=None)`, with `header(command: str, title: str) -> None` and `line(kind: LineKind, text: str) -> None`.\n- `hscaffold.terminal.themes.enums.LineKind` (DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING).\n- `hscaffold.terminal.themes.theme_icons.ThemeIcons`, with `ICONS`, `WORDS` and `MARKERS: ClassVar[Dict[LineKind, str]]`.\n- `hscaffold.terminal.lines.line_wrapper.LineWrapper().cell_width(text: str) -> int`.\n- `hscaffold.terminal.prompts.prompt_text.TextPrompt(console, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger=None).ask() -> str`.\n- `hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default: bool = True, help_text=None, logger=None).ask() -> ConfirmAnswer`.\n- `hscaffold.terminal.prompts.choices.prompt_choice.ChoicePrompt(console, question, answer_from, choices: Sequence[str], default: Optional[str] = None, help_text=None, logger=None).ask() -> str`.\n- `hscaffold.terminal.prompts.choices.prompt_multiple_choice.MultipleChoicePrompt(console, question, answer_from, choices: Sequence[str], defaults: Sequence[str] = (), help_text=None, logger=None).ask() -> List[str]`.\n- `hscaffold.terminal.summaries.summary_table.SummaryTable(console, title: str, logger=None)`, with `answer(key: str, value: str) -> None`, `file_group(name: str, count: int) -> None` and `show() -> None`.\n- `hscaffold.terminal.progress.progress_tracker.ProgressTracker(console, total_steps: int, clock: Optional[Callable[[], float]] = None, logger=None)`, with `begin_step(name: str, total: Optional[int] = None, unit: str = \"files\") -> None`, `advance(amount: int = 1) -> None` and `end_step(state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`.\n- `hscaffold.terminal.progress.enums.StepState` (DONE, FAILED, PENDING, RUNNING, SKIPPED).\nSnapshot files: `tests/terminal/screens/snapshots/<screen>-<mode>-<width>.txt`, where screen is one of `lines`, `prompt-text`, `prompt-choice`, `prompt-multiple-choice`, `prompt-confirm`, `summary` and `progress`, mode is `rich` or `plain`, and width is `120`, `79` or `40`. ESC is stored as the four characters `\\x1b` and CR as `\\r`. They are regenerated only with `HSCAFFOLD_UPDATE_SNAPSHOTS=1`.",
    "done_when": "The 42 files exist; `uv run pytest tests/terminal/screens -n 2` passes twice in a row without HSCAFFOLD_UPDATE_SNAPSHOTS; `uv run pytest tests/terminal -n 2` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "The snapshot test drives these classes of the kit, pinned by their own tasks:\n- `hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None)`.\n- `hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, palette=None, icons=None, wrapper=None, logger=None)`, with `header(command: str, title: str) -> None` and `line(kind: LineKind, text: str) -> None`.\n- `hscaffold.terminal.themes.enums.LineKind` (DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING).\n- `hscaffold.terminal.themes.theme_icons.ThemeIcons`, with `ICONS`, `WORDS` and `MARKERS: ClassVar[Dict[LineKind, str]]`.\n- `hscaffold.terminal.lines.line_wrapper.LineWrapper().cell_width(text: str) -> int`.\n- `hscaffold.terminal.prompts.prompt_text.TextPrompt(console, question: str, answer_from: str, default: Optional[str] = None, help_text: Optional[str] = None, logger=None).ask() -> str`.\n- `hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default: bool = True, help_text=None, logger=None).ask() -> ConfirmAnswer`.\n- `hscaffold.terminal.prompts.choices.prompt_choice.ChoicePrompt(console, question, answer_from, choices: Sequence[str], default: Optional[str] = None, help_text=None, logger=None).ask() -> str`.\n- `hscaffold.terminal.prompts.choices.prompt_multiple_choice.MultipleChoicePrompt(console, question, answer_from, choices: Sequence[str], defaults: Sequence[str] = (), help_text=None, logger=None).ask() -> List[str]`.\n- `hscaffold.terminal.summaries.summary_table.SummaryTable(console, title: str, logger=None)`, with `answer(key: str, value: str) -> None`, `file_group(name: str, count: int) -> None` and `show() -> None`.\n- `hscaffold.terminal.progress.progress_tracker.ProgressTracker(console, total_steps: int, clock: Optional[Callable[[], float]] = None, logger=None)`, with `begin_step(name: str, total: Optional[int] = None, unit: str = \"files\") -> None`, `advance(amount: int = 1) -> None` and `end_step(state: StepState = StepState.DONE, detail: Optional[str] = None) -> None`.\n- `hscaffold.terminal.progress.enums.StepState` (DONE, FAILED, PENDING, RUNNING, SKIPPED).\nSnapshot files: `tests/terminal/screens/snapshots/<screen>-<mode>-<width>.txt`, where screen is one of `lines`, `prompt-text`, `prompt-choice`, `prompt-multiple-choice`, `prompt-confirm`, `summary` and `progress`, mode is `rich` or `plain`, and width is `120`, `79` or `40`. ESC is stored as the four characters `\\x1b` and CR as `\\r`. They are regenerated only with `HSCAFFOLD_UPDATE_SNAPSHOTS=1`.",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "Update the terminal README, its graph and the package README",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/terminal/README.md",
      "src/hscaffold/terminal/.graphify/graph.svg",
      "src/hscaffold/terminal/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/README.md"
    ],
    "brief": "Document the terminal kit that T0.09 adds, in the README of `src/hscaffold/terminal/`, and redraw its graph. Then update the prose of the package README above it, but not that README's graph: `src/hscaffold/` is a container folder, whose graph `ticket_tree.py integrate` redraws (TKT-29).\n\nSpecifications: REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), REQ-T09-02 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), REQ-T09-03 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), REQ-T09-04 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), REQ-T09-05 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), D32 (docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md), D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md), the T9 capability (docs/specs/03-technical/t09-terminal-experience/README.md) and the repository layout (docs/specs/03-technical/repository-layout.md).\n\nWork:\n- `src/hscaffold/terminal/README.md`: keep the shape of the `readme` skill (`.claude/skills/readme/`) and of the current page.\n  - Update the Status note: T0.09 delivered the kit.\n  - Add the Overview rows and the Business logic bullets: rich or plain mode and what triggers plain, non-interactive mode and exit code 2, one theme and one icon set with their ASCII markers, narrow terminals down to 40 columns, the ASCII fallback for a non-UTF-8 encoding.\n  - Extend the Mermaid diagram with ModeProbe, TerminalConsole, ThemePalette/ThemeIcons, LineWrapper, the prompts, SummaryTable and ProgressTracker.\n  - Add the How it works steps, and the Structure tree of the new sub-folders: `exceptions/`, `modes/`, `themes/`, `lines/`, `consoles/`, `prompts/` with `choices/`, `summaries/` and `progress/`.\n  - In Usage, add a short Python example of a command using the console, a prompt and the tracker.\n  - In Testing, cover `tests/terminal` and how to regenerate the snapshots (`HSCAFFOLD_UPDATE_SNAPSHOTS=1`).\n  - Add the related specifications.\n  - Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/terminal` and update the Code graph prose.\n- `src/hscaffold/README.md`: update the Status note, the `terminal/` line of the Structure tree and the mention of the kit, with its prose only. Do not touch `src/hscaffold/.graphify/`.\nWrite plain British English, no em dash, and state only what the code and the specifications state (TKT-8).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/terminal` prints nothing; the graph files of src/hscaffold/terminal/.graphify/ are redrawn from the new code.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
