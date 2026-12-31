# 🎫 T9.45: Layered packs that extend another, with a three-way merge

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.45](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28), no fixed dates (sprints are ordering groups): the agent classes on the one-shot call, the Git hosts as coroutines, the waves' credit share, the desktop capabilities, layered packs and step records
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the engine extensible at every level, layered packs among its pieces

## 🔭 What it delivers

- A workflow pack, an agent pack or a rule pack that declares `extends: <pack>@<range>` (a Proposed name), holds only its changes to the base, and is applied on top of the base's pinned version, as [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) states.
- The changes each kind of extension may make, and the refusals that keep the person's controls and the read-only tools of the planner and the reviewer, as [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 4 state.
- The base and its version recorded in the lock beside the extension, and a three-way merge when a newer base is offered, as [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criterion 5 states.
- One folder per kind under `.hscaffold/` for the packs a team writes, as [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criterion 1 states.
- `hscaffold workflow new --from default` writing an extension with no change, and `--copy` (Proposed) writing the whole copy, as [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criterion 6 states.
- Chains of extensions resolved from the deepest base up, and `workflow explain` naming the pack that set each step, as [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 7 and 8 state.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-26: Layered packs that extend another, with a three-way merge](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md): "A workflow pack, an agent pack or a rule pack must be able to declare `extends: <pack>@<range>`".
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "A pack may extend another and hold only its changes, merged three ways when the base changes; the team's own packs live in one folder".
- [📜 D43: Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): the packs that are extended are data (REQ-T06-26, statement).
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a pack copied before this ticket runs unchanged (REQ-T06-26 criterion 7).
- [📏 BR-F3-10: An overridden managed file is merged three ways](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): the merge an extension follows, "A change of the team and a change of the engine that do not overlap both survive".
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md): the preview and confirmation before a newer base is pinned.
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): "A pack may add checks, never remove one".
- [📏 BR-F9-05: The shared configuration changes only through a pull request](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md): the team's own packs are changed by pull request (REQ-T06-26 criterion 1).
- [📝 UC-F3-08: Update the workflow packs and model catalogues](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md): the update and its preview, and `workflow new --from default` writing an extension (A4).
- [📝 UC-F7-09: Choose the rule packs of a project](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md): how a rule is turned off with its reason, which a rule pack extension follows.
- [🗃️ E-F3-04: Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock's `base` field, such as `default@1.4.0`.
- [🗃️ E-F7-04: Rule pack](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md): the rules of a pack and its `off` list with a reason for each.

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-14: The engine runs versioned workflow packs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md): the workflow pack schema against which the resolved pack is validated.
- [📌 REQ-T05-15: The neutral agent pack is rendered into every adapter](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md): the agent pack that is extended, which "replaces `default` for the kinds it holds, or extends it".
- [📌 REQ-T07-07: Three-way merge of an overridden managed file](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): the three-way merge the engine already specifies for a managed file.

## 🖥️ Screens touched

- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** the packs a team writes, **when** they are read, **then** they are in one folder per kind under the project's `.hscaffold/` (`workflows/` as built, `agent-packs/` and `rule-packs/` Proposed), versioned with the code and changed by pull request, the pack store holds only the fetched packs the lock lists, and the overrides folder holds only overrides of managed files. ([📏 BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md))
2. **Given** a workflow pack with `extends: default@>=1,<2`, **when** it is read, **then** it may add a step, replace a step by its id, change a step's settings (agent kind, tier, reasoning level, limits, lenses, rounds) or remove a step that is not one of the person's controls, a change that removes or weakens a control is refused, and `hscaffold workflow check` validates the resolved pack. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [REQ-T06-14](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md))
3. **Given** an agent pack that extends another, **when** it is read, **then** it may add a kind or change a kind's description, tools, tier or instructions (by replacing the text or appending to it), and the read-only tools of the planner and the reviewer cannot be widened. ([REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), [REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md))
4. **Given** a rule pack that extends another, **when** it is read, **then** it may add rules, replace a base rule by its ID or turn a base rule off with its reason, and a project rule with the ID of a pack rule is still refused. ([📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md))
5. **Given** a pinned extension, **when** the lock is written, **then** it records the base and its version beside the extension. ([🗃️ E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
6. **Given** a newer base within the range, **when** `workflow update`, `pack update` or `rule pack update` shows its preview, **then** the base the extension was made against, the extension and the new base are merged three ways, changes that do not overlap both survive, an overlap is asked about with "keep the extension's" first, and until the person confirms the old base stays pinned. ([📏 BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), [📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
7. **Given** `hscaffold workflow new --from default`, **when** it runs, **then** it writes an extension of `default` at the installed version that holds no change, and `--copy` (Proposed) writes the whole copy as before. ([📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md))
8. **Given** a pack copied before this ticket, **when** it is read, **then** it runs unchanged and `hscaffold workflow explain` says it extends nothing. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md))
9. **Given** an extension of an extension, **when** it is resolved, **then** the chain is applied from the deepest base up, a chain longer than three (Proposed) or with a loop is refused, and `workflow explain` names, for each step, the pack that set it. ([REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md))
10. **Given** a base pack at two versions and an extension of each kind, **when** the tests run on Windows, macOS and Linux, **then** the non-overlapping changes of both survive the update, an overlap is asked about, a refused confirmation keeps the old base, an extension that removes the plan's approval is refused, a copied pack runs unchanged and a loop is refused. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md))

## 🚫 Out of scope

- Pack kinds for skills, hooks and MCP servers, see [T9.47](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- A company level, by source, see [T9.48](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- A personal level for the method, on one's own tickets, see [T9.49](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- A pack that adds a step kind, ruled out by [D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

## 🧐 Assumptions

- REQ-T06-26 is proposed, waiting for the owner: the `extends` name, the `agent-packs/` and `rule-packs/` folders, `--copy` and the chain limit of three are marked Proposed. The ticket takes them as written.
- The roadmap row's paths name no agent pack code (`core/agent/pack/`, `model/core/agent/pack/`) and no `command/` folder for `--copy`, although REQ-T06-26 covers agent packs. The plan lists any file it changes outside those paths.
- REQ-T06-26 gives no file format for the changes of an agent pack or rule pack extension, nor what counts as an overlap in each kind. The plan proposes them, and the person approves them.
- BR-F3-10 lets `--yes` merge non-overlapping changes and keep the team's text on an overlap, while REQ-T06-26 criterion 5 keeps the old base pinned until the person confirms. The specifications do not settle `--yes` with an overlap in a pack. The ticket takes the most conservative option: the old base stays pinned until the person answers the overlap.
- UC-F3-08 "Files written" puts the team's own pack in the overrides folder, while its flow A4 and REQ-T06-26 criterion 1 put it in the project's packs folder. The ticket follows REQ-T06-26.
- The commands `pack update` and `rule pack update` are named by REQ-T06-26 criterion 5. The plan says which of them exist today and adds no other behaviour to them.
- S-F3-01 is listed because UC-F3-08 gives the pack update preview its layout. The ticket changes no front end, and the screen page shows no extension overlap: the plan proposes its lines from the screen's overlap line.
