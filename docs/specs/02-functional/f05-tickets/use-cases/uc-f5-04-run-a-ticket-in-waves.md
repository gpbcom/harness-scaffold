🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-04 Run a ticket in waves

# 📝 UC-F5-04 Run a ticket in waves

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The engine runs an approved plan wave by wave: each worker agent in its own worktree on its tier, hand-offs integrated in task order, until every task is integrated.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

The ticket's work is built in parallel, tests first, in the main checkout, uncommitted, with nothing built twice on a re-run.

## ⚡ Trigger

`hscaffold ticket run <ID>` on a ticket whose plan is approved.

## ⏰ Frequency

Once per ticket, plus once per stop or fix. A ticket's re-run continues where it stopped ([UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)).

## 🛫 Preconditions

- `PLAN.md` says `**Plan:** 🟢 Approved` ([UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)).
- The start rule passes ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
- The paths the approved plan reads as existing are in the tree, or a task creates them.
- The AI coding tool is installed and signed in, and the machine is within its limits ([BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).

## 🛬 Postconditions

- Success: every task is integrated, the ticket's files are in the working tree uncommitted, and the journal lists each task as integrated ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)).
- Failure or stop: the integrated tasks stay, the rest is reported, no worktree is left, and the next run continues.

## 👣 Main flow

1. The developer types `hscaffold ticket run T1.01`.
2. The engine runs the gate: plan approved, start rule, paths of the plan, tool available. A failed gate stops the run before any agent starts.
3. The engine puts the main checkout on the shared work branch, or gives the ticket its own worktree and branch when it shares only mergeable files with a ticket not merged yet ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)): that worktree then stands for the main checkout in every step of this ticket. It records the ticket's own files and its journal ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)).
4. It reads the journal and skips every task listed as integrated.
5. For each wave in order, it creates one worktree beside the main checkout for each task and starts the task's agent through the AI tool adapter, on the tier of its kind ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)), at most `orchestrator.max-agents` at once ([BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).
6. Each worker copies the ticket's uncommitted work into its worktree, changes only its task's files, loads its tests when it writes tests, and hands off an uncommitted patch ([BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md)).
7. After the wave, the engine integrates the patches in task order into the main checkout, adds the files to the ticket's own files, removes the worktrees and records the task ids in the journal.
8. The engine prints a progress report every two minutes meanwhile ([UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).
9. When the last wave is integrated, the engine continues with the done check ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).

## 🛤️ Alternative flows

1. At step 4, every task is integrated: the run goes straight to the done check.
2. At step 6, a worker is blocked by a file another task owns (most often a test with a wrong import): it hands off what it did, reports `blocked` and lists the files in `blocked-by`. The engine sends each file to its owner as a fix, integrates the fix and retries the blocked task once.
3. At step 6, a fixer adds a new file under its task's own folders: the engine integrates it, appends it to the task's `files`, logs it, and the approval stays.
4. At step 5, the machine is over a limit: the next agent waits and the report says so ([BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).
5. The AI tool has no headless mode (Cursor, [Q9](../../../07-questions/q9-cursor-headless-runs.md)): the run is reported degraded or refused, as the tool's adapter says ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## 🚨 Error flows

1. The gate fails (step 2): the run exits non-zero and names the failing step: plan not approved, a prerequisite not done, a file held by another ticket, a path of the plan missing.
2. A worker's patch touches a file outside its task (step 6): `integrate` refuses it and the task goes back to its owner.
3. The integration conflicts (step 7): the engine stops at the first conflict and the `integrator` agent resolves it, then continues in task order.
4. A task fails twice (step 6): the run stops, the person is told which task and why, and the integrated tasks are kept.
5. An agent attempts a commit, merge, rebase, stash, reset or push: the engine refuses it ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) and the attempt is an event.
6. The run is killed (step 5): the journal keeps what was integrated and the next run removes the leftover worktrees ([UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)).

## 📏 Business rules

- [📏 BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📏 BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)
- [📏 BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📏 BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📏 BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [📏 BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)

## 🗃️ Entities

- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [🗃️ E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md)

## 🎛️ Commands and configuration

- `hscaffold ticket run <ID>`, option `--force` to start despite the start rule on the person's word (logged in `PROGRESS.md`).
- `harness.yaml`: `orchestrator.max-agents` (default 8, Proposed), `orchestrator.max-cpu-percent`, `orchestrator.max-memory-percent` (Proposed), `ai-tools`, `git.development-branch`.

## 📁 Files written

- The ticket's own files in the main checkout, uncommitted.
- `docs/tickets/<ID>/PROGRESS.md`: events and timings.
- The run's state and pending hand-offs in the Git directory (`.git/hscaffold/<ID>/`, Proposed).
- Worktrees beside the main checkout, never in a temporary folder of the system, removed at the end of the run.

## 🪛 Adapters involved

- AI coding tool adapter ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)): every agent of the run.
- Language packs ([T2](../../../03-technical/t02-language-packs/README.md)): the test loading step of the test-writers.
- Git host adapter ([T3](../../../03-technical/t03-git-host-adapters/README.md)): none in this use case. The orchestrator is [T6](../../../03-technical/t06-orchestrator/README.md).

