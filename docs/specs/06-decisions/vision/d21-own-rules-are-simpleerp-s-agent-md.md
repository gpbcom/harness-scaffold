🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🎯 [Vision and project](README.md) › 📜 D21 Harness-Scaffold's own code follows the source project's AGENT.md

# 📜 D21 Harness-Scaffold's own code follows the source project's AGENT.md

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The engine's own code needs coding rules.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **The source project's AGENT.md** | One class per file, five files per folder, Google docstrings, banners, sync before async, typing and logging rules, `SE` exceptions, enforced by convention tests; the same rules its Python pack ships |
| Lighter rules | ruff, strict mypy and pytest only |

## 🔑 Choice

The engine's own code follows the source project's `AGENT.md`, enforced by convention tests.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- The Python pack's rules are proven on the engine itself.
- The owner decided on 2026-12-03 that the coding rules (`AGENT.md`, `CLAUDE.md` and the others) are copied from the project the engine was extracted from, not rewritten: `AGENT.md` is a copy, verbatim but for the source project's name, which no page names before P10 ([D70](../product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)), with one section at its top for what differs here (T0.02), and `CLAUDE.md`, `.claude/` and the rest come with the bootstrap harness of T0.04 ([D34](../technical/d34-bootstrap-harness-copied-from-simpleerp.md)).

## 🔗 Related

[T1 Engine core](../../03-technical/t01-engine-core/README.md)

---

⬅️ [D20 Specifications and roadmap first](d20-specifications-and-roadmap-first.md) · ⬆️ [Up](README.md) · ➡️ [D26 The source project moves onto the engine](d26-simpleerp-moves-onto-the-engine.md)
