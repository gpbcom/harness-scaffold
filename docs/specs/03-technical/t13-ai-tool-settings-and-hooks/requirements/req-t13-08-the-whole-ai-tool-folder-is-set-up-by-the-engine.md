🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-08 The whole AI tool folder is set up by the engine

# 📌 REQ-T13-08 The whole AI tool folder is set up by the engine

**Status:** ✅ specified

## 🗣️ Statement

The engine must set up the whole folder of each AI coding tool, `.claude/` for Claude Code, and keep it up to date: after `hscaffold init`, or `hscaffold adopt` then `hscaffold upgrade`, every file in it is a managed file of the manifest, with the team's overrides merged in, a team-owned file ([REQ-T07-10](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)), or one of the exceptions listed below, and nothing in it is written by hand. The same holds for `.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/` and `.opencode/` where their tool is chosen.

| What the source project's `.claude/` holds | What sets it up in Harness-Scaffold |
|---|---|
| `agents/` (13 agents) | The adapter, from the agent templates and their tiers ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)) |
| `skills/` with their templates and scripts | The adapter, from the skill templates of the modules that are on; a script becomes a one-line call to `hscaffold` |
| `rules/tickets.md`, `rules/enforcement.json` | The rules module, rendered for the tool ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) |
| `settings.json` | The managed keys of [REQ-T13-03](req-t13-03-the-settings-file-is-managed-key-by-key.md): hooks, permissions, environment, worktree base, status line |
| `ci/settings.json` | [REQ-T13-05](req-t13-05-settings-of-the-agents-in-ci.md) |
| `hooks/` with `formatters.json` and `layer-checks.json` | The hook catalogue of [REQ-T13-01](req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), and the formatters and layer checks of the language packs: no hook script is left in the folder |
| `harness.json`, `github.json`, `roles.json` | `harness.yaml` ([I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)), outside the tool's folder |
| `scripts/` and `workflows/` | The engine and its orchestrator; where a path must stay stable, a generated one-line call to `hscaffold` |
| `settings.local.json` | Exception: the person's own, never written, ignored by Git ([REQ-T13-04](req-t13-04-personal-settings-are-never-written-into-the-project.md)) |
| `worktrees/` | Exception: the orchestrator's working copies while a run lasts, ignored by Git |

## 💭 Why

The owner asked that, in the end, Harness-Scaffold sets up `.claude/` entirely. A folder that is only partly generated leaves files that nobody upgrades and that drift from the engine, which is the state the source project's harness is in today: 1,316 files written by hand or by its own scripts.

## ☑️ Acceptance criteria

1. Given a new Python and TypeScript project with every module on, when `hscaffold init` runs with Claude Code at project scope, then every file under `.claude/` is in the manifest or is an exception of the table above.
2. Given the source project at the end of P10, when `hscaffold doctor` runs, then it lists no file of `.claude/` that is neither managed nor an exception, and the harness works with nothing else in the folder.
3. Given a file added by hand under `.claude/`, when the drift check runs in CI, then it fails and names the file, and the team keeps it by marking it team-owned ([REQ-T07-10](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)) or, when it changes a managed file, by moving it into the overrides folder ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
4. Given `hscaffold uninstall`, when it runs, then `.claude/` holds only the exceptions, the team-owned files and the team's own keys of the settings file ([BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)).
5. Given Codex, Gemini CLI, Antigravity CLI, Cursor with Grok Build or OpenCode chosen, when the harness is installed, then the same holds for its folder, and what the tool has no place for is kept another way or is a reported lack ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), [REQ-T05-16](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)).

## 📊 Measure

Files of `.claude/` that are neither managed, team-owned nor an exception, on a new project and on the source project after P10: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md).

## 🧪 Tests

A generated sample project checked file by file against its manifest; a planted unmanaged file caught by the drift check; the source project's `.claude/` checked by `hscaffold doctor` in P10.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-07 Settings and hooks are checked](req-t13-07-settings-and-hooks-are-checked.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-09 Every chosen AI coding tool is configured fully](req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
