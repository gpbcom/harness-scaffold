🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D10 `init` creates the harness and the project skeleton

# 📜 D10 `init` creates the harness and the project skeleton

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

An empty project needs more than the harness to start: its layout, toolchain and CI.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Harness and project skeleton** | The harness plus the skeleton of the chosen languages: layout, package manager, linters, test runner, CI, README, specifications folder |
| Harness only | The team creates the code layout itself |
| Pick per step | Each step accepted or skipped |

## 🔑 Choice

`hscaffold init` creates the harness and the project's skeleton for its languages.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Each language pack carries its skeleton ([T2](../../03-technical/t02-language-packs/README.md)).

## 🔗 Related

[F1 Project setup](../../02-functional/f01-project-setup/README.md)

---

⬅️ [D9 Modules of the first release](d9-modules-of-the-first-release.md) · ⬆️ [Up](README.md) · ➡️ [D11 `adopt` extracts the rules from four sources](d11-adopt-extracts-from-four-sources.md)
