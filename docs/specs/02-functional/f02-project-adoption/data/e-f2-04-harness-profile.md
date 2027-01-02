🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F2-04 Harness profile

# 🗃️ E-F2-04 Harness profile

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🧭 Purpose

A harness profile describes a ticket harness other than the engine's: where it keeps its ticket folders, how it writes each state and each approval, how its plan lists the tasks, where it records its runs and the tasks they integrated, how a live run is seen, and how its pull request links look. With it, the carry-over of [UC-F2-10](../use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md) reads any harness with no code of its own ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md), [BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md)).

## 🏷️ Fields

Every field name is Proposed.

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `name` | string | yes | Kebab-case, unique among the built-in and the project's profiles | `bootstrap-harness` |
| `origin` | enum | yes | `built-in`, `drafted` or `written`; a drafted profile is never read before it is confirmed | `drafted` |
| `confirmed` | object | for `drafted` and `written` | Who confirmed it and when, as any approval records it ([BR-F9-03](../../f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)) | `alice, 2027-01-05T09:12:00Z` |
| `markers` | list of paths | yes | The files or folders whose presence identifies the harness in a project; every one must exist for the profile to match | `.claude/scripts/bootstrap_harness/` |
| `tickets.folder` | path | yes | The folder of the ticket folders, relative to the root | `docs/tickets` |
| `tickets.id-pattern` | regular expression | yes | The ID of a ticket, which names its folder | `T\d+\.\d{2}` |
| `tickets.documents` | object | yes | The file of the ticket, of the plan and of the progress log, in the ticket's folder | `TICKET.md, PLAN.md, PROGRESS.md` |
| `states` | list | yes | One entry per state of [UC-F2-10](../use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md): the state, the file and the pattern that shows it, such as a status line | `planned: PLAN.md, no plan line` |
| `approvals.plan` | object | yes | The file, the line pattern of an approved plan and of one awaiting approval, and where the approver and the time are written | `**Plan:** 🟢 Approved` |
| `approvals.push` | object | no | The same for the approval of the push after the code review; absent when the harness has none | `**Push:** 🟢 Approved` |
| `plan.block` | object | yes | How the task list is found in the plan file: its format (`json`, `yaml` or `markdown-table`, Proposed) and the fence or the heading that holds it | `json fence` |
| `plan.fields` | list | yes | Each field of the engine's task ([E-F5-02](../../f05-tickets/data/e-f5-02-plan-and-task.md)) with the name the harness gives it, or none | `depends-on: depends_on` |
| `plan.material-fields` | list | yes | The task fields whose change changes the plan's meaning, compared before and after ([BR-F2-09](../business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)) | `files, brief, done_when` |
| `runs.state` | object | no | Where a ticket's run state lives, with `<ID>` for the ticket, its format, and the keys of the integrated tasks and of their paths | `<Git directory>/<folder>/<ID>/state.json` |
| `runs.live` | object | no | How a live run is seen: a file or a key whose change is recent, and the quiet time after which a run is taken as stopped | `quiet-s: 1200` |
| `pull-requests` | object | no | Where a ticket's pull request link is written, and its pattern for each Git host the project uses: GitHub, GitLab or Bitbucket, as their adapters give it ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)) | `PROGRESS.md, /pull/<n>` |
| `events` | object | yes | Where the carry-over adds its event, such as the events table of the progress log | `PROGRESS.md, Events` |

## 🧬 Relations

Read by the carry-over of [UC-F2-10](../use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md) to build each [E-F5-01](../../f05-tickets/data/e-f5-01-ticket.md), its [E-F5-02](../../f05-tickets/data/e-f5-02-plan-and-task.md) plan and its [E-F5-03](../../f05-tickets/data/e-f5-03-run-journal.md) run journal. Drafted by [UC-F2-11](../use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md). Its markers are read by the scan of [UC-F2-01](../use-cases/uc-f2-01-scan-an-existing-project.md). Named in the adoption report [E-F2-03](e-f2-03-adoption-report.md).

## ♻️ Lifecycle

- **Built-in:** shipped with the engine, one per harness the engine knows (Proposed: `bootstrap-harness`, the format of this repository's bootstrap harness: one folder per ticket under `docs/tickets/`, `**Plan:**` and `**Push:**` lines, one JSON block of tasks in `PLAN.md`, a run state in a JSON file under the Git directory), changed only by a new version of the engine.
- **Drafted:** written by the agent of [UC-F2-11](../use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md) after the person's approval of the write, and not read by the carry-over.
- **Confirmed:** the person read it, changed it if needed and confirmed it; it is then read as a built-in one is.
- **Checked:** before the carry-over writes anything, the profile is checked against every open ticket. A ticket it cannot read stops the whole run ([UC-F2-10](../use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), E1).
- **Retired:** once the carry-over is done, the profile stays with the adoption report as a record of how the tickets were read.

## 📍 Where it is stored

- Built-in: a catalogue section of the engine's configuration (Proposed: `harness-profiles`), never in the project.
- A project's own: `.hscaffold/profiles/harness/<name>.yaml` (Proposed), in the project, committed with the adoption.

## 🛂 Format and validation

YAML, validated by a model of the engine with no unknown key. A pattern that is no valid regular expression, a task field of the engine named twice, a missing `plan.material-fields` or a path that leaves the project root is refused with its field and its line. Paths use forward slashes.

## 🔗 Used by

[UC-F2-01](../use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F2-10](../use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), [UC-F2-11](../use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md).

## ❓ Open questions

None.

---

⬅️ [E-F2-03 Adoption report](e-f2-03-adoption-report.md) · ⬆️ [Up](README.md) · ➡️ [E-F2-05 Specification profile](e-f2-05-specification-profile.md)
