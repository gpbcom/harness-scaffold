🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-12 The roadmap's parallel plan, calibrated from the time measured

# 📌 REQ-T04-12 The roadmap's parallel plan, calibrated from the time measured

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet: `board.calibration-min-tickets`.

## 🗣️ Statement

The engine must build, from the roadmap's phase pages and its ticket graph alone, the parallel plan of the roadmap
(which tickets can run at the same time, in lanes, and its Gantt charts), check that the written plan is up to date,
calibrate the hours of each ticket size from the agent time measured on a finished phase, and list the pilot tickets of
a phase, with or without a project-management tool.

## 💭 Why

A team that runs as many tickets at once as allowed ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md))
needs to see what can run together and when a phase may end, and a plan made from estimates drifts from what the
agents really take. The bootstrap harness builds this plan from the ticket graph (`roadmap_gantt.py build`, `check`,
`calibrate` and `pilots`, TKT-20), and the pilots it lists are the rehearsal of
[BR-F5-17](../../../02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md).
The engine reads the same roadmap ([REQ-T04-06](req-t04-06-no-tool-the-roadmap-in-files-only.md) keeps it in files when
there is no tool) but builds no plan. [D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
carries it into the engine.

## ☑️ Acceptance criteria

1. Given the phase pages and the ticket graph (each ticket's prerequisites, areas, size and the external items its
   acceptance waits for, the hours of each size, and the scenarios with their lanes), when
   `hscaffold board gantt` (Proposed) runs, then it writes the plan page between its markers and the Gantt charts
   beside the ticket graph, and nothing else.
2. Given a scenario of K lanes, when the schedule is built, then a ticket starts once every ticket it needs is merged
   and no open ticket shares one of its areas, holds its lane until it is merged, one person reviews the tickets one
   after another, and the ticket with the most work after it goes first.
3. Given the tickets already merged on the development branch, when the schedule is built, then it starts on the day of
   the last one merged, and those tickets are drawn as done.
4. Given `--check`, when the written plan or charts differ from what the roadmap gives, then it prints one line per
   stale output and exits 1, and prints nothing otherwise.
5. Given `--calibrate P<n>`, when a size has at least `board.calibration-min-tickets` (Proposed, default 3) tickets
   measured in that phase, then its agent hours become their median; a size with fewer keeps its estimate times the
   phase's ratio of measured to estimated hours; the table is printed, and written into the ticket graph only with
   `--write`.
6. Given `--pilots P<n>`, when the phase has kinds of area no earlier phase names, then it prints, for each kind, the
   ticket of that kind with the fewest prerequisites in the phase, and `no pilot left` once each kind has a merged
   ticket.
7. Given a phase whose page or ticket graph is missing or mistyped, when the command runs, then it names the page or the
   key and exits 2, writing nothing.
8. Given the same roadmap and the same merged tickets, when the command runs twice, then the outputs are byte for byte
   the same ([REQ-T01-03](../../t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 📊 Measure

Stale outputs after `hscaffold board gantt` on a sample roadmap: 0. Difference between two runs on the same input:
0 bytes.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md),
[F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md) (the efficiency report reads the
same timings).

## 🧪 Tests

A sample roadmap of two phases, six tickets on three areas, two of them merged with measured times: the schedule of one
and of two lanes; a stale chart caught by `--check`; a calibration with three measured tickets of one size and one of
another; the pilots of a phase that opens a front end. The parity row of `.claude/scripts/reports/roadmap_gantt.py`
turns `carried`. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T04-11 Shortcut](req-t04-11-shortcut.md) · ⬆️ [Up](README.md)
