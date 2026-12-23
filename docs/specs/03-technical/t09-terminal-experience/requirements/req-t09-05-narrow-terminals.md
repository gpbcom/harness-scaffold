🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🖥️ [T9 Terminal experience](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T09-05 Narrow terminals

# 📌 REQ-T09-05 Narrow terminals

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must stay readable on narrow terminals: it reads the width of the terminal each time it draws, shortens its rules and bars under 80 columns, wraps its text without breaking a word or a line of a table, and still prints something correct at 40 columns.

## 💭 Why

Developers work in split panes and small windows, and CI logs have their own width. The screens of F1 to F11 each state their narrow form: under 80 columns, the rule line shortens, the bar shortens to its count, and the detail column wraps under its name ([S-F1-01](../../../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md), [S-F1-05](../../../02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md)). The first phase's ticket T0.09 states 40 columns as the floor.

## ☑️ Acceptance criteria

1. Given a terminal of 120 columns, when a screen is drawn, then it uses the layout of its mock-up.
2. Given a terminal of 79 columns or fewer, when a screen is drawn, then the rule line shortens, a progress bar shortens to its count (`22/38 files`), and a long title wraps under its own start.
3. Given a terminal of 40 columns, when any screen of F1 to F11 is drawn, then no line is longer than 40 characters, no word is cut in the middle, and no table row is broken in two unreadable halves (a table becomes a list of `name: value` lines).
4. Given a width below 40 or an unknown width (no terminal), when a screen is drawn, then plain lines are printed at 80 columns, with no wrapping added to a line a script will read (Proposed).
5. Given the terminal is resized while a command runs, when the next line is drawn, then the new width is used.
6. Given a command, a path or a URL longer than the width, when it is printed, then it is not cut: it is printed on its own line, whole, so that it can be copied.
7. Given a wide character (an emoji, a letter of an East Asian script), when a line is padded or wrapped, then its width is counted as two columns where the terminal draws it so.

## 📊 Measure

A snapshot of every screen at 120, 79 and 40 columns. Target: 0 lines over the width, and 0 cut words, at 79 and 40 columns, in every screen of F1 to F11.

## 🚦 Priority

Should for the screens of F2 to F8, must for the wizard and progress screens of [F1 Project setup](../../../02-functional/f01-project-setup/README.md), which a person sees first.

## 🔗 Capabilities served

[T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md) is the capability. It is used by [F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md) and [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md), whose screens each have a narrow form.

## 🧪 Tests

- Unit tests of the wrapping and of the shortening, at widths 120, 79, 60 and 40, with fixed text (T0.09).
- A snapshot test per screen, in `tests/core/terminal/`, which fails when a line is wider than the width it was drawn for.
- Run on the three systems, because the width reading differs on Windows.

## ❓ Open questions

None.

---

⬅️ [REQ-T09-04 Every terminal of Windows, macOS and Linux](req-t09-04-every-terminal-of-windows-macos-and-linux.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T09-06 Errors that say what to do](req-t09-06-errors-that-say-what-to-do.md)
