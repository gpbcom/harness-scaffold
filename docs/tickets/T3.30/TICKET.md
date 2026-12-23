# 🎫 T3.30: Every write approved by the person, never into the engine's own repository

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.30](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.6 Packs, upgrades and approvals](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): packs from a Git repository, the generic language pack, the three-way merge of an overridden managed file, and every write approved by the person

## 🔭 What it delivers

- With `--yes` a write is made without a question, and with no terminal and no `--yes` the preview is printed, nothing is written and the exit code is 1, in `src/hscaffold/module/lifecycle/approval/`, as [BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) states and [REQ-T07-06](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) previews.
- A hook that refuses an agent's `--yes`, in `src/hscaffold/module/rule/hook/guard/`, as [REQ-T08-07](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) requires, listed in the catalogue of [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).
- The engine refusing to manage files in its own repository unless a maintainer turns dogfooding on, as [BR-F3-09](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md) states.
- What a project's requirements call for coming as one previewed change set, as [REQ-T07-08](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md) requires.
- The tests in `tests/module/lifecycle/approval/`.

## 📚 Features, use cases and business rules

- [📜 D49 Nothing is written without the person's approval, nor into the engine's own repository](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📏 BR-F3-09 The engine never manages its own repository unless told to](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)
- [📝 UC-F3-01 Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
- [📌 REQ-T07-06 Preview of every change](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)
- [📌 REQ-T07-08 Changes a project needs come as one previewed change set](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)
- [📌 REQ-T08-07 An agent never confirms a write for the person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)
- [📌 REQ-T13-01 One catalogue of hooks, run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places `module/lifecycle/` (upgrade, scopes, doctor, uninstall) where the approval code goes.
- [📌 REQ-T08-07 An agent never confirms a write for the person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md): the hook `guard-confirm` (Proposed) and its tests, naming this ticket.
- [📌 REQ-T07-08 Changes a project needs come as one previewed change set](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md): its tests are `tests/module/lifecycle/approval/`, naming this ticket.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds modules and a hook, and the roadmap row names no screen.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** an agent runs `hscaffold upgrade --yes`, **when** the hook sees the command, **then** it is refused naming the rule, the refusal is logged and nothing is written. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
2. **Given** the person runs `hscaffold upgrade --yes` in their own terminal, **when** it runs, **then** the preview is printed and the write is made without a question. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
3. **Given** no terminal and no `--yes`, **when** `upgrade` runs, **then** it prints its preview naming `--yes`, writes nothing and exits 1, as it does today. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
4. **Given** the engine's own repository with dogfooding off, **when** a command that generates, upgrades or removes managed files runs, **then** it writes nothing, says why naming the repository and `dogfooding`, and exits 1. ([📏 BR-F3-09](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
5. **Given** any other project, **when** `upgrade` runs, **then** it is not affected by the dogfooding rule. ([📏 BR-F3-09](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
6. **Given** a new rule or a new pack that needs a hook or a CI job, **when** the engine finds it, **then** one change set lists each file and what calls for it, shown as one preview, and the files written are the files listed once confirmed. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
7. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today and its existing tests pass as they are. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))

## 🚫 Out of scope

- The hook catalogue itself and its Git and ownership guards, see [T3.13](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The three-way merge of an overridden managed file, see [T3.29](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- Packs from a Git repository, see [T3.27](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).

## 🧐 Assumptions

- The ticket graph names T1.10 and T3.13 as prerequisites, so the hook catalogue and the existing `upgrade` are used as those tickets deliver them, not rebuilt here.
- The key `dogfooding`, the hook name `guard-confirm` and the way the engine recognises its own repository (the project name in `pyproject.toml` and the `origin` remote) are Proposed in the specifications, taken as written.
- Dogfooding is allowed only once P5 has replaced the bootstrap harness, as BR-F3-09 says, so this ticket keeps the refusal on in this repository.
- UC-F3-01 is linked as the use case the approval applies to because BR-F3-08 and BR-F3-09 list it and the roadmap row names `upgrade`; the roadmap row names no use case itself.
- BR-F3-08, BR-F3-09, REQ-T07-08 and REQ-T08-07 are still Proposed and wait for the owner's confirmation of their "(Proposed)" items.
- The environment marker for tools with no hooks (REQ-T08-07, criterion 4) is Proposed and not in the roadmap row, so it is left out of the acceptance criteria.
