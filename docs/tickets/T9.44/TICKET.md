# 🎫 T9.44: Neutral agent and skill packs rendered into every adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.44](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27), no fixed dates (sprints are ordering groups): one path for one-off agent calls and the neutral agent pack, among others
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): team-owned files, merged MCP files, the vendors' practice, untrusted content as data, the neutral agent pack, layered packs, the company and personal levels and the rest of D61

## 🔭 What it delivers

- One tool-neutral agent pack and one tool-neutral skill pack, each agent kind and each harness skill held once, from which every adapter renders its tool's agent and skill files, as [REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md) states.
- Overrides of the neutral source that reach the files of every chosen tool, with the per-tool overrides still applying after them, as [REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md) criteria 5 and 6 state.
- Skill descriptions that say what the skill does and then when to use it, as [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) criterion 6 states.
- Skills with side effects outside the working copy that only the person can start, and a reported lack for a tool with no such setting, as [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) criterion 7 states.
- The `ticket-plan` and `ticket-run` skills for Claude Code, as [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) criterion 8 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-15: The neutral agent pack is rendered into every adapter](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md): "The engine must hold each agent kind and each of the harness's skills once".
- [📌 REQ-T13-13: The generated files follow the vendors' published practice](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md): "skill descriptions that say when to use the skill, and skills with side effects that only the person can start".
- [📌 REQ-T13-10: Every harness command is a skill of each AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md): "the engine must render a skill in each AI coding tool chosen in `ai-tools`".
- [📌 REQ-T05-09: Packs and agent instructions are provider-neutral](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md): an agent pack "must name no provider, no AI coding tool and no model".
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): a field or setting a tool has no place for is a reported lack.
- [📌 REQ-T05-10: One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md): each agent file holds the model the provider's catalogue gives for the kind's tier.
- [📏 BR-F5-10: Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): the tier the agent pack holds for each kind.
- [📏 BR-F3-07: An upgrade shows its changes before it writes](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md): the preview shows every rendered file that changes.
- [📝 UC-F3-01: Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md): the upgrade during which the rendered files change and the old overrides still apply.
- [📝 UC-F3-02: Customise a managed file through an override](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md): the override path the neutral source joins.
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "The neutral agent pack is rendered into every adapter".
- [📜 D43: Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): decided the agent pack that each adapter renders into its tool's own files.
- [📜 D56: The engine's data and templates in one conf folder](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md): the agent pack's data is in `conf/app.yaml` and its bodies under `conf/templates/`.
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): overrides made before this ticket apply unchanged.

## 🏗️ Technical pages it builds on

- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): "The agents' files are rendered from the tool-neutral agent pack", through `files()`.
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md): "An override of the neutral agent or skill source applies to every tool's file".
- [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md#command-skills): every harness command a person runs is a skill of each tool, and a lack is declared through `lacks()`.

## 🖥️ Screens touched

- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the preview and the generation of the shipped templates in under 5 seconds on a laptop.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): bytes that differ between two systems for the same generated files, 0; commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** the engine, **when** its data is read, **then** the agent pack `default` (the section `agent-pack` of `conf/app.yaml`, one Markdown body per kind under `conf/templates/agent/`) holds for each agent kind a description that says what it does and when to use it, its tier, its generic tools, its hand-off format and its instructions, and names no provider, tool or model. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md), [📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md))
2. **Given** the harness's skills, **when** their data is read, **then** each is held once, in the Agent Skills layout, and rendered for every chosen tool, so that the per-tool skill templates are no longer needed. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))
3. **Given** each adapter, **when** it renders an agent file, **then** the file holds the description, the model the provider's catalogue gives for the kind's tier, the tool list mapped from the generic tools where the tool has one, and the instructions, and a field the tool has no place for is a reported lack. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
4. **Given** the planner and the reviewer, **when** their files are rendered for a tool that has a tool list per agent, **then** the list holds only reading and searching tools. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md))
5. **Given** an override of the neutral source (`.hscaffold/overrides/agent/<kind>.md` or `.hscaffold/overrides/skill/<name>/SKILL.md`), **when** the files are rendered, **then** it applies to the files of every chosen tool, one neutral planner override reaching both the Claude Code and the Codex files, and an override of one tool's file still applies after it to that tool only. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [📝 UC-F3-02](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md))
6. **Given** a project with overrides of per-tool agent files made before this ticket, **when** it upgrades, **then** those overrides apply unchanged at the same paths, and the preview shows every rendered file that changes. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
7. **Given** the kinds of the agent pack, **when** it is checked, **then** it holds the kinds that a shipped workflow pack runs or that a plan may give a task, and a kind no pack and no plan can call is not rendered. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md))
8. **Given** an agent pack from a Git repository pinned by the project, **when** the files are rendered, **then** it replaces `default` for the kinds it holds. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md))
9. **Given** the contract suite `tests/contract/ai/pack/`, **when** it runs on Windows, macOS and Linux, **then** it renders the neutral packs, not per-tool templates, for every registered adapter, and checks criteria 3 and 4 on each. ([REQ-T05-15](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md))
10. **Given** each generated skill, **when** it is rendered, **then** its description states what it does and then "Use when ..." with its key use first, within the length the tool shows (1,536 characters for Claude Code), and a test fails on a description without a "Use when" sentence. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md))
11. **Given** the catalogue of harness commands, **when** it is read, **then** each command says whether it has side effects outside the working copy, each such skill is rendered so that only the person can start it (`disable-model-invocation: true` for Claude Code, `allow_implicit_invocation: false` for Codex), and a tool with no such setting is a reported lack. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md), [REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))
12. **Given** Claude Code chosen, **when** its skills are rendered, **then** `ticket-plan` and `ticket-run` are among them. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md), [REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))

## 🚫 Out of scope

- An agent pack that extends another, merged three ways, see [T9.45](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- Pack kinds for skills, hooks and MCP servers, see [T9.47](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- A personal level of overrides of the neutral agent pack, see [T9.49](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- Guard hooks, instruction files and the byte budget (REQ-T13-13 criteria 1 to 5), see [T9.42](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The sandbox of the writing runs of Claude Code, see [T9.50](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).

## 🧐 Assumptions

- REQ-T05-15 and REQ-T13-13 are proposed. Their "(Proposed)" values are taken as written: the `agent-pack` section and body folder, the neutral override paths, the kinds the pack holds and the list of commands with side effects.
- REQ-T05-15 criterion 8 says a pinned pack replaces `default` "or extends it". This ticket takes the replacement only, since extension is REQ-T06-26, which T9.45 builds after this ticket.
- The roadmap row's paths name `agents/` and `skills/` template folders for Claude Code, Codex, Gemini CLI and Cursor only, while the contract suite covers every registered adapter. The plan lists any file it changes outside those paths, for Antigravity CLI, OpenCode, Grok Build and the common layer.
- The roadmap row's paths name no `module/lifecycle/doctor/`. A lack of criteria 3 and 11 is declared through `lacks()`, which the doctor report already prints.
- S-F3-01 is listed as touched because criterion 6 says the preview shows every rendered file that changes. The specifications do not say the screen's layout changes.
- The roadmap row names no use case or business rule. BR-F5-10, BR-F3-07, UC-F3-01 and UC-F3-02 are linked because they define the tiers, the preview and the overrides these criteria build on.
