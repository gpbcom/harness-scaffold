🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-09 One plugin bundle for Claude Desktop and ChatGPT Desktop

# 📌 REQ-T10-09 One plugin bundle for Claude Desktop and ChatGPT Desktop

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The release pipeline must build one marketplace bundle that the Claude desktop app and the ChatGPT desktop app both install from: one marketplace catalogue they both read, and one plugin holding the setup skill, the install skill and the entry of the read-only MCP server, with each app's manifest, and no hooks and no top-level `bin/` folder.

## 💭 Why

[D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md) asks for a smooth way in from either app. The formats that [REQ-T10-08](req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) left "to be confirmed before the build" are documented, read on 2026-12-29:

- Claude Code reads `.claude-plugin/marketplace.json` and a plugin's `.claude-plugin/plugin.json`, with its skills in `skills/` and its MCP servers in `.mcp.json` at the plugin's root; claude.ai and Cowork do not install a plugin with a `bin/` folder ([plugin reference](https://code.claude.com/docs/en/plugins-reference.md)).
- Codex reads a plugin's root `plugin.json` on the `agent-plugins.org` schema, its MCP servers in `mcp.json`, an optional `extensions.com.openai.onboardingSkill` run after the install, and a marketplace in `.agents/plugins/marketplace.json` or "a legacy-compatible marketplace at `$REPO_ROOT/.claude-plugin/marketplace.json`"; "Plugins containing lifecycle hooks aren't eligible for the public plugin directory" ([plugins](https://developers.openai.com/plugins/build/plugins.md)).

So one catalogue serves both, and the hooks stay in the project's own files, which the engine writes ([REQ-T13-09](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).

## ☑️ Acceptance criteria

1. Given a release, when `packaging/marketplaces/` builds the bundle, then it holds `.claude-plugin/marketplace.json` listing one plugin, `hscaffold`, and that plugin's folder holds `.claude-plugin/plugin.json`, a root `plugin.json` on the `agent-plugins.org` schema, `skills/hscaffold-setup/` and `skills/hscaffold-install/`, `.mcp.json` and `mcp.json`.
2. Given the bundle, when it is checked, then `claude plugin validate` passes on the plugin where it is on the path, the documented-format check of `packaging/marketplaces/check.py` passes for both manifests, and Codex's own check runs too if one is documented by then (Proposed).
3. Given the plugin, when it is read, then it holds no hooks, no top-level `bin/` folder and no command skills of the project: the command skills are written into the project by the engine, so each command has one name in the chat ([REQ-T13-10](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), Proposed).
4. Given the root `plugin.json`, when the ChatGPT desktop app installs the plugin, then its `extensions.com.openai.onboardingSkill` names `skills/hscaffold-setup/SKILL.md` ([REQ-T13-11](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md)).
5. Given `.mcp.json` and `mcp.json`, when they are read, then each declares one server, `hscaffold`, started as `hscaffold mcp serve` ([REQ-T06-24](../../t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)), with no credential and no environment value.
6. Given the plugin, when it is built, then its version is the engine's, and the install skill carries the SHA-256 checksum of the engine's wheel of that version, written by the release pipeline from the release's checksums ([REQ-T10-06](req-t10-06-checksums-and-signatures.md)).
7. Given one repository of the project's organisation that holds the bundle (Proposed: published from the release by [REQ-T10-07](req-t10-07-one-release-pipeline-for-every-channel.md)), when a person adds it with `/plugin install` in Claude Code or `codex plugin marketplace add <owner>/<repo>`, then the same plugin installs in both.
8. Given a person who installs the engine by another channel, when it runs, then it is unchanged by the bundle ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Apps that install the bundle's plugin from one catalogue: 2 of 2. Hooks or `bin/` folders in the plugin: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[T10 Distribution](../README.md), [T13 AI tool settings and hooks](../../t13-ai-tool-settings-and-hooks/README.md), [F1 Project setup](../../../02-functional/f01-project-setup/README.md).

## 🧪 Tests

`tests/packaging/marketplace/` builds the bundle from a sample version and checks every file of criterion 1, the absence of hooks and `bin/`, the onboarding skill, the server entries and the checksum. The release pipeline's dry run builds and checks it ([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)). Installing it in each app is part of the release's smoke tests on a clean machine.

## ❓ Open questions

None. The bundle's repository and the removal of the command skills from the plugin are Proposed.

---

⬅️ [REQ-T10-08 A plugin in the AI coding tools' marketplaces](req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) · ⬆️ [Up](README.md)
