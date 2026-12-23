🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D15 Managed files plus overrides

# 📜 D15 Managed files plus overrides

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

When the engine is upgraded, the files it generated in each project must follow without losing the team's changes.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Managed plus overrides** | Generated files belong to the tool and `upgrade` rewrites them; teams customise through the configuration and an overrides folder; CI fails on a hand-edited file |
| Three-way merge | Free edits, conflicts at each upgrade |
| Init only | Never updated by the tool |

## 🔑 Choice

Generated files are managed by the tool and rewritten by `upgrade`, teams customise through the configuration and an overrides folder merged in, and a check fails CI when a managed file was edited by hand.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Every managed file is in a manifest with its hash ([T7](../../03-technical/t07-templates-and-managed-files/README.md)).

## 🔗 Related

[F3 Harness lifecycle](../../02-functional/f03-harness-lifecycle/README.md)

---

⬅️ [D14 The QA fleet is a module built with Harness-Scaffold](d14-qa-fleet-module-built-with-it.md) · ⬆️ [Up](README.md) · ➡️ [D22 One default toolchain per pack](d22-one-default-toolchain-per-pack.md)
