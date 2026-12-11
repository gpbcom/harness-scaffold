🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-08 The start rule

# 📏 BR-F5-08 The start rule

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Statement

A ticket starts only when every prerequisite is done, no open ticket and no live run is on the same areas or files, and the ticket is not done or finished. It also wants a verified assignee who is the person starting ([BR-F5-11](br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)). A prerequisite is a ticket that builds what this one uses, as the ticket graph lists, not the whole previous sprint ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)). Done is defined once.

## Why

Tickets share the main checkout, each with its own files. Two tickets on one file would overwrite each other, and a ticket on a prerequisite that is not merged would build on air.

## Examples

| Case | Result |
|---|---|
| A prerequisite merged on the development branch or finished with its pull request open | Done |
| A ticket whose plan shares `pyproject.toml` with an open ticket | Held by the file lock |
| A manifest and its lock file | One owner for both |
| A ticket whose run is live but not yet recorded | Counts as running |
| A group of five tickets, two on one file | Never both running |
| A ticket whose own prerequisites are merged, while another ticket of the previous sprint is not | Starts: a sprint groups tickets for reading only |
| A ticket with no verified assignee, or assigned to someone else | Held until the person confirms the claim or the ticket is reassigned |
| `--force` | Starts on the person's word and logs the problems, but never skips the assignee |

## Applies to

- [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)
- [E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [BR-F5-11](br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)

## Exceptions

`--force` on the person's decision, never for a ticket done or finished, and never for the verified assignee. A ticket whose acceptance needs an external item waits for it.

## Configurable

The areas come from the language packs and the layout of the project. The rule is not configurable, but how many tickets it lets run at once is: as many as it allows by default, capped by `tickets.max-running` (Proposed) if the team sets it ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Across machines see [BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md).

## Open questions

None.

---

⬅️ [BR-F5-07 A person reviews the code before the push](br-f5-07-a-person-reviews-the-code-before-the-push.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-09 The machine is never saturated](br-f5-09-the-machine-is-never-saturated.md)
