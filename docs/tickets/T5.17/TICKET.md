# 🎫 T5.17: Provider neutrality checked on every adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.17](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.4 Workflows as data](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine runs versioned workflow packs and model catalogues that name no provider, with `quick` and `thorough` beside `default`, routing to several tools and a sixth adapter

## 🔭 What it delivers

- The check that a workflow pack or an agent pack names no provider, AI coding tool or model, in `src/hscaffold/engine/orchestrator/pack/check/`, as the check of the `workflow check` command, as [REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md) states.
- A refusal that names the pack, the line and the word, as [BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and [REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md) state.
- A contract suite in `tests/contract/ai/pack/` that renders the agent pack for every adapter and runs `default`, `quick` and `thorough` on each through its stand-in executable, as [REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md) and [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) state.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-09 Packs and agent instructions are provider-neutral](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md): "`hscaffold workflow check` refuses a pack that does, and the contract suite renders the agent pack for every adapter and runs the shipped packs on each."
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md): a step with a model name or a provider name is refused, and the shipped packs pass the same check on every release.
- [📝 UC-F3-08 Update the workflow packs and model catalogues](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md): "`workflow check` refuses it: a pack is provider-neutral".
- [📝 UC-F5-12 Choose the workflow pack of a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md): a named pack that fails `hscaffold workflow check` is named with its problem and plans nothing.
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): a pack run on a tool that lacks a capability it needs has the lack reported.
- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md): the catalogues hold the model names the check refuses.
- [📌 REQ-T06-15 The `quick` and `thorough` packs beside the default](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md): the two packs the suite runs beside `default`.
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): the contract suite runs the three packs "on each registered adapter through its stand-in executable".
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets none of the new keys behaves as today.

## 🏗️ Technical pages it builds on

- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): `files()` renders the agents' files from the tool-neutral agent pack, and the generic tool names are mapped by each adapter.
- [🏗️ Configuration](../../technical/configuration.md#orchestrator): `orchestrator.workflow` and `orchestrator.routing` choose the pack and the tools, never the pack's content.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers, the folders and where the engine's data is kept.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a check and a contract suite, and changes no front end.

## 📊 Budgets touched

- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, with none of the keys of V2 every test that passed before passes unchanged, with the same output and exit codes.
- [🎚️ Platforms](../../specs/05-non-functional/platforms.md): NFR-PLAT-01 and NFR-PLAT-09, the same behaviour and tests on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a workflow pack or an agent pack that holds a model name, a provider name or a tool's own name, **when** the check of `workflow check` runs on it, **then** it is refused and the pack, the line and the word are given. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md))
2. **Given** the packs the engine ships, **when** the same check runs on them, **then** they pass: none names a provider, a tool or a model. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
3. **Given** the agent pack, **when** the contract suite renders it for every registered adapter through `files()`, **then** no rendering holds a tool's own name in the neutral text, and the only generic tool names used are `read`, `search`, `edit`, `write` and `shell`. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
4. **Given** the packs `default`, `quick` and `thorough`, **when** the contract suite runs them on the stand-in of each adapter, **then** they give the same task results, and a pack that passes on one adapter and fails on another is reported as a defect of the pack or of the adapter. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
5. **Given** a pack that needs a capability (`headless`, `structured-output`, `hooks`), **when** it is run on a tool that lacks it, **then** the lack is reported, and the run does not start when the lack is `headless`. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
6. **Given** a pack that does not break the rule, **when** the check reports a finding on it, **then** the finding is a message and the exit code of the command is unchanged. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
7. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today, the `default` pack reproduces today's flow and the existing tests pass unchanged. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The `hscaffold workflow` commands (update, new, check, explain), see [T5.19](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The workflow pack schema and the `default` pack, see [T5.15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The `quick` and `thorough` packs and the choice of a pack per ticket, see [T5.18](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Routing agent kinds to several AI coding tools, see [T5.20](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The adapter of an open, multi-provider coding agent, see [T5.26](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- REQ-T05-09 and the roadmap row render and check an "agent pack" (D43: each agent kind's instructions, generic tools and hand-off format, in tool-neutral Markdown). No agent pack was found in `src/hscaffold/`, and no other roadmap row names building one, while the row's paths are only the check and the contract suite. The most conservative option is that the check and the suite cover the agents' files the adapters already render through `files()`. The owner is to confirm whether this ticket must also create the neutral agent pack.
- `hscaffold workflow check` is delivered by T5.19, which follows this ticket. This ticket builds the check that the command will call, and its tests call it directly.
- The words refused are the model names of the provider catalogues and the tools' own names (REQ-T05-09). The engine already holds a `vendor-words` section in `conf/app.yaml` and a whole-word, case-insensitive scan of installed packs (`PackManifestFile.ensure_neutral`). That list and that matching are reused, so that no second rule is invented.
- The roadmap row says a refusal gives "the pack, the line and the word" and BR-F5-13 says "the step and the word". The row and REQ-T05-09 (the line and the name) are followed.
- "Every adapter" is read as every adapter registered when the ticket is built. An adapter with no headless mode runs no pack and reports the lack. The adapter of T5.26, whose agent is still open in Q17, is covered once it is registered.
- "The same task results" is not defined. It is read as the same tasks ending in the same states on every stand-in.
- The variant of an instruction for a model family (REQ-T05-09, criterion 4) is marked "(Proposed)" and is not built. The neutral text is the one the tests run.
- "A finding is a message with the exit code unchanged for a pack that does not break the rule" does not say which findings these are. No new warning is added beyond the refusal of a pack that breaks the rule.
- REQ-T05-09, BR-F5-13, UC-F3-08, UC-F5-12, I-T05-01 and D43's command names are proposed, waiting for the owner's confirmation.
