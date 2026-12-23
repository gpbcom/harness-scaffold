🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-01 Nothing is built before a person approves the plan

# 📏 BR-F5-01 Nothing is built before a person approves the plan

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Nothing is built until a person has written `**Plan:** 🟢 Approved` in `PLAN.md`, and a plan changed after its approval needs a new one.

## 💭 Why

The person's single gate is the plan: once approved, the graph runs to the end without supervision. A plan is the cheapest place to find a wrong approach, and an agent that approved its own plan would remove the gate ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| `ticket run` on a plan awaiting approval | Exits non-zero, builds nothing |
| The person sets the line to Approved | The run starts |
| A task's brief edited after approval | The approval is void and the line returns to awaiting approval |
| An agent writes the Approved line | Refused and logged |
| A fixer adds a new file under its task's own folders | Integrated and logged, the approval stays |

## 📍 Applies to

- [📝 UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)

## 🚧 Exceptions

None for the plan. `--force` starts despite the start rule ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)), never despite an unapproved plan.

## 🎛️ Configurable

No. Who may approve is configurable under `team` ([F9](../../../02-functional/f09-team-collaboration/README.md)).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [BR-F5-02 Tests come first](br-f5-02-tests-come-first.md)
