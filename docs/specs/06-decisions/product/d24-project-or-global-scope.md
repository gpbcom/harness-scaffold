🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D24 Project or global scope for the AI coding tool

# 📜 D24 Project or global scope for the AI coding tool

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

Claude Code and Gemini CLI read their files from the repository and from the user's own folder.

## ⚖️ Options

The owner asked, after the interview, that the setup for Claude Code or Gemini can be done for the project or globally.

## 🔑 Choice

Each AI coding tool adapter supports a project scope, in the repository and shared by the team, and a global scope, in the user's own configuration (`~/.claude/`, `~/.gemini/`); what only makes sense in one repository always stays in the project, and a project file wins over the global one of the same name.

## 🖋️ Decided by

The owner, after the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- `upgrade` and `uninstall` act on the scope they are given.
- Each adapter declares the scopes it supports.

## 🔗 Related

[T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)

---

⬅️ [D22 One default toolchain per pack](d22-one-default-toolchain-per-pack.md) · ⬆️ [Up](README.md) · ➡️ [D25 Specification templates adapted to a developer tool](d25-spec-templates-adapted-to-a-developer-tool.md)
