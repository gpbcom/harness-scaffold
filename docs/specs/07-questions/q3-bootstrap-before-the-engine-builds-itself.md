🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q3 How Harness-Scaffold is built before it can build itself

# ❓ Q3 How Harness-Scaffold is built before it can build itself

**Status:** ✅ answered on 2026-12-03

## ❓ Question

Which harness builds Harness-Scaffold before its own engine can run its tickets?

## 💭 Why it matters

Its tickets need plan, run, checks and review from P0, but the engine only orchestrates from P5.

## ⚖️ Options

- **A copy of the source project's harness adapted to this repository in P0 (Proposed),** replaced by the engine itself once P5 is done (dogfooding).
- The source project's harness run from the source project's checkout against this repository.
- Manual work until P5.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

The owner left the choice to Claude on 2026-12-03 ("Don't care about that"). The proposed option is taken: a copy of the source project's harness in P0, replaced by the engine once P5 is done ([D34](../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).

---

⬅️ [Q2 Dates and pace of the roadmap](q2-dates-and-pace-of-the-roadmap.md) · ⬆️ [Up](README.md) · ➡️ [Q4 Code signing of the binaries](q4-code-signing-of-the-binaries.md)
