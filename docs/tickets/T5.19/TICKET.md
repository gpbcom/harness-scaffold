# 🎫 T5.19: Workflow commands: update, new, check and explain

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.19](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.4 Workflows as data](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine runs versioned workflow packs and model catalogues that name no provider, with `quick` and `thorough` beside `default`, routing to several tools and a sixth adapter

## 🔭 What it delivers

- The command `hscaffold workflow update` (name Proposed): the workflow packs and model catalogues fetched from their source, their signature and `engine` range checked, and a preview of the models, reasoning settings, turn limits, prices and steps, as [UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) and [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) state, in `src/hscaffold/command/workflow.py` and `src/hscaffold/module/lifecycle/workflow/`.
- Nothing changed until the person confirms, the pins written to `harness.yaml` and the lock, the engine not reinstalled, and the previous pin as the rollback, as [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) and [REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) state.
- The command `hscaffold workflow new --from default`, which copies the `default` pack into the project's overrides, `hscaffold workflow check`, which validates a pack, and `hscaffold workflow explain`, which draws its steps as a diagram (names Proposed), as [UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) states.
- The tests in `tests/module/lifecycle/workflow/`, against a stand-in source, as [REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md) asks for the preview of a newer catalogue.

## 📚 Features, use cases and business rules

- [📝 UC-F3-08 Update the workflow packs and model catalogues](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md): the four commands, the preview, the confirmation, the rollback and the error flows.
- [📝 UC-F3-09 Install a pack from a Git repository](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md): the source a team names for its packs.
- [🗃️ E-F3-04 Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the pins and the lock that the update reads and rewrites.
- [📏 BR-F3-07 An upgrade shows its changes before it writes](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md): the preview comes before any write.
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md): the confirmation, which an agent never gives for the person.
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): `workflow check` refuses a pack that tries.
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md): `workflow check` refuses a pack that does.
- [📌 REQ-T01-07 Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): the signature, the engine range, the lock and the rollback.
- [📌 REQ-T05-09 Packs and agent instructions are provider-neutral](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md): the check that `workflow check` runs, with the line and the name.
- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md): a newer catalogue is shown in the preview and changes nothing until confirmed.
- [📌 REQ-T06-14 The engine runs versioned workflow packs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md): the packs that the commands copy, check and explain.
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): the commands and what `update` shows.
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets none of the new keys behaves as today.
- [📜 D49 Nothing is written without the person's approval, nor into the engine's own repository](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md): no terminal and no `--yes` writes nothing.

## 🏗️ Technical pages it builds on

- [🔌 I-T01-02 harness.yaml schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the `packs` key and the pins the update writes.
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the pins read from `harness.yaml` and the lock.
- [🏗️ Configuration](../../technical/configuration.md#orchestrator): the `orchestrator.workflow` key that pins the pack.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers and folders of the command and its module.

## 🖥️ Screens touched

- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)

## 📊 Budgets touched

- [🎚️ Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes no file (NFR-REL-01) and no file is left half written (NFR-REL-03).
- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, with none of the keys of V2 every test that passed before passes unchanged, with the same output and exit codes.
- [🎚️ Platforms](../../specs/05-non-functional/platforms.md#measure): NFR-PLAT-01 and NFR-PLAT-09, the same behaviour and tests on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a newer catalogue, **when** `hscaffold workflow update --dry-run` runs, **then** the preview lists the changed models, reasoning settings, turn limits and prices, no file changes and the exit code is `0`. ([📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
2. **Given** a stand-in source with newer packs, **when** `update` runs, **then** it shows the preview and writes nothing until the person confirms, then `harness.yaml` and the lock hold the new pins and hashes, the engine is not reinstalled and a second run does nothing. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
3. **Given** no terminal and no `--yes`, **when** `update` runs, **then** the preview is printed, nothing is written and the exit code is `1`. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [📜 D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md))
4. **Given** a pack whose signature does not verify, **when** `update` runs, **then** that pack is not offered, the others are, and the report names it. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
5. **Given** a pack whose `engine` range excludes the installed engine, **when** `update` runs, **then** it is listed as incompatible with the range it needs and is not installed. ([📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
6. **Given** `--rollback <pack>` (Proposed), **when** it is previewed and confirmed, **then** the previous pin and hash are back in force. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
7. **Given** an unreachable source, or a write that fails, **when** `update` runs, **then** the source or the file is named, the pins and the lock are not left half written and the exit code is `1`. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
8. **Given** nothing newer at the source, **when** `update` runs, **then** it prints "Already up to date.", writes nothing and exits with `0`. ([📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
9. **Given** a project, **when** `hscaffold workflow new --from default` runs, **then** the `default` pack is copied into the project's overrides. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
10. **Given** a pack that names a provider, a tool or a model, or that tries to remove a control of the person, **when** `hscaffold workflow check` runs, **then** it refuses the pack and changes no file. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
11. **Given** a pack, **when** `hscaffold workflow explain` runs, **then** its steps are drawn as a diagram and no file changes. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
12. **Given** a project with no `orchestrator.workflow` key, **when** it runs a ticket, **then** it runs the `default` pack exactly as before and the existing tests pass unchanged. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- Fetching, signature check, pin and lock of a pack installed from a Git repository, and its `pack add` and `pack remove` commands, which the registry of the earlier ticket holds, see [T3.27](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).
- The provider neutrality check itself and the contract suite on every adapter, which `workflow check` calls, see [T5.17](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Choosing the pack of a ticket, see [T5.18](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Routing agent kinds to several AI coding tools, see [T5.20](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The command names, the `--rollback` option, the keys `orchestrator.workflow`, `catalogues` and `packs`, the lock file and pack store names and the lock's fields are marked "(Proposed)", and UC-F3-08, E-F3-04 and S-F3-01 are proposed, waiting for the owner's confirmation. They are taken as written.
- The engine's release channel, the default source of UC-F3-08, is not defined by any page. The most conservative option is taken: the source of a pin is used, tests use a stand-in source, and no new channel is published by this ticket.
- The signature scheme and the public keys that ship with the engine are not named (UC-F3-08 marks the keys Proposed). The signature check of the pack registry of T3.27 is reused and no new scheme is added.
- The argument of `workflow check` and `workflow explain` (a pack name or the project's override) and the form of the diagram of `explain` are not stated. The planner takes the narrowest form that covers the team's own pack and the shipped packs, with a text diagram (Mermaid, as the specifications draw their flows).
- UC-F3-08 lets the person confirm "pack by pack or as a whole", and the roadmap row says only that the person confirms. Both are read as allowed, with UC-F3-08 followed.
- The exit code of a declined confirmation is `0`, as the flowchart of UC-F3-08 shows; no other page states it.
- The preview's layout is that of S-F3-01 with the pack changes in a block of their own, and its wording is Proposed there.
