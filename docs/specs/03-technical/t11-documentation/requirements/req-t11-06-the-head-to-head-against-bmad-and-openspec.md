🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-06 The head-to-head against BMAD and OpenSpec

# 📌 REQ-T11-06 The head-to-head against BMAD and OpenSpec

**Status:** ✅ specified

## 🗣️ Statement

The project must keep a scripted head-to-head that takes the same two sample projects, one new and one existing, through BMAD, OpenSpec and Harness-Scaffold, re-scores the benchmark of 2026-12-03 on what is measured, and publishes the result with 1.0: it is the exit test of 1.0.

## 💭 Why

[D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): to beat the others in every aspect that can be built is a claim that needs a proof. The benchmark read the contenders' sources and never ran them, so no claim holds until a run says so. Community and maturity cannot be built and are tracked, not part of the exit test.

## ☑️ Acceptance criteria

1. Given the two sample projects and the scripts, when the head-to-head runs, then each contender is taken through the same steps, with its version recorded in the result.
2. Given the run, when it ends, then it measures tokens, time, the person's minutes, defects found after the merge and ambiguities found, for each contender.
3. Given the benchmark's matrices, when the result is written, then each criterion that can be built is re-scored on what was measured, and each one Harness-Scaffold does not win is listed as a gap with its next step.
4. Given a release of 1.0, when it is published, then the result is published with it (Proposed: `docs/head-to-head/`) and no page claims to beat a contender on a criterion the result does not show; the claim check covers every contender that the published benchmark of [REQ-T11-10](req-t11-10-the-published-benchmark.md) names (Proposed).
5. Given the scripts, when they run twice on the same versions, then the measures that do not depend on a model are the same, and those that do are reported with their spread.
6. Given community and maturity, when the result is written, then they are tracked beside it and not scored.
7. Given the cost of the paid runs, when the head-to-head runs, then its tokens and cost are reported ([REQ-T06-18](../../../03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).
8. Given the contenders, when the head-to-head runs, then one plain session of the same AI tool is one of them, measured on the same criteria ([REQ-T11-07](req-t11-07-a-replay-suite-and-a-plain-session-baseline.md)).

## 📊 Measure

Criteria of the benchmark that can be built and are not re-scored in the result: 0. Claims in the documentation with no row in the result: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T11 Documentation](../../../03-technical/t11-documentation/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

`tests/e2e/benchmark/` holds the scripts and the sample projects, run with stand-in agents in CI for the harness part, and in full with the real tools by the maintainer before 1.0 ([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.15).

## ❓ Open questions

None.

---

⬅️ [REQ-T11-05 Guides to write a language pack or an adapter](req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T11-07 A replay suite and a plain-session baseline](req-t11-07-a-replay-suite-and-a-plain-session-baseline.md)
