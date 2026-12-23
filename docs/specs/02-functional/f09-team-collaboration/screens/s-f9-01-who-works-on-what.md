🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F9-01 Who works on what

# 🖥️ S-F9-01 Who works on what

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U05 Product owner](../../../01-users/personas/u05-product-owner.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🧭 Purpose

Show who works on what: each person with their claimed tickets, pull requests and the approvals waiting for them, and the tickets nobody holds that may start.

## 📍 Entry points

`hscaffold board --team`, `hscaffold board --team --person <id>`, and the `board` skill of the AI coding tool ([UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md)). `hscaffold team list` prints its first block.

## 🖼️ Mock-up

```text
👥 Team  PROJECT roadmap on GitHub Projects                  synced 2 min ago     3 people  4 claims
------------------------------------------------------------------------------------------------
ana  Ana Martin   lead, developer
  🔄 Running (1)    T6.10 Start rule across people    claimed 2 d   worktree ../p-tickets/T6.10
  👀 In review (1)  T6.09 Claim a ticket              PR #212      checks: passed
ben  Ben Roux     developer
  🔄 Running (1)    T6.11 Approvals by named people   claimed 1 d   worktree ../p-tickets/T6.11
  ⚠️ Idle claim     T6.12 Work in progress            claimed 6 d   released in 1 d
chi  Chi Okafor   release-manager
  nothing claimed

⏳ Waiting for an approval
  plan   T6.13  by ana      who may approve: lead (ana)
  push   T6.09  by ana      who may approve: lead, reviewer (ana, chi)

Unclaimed, may start
  T6.14  T6.15      Claim with: hscaffold ticket claim T6.14
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Header | Text | Project, tool, age of the data | `live` with `--sync` |
| Person line | Text | Id, name, roles | One block per active person, in `team.people` order |
| Ticket line | Text | State, ID, title, claim age, worktree or pull request | From [E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md) and [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) |
| Idle claim | Text | Time left before the release | Shown from half of `team.claim-idle-days` ([BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)) |
| Waiting for an approval | Group | Kind, ticket, author, who may approve | From [E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md) and `team.approvers` |
| Unclaimed, may start | Text | Tickets the start rule allows | At most one line |
| `--person <id>` | Option | All | Proposed |
| `--sync`, `--plain`, `--json` | Options | Off | `--sync` and `--plain` as in [S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md) |

## 🕹️ Actions

The screen takes no key: it prints and ends. It never claims, moves or approves anything ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)). Each block says which command to run next.

## ♻️ States

- **Loading.** With `--sync`: `Syncing the board and the pull requests...`.
- **Empty.** `No claims yet. Claim a ticket with: hscaffold ticket claim <ID>`.
- **No team.** `No people are named in harness.yaml. Add them with: hscaffold team add`.
- **Partial.** The host is unreachable: `Warning: GitHub could not be read. Showing the cache, 2 days old.` Pull request cells show `?`.
- **Unknown assignee.** `unknown (octo-cat)  T6.16` with a note that the account is in no person.
- **Error.** No cache and no tool: `The board cannot be read: no cache and no tool.` and a non-zero exit code.
- **Done.** The screen above and exit code zero.

## ⌨️ Non-interactive mode

The same screen as plain text, with no colour or cursor control. `--json` prints the people, claims and approvals. The keys `team.people`, `project-management.tool` and `project-management.columns` replace any question.

## 📟 Narrow terminals and plain output

Under 80 columns each ticket's worktree or pull request moves to a second line. With `NO_COLOR` or no TTY the symbols are replaced by the words `running`, `review`, `idle` and `waiting`, and no box drawing is printed. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Each state has its word beside its symbol, so colour is never the only signal. The idle warning says `idle` and the days left. The plain form reads one ticket per line, from left to right, for a screen reader.

## 🔗 Shown in

[UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md), [UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md) (list form), [FL-F9-01](../../../02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [S-F9-02 Claim conflict](s-f9-02-claim-conflict.md)
