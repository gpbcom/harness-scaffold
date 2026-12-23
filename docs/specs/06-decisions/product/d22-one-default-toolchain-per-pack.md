🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D22 One default toolchain per pack

# 📜 D22 One default toolchain per pack

**Status:** ✅ decided by the owner on 2026-12-03, superseded by [D39](d39-toolchain-chosen-per-pack-in-the-wizard.md) on 2026-12-08

## 🗺️ Context

A language has several package managers, linters and test runners.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **One default, alternatives later** | Python: uv, ruff, mypy, pytest. TypeScript: pnpm, Vite, ESLint, Prettier, Vitest, Playwright. The pack format allows variants |
| Choose in the wizard | Every choice in the first release, many more combinations to test |

## 🔑 Choice

Each language pack ships one default toolchain in the first release, and its format allows variants to be added later.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Variants are [REQ-T02-05](../../03-technical/t02-language-packs/README.md).
- Superseded on 2026-12-08 by [D39](d39-toolchain-chosen-per-pack-in-the-wizard.md): the wizard asks for the toolchain of each chosen pack, and the variants are built in the first release.

## 🔗 Related

[T2 Language packs](../../03-technical/t02-language-packs/README.md)

---

⬅️ [D15 Managed files plus overrides](d15-managed-files-plus-overrides.md) · ⬆️ [Up](README.md) · ➡️ [D24 Project or global scope for the AI coding tool](d24-project-or-global-scope.md)
