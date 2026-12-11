🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q14 Gemini CLI and Cursor changed in 2026

# ❓ Q14 Gemini CLI and Cursor changed in 2026

**Status:** ❓ open

## Question

Do the first-release adapters of [D7](../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md) still target Gemini CLI and Cursor, now that Google has replaced Gemini CLI for consumers with Antigravity CLI (`agy`) and Cursor has been renamed Grok Build?

## Why it matters

The research for the [benchmark](../../BENCHMARK.md) (2026-12-03) found that Google announced Antigravity CLI on 2026-05-19 and ended Gemini CLI's consumer service on 2026-06-18, Gemini CLI staying for enterprise Code Assist and paid API keys, and that Cursor's documentation now reads "Cursor is now Grok Build". D7 was decided on names that have moved since: an adapter built for the old tool could serve fewer teams than planned.

## Options

- **Keep the four adapters, adjusted: Gemini CLI kept for its enterprise users with an Antigravity CLI adapter added, and Cursor kept as Cursor / Grok Build (Proposed).** The headless mode of each is checked when its adapter ticket starts.
- Replace the Gemini CLI adapter with an Antigravity CLI adapter.
- Keep D7 as decided and revisit after the first release.

## Owner

The owner of Harness-Scaffold.

## Answer

Open.

---

⬅️ [Q13 Capture of native desktop applications](q13-capture-of-native-desktop-applications.md) · ⬆️ [Up](README.md) · ➡️ [Q15 Syntax-tree engine of structural rules](q15-syntax-tree-engine-of-structural-rules.md)
