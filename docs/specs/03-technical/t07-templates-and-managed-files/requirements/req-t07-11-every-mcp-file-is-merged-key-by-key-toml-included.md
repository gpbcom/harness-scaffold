🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-11 Every MCP file is merged key by key, TOML included

# 📌 REQ-T07-11 Every MCP file is merged key by key, TOML included

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every adapter must merge each file that holds the tool's MCP servers or its settings key by key with the team's own keys, as [REQ-T13-03](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md) does for Claude Code's settings, and the managed files engine must treat TOML as a structured format beside JSON and YAML, so that a team keeps its MCP servers and its own settings on every AI coding tool, at every upgrade ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

Claude Code's `.mcp.json`, Gemini CLI's `.gemini/settings.json` and OpenCode's `opencode.json` are merged key by key. Codex's `.codex/config.toml`, Cursor's `.cursor/mcp.json`, Antigravity CLI's `.agents/mcp_config.json` and Grok Build's `.grok/config.toml` are managed whole, so a project on those tools loses its MCP servers at the first upgrade unless it puts them in an override. An override of a TOML file then replaces it whole, since [I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) merges only JSON and YAML key by key. [REQ-T13-09](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) lists the MCP surface of each tool but not how the team's part survives.

## ☑️ Acceptance criteria

1. Given each adapter, when its key-managed paths are listed, then they hold every file of the MCP row of [REQ-T13-09](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) and every settings file the tool shares with the team: `.mcp.json` and `.claude/settings.json`; `.codex/config.toml`; `.gemini/settings.json`; `.agents/mcp_config.json`; `.cursor/mcp.json` and `.grok/config.toml`; `opencode.json`. A tool whose file the documentation does not let the engine merge is a reported lack ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
2. Given a project whose `.codex/config.toml` holds a team's `[mcp_servers.<name>]` table and a team key, when `hscaffold upgrade` runs twice, then both stay with their values, the harness's keys are written once, and the second run changes nothing.
3. Given a TOML file merged key by key, when it is written, then the team's keys keep their order and their comments (Proposed), and the file is still valid TOML read back by the tool's own parser in the contract test.
4. Given the manifest, when it is read, then it lists each key-managed file with the harness's keys and their hash, not the whole file ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)), and the drift check fails only when a harness key was changed, naming the key.
5. Given a team key that sets a harness key to another value (`sandbox_mode`, `approval_policy`, a hook, a deny entry), when the merge runs, then the harness's value is written, the drift check names the key, and the team's value is kept only through an override, as for Claude Code's settings today.
6. Given an override of a TOML target that begins with the `extend` header of [I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md), when it is applied, then it is merged key by key, tables merged and arrays appended, as for JSON and YAML.
7. Given `hscaffold uninstall`, when it runs, then it removes only the harness's keys of each of these files and keeps the file when the team's keys remain ([BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)).
8. Given a project whose MCP file the engine managed whole before this requirement, when it upgrades, then the preview shows the switch to key by key and changes no byte the harness did not write.

## 📊 Measure

MCP servers and team keys lost by an upgrade, on any of the seven tools: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md).

## 🧪 Tests

For each adapter, a sample project whose MCP and settings files hold a team server, a team key and a comment: upgraded twice, uninstalled, and read back by the tool's parser where the contract test has it; a team value set on a harness key fails the drift check by name; an `extend` override of a TOML file merged. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T07-10 Team-owned files are never rewritten and never drift](req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-12 The lessons page is written only by its command, each lesson closed with its proof](req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md)
