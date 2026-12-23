🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-12 The done check writes one verdict file

# 📌 REQ-T06-12 The done check writes one verdict file

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The done check must write its whole verdict to one file, read in pages, and every failure must be routed from that file and not from the printed output.

## 💭 Why

A verdict printed on the screen is cut when it is long, and a failure the person or the router never sees is lost ([REQ-T06-03](../../../03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).

## ☑️ Acceptance criteria

1. Given a done check, when it ends, then one verdict file (Proposed: `verdict.json` in the ticket's run folder) holds each check's name, command, exit code, status and the path of its full output.
2. Given a long verdict, when it is read, then it is read in pages (an offset and a size), and a page never cuts a check in two.
3. Given a failure, when it is routed, then it is routed from the file ([REQ-T06-10](../../../03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)), and the same file gives the same routes when read again ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
4. Given a check that is skipped or that times out, when the verdict is written, then it appears with that status and never as a pass.
5. Given a ticket's done check, when it passes, then its exit code and its result are those of today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Failures of a done check missing from the verdict file: 0. Verdicts decided from truncated output: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

A done check on a sample project with many failing checks, a skipped one and a timeout, read in pages, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.24).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-11 An agent that ends without its result is retried once](req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-13 The progress report tells every agent state apart](req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
