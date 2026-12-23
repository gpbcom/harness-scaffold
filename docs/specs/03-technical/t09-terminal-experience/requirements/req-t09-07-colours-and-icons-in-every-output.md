🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🖥️ [T9 Terminal experience](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T09-07 Colours and icons in every output

# 📌 REQ-T09-07 Colours and icons in every output

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must colourise every output of `hscaffold` from one theme and give every command and every kind of line an icon that always goes with its word, as [D32](../../../06-decisions/product/d32-colourised-terminal-with-icons.md) decides, and must fall back to no colour and ASCII markers wherever colour or emoji cannot be shown (Proposed: the exact roles, icons and markers below).

## 💭 Why

[D32](../../../06-decisions/product/d32-colourised-terminal-with-icons.md) says the owner reads progress reports as colour and icons, as SimpleERP's harness does, and wants the command line of Harness-Scaffold to look the same. The terminal is built on rich ([D2](../../../06-decisions/vision/d2-python-with-rich-and-typer.md)) and its kit already owns prompts, summaries and bars ([REQ-T09-01](../../../03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)). A theme and an icon set written once in that kit keep every screen alike, so a person learns the colours once and a test can check them in one place. Colour and icons must not exclude anyone: [REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md) and [REQ-T09-04](../../../03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md) cover terminals with no colour or no UTF-8, [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md) the width, and the [accessibility page](../../../05-non-functional/accessibility.md) the colour-blind and screen-reader users.

## ☑️ Acceptance criteria

1. Given the theme (Proposed), when any output is printed in rich mode, then each colour has one meaning only: success green, warning yellow, error red, information cyan, running blue, muted grey (paths, times, hints) and accent (headings and command names, bold).
2. Given a dark and a light terminal background, when the theme is shown, then every role keeps a contrast of at least 4.5 to 1 (Proposed, as in the [accessibility page](../../../05-non-functional/accessibility.md)), and the theme uses the 16 base ANSI colours so that the terminal's own palette adapts it.
3. Given a command, when it prints its header, then the header starts with the command's icon (Proposed): 🧰 `init`, 🔍 `adopt`, ♻️ `upgrade`, 🩺 `doctor`, 🗑️ `uninstall`, 🎤 `interview`, 📚 `spec`, 📏 `rule`, 🪝 `hook`, 🎫 `ticket`, 🗂️ `board`, 🚀 `release`, 🕵️ `qa`, 🔐 `credentials`, 👥 `team`. The other commands (`config`, `add`, `remove`, `override`, `unmanage`) use ⚙️ for `config` and ♻️ for the rest, because they change managed files (Proposed).
4. Given a line that reports a state, when it is printed, then it starts with the icon of its kind and the word of that kind, never the icon alone: ✅ done, ❌ failed, ⚠️ warning, ℹ️ information, ⏳ waiting, 🔄 running, ⏭️ skipped, 🔒 refused, 💡 next step.
5. Given a ticket or a board card, when its state is printed, then the state icon is the one of the F5 and F6 pages with its word: 🟡 awaiting approval or awaiting code review and 🟢 approved ([BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)), and for a board column (Proposed, SimpleERP's board columns) 📥 backlog, 🟢 ready, 📋 planned, 🔄 running, 👀 in review and 🏁 done ([S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md)).
6. Given no TTY, the variable `NO_COLOR` set, the option `--plain`, `TERM=dumb`, an output encoding that is not UTF-8 or a legacy Windows console code page, when a command prints, then it prints no colour code and each icon is replaced by its ASCII marker followed by its word: `[ok]` done, `[x]` failed, `[!]` warning, `[i]` information, `[..]` waiting, `[>]` running, `[skip]` skipped, `[lock]` refused, `[next]` next step.
7. Given a personal setting `icons: auto|always|never` (Proposed), when it is `never`, then the markers of criterion 6 are used even in a rich terminal, when it is `always`, then icons are printed even when the encoding is not detected as UTF-8, and when it is `auto`, then the kit decides from the terminal, as `colour` does. The setting is personal, beside `colour` in [E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), and is not a `harness.yaml` key. `NO_COLOR` and `--plain` win over `always`.
8. Given a table or a column with an icon, when it is aligned, then every icon counts as two columns, so that the columns stay aligned and no line is wider than 100 columns, and at 40 columns the icon and its word wrap together ([REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)).
9. Given any output, when the colour is stripped and the icons are replaced by their words, then no meaning is lost: each icon has its word on the same line, and a screen reader reads the word ([NFR-ACC-01](../../../05-non-functional/accessibility.md)).
10. Given the source of the commands, when it is read, then the theme and the terminal's icon set exist only in `src/hscaffold/core/terminal/` and no command defines its own colour, icon or marker. The documents the engine writes take their icons from a list of their own ([REQ-T07-09](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)), and a state shown in both has the same icon and the same word.
11. Given the snapshots of each terminal screen in rich mode and in plain mode, when the tests run on Windows, macOS and Linux, then every snapshot matches, the plain ones hold no ESC byte and no character outside ASCII, and the rich ones hold no icon without its word.

## 📊 Measure

Snapshots of the 21 terminal screens (S-F1-01 to S-F11-02) match in rich and in plain mode on the 3 systems: 42 of 42 per system. Icons without their word, colours without their word and non-ASCII bytes in plain output: 0. Commands that define their own theme: 0.

## 🚦 Priority

Must: the owner decided it in [D32](../../../06-decisions/product/d32-colourised-terminal-with-icons.md), and the roles, icons and markers are Proposed until the owner confirms them.

## 🔗 Capabilities served

[T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md) is the capability. Every capability that prints uses it: [F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md), [F9 Team collaboration](../../../02-functional/f09-team-collaboration/README.md), [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) and [F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md).

## 🧪 Tests

- Unit tests of the theme, the icon set and the fallback choice (TTY, `NO_COLOR`, `--plain`, `TERM=dumb`, encoding, Windows code page, `icons` setting) in `tests/core/terminal/`, with the terminal kit of T0.09, on Windows, macOS and Linux.
- A snapshot of each terminal screen in rich and in plain mode, so that a change of look is seen in review.
- A convention test that scans `src/` for a colour code, an emoji or a marker outside `src/hscaffold/core/terminal/`.
- A width test that counts each icon as two columns and fails on a line over 100 columns.

## ❓ Open questions

None: the roles, icons, markers and the `icons` setting are Proposed items of this page for the owner to confirm.

---

⬅️ [REQ-T09-06 Errors that say what to do](req-t09-06-errors-that-say-what-to-do.md) · ⬆️ [Up](README.md)
