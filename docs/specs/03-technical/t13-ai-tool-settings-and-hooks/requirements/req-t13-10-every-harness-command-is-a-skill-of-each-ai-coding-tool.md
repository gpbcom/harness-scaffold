🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-10 Every harness command is a skill of each AI coding tool

# 📌 REQ-T13-10 Every harness command is a skill of each AI coding tool

**Status:** ✅ specified

## 🗣️ Statement

For every command of `hscaffold` that a person runs while working with the harness, the engine must render a skill in each AI coding tool chosen in `ai-tools`, at its scope, so that the person runs it from the tool's chat and never from a terminal ([D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md)). The skill is named after the command and its action in kebab-case (`tickets-approve <refs>` for `hscaffold ticket approve <refs>`), passes its arguments through, runs the command and shows its output in the chat.

## 💭 Why

[D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md): the owner asked that no harness command be typed in a terminal. The harness is worked from the chat, and a step that sends the person to a terminal breaks the flow and is the step most often forgotten.

## ☑️ Acceptance criteria

1. Given a project with Claude Code and Codex chosen, when `hscaffold upgrade` runs, then each command of the catalogue of harness commands has its skill in `.claude/skills/` and in Codex's skills folder, each a managed file of the manifest ([REQ-T13-08](req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)).
2. Given the skill `tickets-approve` with the arguments `P2`, when it runs, then it runs `hscaffold ticket approve P2` in the project's folder and shows its output, its exit code deciding whether the skill reports a failure.
3. Given a command that asks the person to confirm, when its skill runs, then the confirmation is asked in the chat, and nothing is done without it.
4. Given a command of `hscaffold` that the catalogue lists as a person's command, when the check of the AI tool folder runs, then a command without its skill in a chosen tool fails it and names the command and the tool ([REQ-T13-07](req-t13-07-settings-and-hooks-are-checked.md)). A registered command that the catalogue leaves out is found by the test of [REQ-T13-16](req-t13-16-every-registered-command-is-in-the-catalogue-or-on-the-list-of-plumbing-commands.md).
5. Given `hscaffold init`, `hscaffold adopt` and the install of `hscaffold`, when the catalogue is read, then they are reached from the chat through the setup skill of the plugin ([REQ-T13-11](req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md)), and stay terminal commands for CI, scripts and closed networks ([D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)).
6. Given a tool that has no skills, when its folder is set up, then its commands are rendered in the form the tool offers (a custom command or a prompt file), or the gap is reported ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## 📊 Measure

Person's commands without a skill in a chosen tool: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

A sample project generated with every tool chosen: one skill per command of the catalogue, in each tool's folder; a skill run with a stand-in `hscaffold` that records its arguments; a command added to the catalogue without its skill fails the check and names it. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-09 Every chosen AI coding tool is configured fully](req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-11 A setup skill installs and sets up the engine from the app](req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md)
