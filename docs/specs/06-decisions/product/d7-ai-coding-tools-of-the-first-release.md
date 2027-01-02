🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D7 AI coding tools of the first release

# 📜 D7 AI coding tools of the first release

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The harness must adapt to the AI coding tools a team uses, Claude Code and Codex first.

## ⚖️ Options

The owner could pick any of Claude Code, Codex, Gemini CLI and Cursor or others.

## 🔑 Choice

The first release generates a harness for Claude Code, Codex, Gemini CLI and Cursor, Claude Code and Codex first.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Four AI coding tool adapters in P1.
- What a tool lacks (hooks, headless runs) is degraded and reported ([REQ-T05-07](../../03-technical/t05-ai-coding-tool-adapters/README.md), [Q9](../../07-questions/q9-cursor-headless-runs.md)).
- The list grew after this decision: Antigravity CLI and Grok Build ([Q14](../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md)), then OpenCode, the sixth adapter ([Q17](../../07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md)). On 2027-01-02 the owner decided that every stage works with each supported tool, a capability a tool lacks reached another way wherever it can be ([D70](d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md), [REQ-T05-16](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)).

## 🔗 Related

[T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)

---

⬅️ [D6 Project-management tools of the first release](d6-project-management-tools-of-the-first-release.md) · ⬆️ [Up](README.md) · ➡️ [D9 Modules of the first release](d9-modules-of-the-first-release.md)
