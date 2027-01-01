🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-05 Verify a ticket

# 📝 UC-F5-05 Verify a ticket

**Status:** ✅ specified

**Built:** ⬜ not yet: `hscaffold ticket check`, `orchestrator.heavy-slots`.

## 📑 Summary

The engine runs the checks of the project's language packs on the ticket's own changes merged onto the development branch, keeps their outputs as evidence, and sends each failure back to the task that owns the file.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)

## 🎯 Goal

The ticket is done only when the checks CI will run pass, decided by exit codes and not by a model's opinion.

## ⚡ Trigger

The last wave is integrated ([UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)), or the developer runs `hscaffold ticket check <ID>`.

## ⏰ Frequency

At least once per run, and once more after each fix round and after the person's push approval.

## 🛫 Preconditions

- Every task of the plan is integrated.
- The language packs of `languages` declare their checks ([T2](../../../03-technical/t02-language-packs/README.md)).

## 🛬 Postconditions

- Pass: the evidence files are in `tests-evidences/` and the ticket goes to the review ([UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)).
- Fail after the fix rounds: the run stops and the person is told with the first failures.

## 👣 Main flow

1. The engine fetches the development branch and builds a clean tree beside the main checkout: the work branch's commit holding only the ticket's own changes, merged onto the current development branch, its mergeable files included ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
2. It lists the checks that apply to the changed paths, from each language pack: for a Python project the linter, formatter check, type check and tests; for TypeScript the lint, type check and tests of the changed packages.
3. It runs them as fixed commands, one gate in one batch, and keeps each output in `docs/tickets/<ID>/tests-evidences/` ([REQ-T06-03](../../../03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).
4. Every check whose target does not exist yet is marked not applicable, never failed.
5. It checks the ticket's documents: `TICKET.md`, `PLAN.md`, `PROGRESS.md` and, once written, `EXPLAIN.md`, `IMPLEMENTATION.md` and `REVIEW.md`.
6. It removes the clean tree and prints the verdict of each check.

## 🛤️ Alternative flows

1. At step 1, the clean tree cannot merge onto the development branch: the check `onto the development branch` fails on each conflicting file, and no code check runs on the old base.
2. At step 1, there is no remote or no merge base: the checks run on the shared branch and say that the merge check is not applicable, with the reason.
3. At step 3, the code is unchanged since the last passing run: the engine reuses that verdict and checks only the documents. One changed byte runs every check, but in a selected round (alternative flow 6).
4. A ticket with a front end lists its screens and runs their Playwright tests (see [F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)).
5. In the push run, the passing verdict is reused while the ticket's own files and the checks' own code are unchanged, even when the development branch moved; the merge, the documents and the conventions are still checked ([REQ-T06-32](../../../03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md)).
6. In a later fix round, or after the fixes of a review, only what the fix changed is verified, or the whole suite when the selection cannot be trusted ([REQ-T06-34](../../../03-technical/t06-orchestrator/requirements/req-t06-34-between-full-runs-only-what-a-fix-changed-is-verified.md)).
7. At step 5, in a project with a specifications folder, the check `specification names` also fails on each page that names a file, folder, command or configuration key the clean tree does not have, and the ticket fixes the page in its own change; the pages that named a file, folder or command the ticket moved were rewritten before this check ([REQ-T06-36](../../../03-technical/t06-orchestrator/requirements/req-t06-36-the-done-check-fails-on-a-page-that-names-what-the-ticket-s-tree-lacks.md), [REQ-T06-37](../../../03-technical/t06-orchestrator/requirements/req-t06-37-a-ticket-that-moves-a-name-rewrites-every-page-that-names-it.md), [BR-F4-15](../../../02-functional/f04-specifications/business-rules/br-f4-15-the-specifications-name-only-what-the-code-has.md)).

## 🚨 Error flows

1. A check fails (step 3): the failure names the file the tool reports it in. The engine sends it to the task that owns the file, in the same round for every offender, at most twice per ticket ([BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)).
2. A check fails because the environment lacks a tool (step 3): no agent is called, the run stops at once and says what to install.
3. A missing module of the project itself is a wrong import in the ticket's code and goes to its owner.
4. A file no task owns fails (step 3): the stop names it for the person.
5. The run is killed (step 6): the next run removes the clean tree whose process is gone ([UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)).

## 📏 Business rules

- [📏 BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-05](../../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📏 BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)

## 🗃️ Entities

- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)

