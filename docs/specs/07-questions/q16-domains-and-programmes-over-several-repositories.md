🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q16 Domains and programmes over several repositories

# ❓ Q16 Domains and programmes over several repositories

**Status:** ❓ open

## ❓ Question

Does Harness-Scaffold name bounded contexts (domains) in the specifications, and run one programme across several repositories, each with its own `harness.yaml`, and if so when?

## 💭 Why it matters

A large product is often several repositories and several teams. BMAD is rated as serving several teams and polyrepos, and Harness-Scaffold is not ([D46](../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md), addition 20). The feature is large: a roadmap, a ticket graph and a board that span repositories change the start rule and the board. Nothing before 1.0 depends on the answer.

## ⚖️ Options

- **After 1.0 (Proposed):** the head-to-head does not need it, and the single-repository engine is proved first.
- **Never:** one harness per repository, with the teams coordinating outside it.
- **Before 1.0:** a programme layer in V2, which delays 1.0.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬅️ [Q15 Syntax-tree engine of structural rules](q15-syntax-tree-engine-of-structural-rules.md) · ⬆️ [Up](README.md) · ➡️ [Q17 The open, multi-provider coding agent of the sixth adapter](q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md)
