🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-11 A verified assignee before a ticket is planned or run

# 📏 BR-F5-11 A verified assignee before a ticket is planned or run

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

No ticket is planned or run without an assignee, and the assignee is the verified account of the person who starts it, shown to them, confirmed by them and written to the tracker before any agent starts. It is never inferred from `git config`.

## 💭 Why

A guessed name makes a claim that no one can trust, and two people could start one ticket. The owner asked for this rule on 2026-12-11 ([D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)). It is the one deliberate exception to [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): even here the engine asks first, and it stops only when nobody can be asked or confirmed.

## 🔎 Examples

| Case | What happens |
|---|---|
| Unassigned, and the person's account is verified | The engine shows "T3.04 will be assigned to you (@login)", the person confirms, the tracker's assignee is set, then the plan starts |
| Assigned to the person who starts it | It starts, with no question |
| Assigned to someone else | The engine names the assignee and asks whether to leave the ticket to them, which is recommended. It never takes the ticket over silently. Only the assignee or the team lead reassigns (`ticket reassign`, a skill, Proposed), and the reassignment is recorded in `PROGRESS.md`. Until then the ticket does not start |
| Several tickets at once ([UC-F5-09](../use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)) | Every ticket of the group is checked first. The unassigned ones are listed and assigned together after one confirmation. A ticket assigned to someone else is left out and named |
| The account cannot be verified (plain Git, no host credential) | The engine asks the person once to state who they are: `hscaffold whoami --set <handle>` (Proposed), among `team.people`, kept in their personal settings. Until they do, the ticket does not start. The name is never read from `git config` |
| An automation account (CI) | It never becomes an assignee. A CI run works on a ticket already assigned to a person, on their behalf, and the verified actor of the run is that person's account |
| The tracker has no assignee field, or there is no tracker | The assignee is written in the ticket's `TICKET.md` (`**Assignee:** @login`) and on the files-only board ([REQ-T04-06](../../../03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)), instead of refusing |
| A one-person team | The same confirmation once, at the first ticket. Later tickets are assigned to that person without a question, since there is no one else to choose between |
| A claim left idle | Released after the set time ([BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)), which also stops its run from being resumed by another person |

## 📍 Applies to

- [📝 UC-F5-02](../use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04](../use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-09](../use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [📝 UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)
- [🗃️ E-F5-01](../data/e-f5-01-ticket.md)
- [🗃️ E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)

## 🚧 Exceptions

None for a person who starts a ticket. `--force` of [BR-F5-08](br-f5-08-the-start-rule.md) never skips it. A tool with no assignee field uses `TICKET.md`, as the table says.

## 🎛️ Configurable

The people come from `team.people` ([F9](../../../02-functional/f09-team-collaboration/README.md)). The rule is not configurable: no workflow pack can remove it ([BR-F5-12](br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).

## ❓ Open questions

None.

---

⬅️ [BR-F5-10 Each agent kind runs on its tier](br-f5-10-each-agent-kind-runs-on-its-tier.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-12 No workflow pack removes the person's controls](br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
