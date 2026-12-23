🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🖥️ [T9 Terminal experience](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`

# 📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must print plain text, with no colour code, no cursor movement and no box drawing, whenever standard output is not a terminal or the environment variable `NO_COLOR` is set, and the plain text must carry the same information as the rich screen.

## 💭 Why

A job log, a pipe to `grep` and a screen reader cannot use escape codes. The screens of F1 to F8 already state it: "with `NO_COLOR` or no terminal, the output is the same text with no colour or box drawing" ([S-F1-05](../../../02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md), [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md)). [REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) keeps standard output stable for scripts, with logs on standard error.

## ☑️ Acceptance criteria

1. Given standard output redirected to a file, when any command runs, then the file holds no ESC (0x1B) character and no carriage return used to redraw a line.
2. Given `NO_COLOR` set to any non-empty value (see no-color.org), when a command runs in a terminal, then it prints no colour code, and keeps its layout.
3. Given `TERM=dumb`, when a command runs, then it prints plain text.
4. Given the option `--plain` (Proposed, already named by [S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md)), when a command runs in a terminal, then it prints plain text.
5. Given a progress bar, when the output is plain, then no bar is redrawn: one line prints when a step starts and one when it ends, for example `step 4/8 Claude Code (project): done, 38 files, 0.6 s` ([S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md)).
6. Given a status that is a symbol or a colour in the rich screen, when the output is plain, then it is the ASCII marker of [REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) followed by its word (`[ok] done`, `[!] warning`, `[x] failed`), as the screens of [S-F1-01](../../../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) and [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md) show.
7. Given the plain output of a command, when it is read by a script, then each event is one line, in a stable order and wording, on standard output, and logs are on standard error ([REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
8. Given a terminal that cannot show UTF-8, when a command runs, then the output uses ASCII only (see [REQ-T09-04](../../../03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md)).
9. Given the same command in rich and in plain mode, when their texts are compared after removing colour and layout, then no fact is present in one and missing from the other.
10. Given a line that carries an icon in the rich screen, when the output is plain, then the icon is replaced by its ASCII marker followed by its word (`[ok]`, `[x]`, `[!]`, `[i]`, `[..]`, `[>]`, `[skip]`, `[lock]`, `[next]`), and the colour is dropped, as [REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) ([D32](../../../06-decisions/product/d32-colourised-terminal-with-icons.md)) defines (Proposed).

## 📊 Measure

A test strips nothing: it scans the bytes of the output of every command for bytes below 0x20 other than newline and tab, and for ESC. Target: 0 found in plain mode, 100 % of the commands covered, on the 3 systems and on the installed binary ([REQ-T10-01](../../../03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), checked in P9).

## 🚦 Priority

Must: CI use and accessibility depend on it.

## 🔗 Capabilities served

[T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md) is the capability. It is used by every capability that prints: [F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md) and [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md).

## 🧪 Tests

- Unit tests of the plain renderer and of the detection (terminal, `NO_COLOR`, `TERM`, `--plain`).
- A convention test that runs each command of `hscaffold --help` with standard output redirected, and checks the bytes.
- The same test on the frozen binary in P9, on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T09-02 Non-interactive mode asks nothing](req-t09-02-non-interactive-mode-asks-nothing.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T09-04 Every terminal of Windows, macOS and Linux](req-t09-04-every-terminal-of-windows-macos-and-linux.md)
