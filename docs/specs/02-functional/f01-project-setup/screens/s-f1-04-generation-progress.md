🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F1-04 Generation progress

# 🖥️ S-F1-04 Generation progress

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🧭 Purpose

Show the generation step by step, each with its own progress bar, so the person sees what is done, what is running, and what failed. It is also the screen of a resume.

## 📍 Entry points

After the confirmation of [S-F1-03](../../../02-functional/f01-project-setup/screens/s-f1-03-summary.md), in [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md); at the start of a resume, with the done steps marked ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)); in a replay, in its plain form ([UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md)).

## 🖼️ Mock-up

```text
 🧰 Generating acme-api
 ----------------------------------------------------------------------------------
 ✅ done    1 Git repository               initialised                      0.1 s
 ✅ done    2 Python skeleton              ######################  12/12 files    0.4 s
 ✅ done    3 Module: tickets              ######################   9/9  files    0.3 s
 🔄 running 4 Claude Code (project)        ##############........  22/38 files
 ⏳ pending 5 Codex (project)
 ⏳ pending 6 CI for GitHub
 ⏭️ skipped 7 GitHub Projects              adapter not available yet
 ⏳ pending 8 Verify

 Elapsed 1.2 s. Ctrl+C stops safely: finished steps are kept and `hscaffold init` resumes.
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Step line | read-only | not applicable | State word, number, title, bar, count, time |
| State word | read-only | not applicable | `pending`, `running`, `done`, `failed`, `skipped` ([E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md)) |
| Elapsed time | read-only | not applicable | Seconds since the start |

## 🕹️ Actions

- **Ctrl+C:** stops after the current file is written or removed. The step stays `running` for the next run, which restarts it ([BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)). Exit code 130 (Proposed).
- No other key: the screen takes no input.

## ♻️ States

- **Loading:** the list of steps shows with every step `pending`.
- **Partial:** steps `done`, one `running`, the rest `pending`, as above.
- **Resume:** done steps read `[done] ... already done, skipped`, and the first line says "Resuming a setup that stopped at step 4".
- **Error:**

```text
 ❌ failed  4 Claude Code (project)        ##########............  14/38 files
   ❌ Cannot write .claude/settings.json: permission denied.
   💡 Fix the permission, then run `hscaffold init` again: finished steps are skipped.
```

- **Done:** every step `done` or `skipped`, then [S-F1-05](../../../02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).

## ⌨️ Non-interactive mode

Without a terminal or with `NO_COLOR`, no bar is redrawn: one line prints when a step starts and one when it ends, for example `step 4/8 Claude Code (project): done, 38 files, 0.6 s`. No question is asked at any time ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

## 📟 Narrow terminals and plain output

- Under 80 columns, the bar shortens to its count and the title wraps.
- Plain output has one line per step event, stable and easy to parse, on stdout. Logs go to stderr ([REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), [REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

- The state is a word at the start of each line, not a colour.
- A screen reader reads the plain lines, because the redrawn bar is turned off when no capable terminal is found.

## 🔗 Shown in

[UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md), [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md).

## ❓ Open questions

None.

---

⬅️ [S-F1-03 Summary](s-f1-03-summary.md) · ⬆️ [Up](README.md) · ➡️ [S-F1-05 Done and next steps](s-f1-05-done-and-next-steps.md)
