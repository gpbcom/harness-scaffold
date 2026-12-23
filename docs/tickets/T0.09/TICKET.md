# 🎫 T0.09: Terminal kit: theme, prompts, progress bars, plain and non-interactive output

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T0.09](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03) in [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Phase:** [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Sprint:** [S03](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03), no fixed dates (sprints are ordering groups): The terminal kit, a first binary and the documentation base
- **Epic:** [E0.3 Terminal and packaging](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#epics): the terminal kit and the first frozen binary

## 🔭 What it delivers

- The rich terminal kit in `src/hscaffold/terminal/`: prompts with a default and a help line, a summary, and a progress bar for each long step, as [REQ-T09-01](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md) states.
- Non-interactive mode: a prompt raises instead of asking, and names the option or key that gives the answer, as [REQ-T09-02](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) states.
- Plain output with no colour code, no cursor movement and no redrawn bar, without a TTY or with `NO_COLOR`, as [REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md) states.
- Terminals of the three systems, with an ASCII fallback where the encoding cannot hold a character, as [REQ-T09-04](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md) states.
- Narrow terminals: wrapping without a broken word or line, down to 40 columns, as [REQ-T09-05](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md) states.
- The colour theme and the icon set of D32, with their ASCII markers, held only in the kit so that no command defines its own, as [REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) states.
- Tests in `tests/terminal/`, with snapshots of each screen in rich and in plain mode, run on the three systems.

## 📚 Features, use cases and business rules

- [📌 REQ-T09-01: Rich prompts, summaries and progress bars](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)
- [📌 REQ-T09-02: Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📌 REQ-T09-03: Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📌 REQ-T09-04: Every terminal of Windows, macOS and Linux](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md)
- [📌 REQ-T09-05: Narrow terminals](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)
- [📌 REQ-T09-07: Colours and icons in every output](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)
- [📜 D32: A colourised terminal with icons](../../specs/06-decisions/product/d32-colourised-terminal-with-icons.md)
- [📜 D2: Python with rich and Typer](../../specs/06-decisions/vision/d2-python-with-rich-and-typer.md)

## 🏗️ Technical pages it builds on

- [⚙️ T9 Terminal experience](../../specs/03-technical/t09-terminal-experience/README.md): the technical capability that holds REQ-T09-01 to REQ-T09-07.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): `terminal/` is "the rich kit: theme, prompts, progress, plain and non-interactive output (T9)".

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the terminal kit of a command line engine, and no front end.

## 📊 Budgets touched

- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): screens whose meaning depends on colour alone: 0; escape codes in a piped output or a `NO_COLOR` run: 0; narrow forms checked at 79 and 40 columns.

## ☑️ Acceptance criteria

1. **Given** a prompt in non-interactive mode, **when** a command reaches it, **then** no prompt is drawn and nothing waits, an error names the `harness.yaml` key or the option that would have answered, and the exit code is 2. ([REQ-T09-02](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md))
2. **Given** standard output that is not a terminal, **when** a command prints, **then** the output holds no ESC byte and no carriage return used to redraw a line. ([REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md))
3. **Given** `NO_COLOR` set to a non-empty value, **when** a command prints in a terminal, **then** it prints no colour code and keeps its layout. ([REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md))
4. **Given** plain output, **when** a progress bar would be drawn, **then** one line prints when a step starts and one when it ends, and no bar is redrawn. ([REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-01](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md))
5. **Given** a terminal of 40 columns, **when** a prompt, a summary and a progress line are drawn, **then** no line is longer than 40 characters, no word is cut and a table becomes a list of `name: value` lines. ([REQ-T09-05](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md))
6. **Given** a prompt with a default and a help line, **when** the person presses Enter or types `?`, **then** the default is taken, or the help is shown and the question is asked again. ([REQ-T09-01](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md))
7. **Given** a choice prompt, **when** the person types a value that is not offered, **then** it is refused with the allowed values and the same question is asked again. ([REQ-T09-01](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md))
8. **Given** a line that carries an icon in rich mode, **when** the output is plain, **then** the icon is replaced by its ASCII marker followed by its word, and in rich mode no icon is printed without its word. ([REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), [D32](../../specs/06-decisions/product/d32-colourised-terminal-with-icons.md))
9. **Given** the source of the commands, **when** it is read, **then** the theme and the icon set exist only in `src/hscaffold/terminal/` and no command defines its own colour, icon or marker. ([REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md))
10. **Given** an output encoding that is not UTF-8, **when** a command prints, **then** it prints no character the encoding cannot hold and raises no encoding error. ([REQ-T09-04](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md))
11. **Given** the snapshot of each screen, **when** the tests run on Windows, macOS and Linux, **then** every snapshot matches in rich mode and in plain mode. ([REQ-T09-04](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), [REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md))

## 🚫 Out of scope

- Errors that say what to do and the logging set-up, see [T0.08](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The first frozen binary and the terminal tests on it, see [T0.10](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03).
- The wizard, its questions and its screens, which use the kit, see [P2](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md).

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the technical requirements and decisions that state them.
- The roles, icons, markers, the `--plain`, `--non-interactive` and `--yes` options, the `CI` variable, the `icons` setting and the exit code 130 are Proposed in the specifications; the ticket keeps the roadmap's three degraded modes and leaves the `icons` setting (a personal setting of F9), `--yes` and exit code 130 out of the criteria.
- The snapshots cover the screens of the kit itself (prompt kinds, summary, progress, error lines), since the screens of F1 to F11 are built by later phases.
- The measures of REQ-T09-01 (a prompt in under 50 ms, at most 10 redraws per second) are Proposed targets and are left out of the criteria.
- The rich library is the one of D2; its version is not stated and the ticket picks none.
