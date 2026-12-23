🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 📦 [Distribution and documentation](README.md) › 📜 D18 MkDocs Material documentation site

# 📜 D18 MkDocs Material documentation site

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The tool needs a user manual and technical documentation.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **MkDocs Material site** | Markdown in `docs/`, a searchable site on GitHub Pages at each release, readable on GitHub too |
| Markdown in the repository only | No site |
| Sphinx and Read the Docs | API reference from docstrings, another host |

## 🔑 Choice

The user manual and the technical documentation are Markdown in `docs/`, published as a MkDocs Material site on GitHub Pages at each release.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- The site is built by the release pipeline.

## 🔗 Related

[T11 Documentation](../../03-technical/t11-documentation/README.md)

---

⬅️ [D17 Install channels](d17-install-channels.md) · ⬆️ [Up](README.md) · ➡️ [D23 The logo is provided by the owner](d23-logo-provided-by-the-owner.md)
