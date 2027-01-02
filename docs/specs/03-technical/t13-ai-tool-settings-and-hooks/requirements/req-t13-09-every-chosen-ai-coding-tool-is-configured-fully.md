🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-09 Every chosen AI coding tool is configured fully

# 📌 REQ-T13-09 Every chosen AI coding tool is configured fully

**Status:** ✅ specified

## 🗣️ Statement

For every AI coding tool chosen in `ai-tools`, the engine must set up, and keep up to date, every configuration surface the tool offers that the harness needs, at each scope the tool supports: instructions, agents, skills and commands, settings with permissions or approval policy, hooks, MCP servers, the settings of its agents in CI, and the status line. A guarantee of the harness for which a tool offers no surface is kept outside the tool, by the Git hooks, the orchestrator's checks at hand-back, the command that starts the agent, or CI, with the same result and a test on that tool ([REQ-T05-16](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)), and is reported: it is never lost.

The surfaces, as each tool's documentation gave them on 2026-12-03; the OpenCode column is what its adapter writes since T5.26, and "not read yet" where nothing was taken from its documentation:

| Surface | Claude Code | Codex | Gemini CLI | Antigravity CLI | Cursor / Grok Build | OpenCode |
|---|---|---|---|---|---|---|
| Instructions | `CLAUDE.md`, `.claude/rules/` | `AGENTS.md` | `GEMINI.md` | `AGENTS.md`, `.agents/rules/` registered in `.agents/rules.json` | `AGENTS.md`; `.cursor/rules/*.mdc` for the editor, `.grok/rules/*.md` for the `grok` command line | `AGENTS.md` |
| Agents | `.claude/agents/` with model and tools per agent | `.codex/agents/*.toml`, model per agent; no tool list per agent | `.gemini/agents/` with model and tools | `.agents/agents/` with model and tools | `.cursor/agents/` (model, read-only flag; no tool list); `.grok/agents/` (format not documented) | `.opencode/agent/*.md`, a permission per agent; no model named |
| Skills and commands | `.claude/skills/`, `.claude/commands/` | `.agents/skills/` | `.gemini/skills/`, `.gemini/commands/*.toml` | `.agents/skills/` | `.cursor/skills/`, `.cursor/commands/`, `.grok/skills/` | `.opencode/command/*.md`; no skills |
| Settings and permissions | `.claude/settings.json`: allow, ask and deny lists | `.codex/config.toml` (approval policy, sandbox) and `.codex/rules/*.rules`, read for a trusted project | `.gemini/settings.json` (allowed and excluded tools); policy rules only at the user and admin tiers | Only in the user's `~/.gemini/antigravity-cli/settings.json`: no project file | `.grok/config.toml` `[permission]`; the editor's own file not documented | `opencode.json` `permission` |
| Hooks | In `.claude/settings.json` | `.codex/hooks.json`, trusted once by the person | In `.gemini/settings.json` | `.agents/hooks.json`; a refusal is a JSON answer, not an exit code | `.cursor/hooks.json`; `.grok/hooks/*.json`, trusted once by the person | None written by the adapter |
| MCP servers | `.mcp.json` | `.codex/config.toml` | `.gemini/settings.json` | `.agents/mcp_config.json` | `.cursor/mcp.json`, `.grok/config.toml` | Not read yet |
| Agents in CI | `claude -p --settings <file>`, its GitHub Action | `codex exec` with `-c` overrides, its GitHub Action | `gemini -p`, its GitHub Action | `agy -p`; no documented CI sign-in | `grok -p` with `--allow` and `--deny`; no documented action | `opencode run --format json` |
| Status line | `statusLine` | `tui.status-line` | None | `statusLine`, user settings only | `[ui.status-line]`, user settings only | Not read yet |

## 💭 Why

The owner requires that Harness-Scaffold configure each AI coding tool it supports fully, not only Claude Code. A tool set up with instructions alone leaves its agents free of the guards, the permissions and the checks that make the harness's rules hold. The tools differ: Codex has no tool list per agent, Antigravity CLI has no project permissions file and no documented CI sign-in, Gemini CLI has no status line, Grok Build's hooks let an action through on a hook failure unless told otherwise, and Codex, Gemini CLI and Grok Build read project hooks only once the folder is trusted. Each difference needs either the tool's own surface or a replacement outside it. Sources: the documentation of Claude Code (code.claude.com/docs), Codex (learn.chatgpt.com/docs), Gemini CLI (geminicli.com/docs), Antigravity CLI (antigravity.google/docs) and Grok Build (docs.grok.com/build), read on 2026-12-03, and the project's benchmark.

## ☑️ Acceptance criteria

1. Given each of the six tools chosen at project scope, when `hscaffold upgrade` runs, then every surface of the table that the tool has is written and listed in the manifest, and, where the tool lists its own configuration (`grok inspect --json`, `agy plugin validate`, `codex execpolicy check`), that listing shows the harness's agents, skills, hooks, rules and MCP servers.
2. Given a surface a tool lacks, when `hscaffold doctor` runs, then it lists the lack and where its guarantee is kept instead ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)), and the guarantee still holds: for each tool, an agent's push to a long-lived branch is refused by the Git hook ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)), an action reserved to a person is refused ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)), and an unformatted or failing file is caught by the checks at hand-back.
3. Given a tool that reads project hooks or settings only in a trusted folder, when the harness is installed, then the engine says so and names the one command the person runs to trust the folder; it never trusts a folder on the person's behalf on their machine, and in CI the command that starts the agent uses the tool's documented trust option.
4. Given a tool whose hooks let an action through when the hook fails, when the guards are written, then they are written to refuse on failure where the tool allows it (`"onFailure": "block"` for Claude Code, `failClosed` for Grok Build, [REQ-T13-13](req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).
5. Given a tool that also reads another tool's folder (Grok Build reads `.claude/` and `.cursor/`), when both are chosen, then no guard decides differently for being run twice, and `format-edited` run twice changes nothing more.
6. Given a new version of a tool that moves one of its paths, when the adapter's contract test runs against the installed tool, then it fails and names the surface.
7. Given Antigravity CLI, which has no documented sign-in for CI, when the CI pipeline is generated, then the lack is reported and no agent of that tool is started in CI.

## 📊 Measure

Surfaces of the table written for each chosen tool: 100 % of those the tool has. Guarantees lost on a tool that lacks a surface: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

For each tool, a sample project generated and checked surface by surface against the table; the tool's own listing read where it has one; one planted violation per guarantee for each tool (a forbidden push, a write to another task's file, an unformatted file), with the real tool where CI has it and a stand-in executable otherwise.

## ❓ Open questions

[Q14](../../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md): Antigravity CLI and Grok Build in place of, or beside, Gemini CLI and Cursor. [Q9](../../../07-questions/q9-cursor-headless-runs.md): how agents are started with Cursor / Grok Build. [Q10](../../../07-questions/q10-hooks-on-windows.md): the hooks on Windows.

---

⬅️ [REQ-T13-08 The whole AI tool folder is set up by the engine](req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-10 Every harness command is a skill of each AI coding tool](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
