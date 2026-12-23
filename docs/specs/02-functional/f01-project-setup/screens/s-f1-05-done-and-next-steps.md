🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F1-05 Done and next steps

# 🖥️ S-F1-05 Done and next steps

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🧭 Purpose

Say that the setup is finished and healthy, summarise what exists, and give the next commands to run.

## 📍 Entry points

The end of [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), after the verification, and the end of a replay or a resume.

## 🖼️ Mock-up

```text
 🧰 ✅ Setup finished: acme-api
 ----------------------------------------------------------------------------------
 94 files written in 4.1 s, 1 step skipped. `hscaffold doctor`: healthy.

 Files
   harness.yaml           your answers: replay them with `hscaffold init --config harness.yaml`
   .hscaffold/            the manifest of the managed files
   CLAUDE.md, .claude/    the harness of Claude Code (project scope)

 ⏭️ Skipped
   GitHub Projects: adapter not available yet. Run `hscaffold upgrade` when it is.

 💡 Next steps
   1. cd /home/dana/acme-api
   2. uv sync && uv run pytest                      check the Python skeleton
   3. git add -A && git commit -m "Set up the harness"   the first commit is yours
   4. Set the credentials your adapters need: see the manual, "Credentials".
   5. hscaffold doctor                              check the installation at any time
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Result line | read-only | not applicable | File count, time, skipped count, verdict of the check |
| Files block | read-only | not applicable | The key files and what each is for |
| Skipped block | read-only | not applicable | Present only when a step was skipped |
| Next steps | read-only | not applicable | Commands from each pack's toolchain, plus the commit and the credentials |

## 🕹️ Actions

None: the screen ends the command. The exit code is 0 when healthy.

## ♻️ States

- **Done:** as above.
- **Finished with problems:** the title reads "Setup finished with problems", the problems are listed with the action for each, and the exit code is 1.
- **Nothing to do:** after a replay on a folder that is already set up, [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md) prints its refusal instead of this screen.

## ⌨️ Non-interactive mode

The same text prints as plain lines, with no colour. The commands are printed as written, so a job log can show them. The tool never commits or pushes: the commit line is advice ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).

## 📟 Narrow terminals and plain output

- Under 80 columns, the file block wraps its description under each name.
- With `NO_COLOR` or no terminal, the output is the same text with no colour or box drawing. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

- The verdict is a word: "healthy" or "with problems".
- Numbered next steps are in the order to run them.
- Commands are written in full, never as an icon.

## 🔗 Shown in

[UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md), [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md).

## ❓ Open questions

None.

---

⬅️ [S-F1-04 Generation progress](s-f1-04-generation-progress.md) · ⬆️ [Up](README.md)
