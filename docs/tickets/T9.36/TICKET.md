# 🎫 T9.36: One plugin bundle for both desktop apps, and the setup skill

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.36](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed length or dates: every new epic starts, among them the MCP server and the plugin bundle.
- **Epic:** [E9.5 Claude Desktop and ChatGPT Desktop](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the desktop capabilities of the adapters, the notification sink, the read-only MCP server, one plugin bundle with its setup skill, and the open pull requests babysat on a schedule.

## 🔭 What it delivers

- One plugin bundle for Claude Desktop and ChatGPT Desktop, built in `packaging/marketplaces/`: one marketplace catalogue both apps read and one plugin with the setup skill, the install skill, the MCP files and each app's manifest, with no hooks and no command skills, as [📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md) says.
- The wheel's checksum carried by the install skill, as [📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md) says: "the install skill carries the SHA-256 checksum of the engine's wheel of that version".
- The setup skill that installs the engine after one confirmation and sets the project up from the app, as [📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md) says.
- The changes the bundle brings to [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), [📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) and [📜 D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md): `init`, `adopt` and the install are reached from the chat through the setup skill.
- The command templates of `src/hscaffold/conf/templates/adapter/ai/command/` naming the setup skill when `hscaffold` is missing, as [📜 D60](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md) asks for a way in from either app.

## 📚 Features, use cases and business rules

- [📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md): the bundle, "one marketplace bundle that the Claude desktop app and the ChatGPT desktop app both install from".
- [📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md): the setup skill, which "installs the engine after one confirmation, its checksum verified, then sets the project up from what it detects".
- [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md): `init`, `adopt` and the install "are reached from the chat through the setup skill of the plugin".
- [📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md): the marketplace plugin this bundle becomes, built "in the one bundle of REQ-T10-09".
- [📜 D60](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md): "Harness-Scaffold reaches Claude Desktop and ChatGPT Desktop through one plugin bundle, a setup skill, a read-only MCP server and a babysitting skill".
- [📜 D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md): `init`, `adopt` and the install run before the project has its skills, and the setup skill reaches them from the chat.
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): an install by another channel is unchanged by the bundle.
- [📜 D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md): nothing is written without the person's approval.
- [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md): the other install channels, named when neither `uv` nor `pipx` is there.
- [📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md): the setup asks one question at a time, the recommended answer first.

## 🏗️ Technical pages it builds on

- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): the capability that owns the plugin bundle.
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md): the capability that owns the setup skill and the command skills.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `packaging/` holds the packaging of the channels, and templates live in `conf/templates/<owner>/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a plugin bundle, skills and command templates, and changes no front end.

## 📊 Budgets touched

- [🎚️ Security](../../specs/05-non-functional/security.md#measure): NFR-SEC-09, what the tool downloads is verified, so a wheel whose checksum differs is not installed.
- [🎚️ Platforms](../../specs/05-non-functional/platforms.md#measure): NFR-PLAT-01, the same files, output and exit codes on Windows, macOS and Linux.
- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, what V2 adds keeps today's behaviour.

## ☑️ Acceptance criteria

1. **Given** a release, **when** `packaging/marketplaces/` builds the bundle, **then** it holds `.claude-plugin/marketplace.json` listing one plugin, `hscaffold`, whose folder holds `.claude-plugin/plugin.json`, a root `plugin.json` on the `agent-plugins.org` schema, `skills/hscaffold-setup/`, `skills/hscaffold-install/`, `.mcp.json` and `mcp.json`. ([📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md))
2. **Given** the bundle, **when** it is checked, **then** `claude plugin validate` passes on the plugin where it is on the path, and the documented-format check of `packaging/marketplaces/check.py` passes for both manifests, with Codex's own check too if one is documented by then (Proposed). ([📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md))
3. **Given** the plugin, **when** it is read, **then** it holds no hooks, no top-level `bin/` folder and no command skills of the project (Proposed). ([📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md), [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))
4. **Given** the root `plugin.json`, **when** it is read, **then** its `extensions.com.openai.onboardingSkill` names `skills/hscaffold-setup/SKILL.md`. ([📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md), [📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md))
5. **Given** `.mcp.json` and `mcp.json`, **when** they are read, **then** each declares one server, `hscaffold`, started as `hscaffold mcp serve`, with no credential and no environment value. ([📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md))
6. **Given** the plugin, **when** it is built, **then** its version is the engine's and the install skill carries the SHA-256 checksum of the engine's wheel of that version, taken from the release's checksums. ([📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md))
7. **Given** a machine with no `hscaffold`, or an older one than the plugin's, **when** the person runs the setup skill, **then** it says in one message what it downloads, from where and where it installs it, asks one confirmation and waits, silence or an earlier message being no yes. ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md))
8. **Given** the person confirms, **when** the skill installs, **then** it installs the wheel with `uv tool install` or `pipx install`, the first found, after its SHA-256 matches; a tampered wheel installs nothing and both values are named; with neither tool, nothing is installed and the other channels are named. ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md), [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md))
9. **Given** the install ended, **when** it is verified, **then** `hscaffold --version` prints the plugin's version, `hscaffold doctor` runs, both outputs are shown as they are, and the skill says to reload the app's MCP servers if the app needs it. ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md))
10. **Given** a folder with no `harness.yaml`, **when** the setup goes on, **then** it tells a new project (no source file, Proposed) from an existing one, runs `hscaffold adopt --scan-only` first for an existing one, proposes every answer it found in one summary to confirm, and asks only what it did not find, one question at a time, the recommended answer first. ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md), [📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md))
11. **Given** the answers, **when** the setup is about to write, **then** it shows the preview the command shows in a terminal, asks the person's approval in the chat, and only then runs `hscaffold init --config <answers>` or `hscaffold adopt`. ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md), [📜 D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md))
12. **Given** a credential the setup needs is missing, **when** the setup goes on, **then** the skill never asks for it in the chat: it names the keyring entry and the command the person types in a terminal, or uses the sign-in of the host's own tool where its adapter reads one. ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md))
13. **Given** a project already set up, **when** the setup skill runs, **then** it runs `hscaffold doctor`, offers `hscaffold upgrade` if the engine is newer than the project, and changes nothing without the person's approval. ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md))
14. **Given** a teammate's clone of a project already set up with `hscaffold` not on the path, **when** a command skill of the project runs, **then** the skill says so, names the setup skill of the plugin and the other channels, and runs nothing (Proposed). ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md))
15. **Given** a sample new project and a sample existing one, **when** the chat's answers are given to the skill, **then** the files are byte for byte those of `hscaffold init --config` and `hscaffold adopt` with the same answers, and the terminal commands stay. ([📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md))
16. **Given** a person who installs the engine by another channel, **when** it runs, **then** it is unchanged by the bundle. ([📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The read-only `hscaffold` MCP server that the bundle's entries start, see [T9.35](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The skills of the apps' scheduled tasks, see [T9.37](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- The desktop capabilities of the adapters and the notification sink, see [T9.30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- Publishing the bundle with the release and installing it in each app on a clean machine, see [T9.70](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).

## 🧐 Assumptions

- [REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md) and [REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md) are "proposed, waiting for the owner's confirmation". Their "(Proposed)" items (the skill name `hscaffold-setup`, how a new project is told from an existing one, the removal of the command skills from the plugin, the teammate's message, Codex's own check) are taken as written.
- The bundle's repository, published from the release, is "(Proposed)" and no repository is named. The ticket builds and checks the bundle and publishes nothing, so the install from a repository with `/plugin install` or `codex plugin marketplace add` is left to the release.
- REQ-T10-09 says the release pipeline builds the bundle and writes the checksum, but the ticket's area holds no workflow file. The builder of `packaging/marketplaces/` takes the version and the checksum as inputs, and no `.github/workflows/` file is changed unless the plan finds the existing pipeline cannot call it.
- The bundle replaces the one plugin per marketplace that T9.13 built, as REQ-T10-08 now says ("in the one bundle of REQ-T10-09").
- `hscaffold mcp serve` is delivered by T9.35, which is not a prerequisite of this ticket. The MCP files only declare the command.
- "Where its adapter reads one" (the sign-in of the host's own tool) adds no new adapter behaviour in this ticket.
