🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F2-03 Adoption report

# 🖥️ S-F2-03 Adoption report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🧭 Purpose

Show what the adoption did: rules by status and source, backups, installed files, unenforced rules and what was not read, and the next steps.

## 📍 Entry points

The end of `hscaffold adopt`, and `hscaffold adopt --report` to show the last report again (Proposed flag). Shown by [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md). The same data is written to `.hscaffold/adoption/report.md` ([E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)).

## 🖼️ Mock-up

```text
🔍 hscaffold adopt                                                  acme-api  [4/4 Report]
------------------------------------------------------------------------------------------
✅ Adoption finished in 2 min 41 s.   Doctor: passed.

Rules            42 found: 33 installed (30 confirmed, 3 edited), 9 rejected, 0 waiting
By source        AI tool files 14, linter 12, CI and hooks 7, inferred 9 (Proposed, 5 confirmed)
Unenforced       6 rules installed without an enforcer
                   AR-01 Every class has a docstring (CLAUDE.md:42)
                   AR-35 Services have one class per file (Proposed)   ... 4 more in the report

Backups          3 files replaced, copies in .hscaffold/adoption/backups/2026-12-03T10-15-02Z/
                   CLAUDE.md, .github/workflows/ci.yml, .pre-commit-config.yaml
Installed        27 managed files, listed in the manifest
⏭️ Not read      branch protection: no token. Give a read-only token with "hscaffold credentials".
                 legacy/lint.cfg: no reader for this tool

Report           .hscaffold/adoption/report.md

💡 Next steps
  1. Review the changes and commit them.
  2. Add an enforcer to the 6 unenforced rules: hscaffold rule check
  3. Specify the existing code: hscaffold spec retro
  4. This project has a GUI: map its screens (F10, UC-F10-06).
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Rules, By source, Unenforced, Backups, Installed, Not read | Read-only lines | None | Counts come from the report ([E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)) |
| Next steps | Read-only list | None | Item 4 shows only for a project with a GUI ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)) |

## 🕹️ Actions

- `Enter` or `q` ends the command. `d` shows the details of a line (all unenforced rules, every backup). `o` prints the path of the report. There is no destructive action on this screen.
- Exit code 0 when the installation and the doctor passed, non-zero when the doctor failed or the run was cancelled.

## ♻️ States

- **Loading:** a progress bar per installation step: `Backing up 3 files [######----] 60%`, then `Writing 27 managed files`, then `Running doctor`.
- **Empty:** `No rule was adopted. The harness was installed with the rules of its language packs.`
- **Partial:** `Doctor: 2 checks failed. The installation was kept. See the report.`
- **Error:** `Installation failed at .github/workflows/ci.yml: permission denied. All 3 replaced files were restored from their backups.`
- **Done:** the screen above.
- **Unchanged:** on a second run, `Nothing to change. The project is already adopted.`

## ⌨️ Non-interactive mode

The same lines print as plain text and the report is written. The exit code carries the result. With `--yes` absent, the run prints the preview and writes nothing ([BR-F2-01](../../../02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

## 📟 Narrow terminals and plain output

Under 80 columns each label sits above its value, and long paths wrap. Without a TTY or with `NO_COLOR`, no colour or box drawing is used, and paths use forward slashes on every system ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Results are words: `passed`, `failed`, `unenforced`, `not read`. Counts are numbers in the text. The next steps are a numbered list with commands in plain text.

## 🔗 Shown in

[UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), [FL-F2-01](../../../02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md).

## ❓ Open questions

None.

---

⬅️ [S-F2-02 Rule review](s-f2-02-rule-review.md) · ⬆️ [Up](README.md)
