🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-08 A plugin in the AI coding tools' marketplaces

# 📌 REQ-T10-08 A plugin in the AI coding tools' marketplaces

**Status:** ✅ specified

## 🗣️ Statement

The release pipeline must publish a plugin in the Claude Code and Codex marketplaces that installs the engine and its skills, so that a person finds the harness where they already look for tools.

## 💭 Why

The benchmark of BMAD and OpenSpec (2026-12-03) found the harness reached through a Python engine and `uv` where its rivals install with `npx` or from a marketplace ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). Reaching people where they are widens the first contact, and the install channels of [D17](../../../06-decisions/distribution/d17-install-channels.md) stay.

## ☑️ Acceptance criteria

1. Given a release, when the pipeline runs, then it builds one plugin for each marketplace (in the one bundle of [REQ-T10-09](req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md), whose formats are documented) from the engine's own skills ([REQ-T13-10](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
2. Given a person who installs the plugin, when it runs, then it installs the skills and the engine through a package manager the person already has, after asking for their confirmation.
3. Given a plugin, when it is built, then its version is the engine's, and it passes each tool's own plugin check where the tool has one.
4. Given the release pipeline, when the plugin is published, then it is published with the other channels, signed or checksummed as they are ([REQ-T10-07](../../../03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).
5. Given a person who installs the engine by another channel, when it runs, then it is unchanged by the plugin ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Marketplaces with a published plugin of the release's version: 2 of 2. Plugins that install the engine without a confirmation: 0.

## 🚦 Priority

Could.

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md), [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md), [F1 Project setup](../../../02-functional/f01-project-setup/README.md).

## 🧪 Tests

`packaging/marketplaces/` builds each plugin and runs each tool's own check where it exists, in the release pipeline's dry run ([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.13).

## ❓ Open questions

None.

---

⬅️ [REQ-T10-07 One release pipeline for every channel](req-t10-07-one-release-pipeline-for-every-channel.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T10-09 One plugin bundle for Claude Desktop and ChatGPT Desktop](req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md)
