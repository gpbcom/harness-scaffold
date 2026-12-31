# 🎫 T9.49: A personal level for the method, on one's own tickets

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.49](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30), no fixed dates (sprints are ordering groups): the rate-limit answers of the AI tools, the skills of the apps' scheduled tasks, pack kinds for skills, hooks and MCP servers, and the personal level
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the engine extensible at every level, the company and personal levels among its pieces

## 🔭 What it delivers

- The personal settings keys `method.workflow`, `method.overrides-dir` and `method.rules`, every other key refused as today, as [REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md) criterion 1 states.
- The personal variant applied only to the tickets the person claimed from their verified account, never in CI, a scheduled run or a run on behalf of another person, as [REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md) criteria 2 and 3 state.
- The parts of the variant listed with their versions and hashes in `PLAN.md` before the approval line, and reused on a resume or a new run, as [REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md) criteria 2 and 6 state.
- The refusal of a personal variant that removes or weakens a control or a check, as [BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md) states.
- No file of the variant in a commit or in a shared file, as [REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md) criterion 5 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-14: A personal level for the method, on one's own tickets](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md): "A person's settings ... must accept a **personal variant of the method**".
- [📏 BR-F3-11: No level weakens a control, and a locked key stays locked](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md): "then the person's variant on their own tickets".
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "A personal level for the method, on one's own tickets only".
- [🗃️ E-F9-05: Personal settings](../../specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md): the fields `method.workflow`, `method.overrides-dir` and `method.rules`, "outside the repository".
- [📏 BR-F9-06: Each person keeps their own credentials and personal settings](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md): "never written to the shared configuration, the repository or a log".
- [📏 BR-F5-11: A verified assignee before a ticket is planned or run](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md): "the assignee is the verified account of the person who starts it".
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): a personal workflow pack without the code review step is refused (BR-F3-11 examples).
- [📝 UC-F5-12: Choose the workflow pack of a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md): "the plan records the pack and its version, and the run follows the pack's steps".
- [📜 D44: A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md): the claim from a verified account that the personal variant depends on (REQ-T01-14 criterion 2).
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): with no personal variant a ticket "runs as today".
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): a variant that would remove or weaken a person-only action is refused.
- [📌 REQ-T06-27: Each step records what shaped its agent](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md): the journal holds "the path and hash of each override and personal variant applied to its agent".

## 🏗️ Technical pages it builds on

- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md): how the generated text and an override are merged.
- [📌 REQ-T05-15: The neutral agent pack is rendered into every adapter](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md): an override of the neutral source, which the personal overrides apply to.
- [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md#agents-and-skills): how the agents whose briefs the variant overrides reach each tool.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the personal settings, the ticket plan and the agent run request, and no front end, and the roadmap row names no screen page.

## 📊 Budgets touched

- [🔏 Privacy](../../specs/05-non-functional/privacy.md#measure): generated files that hold a user name, an absolute path or a timestamp, 0; a personal preference lives in the person's own account (NFR-PRIV-07).
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.
- [🔒 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command, 0; files written or removed outside the given root, 0.

## ☑️ Acceptance criteria

1. **Given** the personal settings, **when** they are read, **then** they accept `method.workflow` (an installed or a personal pack), `method.overrides-dir` (a folder outside the repository) and `method.rules` (rule files that add checks), and every other key is refused as today. ([REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md), [BR-F9-06](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [E-F9-05](../../specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md))
2. **Given** a ticket the person claimed from their verified account, **when** it is planned on their machine, **then** the personal variant applies, and `PLAN.md` lists the pack and its version, each override's path and hash and each rule's ID and hash before the approval line. ([BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
3. **Given** a ticket claimed by someone else or with no verified assignee, a run in CI, a scheduled run or a run on behalf of another person, **when** it is planned or run, **then** no personal variant applies and `PLAN.md` says "no personal variant". ([REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md), [BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md))
4. **Given** a personal variant that would remove or weaken one of the person's controls, a person-only action or one of the project's own checks, or a personal rule that turns off a project or pack rule, **when** it is read, **then** it is refused and named. ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md))
5. **Given** a personal variant, **when** the ticket's files are committed, **then** no file of the variant is in the commit, the shared configuration and the overrides folder are unchanged, and the drift check of the project passes as before. ([BR-F9-06](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md))
6. **Given** a plan made with a personal variant, **when** it is resumed or run again, **then** the same variant is used, checked by its hashes in `PLAN.md`, and a changed variant needs the plan approved again. ([UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md))
7. **Given** a ticket handed over to another person, **when** that person runs it, **then** their own variant, or none, applies, and the change is shown before the run. ([BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md))
8. **Given** no personal variant, **when** a ticket runs, **then** it runs as today. ([REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
9. **Given** two stand-in people on one sample project, each with a variant of the planner's brief, **when** the tests run on Windows, macOS and Linux, **then** each variant applies only to its owner's claimed ticket and is listed in its `PLAN.md`, a variant that removes the code review is refused, a run in CI has none, a changed variant asks for the plan's approval again, and the commit holds no file of the variant. ([REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md), [BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))

## 🚫 Out of scope

- Proposing a personal override upwards, see [T9.52](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31).
- The company level, see [T9.48](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The step record itself, see [T9.46](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The mark of a scheduled run and the skills of the apps' scheduled tasks, see [T9.37](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).

## 🧐 Assumptions

- REQ-T01-14 and BR-F3-11 are proposed, waiting for the owner: the keys `method.*` and the folder `~/.hscaffold/method/` are marked Proposed. The ticket takes them as written.
- The specifications give no format of a personal pack, of a personal override folder or of a personal rule file. The plan proposes them from the formats of the project's packs, overrides and rules, and the person approves them.
- REQ-T01-14 lists each override's path in `PLAN.md`, a shared file, while the privacy measure allows no user name or absolute path in a generated file. The most conservative option is a path relative to the personal overrides folder.
- Criterion 3 needs a scheduled run to be recognised, which T9.37 delivers in the same sprint and is not a prerequisite of this ticket. If the mark is not there when this ticket runs, the plan says how a scheduled run is recognised, and applies no variant when in doubt.
- The roadmap row's paths name no module that resolves packs, rules or the claim, no settings file reader and no `PLAN.md` approval check, which criteria 1, 4 and 6 may need. The plan lists any file it changes outside those paths.
- E-F9-05 lists other personal fields that the row does not ask for. The ticket adds the `method` keys only.
