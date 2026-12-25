# 🎫 T5.26: An adapter for an open, multi-provider coding agent

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.26](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.4 Workflows as data](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine runs versioned workflow packs and model catalogues that name no provider, with `quick` and `thorough` beside `default`, routing to several tools and a sixth adapter

## 🔭 What it delivers

- The sixth AI coding tool adapter, `opencode`, which drives OpenCode run headless so that any provider's API and local models run the same packs, in `src/hscaffold/extension/adapter/ai/opencode/`, as [REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md) states.
- The adapter implements the operations of [I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and is registered so that `ai-tools` may name it.
- What OpenCode lacks is degraded and reported with what replaces it, as [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) requires.
- The contract tests in `tests/contract/ai/opencode/`, with a stand-in executable of OpenCode, on the three systems, as [REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md) says under Tests.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-12 An adapter for an open, multi-provider coding agent](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md): "a sixth AI coding tool adapter that drives an open coding agent run headless".
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): "A new adapter is a Python package that implements the operations and registers its class" under `hscaffold.ai_tools`.
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): "A sixth adapter drives an open, multi-provider coding agent run headless", and the agent is OpenCode.
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): today's behaviour is unchanged.
- [❓ Q17 The open, multi-provider coding agent of the sixth adapter](../../specs/07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md): answered on 2026-12-25, "the sixth adapter drives **OpenCode**", named `opencode`, with `opencode run`, `--format json`, `--model <provider>/<model>` and an agent's `steps` read from its documentation.
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): "the adapter must degrade to the closest thing it can do and must report the lack".
- [📌 REQ-T05-09 Packs and agent instructions are provider-neutral](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md): the agent pack is rendered "for every registered adapter" and the three shipped packs run on each.
- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md): the contract suite "builds the headless command of each adapter for every tier and every level of its catalogue".
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): the engine writes no credential for OpenCode into `harness.yaml`, a file or a log.

## 🏗️ Technical pages it builds on

- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): the operations, the errors and the contract suite of an adapter.
- [📌 REQ-T05-12 An adapter for an open, multi-provider coding agent](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md): the adapter's acceptance criteria and tests.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): where an adapter and its templates sit, and that an adapter never imports another one.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter of the engine and changes no front end.

## 📊 Budgets touched

- The ticket touches no budget: the roadmap row and the specifications give it none.

## ☑️ Acceptance criteria

1. **Given** OpenCode, **when** the `opencode` adapter is registered, **then** it implements I-T05-01 and the contract suite of the adapters passes against a stand-in executable. ([📌 REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
2. **Given** a provider's API or a local model, **when** `ai-tools` and `catalogues` name it, **then** the adapter builds the headless command for each tier and level of that provider's catalogue. ([📌 REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md), [📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md))
3. **Given** the packs `default`, `quick` and `thorough`, **when** they run through the adapter's stand-in executable, **then** they pass as on the other adapters. ([📌 REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md), [📌 REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md))
4. **Given** OpenCode is not installed, **when** the adapter is asked for it, **then** a reported error is given and nothing crashes. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
5. **Given** a capability OpenCode lacks, **when** the harness is installed, **then** the lack is reported with what replaces it. ([📌 REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md), [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
6. **Given** OpenCode's own sign-in or key, **when** the adapter runs it, **then** the engine writes no credential into `harness.yaml`, a file or a log. ([📌 REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md), [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))
7. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today: the five other adapters and their tests are unchanged and the `default` pack's existing tests pass unchanged. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📌 REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md))

## 🚫 Out of scope

- Model catalogues and generic reasoning levels as such, see [T5.16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The provider neutrality check of the packs, see [T5.17](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Routing agent kinds to several AI coding tools, see [T5.20](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The parity check with the bootstrap harness, see [T5.27](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The roadmap row names only `src/hscaffold/extension/adapter/ai/opencode/` and `tests/contract/ai/opencode/`. Registering the adapter under `hscaffold.ai_tools` (in `pyproject.toml`) and keeping its templates in `src/hscaffold/conf/templates/`, as I-T05-01 and the repository layout say, are taken as part of the ticket, with no other file changed.
- How OpenCode maps onto I-T05-01 and what it lacks is left to this ticket by Q17; a capability its documentation does not show is listed as a lack.
- The specifications do not say which model catalogue the adapter reads for each provider or local model, nor what a project that names OpenCode with no `catalogues` pin runs on; the most conservative option is taken: no model name or price is invented and an unknown figure is `not known`.
- REQ-T05-12 is proposed and waits for the owner's confirmation of its "(Proposed)" items.
- `PROGRESS.md` records an earlier run that stopped on blocking review findings, with a work on an agent-neutral base kept unmerged until Q17 was answered. That decision's condition is met; the ticket does not assume that any of that code exists.
