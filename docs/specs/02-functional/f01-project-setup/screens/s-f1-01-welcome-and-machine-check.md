🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F1-01 Welcome and machine check

# 🖥️ S-F1-01 Welcome and machine check

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🧭 Purpose

Welcome the person, show the version, and tell at once whether the machine and the folder can take the setup, before any question.

## 📍 Entry points

`hscaffold init` with no `--config`, as the first screen of [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md). A resume shows it too, then goes to [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md).

## <a id="mock-up"></a>🖼️ Mock-up

```text
 🧰 hscaffold 0.1.0                                    Harness-Scaffold project setup
 ----------------------------------------------------------------------------------
 Set up the harness and the skeleton of a new project.
 Nothing is written until you confirm the summary.

 Machine check
   ✅ ok   Operating system     Linux 7.0 (x86_64)
   ✅ ok   Terminal             interactive, 120 columns, colour
   ✅ ok   Git                  2.45.1
   ✅ ok   Write access         /home/dana/acme-api
   ⚠️ warn Claude Code          not found on the path, files are still generated

 Folder check
   ✅ ok   /home/dana/acme-api is empty

 Press Enter to start, Ctrl+C to cancel.
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Start | key press | Enter | Starts the wizard at the project name ([S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)) |
| Machine check lines | read-only | not applicable | One line each: symbol, word, name, detail |

## 🕹️ Actions

- **Enter** starts the wizard.
- **Ctrl+C** cancels with "Setup cancelled. Nothing was written." and exit code 130 (Proposed).
- The tool shows no other key on this screen.

## ♻️ States

- **All ok:** as above.
- **A required check fails:** the line is `❌ failed` (`[x] failed` in plain output), the screen ends with the cause and the action, and the tool exits with code 1:

```text
   ❌ fail Git                  not found
 ❌ Error: Git was not found. Install Git, then run `hscaffold init` again.
```

- **Folder holds a project:** `❌ /home/dana/acme-api holds a project (pyproject.toml found).` then "Use `hscaffold adopt` for an existing project." ([BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).
- **Interrupted setup found:** `[info] An unfinished setup was found. Resume it? [Y/n]`.

## ⌨️ Non-interactive mode

With `--config`, the screen is printed as plain lines with no "Press Enter" line, and the wizard is not started ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)). Without a terminal and without `--config`, the tool prints "No terminal found. Give `--config harness.yaml`." and exits with code 2 ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

## 📟 Narrow terminals and plain output

- Under 80 columns, the rule line shortens and the detail column wraps under its name.
- With `NO_COLOR` or no terminal, the icons become the ASCII markers and words of REQ-T09-07 (`[ok]`, `[!]`, `[x]`) and no colour or cursor code is printed ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

- A result is its word (`ok`, `warn`, `fail`), never only a colour or an icon.
- Lines are read in order by a screen reader, and no line is redrawn in place on this screen.

## 🔗 Shown in

[UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [S-F1-02 Wizard step](s-f1-02-wizard-step.md)
