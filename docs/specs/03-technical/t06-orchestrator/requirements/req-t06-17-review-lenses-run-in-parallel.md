🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-17 Review lenses run in parallel

# 📌 REQ-T06-17 Review lenses run in parallel

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must run the review as parallel lenses (specifications, tests, security, performance, readability) set by the workflow pack, with findings that stay blocking or follow-up, the default being today's single review.

## 💭 Why

The benchmark of BMAD and OpenSpec (2026-12-03) found one reviewer where a rival has several lenses ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). TKT-12 keeps the review converging: only blocking findings are fixed and later rounds only confirm the fixes ([UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)).

## ☑️ Acceptance criteria

1. Given a pack that lists lenses, when the review step runs, then one read-only agent per lens runs in parallel, counted against `orchestrator.max-agents`.
2. Given a finding, when it is written, then it names its lens and is blocking or follow-up, and only blocking ones are fixed.
3. Given a second round, when it runs, then it only confirms the fixes of the first, and follow-ups never hold the merge.
4. Given the `default` pack, when a ticket is reviewed, then its lens list is the single review of today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
5. Given the reviewers' approval, when the person's review comes, then it still comes after, as [BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md) says.

## 📊 Measure

Lenses that edit a file: 0. Rounds after the first that raise a new blocking finding on code not touched by a fix: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

`tests/module/ticket/review/` runs lenses through stand-in agents, with findings of each kind and a second round, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.21).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-16 Agent kinds routed to several AI coding tools](req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-18 Each step records its provider, model, reasoning level and turns](req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
