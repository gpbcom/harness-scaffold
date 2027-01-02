🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D34 A bootstrap harness copied from the source project's

# 📜 D34 A bootstrap harness copied from the source project's

**Status:** ✅ decided by Claude on 2026-12-03, the owner having left the choice to it

## 🗺️ Context

[Q3](../../07-questions/q3-bootstrap-before-the-engine-builds-itself.md) asked which harness builds Harness-Scaffold before its own engine can run its tickets: the tickets need plan, run, checks and review from P0, but the engine only orchestrates from P5.

## ⚖️ Options

- A copy of the source project's harness adapted to this repository in P0, replaced by the engine itself once P5 is done.
- The source project's harness run from the source project's checkout against this repository.
- Manual work until P5.

## 🔑 Choice

A copy of the source project's harness adapted to this repository in P0 (ticket T0.04): its rules, agents, skills, hooks and scripts, so that tickets are written, planned, run and reviewed from P1. Once P5 is done, the engine runs Harness-Scaffold's own tickets and the copy is removed, so the tool is built with itself.

## 🖋️ Decided by

Claude, on 2026-12-03: the owner answered Q3 with "Don't care about that", leaving the choice to Claude, which took the proposed option.

## 🌱 Consequences

- T0.04 of [P0](../../00-vision/roadmap/phases/01-p0-foundations.md) delivers the copy; the risk of P0 that waited for Q3 is closed.
- The copy follows the source project's `AGENT.md` like the engine ([D21](../vision/d21-own-rules-are-simpleerp-s-agent-md.md)), and is removed once P5 is done, with no redundant code left.

## 🔗 Related

[D4](../vision/d4-new-github-repository.md), [D13](d13-engine-orchestrator.md), [the roadmap](../../00-vision/roadmap/README.md)

---

⬅️ [D19 Credentials in the OS keyring, overridden by environment variables](d19-os-keyring-and-environment-variables.md) · ⬆️ [Up](README.md) · ➡️ [D35 AI tool settings and hooks are managed files, specified as T13](d35-ai-tool-settings-and-hooks-are-managed-files.md)
