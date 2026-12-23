🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q9 Cursor's headless runs

# ❓ Q9 Cursor's headless runs

**Status:** ❓ open

## ❓ Question

How does the orchestrator start agents with Cursor?

## 💭 Why it matters

Cursor is first an editor; its command-line agent is newer than Claude Code's and Codex's headless modes. Since Cursor was renamed Grok Build (2026-11-30), its command line is `grok`, whose `grok -p` runs headless with `--allow`, `--deny`, `--tools` and `--max-turns`, but documents no exit codes and no CI action (docs.grok.com/build, read on 2026-12-03).

## ⚖️ Options

- **Use Cursor's command-line agent when it is installed, with Cursor configured fully either way ([REQ-T13-09](../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)), and the missing agent reported (Proposed).**
- Rules only for Cursor in the first release.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬅️ [Q8 Pydantic in the engine](q8-pydantic-in-the-engine.md) · ⬆️ [Up](README.md) · ➡️ [Q10 Hooks on Windows](q10-hooks-on-windows.md)
