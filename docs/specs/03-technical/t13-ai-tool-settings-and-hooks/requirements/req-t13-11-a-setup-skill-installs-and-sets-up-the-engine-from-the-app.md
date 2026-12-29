🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-11 A setup skill installs and sets up the engine from the app

# 📌 REQ-T13-11 A setup skill installs and sets up the engine from the app

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The plugin bundle must carry a setup skill, `hscaffold-setup` (Proposed name), that a person runs from the chat of the Claude desktop app or the ChatGPT desktop app: it installs the engine after one confirmation, its checksum verified, then sets the project up from what it detects, asking only what it cannot detect, and writes nothing without the person's approval of the preview.

## 💭 Why

[D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md) asks for a smooth way in, from nothing to a first board without a terminal, and the owner allowed setup from the chat. Until now `init`, `adopt` and the install stayed in the terminal because they run before any skill exists ([D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md)); a plugin's skill exists before them. `hscaffold adopt` already reads much of a project ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)), and `hscaffold init --config` replays a setup from a file ([UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md)).

## ☑️ Acceptance criteria

1. Given a machine with no `hscaffold`, or an older one than the plugin's, when the person runs the setup skill, then it says in one message what it downloads (the engine's wheel of the plugin's version), from where, and where it installs it, asks one confirmation, and waits; silence or an earlier message is no yes ([REQ-T08-07](../../t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)).
2. Given the person confirms, when it installs, then it downloads the wheel, compares its SHA-256 with the checksum the plugin carries ([REQ-T10-09](../../t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md)), stops with both values named and installs nothing on a difference, and otherwise installs it with `uv tool install` or `pipx install`, the first found. With neither, it installs nothing and names the other channels ([D17](../../../06-decisions/distribution/d17-install-channels.md)), as the install skill does today.
3. Given the install ended, when it is verified, then `hscaffold --version` prints the plugin's version and `hscaffold doctor` runs; the skill shows both outputs as they are, and says to reload the app's MCP servers if the app needs it.
4. Given a folder with no `harness.yaml`, when the setup goes on, then it tells a new project (no source file, Proposed) from an existing one, and for an existing one runs the read-only scan (`hscaffold adopt --scan-only`) first.
5. Given the scan and the project's files, when the setup asks its questions, then every answer it found (name, languages and toolchains, Git host from the remote, AI coding tools from their folders, project-management tool where the project names it) is proposed and only confirmed in one summary; it asks only what it did not find, one question at a time, with the recommended answer first ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
6. Given the answers, when the setup is about to write, then it shows the preview the command shows in a terminal ([UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)), asks the person's approval in the chat, and only then runs `hscaffold init --config <answers>` or `hscaffold adopt`; the approval is the person's own, through a skill they called ([D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).
7. Given a credential the setup needs (a token of the Git host or the project-management tool), when it is missing, then the skill never asks for it in the chat: it names the keyring entry and the command that stores it, typed by the person in a terminal ([REQ-T08-01](../../t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)), or uses the sign-in of the host's own tool where its adapter reads one.
8. Given a project already set up, when the setup skill runs, then it runs `hscaffold doctor`, offers `hscaffold upgrade` if the engine is newer than the project, and changes nothing without the person's approval ([UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)).
9. Given a teammate who clones a project already set up, when a command skill of the project runs and `hscaffold` is not on the path, then the skill says so, names the setup skill of the plugin and the other channels, and runs nothing (Proposed).
10. Given the setup in the chat, when it ends, then the project is the same as the one the same answers give through `hscaffold init` or `hscaffold adopt` in a terminal, byte for byte; the terminal commands stay for CI, scripts and closed networks.

## 📊 Measure

Questions asked whose answer the scan had found: 0. Installs without a confirmation or with a checksum that differs: 0. Terminal commands the person types to reach a first board, credentials apart: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T10 Distribution](../../t10-distribution/README.md).

## 🧪 Tests

The skill's script runs against a local stand-in index and a stand-in `uv` that record their calls: no call before the confirmation, none with a tampered wheel. On a sample new project and a sample existing one, the chat's answers given to the skill produce the same files as `hscaffold init --config` and `hscaffold adopt` with the same answers. On Windows, macOS and Linux.

## ❓ Open questions

None. The skill's name and how a new project is told from an existing one are Proposed.

---

⬅️ [REQ-T13-10 Every harness command is a skill of each AI coding tool](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-12 Skills for the apps' scheduled tasks](req-t13-12-skills-for-the-apps-scheduled-tasks.md)
