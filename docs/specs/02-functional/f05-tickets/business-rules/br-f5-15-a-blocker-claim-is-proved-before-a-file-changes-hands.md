🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-15 A blocker claim is proved before a file changes hands

# 📏 BR-F5-15 A blocker claim is proved before a file changes hands

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A worker's claim that a file outside its task blocks it is proved before that file is sent to its owner or given to
the worker: the check the claim names runs once, on the ticket's tree and then with the blocked task's own change, and
a claim that check does not prove goes back to the worker. A file no task owns is given to a task only once its claim
is proved, never to a test-writer as a source file, never when the development branch has already fixed it, and a
blocked task is retried only once the owner of its blocking file is integrated.

## 💭 Why

[REQ-T06-10](../../../03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
sends each blocking file to its owner, and [BR-F5-03](br-f5-03-a-file-is-owned-by-one-task-per-wave.md) keeps a file to
one task. Neither says when a worker's word is enough. The bootstrap harness took it as enough and paid for it (TKT-19):
a worker's false claim on a file no task owned gave it the file and stopped the run (lesson L-135); a claim was checked
without the change that made its test fail, so a real block was refused (L-195); a check of a claim ran the whole suite
and was asked again (L-185); a worker was given a file the development branch had already fixed (L-186), a test-writer
a source file (L-187), and a blocked worker was retried before its blocker's owner was integrated (L-134).
[D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) carries the rule
into the engine.

## 🔎 Examples

| Case | Result |
|---|---|
| A worker claims a test of wave 1 blocks it, and that test fails on the ticket's tree | Proved: the test goes to its test-writer, then the worker is retried |
| The named test passes on the ticket's tree and fails with the blocked task's change applied | Proved: the change is what the test refuses, and the file goes to its owner |
| The named test passes on the ticket's tree and with the blocked task's change | Not proved: the claim goes back to the worker, with the output |
| A claim that names a whole suite, or no check | The engine runs the one test target the claim's file maps to, once, never the whole suite (Proposed) |
| The same claim made again in the same round | The result already recorded is used, and nothing runs again |
| A file no task owns, its claim proved | Given to the blocked task, recorded as the ticket's own file |
| A file no task owns, which the development branch has changed since the ticket started | Not given: the run stops and asks for the ticket to be rebuilt on the development branch, with no plan change |
| A source file claimed by a test-writer | Given to the coding task of the same fix when there is one; otherwise not given, and the run stops for a change of the plan the person approves |
| A blocker whose owner ran in the same wave and is not integrated yet | The blocked task waits until that owner is integrated |

## 📍 Applies to

- [📝 UC-F5-04](../use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-05](../use-cases/uc-f5-05-verify-a-ticket.md)
- [📝 UC-F5-06](../use-cases/uc-f5-06-review-a-ticket.md)
- [🗃️ E-F5-02](../data/e-f5-02-plan-and-task.md)
- [🗃️ E-F5-04](../data/e-f5-04-hand-off.md)
- [📏 BR-F5-03](br-f5-03-a-file-is-owned-by-one-task-per-wave.md)

## 🚧 Exceptions

A claim on a file of the same task, or on a file the task's plan entry already lists, needs no proof: it is no claim.
A person may give a file to a task by changing the plan and approving it
([BR-F5-01](br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).

## 🎛️ Configurable

No. The proof costs one run of one test target, and a file that changes hands on a worker's word alone is how runs
stopped.

## ❓ Open questions

None.

---

⬅️ [BR-F5-14 The plan check asks about what a plan seems to miss](br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-16 A ticket starts only in a checkout that holds its merged prerequisites](br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)
