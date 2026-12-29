🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-29 The watch follows a run until it really ends

# 📌 REQ-T06-29 The watch follows a run until it really ends

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The watch that prints the progress report every two minutes must follow each run until the run really ends: it must
never end a run's watch while an agent of it works, must read a run resumed after a hand stop as running again, a run
whose session died as stopped, and a cancelled check as failed, and must print its report even when one of its sources
changes under it.

## 💭 Why

The person follows a run only through the report ([REQ-T06-06](req-t06-06-progress-report-every-two-minutes.md),
[UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)), and
[REQ-T06-13](req-t06-13-the-progress-report-tells-every-agent-state-apart.md) says how each state is shown. The
bootstrap harness learnt how the watch itself goes wrong (TKT-9): it stopped a healthy run as stalled when one agent sat
inside a long tool call and wrote nothing for 20 minutes (lesson L-197); a run resumed after a hand stop still read as
stopped (L-194); a run whose session process had died stayed live (L-66); a worktree removed while the report read it
dropped the whole section (L-138); a cancelled check was counted nowhere, so a pull request that could not merge looked
green (L-143); and a pull request that conflicted with the development branch showed every check passed (L-110).
[D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) carries these
into the engine.

## ☑️ Acceptance criteria

1. Given a run whose journal has not changed for longer than `orchestrator.stall-after-s` (Proposed, default 1,200),
   when any of its agents is working, inside a long tool call included, then the watch goes on and the run is shown
   live; only when no agent of the run works is it shown stalled, and the watch says so.
2. Given a run stopped by hand and recorded, when it is resumed (a start or launch event after the stop in its
   journal), then the next report shows it running, and the stop counts only for the time before the resume.
3. Given a run whose session process is gone and that has not ended, when the report is printed, then the run is shown
   stopped, never live, and its ticket stays open.
4. Given a worktree, a branch or a file that disappears while the report reads it, when the report is printed, then
   that entry is left out with a warning, and the rest of the section is printed.
5. Given a check of a pull request that was cancelled or timed out, when the report counts the checks, then it counts
   it as failed, never as passed or pending.
6. Given a ticket's pull request that conflicts with the development branch, when the report is printed, then its line
   says it conflicts, whatever its checks say.
7. Given `hscaffold ticket status --watch` (Proposed) on several runs, when every run has ended, been stopped or been
   merged, then the watch prints one last report and ends with exit code zero, and a run that failed makes it end with
   exit code one.
8. Given a run that shows none of these cases, when a report is printed, then it is the one of
   [REQ-T06-06](req-t06-06-progress-report-every-two-minutes.md), unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Healthy runs whose watch ends before them, over a stand-in run with one tool call of 30 minutes: 0. Reports cut short
by a source that changes under them: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md).

## 🧪 Tests

A stand-in run whose one agent stays inside a tool call past the stall time; a run stopped, recorded and resumed; a
session process killed; a worktree removed between two reads; a pull request of a stand-in host with a cancelled check
and one with a conflict. The parity rows of TKT-9 and `.claude/scripts/reports/progress.py` turn `carried`. On Windows,
macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-28 Running agents and starts per minute are capped across every session of the machine](req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-30 Only a material change of an approved task runs it again](req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md)
