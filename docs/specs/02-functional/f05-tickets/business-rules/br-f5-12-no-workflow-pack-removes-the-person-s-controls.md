🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-12 No workflow pack removes the person's controls

# 📏 BR-F5-12 No workflow pack removes the person's controls

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The schema of a workflow pack cannot express the person's controls, so no pack, override or project setting removes them: the plan approved by a person, the code reviewed by a person before the push, one commit per ticket with only its own files, the start rule, the shared credit check and the machine's limits, a verified assignee, and the project's own checks. A pack may add checks, never remove one.

## 💭 Why

Workflows become data that teams can change ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)). What makes a run safe must not depend on a pack being well written, so it is held by the engine's code and the schema has no key to turn it off.

## 🔎 Examples

| Case | Result |
|---|---|
| A pack with a step `approve: {person: false}` | Refused by `hscaffold workflow check`: the key does not exist ([BR-F5-01](br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) |
| A pack that pushes without the person's code review | Refused: the push step always waits for the person ([BR-F5-07](br-f5-07-a-person-reviews-the-code-before-the-push.md)) |
| A pack that commits several tickets together or other files | Refused ([BR-F5-05](br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)) |
| A pack that lifts the start rule or the machine's limits | Refused ([BR-F5-08](br-f5-08-the-start-rule.md), [BR-F5-09](br-f5-09-the-machine-is-never-saturated.md), [REQ-T06-09](../../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)) |
| A pack that plans without a verified assignee | Refused ([BR-F5-11](br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)) |
| A pack that drops one of the project's checks | Refused. The project's checks run before a ticket is done, whatever the pack says |
| A pack that adds a security review lens or a check | Accepted: a pack adds, never removes |

## 📍 Applies to

- [📝 UC-F5-02](../use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04](../use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-12](../use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
- [📝 UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)

## 🚧 Exceptions

None.

## 🎛️ Configurable

No. It is what keeps every other setting of the packs safe.

## ❓ Open questions

None.

---

⬅️ [BR-F5-11 A verified assignee before a ticket is planned or run](br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-13 A workflow pack names no provider, tool or model](br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
