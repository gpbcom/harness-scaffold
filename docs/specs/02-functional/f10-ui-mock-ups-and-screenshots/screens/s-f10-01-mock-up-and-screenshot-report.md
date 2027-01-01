🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F10-01 Mock-up and screenshot report

# 🖥️ S-F10-01 Mock-up and screenshot report

**Status:** ✅ specified

**Built:** ⬜ not yet: `hscaffold spec gui capture`, `hscaffold spec gui draw`.

## 👤 Personas

[U08](../../../01-users/personas/u08-product-designer.md), [U05](../../../01-users/personas/u05-product-owner.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U02](../../../01-users/personas/u02-developer.md).

## 🧭 Purpose

The report of `hscaffold spec gui check` ([UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)) and of the commands that write mock-ups and screenshots ([UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)): which screens and states have no mock-up or screenshot, which are stale, which statements wait for confirmation, in the order a person fixes them. When all is right, it prints nothing in plain mode.

## 📍 Entry points

`hscaffold spec gui check`, `hscaffold spec gui mockups`, `hscaffold spec gui screenshots`, `hscaffold spec gui capture`, `hscaffold spec gui draw`, and the same commands run by a hook, CI or the done check of a ticket.

## 🖼️ Mock-up

```text
$ hscaffold spec gui check
📚 Checking 2 interfaces (backoffice web, field-app mobile)  9 screens, 41 states

❌ FAIL  S-F6-01 Customer list (backoffice)
  state empty      mock-up      missing    run: hscaffold spec gui mockups --screen S-F6-01
  state error      screenshot   stale      desktop dark: persona U05 page changed
  state offline    screenshot   missing    mobile light, mobile dark
❌ FAIL  S-F6-02 Order list (field-app)
  state normal     mock-up      stale      entity E-F6-04 changed
⏳ WAIT  S-F6-07 Invoice (drawn from the code)
  3 statements are still "(Proposed)": confirm or edit them
ℹ️ NOTE  S-F2-03 Settings (desktop, Qt)  not captured: native toolkit (Q13)

Checks   mock-ups 2   screenshots 3   proposed 1   not captured 1
❌ Result   FAIL: 5 gaps in 2 screens. Exit code 1.
```

## 🏷️ Prompts and fields

None: the report asks nothing. Its columns are:

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Status word | `FAIL`, `WAIT`, `NOTE` | `FAIL` per screen with a gap | `WAIT` for proposed statements, `NOTE` for not captured and orphaned |
| Screen | ID and title | The screen page | A screen with no gap is not printed |
| State | Name | A state of `gui.states` | One line per state with a gap |
| Kind | `mock-up` or `screenshot` | The picture at fault | Fixed set |
| Problem | `missing` or `stale` | | `stale` says which source changed |
| Hint | Text | The command that clears it | One sentence |

## 🕹️ Actions

- None are accepted: the screen is a report.
- Options of the command: `--screen <ID>`, `--changed --base <ref>`, `--format json` (the same findings, machine-readable) and `--fix`.
- The exit code is 0 when there is no gap, 1 when there is one, and 2 when the check could not run. `WAIT` and `NOTE` never change the exit code.

## ♻️ States

| State | What prints |
| --- | --- |
| Loading | On a terminal, a progress bar `Checking ... 18/41 states`; nothing without one |
| Empty | Nothing in plain mode; on a terminal, `ok  41 states, all complete and fresh` |
| Partial | `--changed`: `Checking 3 screens the change touches` |
| Error | `Cannot check: the gui key of harness.yaml is invalid at line 12. Fix it, then run again.` and exit code 2 |
| Off | `No graphical interface declared: nothing to check.` and exit code 0 |
| Done | The summary line `Result  FAIL: 5 gaps in 2 screens. Exit code 1.` or `Result  ok` |

After a capture or a drawing, the same screen lists what was written, for example `taken 24  kept 12  failed 1  not reached 2` and, for a drawing, `pages 9  statements waiting for confirmation 37`.

## ⌨️ Non-interactive mode

Nothing is asked in any mode. Without a TTY, no progress bar is drawn and only findings print; `--format json` replaces the text report for tools and hooks, with the same exit code.

## 📟 Narrow terminals and plain output

- Under 80 columns, each finding wraps with the screen on a line of its own, then state, kind, problem and hint on the next, indented by two spaces.
- With `NO_COLOR` or without a TTY, there is no colour and no box or bar characters; every line still starts with its word.
- Paths and commands are printed with forward slashes on every system. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

- Meaning is never carried by colour alone: each line starts with `FAIL`, `WAIT` or `NOTE`, and the problem is a word.
- A screen reader reads each finding in the order screen, state, kind, problem, hint, as plain lines with no table drawing.
- Symbols, when the terminal draws them, are always followed by their text.

## 🔗 Shown in

[UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), [FL-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md), [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md).

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): how a native desktop application is captured, which decides when the NOTE line disappears.

---

⬆️ [Up](README.md)
