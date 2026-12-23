🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F5-02 Plan view

# 🖥️ S-F5-02 Plan view

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🧭 Purpose

Lets the person read a plan in one sitting before approving it: the waves, each task's agent and files, what depends on what, and which line to change.

## 📍 Entry points

- `hscaffold ticket plan <ID>` prints it after writing `PLAN.md`.
- `hscaffold ticket show <ID>` prints it again (Proposed).

## 🖼️ Mock-up

```text
🎫 Plan of T1.01 Open and plan a ticket                Plan: 🟡 AWAITING APPROVAL   Push: -
──────────────────────────────────────────────────────────────────────────────────────────
 Wave 1   K01 test-writer   Tests of the graph validator       tests/graph/test_graph.py
          K02 test-writer   Tests of the plan renderer         tests/plan/test_render.py
 Wave 2   K03 implementer   Graph validator        after K01    src/x/graph.py
          K04 implementer   Plan renderer          after K02    src/x/render.py
 Wave 3   K05 doc-writer    README of the module   after K03 K04   src/x/README.md
──────────────────────────────────────────────────────────────────────────────────────────
 5 tasks, 3 waves, up to 2 agents at once. Held by: nothing.
 Assumptions: none.
 💡 To approve: set the line `**Plan:** 🟢 Approved` in docs/tickets/T1.01/PLAN.md
 Then run:   hscaffold ticket run T1.01
```

## 🏷️ Prompts and fields

| Field | Kind | Default | Rule |
|---|---|---|---|
| Plan and Push status | text | `AWAITING APPROVAL`, `-` | From the two lines of `PLAN.md` |
| Wave | number |  | Computed from `depends-on` |
| Task, agent, title, depends on, files | text |  | From [E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) |
| Held by | text | `nothing` | The start rule's verdict ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)): a prerequisite, a ticket or a file |
| Assumptions | list | `none` | Listed from the plan, to be checked by the reviewer |

## 🕹️ Actions

None: the screen is output only. The person approves by editing the line, or with `hscaffold ticket approve <ID>` (Proposed), which asks to confirm.

## ♻️ States

- Loading: `Rendering the plan...`.
- Empty: `No plan yet. Run: hscaffold ticket plan <ID>`.
- Partial: the view is stale, printed as `STALE: render again before approving`.
- Error: an invalid plan prints the task and field at fault.
- Done: `Plan: APPROVED` and `Push: AWAITING CODE REVIEW` or `APPROVED` once the ticket is complete.

## ⌨️ Non-interactive mode

The same text prints without colour. `--format json` prints the task graph (Proposed).

## 📟 Narrow terminals and plain output

Under 80 columns each task takes two lines: the first its ID, agent and title, the second its dependencies and files. With `NO_COLOR` or without a TTY, the rules of the table are plain characters ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Statuses are words, never colour alone. The waves read in order, one task per line, so that a screen reader reads each in turn.

## 🔗 Shown in

- [📝 UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📝 UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📝 UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)

## ❓ Open questions

None.

---

⬅️ [S-F5-01 Progress report](s-f5-01-progress-report.md) · ⬆️ [Up](README.md)
