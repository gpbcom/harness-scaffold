<p align="center">
  <h1 align="center">🖥️ <code>terminal/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The terminal kit</b> of <code>hscaffold</code> is the code that writes to the terminal. Its logs and its errors go to
  <b>standard error</b>, and keep <b>standard output</b> stable for scripts, with no <b>secret</b> in either. Its rich
  output, with colours and icons, falls back to <b>plain text</b> when no person is watching.
</p>

> [!NOTE]
> **Status:** T0.05 adds `version_flag.py`, with `VersionFlag`, which writes the version for `hscaffold --version`.
> T0.08 adds the logging and error modules: `secret_mask.py` (`SecretMask`), `log_setup.py` (`LogSetup`) and
> `error_report.py` (`ErrorReport`). T0.09 delivered the kit: one theme and one icon set, the console, the prompts, the
> summaries and the progress tracker, with the rich or plain mode, the non-interactive mode and the narrow-terminal
> wrapping ([t09-terminal-experience](../../../../docs/specs/03-technical/t09-terminal-experience/README.md)).
> T5.05 adds `progress/report.py` (`ProgressReportPrinter`), which prints the progress report of a run, every two
> minutes, as one block that is never redrawn ([S-F5-01](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds what `hscaffold` writes to the terminal, apart from the commands' own help, and the logging that
goes with it. Its users are the people who run the command line and the scripts that parse its output. It sits in the
`hscaffold` package of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md), next to
[`command/`](../../command/README.md), which calls it.

| Delivers | Specification |
| --- | --- |
| The version line of `hscaffold --version` | [I-T01-01](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) |
| Logs on stderr, a stable stdout for scripts | [REQ-T01-04](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) |
| Errors that say what to do | [REQ-T09-06](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) |
| No credential in a log or an error | [REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [NFR-SEC-02](../../../../docs/specs/05-non-functional/security.md#measure) |
| Rich prompts, summaries and progress bars | [REQ-T09-01](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md) |
| A non-interactive mode that asks nothing | [REQ-T09-02](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) |
| Plain output without a terminal, or with no colour | [REQ-T09-03](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md) |
| Every terminal of Windows, macOS and Linux | [REQ-T09-04](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md) |
| Narrow terminals | [REQ-T09-05](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md) |
| The progress report of a run, every two minutes | [S-F5-01](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [REQ-T06-06](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) |
| Colours and icons in every output | [REQ-T09-07](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), [D32](../../../../docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md) |

## 💼 Business logic

- **Scripts get clean output.** The version line goes to standard output and nothing else, so a script can read it
  ([I-T01-01](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- **Standard output is the same at every log level.** The level chosen with `HSCAFFOLD_LOG_LEVEL` changes only what is
  logged, on standard error, never what a command prints on standard output
  ([REQ-T01-04](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
- **An unknown level is not fatal.** A value that names no level keeps `WARNING`, and the warning names the levels
  accepted, without quoting the value typed.
- **Errors say what to do.** An engine error is written as its cause, then its action, and the process ends with the
  exit code of the error ([REQ-T09-06](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- **No secret in a log or an error.** A registered secret is replaced by `***` in every log line, in every exception
  text and in every error written on stderr. Logs keep only the number of characters of a secret, and the type name of
  an error, never its text
  ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md),
  [NFR-SEC-02](../../../../docs/specs/05-non-functional/security.md#measure)).
- **Rich or plain, decided in one place.** `ModeProbe` gives plain output when plain output was asked for, when nobody can
  answer a prompt, when the output is not a terminal, when `NO_COLOR` is set, when `TERM` is `dumb`, or when the
  output encoding is not UTF-8 ([REQ-T09-03](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
- **Non-interactive mode asks nothing.** Nobody can answer a prompt when non-interactive mode is asked for, when the
  `CI` variable is set, or when the input is not a terminal. A text prompt then refuses with
  `SETerminalNonInteractiveError`, naming the option or key that answers it, which ends the command with exit code `2`.
  A confirm prompt answers `ConfirmAnswer.UNATTENDED`, with nothing written or read
  ([REQ-T09-02](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).
- **One theme and one icon set.** Every kind of line has one colour role, one emoji and one word, and an ASCII marker
  that replaces the emoji in plain output, so the colours and icons are the same in every command
  ([REQ-T09-07](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md),
  [D32](../../../../docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md)).
- **Narrow terminals are wrapped.** Text is wrapped on spaces without cutting a word, and icons and wide letters count
  as two columns. A terminal narrower than 40 columns is treated as of unknown width, so no wrapping is added
  ([REQ-T09-05](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)).
- **A progress report is one block, never redrawn.** Each report is printed once, with its header, its agent table,
  its machine line and no cursor movement. The tier and the tokens leave the table under 80 columns, and a figure that
  cannot be read prints `not known` ([S-F5-01](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md),
  [UC-F5-10](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).
- **Typer and rich for the terminal** ([D2](../../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    entry["Entry of the command line: HscaffoldCommand.main"] -->|configure| setup[LogSetup.configure]
    setup -->|level from HSCAFFOLD_LOG_LEVEL| handler[One stderr handler on hscaffold]
    handler -->|every record| mask[SecretMask.filter]
    entry -->|guard the application| guard[ErrorReport.guard]
    guard -->|SE exception| report[ErrorReport.write]
    report -->|cause and action, masked| err[stderr]
    report -->|exit code| stop[Process ends]
    flag[Root callback] -->|version flag| out[VersionFlag.show: stdout]
    probe[ModeProbe] -->|plain or rich, interactive, width| console[TerminalConsole]
    theme[Theme] -->|styles, emoji or ASCII marker| console
    console -->|wraps lines| wrapper[LineWrapper]
    console -->|header, lines, tables| summary[SummaryTable]
    text[TextPrompt, ChoicePrompt, MultipleChoicePrompt, ConfirmPrompt] -->|questions and answers| console
    text -->|nobody can answer| refuse[SETerminalNonInteractiveError]
    tracker[ProgressTracker] -->|live line and end lines| console
    report[ProgressReportPrinter] -->|one block per report, icons or markers| console
    report -->|header, rules, agent table, machine line| console
    summary -->|answers and files to write| console
```

1. **The mode.** `ModeProbe` ([`mode/mode.py`](output/mode/mode.py)) tells whether anyone can answer a prompt,
   whether the output is plain, and the current width of the terminal, which is read each time and is unknown below 40
   columns. The `COLUMNS` variable forces the width. `help_markup()` gives the command help its markup: none in plain
   mode, so that the help is plain text even where Typer would force Rich's styles, as under `GITHUB_ACTIONS`.
2. **The theme.** `Theme` ([`theme/theme.py`](output/theme/theme.py)) builds the rich theme, one style per role of
   `ThemeRole`, and gives each `LineKind` its emoji, word, ASCII marker and role, and each command its own emoji.
3. **The console.** [`console/console.py`](output/console/console.py) `TerminalConsole` prints through rich when the output
   is not plain, and as plain writes otherwise. It writes a header with a rule, lines behind their badge, wrapped text
   and two-column tables. It replaces what the output encoding cannot hold, and never crashes on it.
4. **The wrapping.** [`line/line.py`](output/console/line/line.py) `LineWrapper` wraps a text greedily on spaces to
   the width, counting icons and wide letters as two columns.
5. **The prompts.** [`prompt/prompt.py`](prompt/prompt.py) `Prompt` asks a question until it is answered, and
   refuses with `SETerminalNonInteractiveError` when nobody can answer, and each prompt gives its `answer_from` option
   or key in that error. `TextPrompt` answers with text, and `ConfirmPrompt` with `ConfirmAnswer`, which answers
   `UNATTENDED` when nobody can. [`prompt/choice/`](prompt/choice/) holds `ChoicePrompt`, which takes one choice
   typed by its value, ignoring case and shown as `(a/b/c)`, and `MultipleChoicePrompt`, which takes several choices
   numbered from one to the count of choices.
6. **The summaries.** [`summary/table.py`](output/table/table.py) `SummaryTable` collects the answers,
   each with its `harness.yaml` key, and the groups of files to write, then draws them under a title.
7. **The progress.** [`progress/progress.py`](progress/progress.py) `ProgressTracker` runs steps one at a
   time: `begin_step` shows the running step, `advance` counts its units, and `end_step` ends it as `done`, `failed` or
   `skipped` (its `StepState`), and writes its line. The live line is redrawn at most a few times a second, and it
   refuses an advance when no step is running, and a step begun while another runs.
8. **The progress report.** [`progress/report.py`](progress/report.py) `ProgressReportPrinter` builds the lines of a
   `ProgressReport`: a header with the ticket, wave, elapsed time and report number, a rule, one line per agent
   (task, agent, tier, doing now, result so far, tokens), a rule, and a machine line with agents, CPU, RAM and
   integrated tasks. `print_report` writes them as one block. In rich mode the badge of each agent takes the colour of
   its state, and in plain mode, or with `NO_COLOR`, each line is written as it is, with ASCII markers and no escape
   or carriage return. A figure that cannot be read prints `not known`.
9. **The views.** [`view/view.py`](output/view/view.py) `TerminalView` is the generic base of every screen that prints one
   model: it holds the console and the logger, and its subclass writes `display(model)`. `PreviewScreen`
   (`TerminalView[ChangePreview]`) and `DiagnosticPrinter` (`TerminalView[Diagnostic]`) of the lifecycle module, and
   `DriftReportPrinter` (`TerminalView[DriftReport]`) of the managed files, are its views.
10. **The errors.** [`exception/terminal_errors.py`](exception/terminal_errors.py) holds the family `SETerminalError`
   and its three errors: a prompt with nobody to answer it, which exits with `2`, a misused progress step, and an icon
   asked for a command the set does not hold.
11. **The logs and the errors.** [`log_setup.py`](log/setup.py), [`secret_mask.py`](log/mask.py) and
   [`error_report.py`](error/report.py) are described in the status above. `LogSetup` reads `HSCAFFOLD_LOG_LEVEL`
   and puts one stderr handler on the `hscaffold` logger, `SecretMask` masks the registered secrets in every record, and
   `ErrorReport.guard` writes an `SEException` on stderr and returns its exit code.
12. **The version.** [`version_flag.py`](version/flag/flag.py) writes `hscaffold <version>` to standard output when the flag is
    given, then calls the stop function, which ends the command with exit code `0`. When the flag is not given,
    `VersionFlag.show` only logs a debug line and returns.

> [!NOTE]
> `HscaffoldCommand.main` in [`command/`](../../command/hscaffold.py) builds the `SecretMask`, configures
> `LogSetup` with it, and runs the Typer application through `ErrorReport.guard`, so the command line uses all three.

## 🕸️ Code graph

![graphify graph of terminal](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. It shows the classes of the folder, from `VersionFlag`,
`SecretMask`, `LogSetup` and `ErrorReport` to the kit's `ModeProbe`, `TerminalConsole`, `Theme`,
`LineWrapper`, the prompts, `SummaryTable` and `ProgressTracker`. The [graph report](.graphify/GRAPH_REPORT.md) lists
its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core/terminal
```

## 📁 Structure

```text
src/hscaffold/core/terminal/
├── README.md         # This page
├── __init__.py       # Makes the folder a package
├── error/            # The report of an error
│   └── report.py     # ErrorReport: writes an SE exception on stderr and returns its exit code
├── exception/        # SETerminalError and its errors: non-interactive, progress, unknown icon (T0.09)
├── log/              # The set-up of the logs and the mask of the secrets
│   ├── mask.py       # SecretMask: log filter that masks registered secrets as ***
│   └── setup.py      # LogSetup: one stderr handler on the hscaffold logger, at HSCAFFOLD_LOG_LEVEL
├── output/           # What is shown: console, mode, table, theme and view
│   ├── console/      # TerminalConsole: the one place that writes headers, lines, tables and questions (T0.09)
│   │   └── line/     # LineWrapper: wraps text to the width, counting wide characters (T0.09)
│   ├── mode/         # ModeProbe: plain or rich, interactive or not, and the width (T0.09)
│   ├── table/        # SummaryTable: the answers and the files to write, before a write (T0.09)
│   ├── theme/        # Theme (the rich theme, emoji and markers), LineKind and ThemeRole
│   └── view/         # TerminalView: the generic base of the screens that print one model
├── progress/         # ProgressTracker and StepState: the steps and their live line (T0.09)
│                     # ProgressReportPrinter: the progress report of a run, one block (T5.05)
├── prompt/           # Prompt and its answers: text, confirm (T0.09)
│   ├── enums.py      # ConfirmAnswer: yes, no or unattended
│   └── choice/       # ChoicePrompt and MultipleChoicePrompt (T0.09)
└── version/          # The installed version and its flag
    ├── version.py    # PackageVersion: reads the installed version of harness-scaffold
    └── flag/flag.py  # VersionFlag: writes the version for hscaffold --version
```

## 🚀 Usage

```bash
uv run hscaffold --version
HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version
```

The first command prints `hscaffold <version>` on standard output and exits. The second prints the same line, and its
debug logs on standard error, so `2>/dev/null` gives a script the same output at any level.

A command that uses the kit builds one console, asks its questions through it, and reports its steps:

```python
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.core.terminal.output.table.table import SummaryTable

console = TerminalConsole()
console.header("init", "Set up the harness")
name = TextPrompt(console, "Project name?", "project-name", default="my-project").ask()
summary = SummaryTable(console, "Ready to write")
summary.answer("project-name", name)
summary.file_group("harness.yaml", 1)
summary.show()
tracker = ProgressTracker(console, total_steps=1)
tracker.begin_step("Write files", total=1)
tracker.advance()
tracker.end_step()
```

When nobody can answer, `TextPrompt.ask` raises `SETerminalNonInteractiveError`, and `ConfirmPrompt.ask` returns
`ConfirmAnswer.UNATTENDED`.
Run `HSCAFFOLD_UPDATE_SNAPSHOTS=1` to rewrite the screen snapshots after a deliberate change to the output.

## ✅ Testing

```bash
uv run pytest tests/core/terminal -n 2
```

The tests mirror this folder under [`tests/core/terminal/`](../../../../tests/core/terminal), with one folder per sub-folder. The
screen snapshots of `tests/core/terminal/screen/` pin the rich and the plain output of each screen. They are rewritten by
running the tests with `HSCAFFOLD_UPDATE_SNAPSHOTS=1`, and the new snapshots are then reviewed before they are committed.

## 📖 Related documentation

- [t09-terminal-experience](../../../../docs/specs/03-technical/t09-terminal-experience/README.md), the terminal kit.
- [REQ-T09-01, rich prompts, summaries and progress bars](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).
- [REQ-T09-02, a non-interactive mode that asks nothing](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md).
- [REQ-T09-03, plain output without a terminal or with no colour](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md).
- [REQ-T09-04, every terminal of Windows, macOS and Linux](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md).
- [REQ-T09-05, narrow terminals](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md).
- [REQ-T09-06, errors that say what to do](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).
- [REQ-T09-07, colours and icons in every output](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md).
- [D32, a colourised terminal with icons](../../../../docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md).
- [REQ-T01-04, logs on stderr and a stable stdout](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md).
- [REQ-T08-03, no credential in a configuration file or a log](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
- [I-T01-01, the command line](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).
- [NFR-SEC-02, security measures](../../../../docs/specs/05-non-functional/security.md#measure).
- [S-F5-01, the progress report](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).
- [UC-F5-10, follow the progress of the runs](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).
- [REQ-T06-06, a progress report every two minutes](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md).
- [D2, Python with Rich and Typer](../../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