## 🤖 AI involvement

- Agents: `test-writer`, `implementer`, `frontend-implementer`, `doc-writer`, `integrator` (only on a conflict), on the tiers of [BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- A worker changes only its task's files and never works around a wrong file of another task.
- No agent commits, merges, rebases, stashes, resets or pushes. Fixed commands are run by the engine, their exit code deciding ([REQ-T06-03](../../../03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).

## 🖥️ Terminal screens

- [🖥️ S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold ticket run ID"] --> B{"Gate: plan approved?"}
    B -->|"no"| E1["Error: plan not approved"]
    B -->|"yes"| C{"Start rule passes?"}
    C -->|"no"| E2["Error: prerequisite or file held"]
    C -->|"yes"| D{"Paths of the plan exist?"}
    D -->|"no"| E3["Error: stale plan, approve a fix"]
    D -->|"yes"| F["Prepare the main checkout and the journal"]
    F --> G["Skip tasks already integrated"]
    G --> H{"Wave with work left?"}
    H -->|"no"| Z["Done check"]
    H -->|"yes"| I["One worktree and one agent per task"]
    I --> J{"Machine within limits?"}
    J -->|"no"| K["Wait for CPU or memory to drop"]
    K --> J
    J -->|"yes"| L["Workers hand off patches"]
    L --> M{"A task blocked by a file?"}
    M -->|"yes"| N["Owner fixes it, retry the task once"]
    N --> L
    M -->|"no"| O["Integrate patches in task order"]
    O --> P{"Conflict?"}
    P -->|"yes"| Q["Integrator agent resolves it"]
    Q --> O
    P -->|"no"| R["Record the tasks as integrated"]
    R --> H
    L -->|"task fails twice"| E4["Error: run stops, person told"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant HS as hscaffold
    participant EN as Engine
    participant WT as Worktree
    participant AI as AI tool adapter
    Dev->>HS: ticket run T1.01
    HS->>EN: run ticket
    EN->>EN: gate, prepare, read the journal
    loop each wave
        EN->>WT: create a worktree per task
        EN->>AI: start the agent of each task
        AI-->>WT: files changed in the task's own files
        EN->>WT: take the hand-off patch
        EN->>EN: integrate in task order, write the journal
        EN->>WT: remove the worktrees
    end
    EN-->>HS: every task integrated
    HS-->>Dev: reports every two minutes, then the done check
```

## ☑️ Acceptance criteria

1. Given a sample ticket with a three-wave approved plan and a stand-in AI tool, when `hscaffold ticket run <ID>` runs, then its files are in the working tree uncommitted and the journal lists every task as integrated.
2. Given a plan with two tasks owning one file in one wave, when the run starts, then the two tasks never run together.
3. Given an approved plan and a wave of ten tasks with `orchestrator.max-agents` at 8, when the wave runs, then never more than eight agents run at once.
4. Given a task that writes tests, when its worker hands off, then the tests load, or the only error is an import of code the pinned interface names.
5. Given a worker that commits, when the engine sees the call, then it is refused and an event is logged.
6. Given a run that ends, passes or fails, when it returns, then no worktree and no temporary file of the run is left.
7. Given Windows, macOS and Linux, when the run executes, then paths with spaces and long paths work.

## 🎚️ Non-functional notes

- At most eight agents run at once and the machine is never saturated ([BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).
- Worktrees live beside the main checkout, never in `/tmp` or the Git directory.
- The run works without a network when the AI tool is local, and without a Git host.
- No credential appears in a brief, a log or `PROGRESS.md`.

## 📝 Related use cases

- Before: [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- After: [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- Stopped runs: [UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)
- Flow: [FL-F5-02](../../../02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)

## ❓ Open questions

- The cost of a run is not capped yet: [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).

---

⬅️ [UC-F5-03 Approve a plan](uc-f5-03-approve-a-plan.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-05 Verify a ticket](uc-f5-05-verify-a-ticket.md)
