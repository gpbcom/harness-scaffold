🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-26 Layered packs that extend another, with a three-way merge

# 📌 REQ-T06-26 Layered packs that extend another, with a three-way merge

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A workflow pack, an agent pack or a rule pack must be able to declare `extends: <pack>@<range>` (Proposed) and hold only its changes to that base, which the engine applies on top of the base's pinned version and merges three ways when the base changes, as [BR-F3-10](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md) does for a managed file; and the packs a team writes must live in one folder of the project, so that a company or a team customises a pack and still receives every improvement of its base ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

`hscaffold workflow new --from default` copies the pack: when `default` improves, the copy does not, and nothing merges them. A company improvement cannot flow into a project that customised the same pack, and a company rule and a project rule may not share an ID. The team's own pack is also said to live in three places: "the project's overrides" ([UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) A4), the pack store `.hscaffold/packs/` ([E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)), and `.hscaffold/workflows/`, where the engine as built writes it.

## ☑️ Acceptance criteria

1. Given the packs a team writes, when they are read, then they are in one folder per kind under the project's `.hscaffold/` (`.hscaffold/workflows/` as built, `.hscaffold/agent-packs/` and `.hscaffold/rule-packs/` Proposed), versioned with the code and changed by pull request ([BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)); the pack store holds only fetched packs, as the lock lists them, and the overrides folder holds only overrides of managed files.
2. Given a workflow pack with `extends: default@>=1,<2`, when it is read, then it may add a step, replace a step by its id, change a step's settings (agent kind, tier, reasoning level, limits, lenses, rounds) or remove a step that is not one of the person's controls; a change that removes or weakens a control is refused ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)), and `hscaffold workflow check` validates the resolved pack, not only the changes ([REQ-T06-14](req-t06-14-the-engine-runs-versioned-workflow-packs.md)).
3. Given an agent pack that extends another, when it is read, then it may add a kind or change a kind's description, tools, tier or instructions, the instructions changed by replacing the text or by appending to it; the read-only tools of the planner and the reviewer cannot be widened.
4. Given a rule pack that extends another, when it is read, then it may add rules, replace a base rule by its ID, or turn a base rule off with its reason, as [UC-F7-09](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md) does for a project; a project rule with the ID of a pack rule is still refused, as today.
5. Given an extension, when it is pinned, then the lock records the base and its version beside the extension ([E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)); given a newer base within the range, when `workflow update`, `pack update` or `rule pack update` shows its preview, then the base the extension was made against, the extension and the new base are merged three ways: changes that do not overlap both survive, an overlap is asked about with "keep the extension's" first, and until the person confirms the old base stays pinned.
6. Given `hscaffold workflow new --from default`, when it runs, then it writes an extension of `default` at the installed version that holds no change yet; `--copy` (Proposed) writes the whole copy, as before.
7. Given a pack copied before this requirement, when it is read, then it runs unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)), and `hscaffold workflow explain` says it extends nothing.
8. Given an extension of an extension, when it is resolved, then the chain is applied from the deepest base up, a chain longer than three (Proposed) or with a loop is refused, and `workflow explain` names, for each step, the pack that set it.

## 📊 Measure

Extensions that lose a non-overlapping change of their base, or of their own, at an update: 0. Resolved packs that remove a control: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

A base pack at two versions and an extension of each kind: the non-overlapping changes of both survive the update, an overlap is asked about, a refused confirmation keeps the old base; an extension that removes the plan's approval refused; a copied pack runs unchanged; a loop refused. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-25 The notification sink](req-t06-25-the-notification-sink.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-27 Each step records what shaped its agent](req-t06-27-each-step-records-what-shaped-its-agent.md)
