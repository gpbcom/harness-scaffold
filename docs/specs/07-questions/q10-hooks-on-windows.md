🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q10 Hooks on Windows

# ❓ Q10 Hooks on Windows

**Status:** ❓ open

## ❓ Question

In which language do the hooks run, so that they work in PowerShell and cmd as well as in POSIX shells?

## 💭 Why it matters

The source project's hooks are Python scripts called from Claude Code; shell scripts would not run on Windows.

## ⚖️ Options

- **Hooks call `hscaffold hook <name>`, so the frozen binary runs them on every platform (Proposed).**
- Python scripts, which need a Python on Windows.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬅️ [Q9 Cursor's headless runs](q9-cursor-headless-runs.md) · ⬆️ [Up](README.md) · ➡️ [Q11 Cost limits of agent runs](q11-cost-limits-of-agent-runs.md)
