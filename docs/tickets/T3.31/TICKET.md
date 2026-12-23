# 🎫 T3.31: The common layer for any AI coding tool: `AGENTS.md` and Agent Skills

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.31](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates: checks, retro-specs, mock-ups and screenshots
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- `AGENTS.md` and Agent Skills rendered from the same rules and commands as the adapters of P1, in `src/hscaffold/extension/adapter/ai/common/` with its tests in `tests/contract/ai/common/`, so that a tool with no adapter gets them and they are listed in the manifest, as [REQ-T05-11](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md) states.
- Each capability the layer cannot give (hooks, permissions, headless runs) listed as a lack with what replaces it, and reported by `doctor`, as [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) asks.
- Each skill an Agent Skill that calls `hscaffold`, never a copied script, following [REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md).
- The four adapters write the files they wrote before, and a project that sets none of the new keys behaves as today.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-11: A common layer for any AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md)
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-10: Every harness command is a skill of each AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
- [📏 BR-F7-02: What every session loads stays under its byte budget](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
- [📜 D46: The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T05-01: AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): the interface the full adapters implement, whose files the common layer must leave unchanged.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `extension/adapter/ai/` holds the AI coding tool adapters.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter module and its tests, no front end.

## 📊 Budgets touched

- ➖ No budget: no page of `05-non-functional/` gives this ticket a measure. The byte budget of BR-F7-02 is a business rule, listed under the use cases and business rules above.

## ☑️ Acceptance criteria

1. **Given** `ai-tools` names a tool with no adapter, **when** `hscaffold upgrade` runs, **then** `AGENTS.md` and the skills are written for it from the same rules and commands as the full adapters' files, and listed in the manifest. ([📌 REQ-T05-11](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md))
2. **Given** the rules index, **when** the common layer is rendered, **then** it stays within the byte budget. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md))
3. **Given** a tool that has no adapter, **when** the common layer is rendered, **then** each capability the layer cannot give is listed as a lack with what replaces it, and `doctor` reports it. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
4. **Given** the harness commands, **when** the skills are rendered, **then** each is an Agent Skill that calls `hscaffold`, never a copied script. ([📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))
5. **Given** a project that uses a full adapter, **when** it upgrades, **then** the files that adapter writes are unchanged by the common layer. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
6. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today and its existing tests pass as they are. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The rules rendered for each of the four adapters, see [T3.02](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The byte budget measure and its check, see [T3.04](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- An adapter for an open, multi-provider coding agent, see [REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md).

## 🧐 Assumptions

- The tool id `agents-md` is Proposed in REQ-T05-11 and the page is still waiting for the owner's confirmation of its "(Proposed)" items: it is used as a Proposed name.
- The roadmap row placed the code in `src/hscaffold/extension/adapter/ai/agent/md/`, while the ticket graph names `src/hscaffold/extension/adapter/ai/common/`. The owner settled it on 2026-12-18: the code goes in `src/hscaffold/extension/adapter/ai/common/`, since `agent` is a pack kind of the registry, and the roadmap row is corrected to the same folder.
- The roadmap names no page of `05-non-functional/` for this ticket. The only budget is that of BR-F7-02, taken as a business rule, and its default value is T3.04's to record.
- Prerequisite from the ticket graph: T3.02, which renders the rules for the four adapters.
