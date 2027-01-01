🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › 🕸️ T6 Orchestrator

# ⚙️ T6 Orchestrator

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P5 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

The engine runs the task graph itself (D13): waves with file ownership, worker agents started through the AI coding tool adapter in their own worktrees, hand-offs integrated, the fixed commands run by the engine directly rather than by an agent, a journal that lets a stopped run resume, a progress report every two minutes with CPU and RAM, and the timings, tokens and costs of each run, within the machine's limits. It runs versioned workflow packs ([REQ-T06-14](../../03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)), routes each finding to the owner of its files ([REQ-T06-10](../../03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)), and tells every agent state apart ([REQ-T06-13](../../03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)). It reuses a passing verdict in the push run ([REQ-T06-32](requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md)), verifies only what a fix changed between full runs ([REQ-T06-34](requirements/req-t06-34-between-full-runs-only-what-a-fix-changed-is-verified.md)), measures its queues ([REQ-T06-33](requirements/req-t06-33-the-queues-of-a-run-are-measured.md)) and has each plan own the files its tasks need ([REQ-T06-35](requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)).

## 🔗 Used by

[F5 Tickets](../../02-functional/f05-tickets/README.md), [F2 Project adoption](../../02-functional/f02-project-adoption/README.md), [F4 Specifications](../../02-functional/f04-specifications/README.md), [F8 QA persona fleet](../../02-functional/f08-qa-persona-fleet/README.md)

## 📜 Decisions

[D13](../../06-decisions/technical/d13-engine-orchestrator.md), [D41](../../06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D43](../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D48](../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md), [D52](../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md), [D59](../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), [D67](../../06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), [D68](../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | 🔄 |
| 🔌 |  | [Interfaces](interfaces/README.md) | ✅ |

---

⬅️ [T5 AI coding tool adapters](../t05-ai-coding-tool-adapters/README.md) · ⬆️ [Up](../README.md) · ➡️ [T7 Templates and managed files](../t07-templates-and-managed-files/README.md)
