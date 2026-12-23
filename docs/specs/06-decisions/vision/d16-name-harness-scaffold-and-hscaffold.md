🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🎯 [Vision and project](README.md) › 📜 D16 Name: harness-scaffold, command `hscaffold`

# 📜 D16 Name: harness-scaffold, command `hscaffold`

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The package and its command need names.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **harness-scaffold / `hscaffold`** | Clear and unlikely to clash |
| harness-scaffold / `hs` | Short, may clash with other tools |
| harness-scaffold / `harness` | Generic, likely to clash |

## 🔑 Choice

The package is `harness-scaffold` and its command `hscaffold` (`hscaffold init`, `hscaffold adopt`, `hscaffold upgrade`).

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Every channel installs the command `hscaffold`.

## 🔗 Related

[T1 Engine core](../../03-technical/t01-engine-core/README.md)

---

⬅️ [D8 Apache-2.0 licence](d8-apache-2-licence.md) · ⬆️ [Up](README.md) · ➡️ [D20 Specifications and roadmap first](d20-specifications-and-roadmap-first.md)
