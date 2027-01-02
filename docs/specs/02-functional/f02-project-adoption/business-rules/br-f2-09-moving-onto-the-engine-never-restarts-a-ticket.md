🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-09 Moving onto the engine never restarts a ticket

# 📏 BR-F2-09 Moving onto the engine never restarts a ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

A project that moves onto the engine keeps every open ticket at the step it had reached: no ticket has to be closed first, and none is planned, approved, built or reviewed again because of the move.

## 💭 Why

A large project always has open tickets, so a move that waits for none never happens, and a move that restarts them makes the team pay for it ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)). The approvals are a person's decisions on a plan: they stay valid while the plan means the same.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A ticket is planned and approved, and not started | It starts with the engine, with its plan and its approval |
| A ticket is running | Its run ends with the harness it started with, or the person stops it, and only then is the harness replaced |
| A ticket waits for the person's code review | Its uncommitted code stays as it is, and the engine commits it after the approval |
| The pages a plan links to move | The links are rewritten and the approval stays |
| The brief of a task would change in meaning | The carry-over is refused: an approval never covers a plan nobody read |
| A person wants to start a ticket during the switch | It waits for the switch to merge. Planning, approving and reviewing go on |
| A pull request is open | It merges as it is, and the names of the checks it needs still exist |

## 📍 Applies to

[UC-F2-09](../use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), [UC-F2-10](../use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), [UC-F5-03](../../f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [UC-F5-11](../../f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).

## 🚧 Exceptions

A ticket whose own purpose is a part of the harness that the move removes is listed, and the person closes or rewrites it.

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F2-08 Adoption marks the team's own files team-owned](br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md) · ⬆️ [Up](README.md) · ➡️ [BR-F2-10 An unknown harness or specification layout is read only through a profile the person confirmed](br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md)