## 🎛️ Commands and configuration

- `hscaffold ticket run <ID>` (the step is part of the run), `hscaffold ticket check <ID>`.
- `harness.yaml`: `languages` and their packs, `orchestrator.heavy-slots` (heavy runs at once, default 2), `git.development-branch`.

## 📁 Files written

- `docs/tickets/<ID>/tests-evidences/*.txt`, one per check.
- `docs/tickets/<ID>/PROGRESS.md`: one event per verify round.
- A clean tree beside the main checkout, removed at the end.

## 🪛 Adapters involved

- Language packs ([T2](../../../03-technical/t02-language-packs/README.md)): the commands of each check.
- Git host adapter: the fetch of the development branch only.

## 🤖 AI involvement

- The `verifier` agent may run the one batch and report. It never edits code and never judges: each verdict is the exit code of its command.
- `implementer` and `test-writer` agents fix what failed, in the files they own.

## 🖥️ Terminal screens

- [🖥️ S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Every task integrated"] --> B["Build a clean tree onto the development branch"]
    B --> C{"Merges cleanly?"}
    C -->|"no"| E1["Fail: conflicting files named"]
    C -->|"yes"| D["List the checks of each language pack"]
    D --> F["Run the checks, keep the evidence"]
    F --> G{"All pass?"}
    G -->|"yes"| H["Check the ticket documents"]
    G -->|"no, tool missing"| E2["Stop: fix the environment"]
    G -->|"no, a file fails"| I{"Rounds left of two?"}
    I -->|"yes"| J["Send each failure to the owner of the file"]
    J --> B
    I -->|"no"| E3["Stop: the person decides"]
    E1 --> I
    H --> K{"Documents valid?"}
    K -->|"yes"| Z["Go to the review"]
    K -->|"no"| E4["Fail: document named"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    participant EN as Engine
    participant GIT as Git
    participant PK as Language pack
    participant AI as AI tool adapter
    EN->>GIT: fetch the development branch
    EN->>GIT: build the clean tree
    EN->>PK: list the checks for the changed paths
    PK-->>EN: commands
    EN->>EN: run each command, keep the output
    alt a check fails
        EN->>AI: send the failure to the owner task
        AI-->>EN: patch
        EN->>EN: integrate and run again
    else all pass
        EN->>EN: check the documents, remove the clean tree
    end
```

## ☑️ Acceptance criteria

1. Given a Python project and a TypeScript project each with a valid ticket, when the done check runs, then the pack's linter, type check and tests run and pass, and their outputs are in `tests-evidences/`.
2. Given a planted lint error, when the check runs, then it fails with the file and line, and the failure goes to the owner of that file.
3. Given a change that conflicts with the development branch, when the check runs, then it fails on each conflicting file and no code check runs.
4. Given a tool missing from the machine, when the check runs, then no agent is called and the run stops naming the tool.
5. Given code unchanged since the last pass, when the check runs again, then the verdict is reused and only the documents are checked.
6. Given any end of the run, when it passes, fails or is killed, then the clean tree is removed, or the next run removes it.
7. Given Windows, macOS and Linux, when the check runs, then the same checks pass on each.

## 🎚️ Non-functional notes

- Heavy runs are limited by `orchestrator.heavy-slots` so that two tickets never saturate the machine.
- The clean tree is on disk beside the main checkout, never in a memory file system.
- Every output is plain text and holds no secret.

## 📝 Related use cases

- Before: [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- After: [UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- After the approval: [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-04 Run a ticket in waves](uc-f5-04-run-a-ticket-in-waves.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-06 Review a ticket](uc-f5-06-review-a-ticket.md)
