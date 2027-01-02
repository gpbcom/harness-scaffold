🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q12 Relicensing the source project's harness code under Apache-2.0

# ❓ Q12 Relicensing the source project's harness code under Apache-2.0

**Status:** ❓ open

## ❓ Question

May the code of the source project's harness (`<project>_harness`, its agents, skills, workflows and hooks), licensed under AGPL-3.0, be moved into Harness-Scaffold under Apache-2.0?

## 💭 Why it matters

D1 makes the engine from `<project>_harness`, and D2 chose Python so that its parts move rather than being rewritten; but code under AGPL-3.0 can only be released under Apache-2.0 by all its copyright holders.

## ⚖️ Options

- **The owner, as the copyright holder of the source project's harness, releases it under Apache-2.0 for Harness-Scaffold, after a check that no other contributor's code is in it (Proposed).**
- The engine is written anew from the specifications, with no code copied.
- The source project's harness is first dual-licensed in the project the engine was extracted from itself.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬅️ [Q11 Cost limits of agent runs](q11-cost-limits-of-agent-runs.md) · ⬆️ [Up](README.md) · ➡️ [Q13 Capture of native desktop applications](q13-capture-of-native-desktop-applications.md)
