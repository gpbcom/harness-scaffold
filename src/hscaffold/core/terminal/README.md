<p align="center">
  <h1 align="center">🖥️ <code>terminal/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The terminal kit</b> of <code>hscaffold</code> is the code that writes to the terminal. Its logs and its errors go to
  <b>standard error</b>, and keep <b>standard output</b> stable for scripts, with no <b>secret</b> in either. Its rich
  output, with colours and icons, falls back to <b>plain text</b> when no person is watching.
</p>

> [!NOTE]
> **Status:** T0.05 adds `version/version.py`, with `PackageVersion`, which writes the version for `hscaffold --version`.
> T0.08 adds the logging and error modules: `log/mask.py` (`SecretMask`), `log/setup.py` (`LogSetup`) and
> `error/report.py` (`ErrorReport`). T0.09 delivered the kit: one theme and one icon set, the console, the prompts, the
> summaries and the progress tracker, with the rich or plain mode, the non-interactive mode and the narrow-terminal
> wrapping ([t09-terminal-experience](../../../../docs/specs/03-technical/t09-terminal-experience/README.md)).
> T5.05 adds `progress/report.py` (`ProgressReportPrinter`), which prints the progress report of a run, every two
> minutes, as one block that is never redrawn ([S-F5-01](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)).
> T5.25 gives the printer the states of an agent's line that the judge sets: capped, deadlocked, failed, silent and stopped,
> each with its badge, and the header word `stopped` for a run that is not live.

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
  its machine line and no cursor movement. Each agent's state has its own badge, so a person sees a stuck agent at a
  glance. The tier and the tokens leave the table under 80 columns, and a figure that cannot be read prints `not known` ([S-F5-01](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md),
  [UC-F5-10](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).
- **Typer and rich for the terminal** ([D2](../../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    entry["Entry of the command line: HscaffoldCommand.main"] -->|configure| setup[LogSetup.configure]
    setup -->|dictConfig of conf/logger.yaml, console level from HSCAFFOLD_LOG_LEVEL, file at DEBUG| handler[Console on stderr and rotating file on hscaffold]
    handler -->|every record| mask[SecretMask.filter]
    entry -->|guard the application| guard[ErrorReport.guard]
    guard -->|SE exception| report[ErrorReport.write]
    report -->|cause and action, masked| err[stderr]
    report -->|exit code| stop[Process ends]
    flag[Root callback] -->|version flag| out[PackageVersion.show: stdout]
    probe[ModeProbe] -->|plain or rich, interactive, width| console[TerminalConsole]
    theme[Theme] -->|styles, emoji or ASCII marker| console
    console -->|header, lines, tables| summary[SummaryTable]
    text[TextPrompt, ChoicePrompt, MultipleChoicePrompt, ConfirmPrompt] -->|questions and answers| console
    text -->|nobody can answer| refuse[SETerminalNonInteractiveError]
    tracker[ProgressTracker] -->|live line and end lines| console
    preport[ProgressReportPrinter] -->|one block per report, icons or markers| console
    preport -->|header, rules, agent table, machine line| console
    summary -->|answers and files to write| console
```

The steps follow a run: the logs are set up, a command runs and reports, then the kit draws what it prints.

1. **The logs.** [`LogSetup`](log/setup.py) applies [`conf/logger.yaml`](../../conf/logger.yaml), which holds the
   format, the colours and the handlers: a coloured console on standard error, and a coloured rotating file of 10 MiB
   with five backups. It reads `HSCAFFOLD_LOG_LEVEL` (`CRITICAL`, `DEBUG`, `ERROR`, `INFO` or `WARNING`, in any case,
   `WARNING` by default) for the level of the console handler only: the `hscaffold` logger and the rotating file stay at `DEBUG`, as
   `conf/logger.yaml` sets them, so the file holds `DEBUG` lines whatever level is chosen. `configure()` removes any handler it added before, puts
   the `SecretMask` filter on both handlers, and warns, without quoting the value typed, when the level is unknown. The
   file is written in the user's log folder, `<state>/hscaffold/logs/hscaffold.log`, where the state folder is
   `XDG_STATE_HOME` or `~/.local/state`. Colour is forced in that file, so it is read with `less -R`. `level()` gives the level and `is_known()` tells whether the name is unset, empty or a
   level.
2. **The mask.** [`SecretMask`](log/mask.py) is a log filter. `register(secret)` adds a secret, ignoring an empty one
   and logging only its length. `mask(text)` replaces every secret by `***`, the longest first. `filter(record)` masks
   the message (and drops its arguments), the exception text and the stack of a record, and always keeps the record.
   It logs nothing, since a log there would feed its own handler. The `CredentialStore` registers each token it reads.
3. **The version.** [`PackageVersion.show`](version/version.py) writes `hscaffold <version>` to standard output when the
   flag is given, then calls the stop function, which ends the command with exit code `0`. When the flag is not given,
   it only logs a debug line and returns. `read()` gives the installed version of the `harness-scaffold` distribution
   and raises `PackageNotFoundError` when it is not installed.
4. **The errors.** [`ErrorReport`](error/report.py) takes a mask. `guard(application, name)` calls the application with
   its program name and returns `0` when it returns; `write(error)` writes the cause and the action of an `SEException`
   on stderr, each masked and on a line of its own, and returns its exit code. Only the type name and the code are
   logged.
5. **The mode.** `ModeProbe` ([`mode/mode.py`](output/mode/mode.py)) takes the environment, the streams and two flags
   (`plain`, `non_interactive`), and reads the real ones at each call by default. `is_interactive()` is false when
   non-interactive mode was asked for, when `CI` is set, or when the input is closed or not a terminal. On Windows, where
   `isatty()` is true for every character device, the input is a terminal only when it is a console, so `NUL` is none.
   `is_plain()` is true when plain output was asked for, when nobody can answer, when the output is not a terminal,
   when `NO_COLOR` is set, when `TERM` is `dumb`, or when the encoding is not UTF-8. `width()` is read each time, from
   `COLUMNS` or the terminal, and is unknown (`None`) below 40 columns or off a terminal. `encoding()` normalises the encoding of the out
   stream and assumes `utf-8` when it has none. `out_stream()` and `in_stream()` give the streams, and
   `help_markup()` gives the command help its markup: none in plain mode, so that the help is plain text even where
   Typer would force Rich's styles, as under `GITHUB_ACTIONS`.
6. **The theme.** `Theme` ([`theme/theme.py`](output/theme/theme.py)) holds, for each `LineKind` (`done`, `failed`,
   `information`, `next-step`, `refused`, `running`, `skipped`, `waiting`, `warning`), an emoji, a word, an ASCII
   marker (`[ok]`, `[x]`, `[!]`, `[i]`, `[..]`, `[>]`, `[skip]`, `[lock]`, `[next]`) and a `ThemeRole`; and for each
   role one style of the 16 base ANSI colours, so that the terminal's own theme shows. `badge(kind, plain)` gives the
   icon or marker then the word. `command_icon(command)` gives the emoji of a command and raises
   `SETerminalUnknownIconError` for one that has none. `every_icon()` lists the emojis, `icon`, `word`, `marker`,
   `role` and `style` read one entry, and `rich_theme()` builds the rich theme, one style per role.
7. **The console.** `TerminalConsole` ([`console/console.py`](output/console/console.py)) prints through rich when the
   output is not plain, and as plain writes otherwise, where no ESC and no carriage return is written. Characters the
   encoding cannot hold become `?`, and it never crashes on them. `header(command, title)` writes the title behind the
   command's emoji and a rule, up to 80 columns. `line(kind, text)` writes a line behind its badge, `text(text, role)`
   a wrapped text, `write(text)` a bare line, and `read(question)` asks a question, writes a `> ` marker and reads one
   line, returning `None` at the end of input. `table(rows, headers)` draws a rich table from 80 columns and
   `name: value` lines otherwise. `renderer()` builds a rich console on the out stream.
8. **The wrapping.** `TerminalConsole.wrap(text, width, indent, keep)` wraps a text greedily on spaces to the width
   without cutting a word, counting icons and wide letters as two columns, as `cell_width` measures them (U+FE0F makes
   the character before it two columns wide). A word wider than the room goes whole on a line of its own, and a `keep`
   text, such as a badge, moves whole to the next line when it does not fit. With no known width, nothing is wrapped.
9. **The prompts.** `Prompt` ([`prompt/prompt.py`](prompt/prompt.py)) is the generic base. Its `ask()` returns
   at once with the unattended answer when `is_interactive()` is false, and otherwise asks until `_parse` accepts the
   answer. `?` shows the help line when there is one, and the end of the input refuses with
   `SETerminalNonInteractiveError`, which names the option or `harness.yaml` key given as `answer_from`. The answer
   typed is never logged. The subclasses write `_question_line` and `_parse`:
   - [`TextPrompt`](prompt/text.py) answers with text. An empty line takes the default, or asks again with
     `An answer is needed.` when there is none. Without a terminal it raises `SETerminalNonInteractiveError`;
   - [`ConfirmPrompt`](prompt/confirm.py) answers with `ConfirmAnswer` (`yes`, `no` or `unattended`), shows
     `[Y/n]` or `[y/N]` by its default, and takes `y`, `yes`, `n` and `no` in any case. Without a terminal it returns
     `ConfirmAnswer.UNATTENDED`, with nothing written or read;
   - [`ChoicePrompt`](prompt/choice/choice.py) takes one value of its choices, typed in any case, shown as `(a/b/c)`,
     and answers the choice as offered. Without a terminal it raises `SETerminalNonInteractiveError`;
   - [`MultipleChoicePrompt`](prompt/choice/multiple.py) lists the choices numbered from one, with `[x]` on the
     defaults, and takes numbers separated by commas or spaces. An empty line picks the defaults, and the answer keeps
     the offered order. Without a terminal it raises `SETerminalNonInteractiveError`.
10. **The summary.** [`SummaryTable`](output/table/table.py) collects answers, each with its `harness.yaml` key
    (`answer`), and groups of files to write with their counts (`file_group`), then `show()` draws them under a title as
    two tables, `Answers` and `Files to write` (`1 file` or `<n> files`). It writes no file and asks nothing. No module
    outside the kit calls it yet.
11. **The views.** [`TerminalView`](output/view/view.py) is the generic base of every screen that prints one model: it
    holds the console and the logger, and its subclass writes `display(model)`. Its subclasses are `UpgradePreview`
    (`ChangePreview`) of the lifecycle module, `SummaryFlow` (`SetupSummary`), `InterviewReport` (`InterviewRecord`) and
    `QuestionScreen` (`InterviewQuestion`) of the setup module, and `DriftCheck` (`DriftReport`) and `SafetyScan`
    (`SafetyScanQuestion`) of the managed files.
12. **The progress.** [`ProgressTracker`](progress/progress.py) runs steps one at a time. `begin_step(name, total, unit)`
    shows the running step: a live line in rich mode (the badge, `step n/N name`, a 20-column bar from 80 columns, the
    count and the time), a start line in plain mode. `advance(amount)` counts units, and the live line is redrawn at
    most ten times a second. `end_step(state, detail)` ends it as `done`, `failed` or `skipped` (its `StepState`; `pending`
    and `running` are refused) and writes its end line with the count and the seconds. It raises
    `SETerminalProgressError` for an advance or an end with no step running, a step begun while another runs, and a step
    begun past the announced count.
13. **The progress report.** [`ProgressReportPrinter`](progress/report.py) builds the lines of a `ProgressReport`: a
    header with the ticket, title, wave, elapsed time and report number, a rule, one line per agent (task, agent,
    tier, doing now cut to 34 characters, result so far, tokens as `41k` from a thousand), a rule, and a machine line
    with agents, CPU, RAM, the free inodes and the free space of the volume that holds the run's temporary folder, and
    integrated tasks. Each of the two volume figures takes a warning while it is below 10 percent of the volume's, and
    prints `not known` when the system cannot tell ([REQ-T06-06](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)). The header ends with the word `stopped` when the snapshot says the run is
    not live. `lines(report)` gives them with no style code and `print_report` writes them as one block. Each agent's
    state has a badge, its icon and word in rich mode and its marker in plain mode, and the badge takes the colour of
    the state's kind:

    | `AgentLineState` | Line kind | Rich badge | Plain marker | Colour role |
    | --- | --- | --- | --- | --- |
    | `running` | `RUNNING` | 🔄 running | `[>]` | running |
    | `waiting` | `WAITING` | ⏳ waiting | `[..]` | muted |
    | `capped` | `REFUSED` | 🔒 refused | `[lock]` | warning |
    | `deadlocked` | `FAILED` | ❌ failed | `[x]` | error |
    | `failed` | `FAILED` | ❌ failed | `[x]` | error |
    | `silent` | `WARNING` | ⚠️ warning | `[!]` | warning |
    | `stopped` | `SKIPPED` | ⏭️ skipped | `[skip]` | muted |

    In plain mode each line is written as it is, with ASCII markers. The tier and the tokens leave the
    table under 80 columns. A figure that cannot be read prints `not known`, and a report with no snapshot says `Run
    not known: the journal could not be read.` The orchestrator's progress loop is its caller.
14. **The errors of the kit.** [`SETerminalError`](exception/terminal_errors.py) derives from `SEError`, and has three
    errors: `SETerminalNonInteractiveError` (a prompt with nobody to answer it, exit `2`), `SETerminalProgressError` (a
    misused progress step) and `SETerminalUnknownIconError` (an icon asked for a command the set does not hold).

> [!NOTE]
> `HscaffoldCommand.main` in [`command/`](../../command/hscaffold.py) builds the `SecretMask`, configures
> `LogSetup` with it, and runs the Typer application through `ErrorReport.guard`, so the command line uses all three.

### The board screen

`hscaffold board` prints its screen through [`BoardScreenView`](output/view/board/board.py), a `TerminalView` of the
`BoardScreen` model (S-F6-01). The view is the only place that knows the look of a column, and it asks the console for
its mode: rich or plain, and the width of the terminal (`ModeProbe`).

Each column of a phase has an icon, a name and a plain word, and a colour role (REQ-T09-07):

| Column | Icon | Name | Plain word | Colour role |
| --- | --- | --- | --- | --- |
| Backlog | 📥 | Backlog | `backlog` | muted |
| Ready | 🟢 | Ready | `ready` | success |
| Planned | 📋 | Planned | `planned` | information |
| Running | 🔄 | Running | `running` | running |
| In review | 👀 | In review | `review` | warning |
| Done | 🏁 | Done | `done` | success |

- **Rich mode.** The columns Backlog, Ready and Done are drawn on one line each, with their ticket ids (a Backlog ticket
  shows what it waits for). The other columns list one ticket per line, with its title.
- **Plain mode.** When the output is not a rich terminal, there are no icons, and each ticket is one line that starts
  with the plain word of its column, then the ticket id and the title. Nothing is drawn with colour, so the output can be
  read by a script or a log.
- **Narrow terminals.** Below 80 columns (`WIDE_COLS_MIN`), a ticket title is cut to 24 columns (`TITLE_COLS_MAX`) and the
  details of the ticket go on a second line, indented: its assignee, its pull request or its cell (`PR unknown`, or the
  branch on plain Git), its worktree and the tickets it waits for. Lines are wrapped at the width of the terminal and
  never wider than 100 columns (`LINE_COLS_MAX`).
- **Notices and advice.** The header comes first, then the notices (no tool, an unread tool, the warnings of the
  screen), the phases and, after a blank line, the advice lines, each with the next-step mark.

> [!NOTE]
> The header gives the project, the tool, how fresh the data is (`age_text` writes `2 min`, `1 day` and so on), and the
> running and in-review counts. A project with no tool says that the columns come from the files.

### The team screen

`hscaffold board --team` prints who works on what through [`ActivityScreenView`](output/view/activity/activity.py), a
`TerminalView` of the `ActivityScreen` model (S-F9-01, UC-F9-07). It follows the look of the board screen: the same
console, the same mode probe and the same age text for the header, so a person who reads one screen reads the other.

- **Rich mode.** The header is a team icon, the project, the tool, how fresh the data is and the counts of people and
  claims, above a rule drawn to the width of the terminal. Each person is one line, with their id, name and roles, then
  one line per claim. An idle claim carries a warning icon and the words `Idle claim`, with the time left before its
  release. Below the people come the sections of the approvals that wait (an hourglass icon), then the tickets that may
  start.
- **Plain mode.** When the output is not a rich terminal, there are no icons and no rule. An idle claim is marked with the
  word `idle` and an approval that waits with the word `waiting`, and nothing is coloured, so a script or a log can read it.
- **Narrow mode.** Below 80 columns (`WIDE_COLS_MIN`), the cells of a claim, which are its release, its pull request with
  the state of its checks, or its branch on plain Git, or its worktree, go on a second line, indented, instead of after
  the title.
- **The snapshot.** A test pins the whole plain screen of a fixed sample, with no colour, as a snapshot. A change to the
  wording or the layout of a line therefore shows up as a change of the snapshot, and is a deliberate one.
- **Unknown accounts.** A claim held by an account that is no active person is printed as `unknown (<account>)`, with a
  line that says the account belongs to nobody on the team. A project with no `team` section gets the board, and the line
  that no people are named.

> [!NOTE]
> The view prints what it is given. The grouping of the claims, the approvals and the start rule are done by the
> [`module/board/activity/`](../../module/board/README.md) flow, before the view is called.

### The reach line of the progress report

The progress report ends its header with a reach line when it has a `TicketReach`
([S-F5-01](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)). It tells the person how
to reach the ticket: the ticket's ID, the address to open, the command skill to call with the ID, and the pull request
hint when the tool gives one. It is built by `_reach` and written after the machine line.

```mermaid
flowchart LR
    Reach["TicketReach"] --> Line["Reach line"]
    Line --> Parts["ticket, address, call skill ticket, hint"]
    Parts --> Report["Progress report, after the machine line"]
```

- When the AI tool keeps a conversation per ticket, there is no reach, so no line is written.
- Empty parts are dropped, so a report without an address still shows the ticket and the skill.

## 🕸️ Code graph

![graphify graph of terminal](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. It shows the classes of the folder, from `PackageVersion`,
`SecretMask`, `LogSetup` and `ErrorReport` to the kit's `ModeProbe`, `TerminalConsole`, `Theme`, the prompts,
`SummaryTable` and `ProgressTracker`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core/terminal
```

## 📁 Structure

```text
src/hscaffold/core/terminal/
├── .graphify/        # The code graph of this folder, drawn by readmes.py
├── README.md         # This page
├── __init__.py       # Makes the folder a package
├── error/            # The report of an error
│   └── report.py     # ErrorReport: writes an SE exception on stderr and returns its exit code
├── exception/        # The errors of the kit
│   └── terminal_errors.py  # SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError
├── log/              # The set-up of the logs and the mask of the secrets
│   ├── mask.py       # SecretMask: log filter that masks registered secrets as ***
│   └── setup.py      # LogSetup: applies conf/logger.yaml, console on stderr at HSCAFFOLD_LOG_LEVEL, logger and file at DEBUG
├── output/           # What is shown: console, mode, table, theme and view
│   ├── console/      # console.py: TerminalConsole, the one place that writes headers, lines, tables and questions, wrapped
│   ├── mode/         # mode.py: ModeProbe, plain or rich, interactive or not, and the width
│   ├── table/        # table.py: SummaryTable, the answers and the files to write, before a write
│   ├── theme/        # theme.py: Theme (the rich theme, emoji and markers); enums.py: LineKind and ThemeRole
│   └── view/         # view.py: TerminalView, the generic base of the screens that print one model
│       ├── activity/ # activity.py: ActivityScreenView, the team screen of hscaffold board --team
│       └── board/    # board.py: BoardScreenView, the board screen of hscaffold board
├── progress/         # The long steps and the progress report
│   ├── enums.py      # StepState: pending, running, done, failed or skipped
│   ├── progress.py   # ProgressTracker: the steps and their live line
│   └── report.py     # ProgressReportPrinter: the progress report of a run, one block
├── prompt/           # The questions
│   ├── confirm.py    # ConfirmPrompt: yes or no, unattended without a terminal
│   ├── enums.py      # ConfirmAnswer: yes, no or unattended
│   ├── prompt.py     # Prompt: the generic base of every question
│   ├── text.py       # TextPrompt: a line of text
│   └── choice/       # The questions with offered values
│       ├── choice.py    # ChoicePrompt: one value
│       └── multiple.py  # MultipleChoicePrompt: several values, picked by number
└── version/          # The installed version
    └── version.py    # PackageVersion: reads the installed version, and writes it for hscaffold --version
```

## 🚀 Usage

```bash
uv run hscaffold --version
HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version
```

The first command prints `hscaffold <version>` on standard output and exits. The second prints the same line, and its
debug logs on standard error, so `2>/dev/null` gives a script the same output at any level. The file log of the same
run is read with `less -R ~/.local/state/hscaffold/logs/hscaffold.log`, or the `XDG_STATE_HOME` folder when it is set.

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
