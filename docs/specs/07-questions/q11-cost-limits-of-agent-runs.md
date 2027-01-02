🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q11 Cost limits of agent runs

# ❓ Q11 Cost limits of agent runs

**Status:** ✅ answered by the owner on 2026-12-08

## ❓ Question

Are there limits on the tokens or money a run, a ticket or a phase may spend, per AI coding tool?

## 💭 Why it matters

The orchestrator starts many agents at once; some tools bill per token, others per seat.

## ⚖️ Options

- **A per-run and per-ticket limit in `harness.yaml`, off by default, the run paused when it is reached (Proposed).**
- No limit: the tools' own limits apply.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

The owner answered on 2026-12-08, in `IDEAS.md`: "Cross sessions credit check to avoid overloading LLM provider APIs (and therefore HTTP 429 errors)", for both the engine's orchestrator and the bootstrap harness. The orchestrator keeps one credit check per provider, shared by every session of the machine ([D41](../06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [REQ-T06-09](../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)). The per-run and per-ticket cost limit proposed above is kept, off by default (Proposed).

---

⬅️ [Q10 Hooks on Windows](q10-hooks-on-windows.md) · ⬆️ [Up](README.md) · ➡️ [Q12 Relicensing the source project's harness code under Apache-2.0](q12-relicensing-simpleerp-s-harness-code.md)
