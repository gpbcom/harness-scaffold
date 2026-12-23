🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-11 An agent that ends without its result is retried once

# 📌 REQ-T06-11 An agent that ends without its result is retried once

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must retry once an agent that ends without its result, carrying the work it had done, name the cause (out of context or turn limit), and keep the last worktree of each task that is not integrated yet.

## 💭 Why

An agent that runs out of context or turns ends with nothing to read, and a run that stops there loses its whole round ([I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) already has one retry for an unreadable answer). Keeping the last worktree lets the retry, or the person, start from what was done ([REQ-T06-04](../../../03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md)).

## ☑️ Acceptance criteria

1. Given an agent that ends with no result, when the orchestrator notices, then it starts the same task once more with its earlier work (its worktree's changes and its notes) in the brief.
2. Given a retry or a stop, when it is reported, then the cause is named: out of context, or the turn limit ([REQ-T06-13](../../../03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)).
3. Given the retry also ends with no result, when the task is closed, then it is `failed` and never read as a pass ([I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).
4. Given a run that ends, when its worktrees are cleaned, then the last worktree of each task not integrated is kept and listed, and removed when the task is integrated or when the person prunes it (Proposed).
5. Given a task whose agent finishes with its result, when the run goes on, then there is no retry, as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Agents retried more than once: 0. Tasks not integrated whose last worktree is lost: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

A stand-in agent that ends without a result for each cause, once and twice, and a cleanup test, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.24).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-10 Blocking findings reach the owners of their files](req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-12 The done check writes one verdict file](req-t06-12-the-done-check-writes-one-verdict-file.md)
