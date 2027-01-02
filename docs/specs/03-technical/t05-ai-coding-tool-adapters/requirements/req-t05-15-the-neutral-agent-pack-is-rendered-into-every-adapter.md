🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-15 The neutral agent pack is rendered into every adapter

# 📌 REQ-T05-15 The neutral agent pack is rendered into every adapter

**Status:** ✅ specified

## 🗣️ Statement

The engine must hold each agent kind and each of the harness's skills once, in a tool-neutral agent pack and a tool-neutral skill pack, and every adapter must render its tool's agent and skill files from them, with each agent's description, generic tools mapped to the tool's own and model from the provider's catalogue, so that an agent or a skill is changed once, by an override of the neutral source, for every AI coding tool the project uses ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

D43 decided an agent pack "rendered by each adapter into its tool's own files", and [REQ-T05-09](req-t05-09-packs-and-agent-instructions-are-provider-neutral.md) checks that the rendered files are neutral, but no requirement delivers the pack itself. The engine ships one template per agent per tool: thirteen Claude Code agent files with a `model` and a placeholder body, thirteen Codex files with placeholder instructions. A team on two tools writes two overrides of the planner and keeps them in step by hand. The vendors' guidance for sub-agents asks for a description, a restricted tool list and a model per agent (<https://code.claude.com/docs/en/sub-agents>), which the generated files lack.

## ☑️ Acceptance criteria

1. Given the engine, when its data is read, then the agent pack `default` (Proposed: the section `agent-pack` of `src/hscaffold/conf/app.yaml`, with one Markdown body per kind under `src/hscaffold/conf/templates/agent/`, [D56](../../../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)) holds, for each agent kind, a description that says what it does and when to use it, its tier, its generic tools (`read`, `search`, `edit`, `write`, `shell`), its hand-off format and its instructions, and names no provider, tool or model ([REQ-T05-09](req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)).
2. Given the harness's skills ([REQ-T13-10](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)), when their data is read, then each is held once, in the Agent Skills layout, and rendered for every chosen tool, so that the per-tool skill templates are no longer needed.
3. Given each adapter, when it renders an agent file, then the file holds the description, the model the provider's catalogue gives for the kind's tier ([REQ-T05-10](req-t05-10-one-model-catalogue-per-provider.md)), the tool list mapped from the generic tools where the tool has one, and the instructions; a field the tool has no place for is a reported lack ([REQ-T05-07](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
4. Given the planner and the reviewer, when their files are rendered for a tool that has a tool list per agent, then the list holds only reading and searching tools, the same rule as the engine's own runs.
5. Given an override of the neutral source (Proposed: `.hscaffold/overrides/agent/<kind>.md` and `.hscaffold/overrides/skill/<name>/SKILL.md`), when the files are rendered, then it applies to the files of every chosen tool, and an override of one tool's file, as today, still applies after it to that tool only ([I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)).
6. Given a project with overrides of per-tool agent files made before this requirement, when it upgrades, then those overrides apply unchanged, at the same paths, and the preview shows every rendered file that changes ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
7. Given the kinds of the agent pack, when it is checked, then it holds the kinds that a shipped workflow pack runs or that a plan may give a task, and a kind no pack and no plan can call is not rendered.
8. Given an agent pack from a Git repository ([REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)) pinned by the project, when the files are rendered, then it replaces `default` for the kinds it holds, or extends it ([REQ-T06-26](../../../03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)).
9. Given the contract suite of [REQ-T05-09](req-t05-09-packs-and-agent-instructions-are-provider-neutral.md), when it runs, then it renders the neutral packs, not per-tool templates, for every registered adapter, and checks criteria 3 and 4 on each.

## 📊 Measure

Agent or skill templates held per tool rather than once: 0. Rendered agent files with a placeholder body: 0. Planner or reviewer files that list a writing tool: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md), [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md).

## 🧪 Tests

`tests/contract/ai/pack/` renders the agent and skill packs for every adapter and checks each file's description, model, tool list and neutrality; one override of the planner's neutral source reaches the Claude Code and the Codex files of one sample project; an old per-tool override still applies. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T05-14 A conversation per ticket in the desktop apps](req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-16 Every stage works with every supported AI tool](req-t05-16-every-stage-works-with-every-supported-ai-tool.md)
