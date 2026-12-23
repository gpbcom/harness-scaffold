🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🖥️ [T9 Terminal experience](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T09-01 Rich prompts, summaries and progress bars

# 📌 REQ-T09-01 Rich prompts, summaries and progress bars

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must give every command that talks to a person one terminal kit, built on rich ([D2](../../../06-decisions/vision/d2-python-with-rich-and-typer.md)), with prompts that have a default and a help line, a summary that is shown before anything is written, and a progress bar for each long step, all of them in `src/hscaffold/core/terminal/`.

## 💭 Why

The wizard of [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) to [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) asks one question per screen, shows the summary of [S-F1-03](../../../02-functional/f01-project-setup/screens/s-f1-03-summary.md) and then the progress bars of [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md). [D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md) says every wizard question has its `harness.yaml` key. `upgrade`, `adopt`, `release` and `board` use the same prompts and the same look, so the person learns them once. The kit is written once in P0 so that the wizard of P2 only uses it.

## ☑️ Acceptance criteria

1. Given a prompt with a default, when the person presses Enter, then the default is taken and the screen shows it first in the question.
2. Given a prompt with a help line, when the person types `?`, then the help is shown and the question is asked again.
3. Given a choice prompt, when the person types a value that is not offered, then the value is refused with the allowed values and the same question is asked again, without a restart of the wizard.
4. Given a multiple-choice prompt, when it is shown, then each choice has its number or its letter and an indication of what is selected that is a word or a symbol, never a colour alone.
5. Given a confirm prompt, when the person answers, then `y`, `yes`, `n` and `no` are accepted in any case, and Enter takes the capital letter of `[Y/n]` or `[y/N]`.
6. Given a command with several steps, when it runs in an interactive terminal, then each step shows a state word (`pending`, `running`, `done`, `failed`, `skipped`), a bar with a count when the total is known, and its time, as in [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md).
7. Given Ctrl+C at a prompt or during a step, when it is pressed, then the command stops after the current file is written or removed, says what was kept, and exits with code 130 (Proposed), on Windows, macOS and Linux.
8. Given a summary, when it is shown, then it lists every answer with its `harness.yaml` key and every file group that will be written, and nothing is written until the person confirms ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
9. Given the kit, when its source is read, then no command draws its own prompt or bar: every command calls the classes of `src/hscaffold/core/terminal/`.
10. Given a prompt, a summary or a progress step, when it is printed in rich mode, then it uses the theme and the icons of [REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) ([D32](../../../06-decisions/product/d32-colourised-terminal-with-icons.md)), each icon with its word.

## 📊 Measure

A test drives each prompt kind with a scripted terminal and counts the cases above that pass: 9 of 9. A prompt answers in under 50 ms on the test machine, and a progress bar redraws at most 10 times per second so that it does not slow the step (Proposed targets).

## 🚦 Priority

Must: the wizard of P2 and every confirmation of a later phase use it.

## 🔗 Capabilities served

[T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md) is the capability. It is used by [F1 Project setup](../../../02-functional/f01-project-setup/README.md) (wizard, summary, progress), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md) (review of the inferred rules), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md) (upgrade preview and confirmation) and [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md) (board, release confirmation).

## 🧪 Tests

- Unit tests of the prompt, summary and progress classes in `tests/core/terminal/`, with a scripted terminal that feeds keys and records the screen, on Windows, macOS and Linux (T0.09).
- A snapshot of each prompt kind and of the progress screen in colour, so that a change of look is seen in review.
- The wizard screens of [F1 Project setup](../../../02-functional/f01-project-setup/README.md) reuse them in P2, tested there with the same scripted terminal.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [REQ-T09-02 Non-interactive mode asks nothing](req-t09-02-non-interactive-mode-asks-nothing.md)
