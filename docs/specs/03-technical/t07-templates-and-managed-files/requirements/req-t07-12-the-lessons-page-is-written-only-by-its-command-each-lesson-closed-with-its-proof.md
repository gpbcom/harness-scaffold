🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-12 The lessons page is written only by its command, each lesson closed with its proof

# 📌 REQ-T07-12 The lessons page is written only by its command, each lesson closed with its proof

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every gap the harness of a project causes or lets through must be recorded the day it is met as one lesson of one
generated page, which only its command writes and checks: each lesson with an ID that never changes, what was seen,
what happened and its cause, and closed only with its fix, a test that exists and a rule whose enforcers list that test.

## 💭 Why

[UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md) closes a gap
with its fix, a test and a rule, and the efficiency report lists the gaps of a phase
([E-F7-03](../../../02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md)). Neither keeps the gaps
that are not closed yet, nor what happened, so a gap met twice is met as new. The bootstrap harness keeps them as
lessons, 168 so far, in one page that only `lessons.py` writes (TKT-22), after it once cited lessons that no page held
(lesson L-56). [D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
carries the page into the engine, as a generated document of [T7](../README.md).

## ☑️ Acceptance criteria

1. Given `hscaffold rule lesson add` (Proposed) with a title, what was seen, what happened and its cause, when it runs,
   then the page `docs/tickets/LESSONS.md` (Proposed path, `rules.lessons-file`) gets one lesson with the next free
   `L-<n>`, the day's date and the status open, in its summary table and its section.
2. Given `hscaffold rule lesson update <ID> --status closed` with a fix, when the lesson has no test, its test does not
   exist, or no rule lists that test among its enforcers ([E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)),
   then it exits 1 and changes nothing.
3. Given a lesson handled by a habit and no test, when it is updated, then its status is "worked around", never
   closed; a lesson that records expected behaviour is "by design".
4. Given `hscaffold rule check`, when the page was edited by hand into another shape, a lesson lacks a part, an ID is
   used twice, or a rule, a skill or an agent of the harness cites an `L-<n>` the page does not hold, then it fails and
   names each problem ([UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).
5. Given `hscaffold rule lesson list --open`, when it runs, then it prints the lessons not closed, which the efficiency
   report of the phase ranks ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).
6. Given the page, when it is written, then it takes its icons from the one list of
   [REQ-T07-09](req-t07-09-every-generated-document-takes-its-icons-from-one-list.md), and the same command run twice
   with the same input writes the same bytes.
7. Given a project with no lesson, when the harness is installed, then no page is written until the first lesson.

## 📊 Measure

Lessons the harness cites that the page does not hold: 0. Lessons closed without an existing test listed by a rule: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

A sample project: a lesson added, refused as closed with a missing test, closed with a test that a rule lists; a page
edited by hand, a duplicate ID and a citation of an unknown lesson, each caught by the check. The parity row of
`.claude/scripts/reports/lessons.py` turns `carried`. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T07-11 Every MCP file is merged key by key, TOML included](req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) · ⬆️ [Up](README.md)
