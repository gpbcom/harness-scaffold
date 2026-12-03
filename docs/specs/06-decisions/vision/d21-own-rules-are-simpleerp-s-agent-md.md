🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🎯 [Vision and project](README.md) › 📜 D21 Harness-Scaffold's own code follows SimpleERP's AGENT.md

# 📜 D21 Harness-Scaffold's own code follows SimpleERP's AGENT.md

**Status:** ✅ decided by the owner on 2026-12-03

## Context

The engine's own code needs coding rules.

## Options

| Option | Trade-off |
|---|---|
| **SimpleERP's AGENT.md** | One class per file, five files per folder, Google docstrings, banners, sync before async, typing and logging rules, `SE` exceptions, enforced by convention tests; the same rules its Python pack ships |
| Lighter rules | ruff, strict mypy and pytest only |

## Choice

The engine's own code follows SimpleERP's `AGENT.md`, enforced by convention tests.

## Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## Consequences

- The Python pack's rules are proven on the engine itself.

## Related

[T1 Engine core](../../03-technical/t01-engine-core/README.md)

---

⬅️ [D20 Specifications and roadmap first](d20-specifications-and-roadmap-first.md) · ⬆️ [Up](README.md) · ➡️ [D26 SimpleERP moves onto the engine](d26-simpleerp-moves-onto-the-engine.md)
