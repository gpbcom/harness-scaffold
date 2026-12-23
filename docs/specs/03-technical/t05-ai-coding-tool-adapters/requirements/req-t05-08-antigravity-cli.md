🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-08 Antigravity CLI

# 📌 REQ-T05-08 Antigravity CLI

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Antigravity CLI adapter (Proposed, [Q14](../../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md)) must configure Antigravity CLI fully, at project scope in `AGENTS.md` and `.agents/` and at global scope in `~/.gemini/config/`, and must build the command line of `agy -p` for a headless run.

## 💭 Why

Google replaced Gemini CLI with Antigravity CLI for every user but enterprise ones and paid API keys (announced on 2026-05-19, consumer service of Gemini CLI ended on 2026-06-18). Without this adapter, most teams that used Gemini CLI would find no adapter for the tool they now run. The owner requires every supported tool to be configured fully ([REQ-T13-09](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).

## ☑️ Acceptance criteria

1. Given `ai-tools` holds `antigravity` at project scope, when `hscaffold upgrade` runs, then `AGENTS.md`, the rules in `.agents/rules/` with their `.agents/rules.json`, the agents, the skills, `.agents/hooks.json` and `.agents/mcp_config.json` are written in the repository and listed in the project's manifest.
2. Given a rule file whose front matter Antigravity CLI would drop silently, when the settings check runs, then it fails and names the file.
3. Given the permissions, which Antigravity CLI reads only from the user's own settings, when the harness is installed at project scope, then the guards are written as hooks that refuse through their JSON answer, the lack of a project permissions file is reported ([REQ-T05-07](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)), and the user's settings are written only at global scope, the harness's own keys alone.
4. Given a run request, when the adapter builds the headless command, then the command is `agy -p` with the model mapped to the tier, `--output-format json` and the output the orchestrator reads back; given output lost when it is piped, the orchestrator reports the run as failed, never as done.
5. Given CI, which has no documented sign-in for Antigravity CLI, when the pipeline is generated, then the lack is reported and no agent of this tool is started in CI.

## 📊 Measure

Contract tests passed: all of [I-T05-01](../interfaces/i-t05-01-ai-coding-tool-adapter-interface.md). Every surface of the table of REQ-T13-09 that Antigravity CLI has: written and listed.

## 🚦 Priority

Should, until [Q14](../../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is answered.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md).

## 🧪 Tests

The contract suite and the adapter's own tests, with a stand-in `agy` executable, a temporary project and a temporary home folder, on Windows, macOS and Linux; `agy plugin validate` run on the generated folder where the real tool is installed.

## ❓ Open questions

[Q14](../../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md): whether this adapter is added beside Gemini CLI.

---

⬅️ [REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-09 Packs and agent instructions are provider-neutral](req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)
