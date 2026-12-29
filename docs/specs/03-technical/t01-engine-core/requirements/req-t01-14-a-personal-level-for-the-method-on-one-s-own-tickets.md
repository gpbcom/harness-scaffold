🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-14 A personal level for the method, on one's own tickets

# 📌 REQ-T01-14 A personal level for the method, on one's own tickets

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A person's settings ([E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)) must accept a **personal variant of the method**: a personal workflow pack or pin, personal overrides of the neutral agent pack and of the agents' briefs, and personal rules that only add checks, which the engine applies only to the tickets that person has claimed from their verified account, records with their hashes in the ticket's `PLAN.md` so that the plan's approval sees them, and never writes into a shared file ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

The individual level is a closed list of personal settings and the tool's global scope, which loses to any project file of the same name and which the orchestrator's agents do not read. A developer cannot try a variant of the planner's brief, a personal workflow pack or a personal rule on their own tickets, so personal improvement happens outside the harness and is never measured. [UC-F5-12](../../../02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) already lets a person pick the pack of one ticket, recorded in `PLAN.md`: this extends that one controlled choice. The owner set its limits: one's own claimed tickets only, recorded in `PLAN.md`, and never able to weaken a control.

## ☑️ Acceptance criteria

1. Given the personal settings, when they are read, then they accept `method.workflow` (an installed pack or a personal pack, Proposed), `method.overrides-dir` (a folder outside the repository holding overrides of the neutral agent pack and of the agents' briefs, Proposed: `~/.hscaffold/method/`) and `method.rules` (rule files that add checks, Proposed); every other key stays refused as today ([BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)).
2. Given a ticket claimed by the person from their verified account ([D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)), when it is planned on that person's machine, then the personal variant applies, and `PLAN.md` lists each part of it (the pack and its version, each override's path and hash, each rule's ID and hash) before the approval line, so that the person who approves the plan sees it.
3. Given a ticket claimed by someone else, a ticket with no verified assignee, a run in CI, a scheduled run, or a run on behalf of another person, when it is planned or run, then no personal variant applies, and `PLAN.md` says "no personal variant".
4. Given a personal variant that would remove or weaken one of the person's controls, a person-only action, or one of the project's own checks, when it is read, then it is refused and named ([BR-F3-11](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)); a personal rule that turns off a project or pack rule is refused.
5. Given a personal variant, when the ticket's files are committed, then no file of the variant is in the commit, the shared configuration and the overrides folder are unchanged, and the drift check of the project passes as before.
6. Given a plan made with a personal variant, when it is resumed or run again, then the same variant is used, checked by its hashes in `PLAN.md`; a changed variant needs the plan approved again ([UC-F5-12](../../../02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)).
7. Given a ticket handed over to another person, when that person runs it, then their own variant, or none, applies, and the change is shown before the run.
8. Given no personal variant, when a ticket runs, then it runs as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Personal variants applied to a ticket the person has not claimed, or not listed in `PLAN.md`: 0. Shared files changed by a personal variant: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F9 Team collaboration](../../../02-functional/f09-team-collaboration/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md) (the efficiency reports).

## 🧪 Tests

Two stand-in people on one sample project: each with a variant of the planner's brief; each one's variant applies only to their own claimed ticket and is listed in its `PLAN.md`; a variant that removes the code review refused; a run in CI with none; a changed variant asks for the plan's approval again; the commit holds no file of the variant. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T01-13 A company level, by source](req-t01-13-a-company-level-by-source.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-15 No field of a Pydantic model is a dictionary](req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md)
