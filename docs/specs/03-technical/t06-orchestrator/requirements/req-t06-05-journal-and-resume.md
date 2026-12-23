🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-05 Journal and resume

# 📌 REQ-T06-05 Journal and resume

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must write a journal of each run as the run goes, and a run started again must skip the tasks the journal lists as integrated and start from the first wave with work left.

## 💭 Why

A run lasts minutes to hours and may be stopped by the person, a crash or a limit ([UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)). Without a journal the same work is paid twice. The journal also holds the facts of the efficiency report ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).

## ☑️ Acceptance criteria

1. Given a run, when each task starts, hands off and is integrated, then its state, its timestamps in UTC and its hand-off are written to `.git/hscaffold/<ID>/state.json` (Proposed, [E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)), atomically.
2. Given a run killed in wave 2, when the same command runs again, then wave 1 is not redone and the result equals that of an uninterrupted run.
3. Given a run that is finished, when the same command runs again, then nothing is done twice ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
4. Given the approved plan changed since the journal was written, when a run starts, then it is refused until the person approves the plan again.
5. Given the journal is unreadable, when a run starts, then the engine reports it, rebuilds the integrated tasks from the records of the Git directory where it can, and otherwise asks for the person's choice and writes nothing.
6. Given the journal changes, when `PROGRESS.md` is mirrored, then the events and timings are in the committed file and the journal itself is never committed.

## 📊 Measure

Tasks redone after a resume: 0. Journal writes that leave a half-written file after a kill: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

A test kills the stand-in run between two tasks, at each wave boundary, and starts it again; a test truncates the journal; a test edits the plan. On Windows, macOS and Linux (the atomic write uses a rename that replaces the file).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-04 Worktrees and hand-offs](req-t06-04-worktrees-and-hand-offs.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-06 Progress report every two minutes](req-t06-06-progress-report-every-two-minutes.md)
