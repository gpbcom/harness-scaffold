🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 📦 [Distribution and documentation](README.md) › 📜 D17 Install channels

# 📜 D17 Install channels

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The tool must install easily on Windows, macOS and Linux; cx_Freeze binaries are attached to every release.

## ⚖️ Options

The owner could pick any of PyPI, a Homebrew tap, winget and Scoop, and install scripts.

## 🔑 Choice

`hscaffold` is distributed as cx_Freeze binaries on every GitHub release, on PyPI (`uv tool`, `pipx`), through a Homebrew tap, winget and Scoop, and by install scripts for shells and PowerShell.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- One release pipeline produces every channel ([T10](../../03-technical/t10-distribution/README.md)).
- Code signing is open: [Q4](../../07-questions/q4-code-signing-of-the-binaries.md).

## 🔗 Related

[T10 Distribution](../../03-technical/t10-distribution/README.md)

---

⬆️ [Up](README.md) · ➡️ [D18 MkDocs Material documentation site](d18-mkdocs-material-site.md)
