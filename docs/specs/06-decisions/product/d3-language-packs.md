🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D3 Language packs

# 📜 D3 Language packs

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The skills, rules and agents must adapt to the languages a team works with: Python and JavaScript/TypeScript first, Go and Rust easily later.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Language packs** | One pluggable pack per language holds everything the harness knows of it; a project picks the packs it needs |
| A language set per project | Languages declared per project, their rules combined by the engine |
| Both | Pluggable packs, and several combined in one project |

## 🔑 Choice

Everything the harness knows of one language is a pluggable language pack.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- A new language never changes the engine.
- Several packs in one repository (the source project mixes Python and TypeScript) is proposed in [REQ-T02-04](../../03-technical/t02-language-packs/README.md) and asked in [Q7](../../07-questions/q7-several-language-packs-in-one-project.md).

## 🔗 Related

[T2 Language packs](../../03-technical/t02-language-packs/README.md)

---

⬆️ [Up](README.md) · ➡️ [D5 Git hosts of the first release](d5-git-hosts-of-the-first-release.md)
