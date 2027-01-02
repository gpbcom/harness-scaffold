🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🎯 [Vision and project](README.md) › 📜 D2 Python, with rich and Typer

# 📜 D2 Python, with rich and Typer

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The tool needs a language for its engine and command line, a rich terminal and frozen binaries for every platform.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Python with rich and Typer** | Same language as `<project>_harness`, so its parts move rather than being rewritten; rich gives the prompts and progress bars; cx_Freeze builds the binaries; PyPI for teams with Python |
| Python with Textual | A full-screen terminal application with forms and panes; heavier, less scriptable |
| Go single binary | Native binaries with no freezing, but every part of `<project>_harness` rewritten |

## 🔑 Choice

The engine and its command line are written in Python, with rich for the terminal and Typer for the commands.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Binaries are frozen with cx_Freeze: [D17](../distribution/d17-install-channels.md).
- The minimum Python version for PyPI installs is open: [Q1](../../07-questions/q1-minimum-python-version.md).

## 🔗 Related

[T9 Terminal experience](../../03-technical/t09-terminal-experience/README.md), [T10 Distribution](../../03-technical/t10-distribution/README.md)

---

⬅️ [D1 An engine library plus generated configuration](d1-engine-plus-generated-configuration.md) · ⬆️ [Up](README.md) · ➡️ [D4 A new GitHub repository](d4-new-github-repository.md)
