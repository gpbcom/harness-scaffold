🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F1-03 Summary

# 🖥️ S-F1-03 Summary

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md).

## 🧭 Purpose

Show everything the setup will write, so the person can confirm it, change an answer, or cancel, before anything is written ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).

## 📍 Entry points

After the modules step of [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), as the main step of [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md). With `--config`, the same screen is printed without its question ([UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md)), and with `--dry-run` it is the only output.

## <a id="mock-up"></a>🖼️ Mock-up

```text
 🧰 Summary
 ----------------------------------------------------------------------------------
 Project        acme-api                  Folder   /home/dana/acme-api
 Languages      Python (uv, ruff, mypy, pytest)
 Git host       GitHub, main: main, development: develop
 Management     GitHub Projects
 AI tools       Claude Code (project), Codex (project)
 Modules        tickets, specs, board, rules          off: qa

 Will write 94 files in 18 folders
   Skeleton       python            12 files   pyproject.toml, src/, tests/ ...
   Modules        4                 21 files   harness/, docs/ ...
   Claude Code    project           38 files   CLAUDE.md, .claude/ ...
   Codex          project           17 files   AGENTS.md, .codex/ ...
   CI             github             4 files   .github/workflows/ ...
   Harness        harness.yaml, manifest         2 files
 ⏭️ Skipped       GitHub Projects adapter: not available yet

 ⚠️ Warnings
   ⚠️ warn uv was not found: install it before running the project's commands.

 Write these files? [y/N/e]  y yes   n no   e edit an answer
```

An answer that the interview wrote ends with the mark `[from the interview]` (Proposed), for example `Languages      Python (uv, ruff, mypy, pytest)   [from the interview]`.

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Answers block | read-only | not applicable | One line per `harness.yaml` section |
| Files block | read-only | not applicable | One line per pack, module, adapter, with its file count and first paths |
| Skipped | read-only | not applicable | Choices whose adapter is not built |
| Warnings | read-only | not applicable | Missing tools; never blocks |
| Write these files? | y, n or e | n | `y` confirms, see [BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) |

## 🕹️ Actions

- **y:** confirm. `harness.yaml` is written, then generation starts ([S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md)).
- **n or Enter:** cancel with "Nothing was written." and exit code 0.
- **e:** ask which step to change, go back to it, and show this screen again.
- **l:** list every file, one per line, paged (Proposed).

## ♻️ States

- **Loading:** "Building the summary..." while the packs and adapters list their files.
- **Clash:** `[fail] python and typescript both write .gitignore` with the action "Choose one pack for it or change the languages", and the question is `e` only.
- **Partial:** a choice whose adapter is not built appears under Skipped.
- **Done:** the screen is replaced by [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md).

## ⌨️ Non-interactive mode

With `--config`, the screen prints in full with no question line, and the generation follows ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)). With `--dry-run`, the screen prints and the command ends with code 0 (Proposed).

## 📟 Narrow terminals and plain output

- Under 80 columns, the answers block becomes one `name: value` line per answer, and the file table wraps its path column.
- With `NO_COLOR` or no terminal, the output is these same lines with no colour and no box drawing. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

- Warnings carry the words `[warn]` and `[fail]`.
- The question line states its keys in words. A default of no is stated: "default n".
- Counts are written as numbers, never only as a bar.

## 🔗 Shown in

[UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md), [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md).

## ❓ Open questions

None.

---

⬅️ [S-F1-02 Wizard step](s-f1-02-wizard-step.md) · ⬆️ [Up](README.md) · ➡️ [S-F1-04 Generation progress](s-f1-04-generation-progress.md)
