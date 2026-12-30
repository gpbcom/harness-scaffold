# 🎫 T9.54: The watch and the progress report

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.54](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, eight harness improvements among them
- **Epic:** [E9.7 The bootstrap harness's improvements in the engine](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist

## 🔭 What it delivers

- A watch that follows each run until it really ends, as [REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) states.
- A progress source that reads the journal of a run into the report printed every two minutes, as [REQ-T06-06](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) states and the [parity checklist](../../technical/parity.md#the-checklist) finds missing.
- The record of a run stopped by hand, as [REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) states.
- The timer of the person's code review, as [UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md) states.
- The free inodes and the free space of the volume that holds a run's temporary folder: read by the machine meter, shown on the report's machine line, and holding new agents while that volume is nearly full, as [REQ-T06-06](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) and [REQ-T06-08](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) state, on the person's request of 2026-12-30.
- The rows of the parity checklist for this work turned from `failing` to `carried`, as the [roadmap row](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-29: The watch follows a run until it really ends](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md): "must never end a run's watch while an agent of it works".
- [📌 REQ-T06-06: Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md): "one line per agent and the machine's CPU and RAM".
- [📌 REQ-T06-08: Limits on agents, CPU and memory](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md): "must not start a new agent while a limit is reached", and "a running agent is never stopped for it".
- [📌 REQ-T06-13: The progress report tells every agent state apart](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): "when the person records it (`hscaffold ticket status --stopped`, Proposed), then the journal holds the stop".
- [📝 UC-F5-10: Follow the progress of the runs](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md): "`hscaffold ticket status` prints the same report once, for runs started in another terminal".
- [📝 UC-F5-07: Review the code and approve the push](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): "The person starts the review timer: `hscaffold ticket review <ID> --start`".
- [🗃️ E-F5-03: Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md): the journal the report reads, its events mirrored in `PROGRESS.md`.
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "the progress source, the review timer and the hand stop" are already required and built in P9.
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): the parity checklist whose rows the ticket turns to `carried`.

## 🏗️ Technical pages it builds on

- [✅ Parity checklist](../../technical/parity.md#the-checklist): the rows `TKT-9`, `progress-review`, `progress-stop` and `.claude/scripts/reports/progress.py` are `failing`.
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): the `ticket` commands, `review` and `status` among them, and the `--watch` option.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): "`command/` holds no logic: each command class calls a module", and `model/` and `tests/` mirror the code.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.

## 🖥️ Screens touched

- [🖥️ S-F5-01: Progress report](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-07, the progress report comes every 2 minutes.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): NFR-SEC-02, no report and no `PROGRESS.md` holds a secret or a typed value.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** a run whose journal has not changed for longer than `orchestrator.stall-after-s` (Proposed, default 1,200), **when** any of its agents is working, inside a long tool call included, **then** the watch goes on and the run is shown live, and only when no agent of the run works is it shown stalled, and the watch says so. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
2. **Given** a run stopped by hand and recorded, **when** it is resumed (a start or launch event after the stop in its journal), **then** the next report shows it running, and the stop counts only for the time before the resume. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md))
3. **Given** a run whose session process is gone and that has not ended, **when** the report is printed, **then** the run is shown stopped, never live, and its ticket stays open. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md))
4. **Given** a worktree, a branch or a file that disappears while the report reads it, **when** the report is printed, **then** that entry is left out with a warning, and the rest of the section is printed. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md))
5. **Given** a check of a pull request that was cancelled or timed out, **when** the report counts the checks, **then** it counts it as failed, never as passed or pending. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md))
6. **Given** a ticket's pull request that conflicts with the development branch, **when** the report is printed, **then** its line says it conflicts, whatever its checks say. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md))
7. **Given** `hscaffold ticket status --watch` (Proposed) on several runs, **when** every run has ended, been stopped or been merged, **then** the watch prints one last report and ends with exit code zero, and a run that failed makes it end with exit code one. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md))
8. **Given** a run that shows none of these cases, **when** a report is printed, **then** it is the report of REQ-T06-06, unchanged. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-06](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md))
9. **Given** the journal of a run, **when** `hscaffold ticket status` runs, **then** it prints once the same report as the one printed during the run, with one line per agent and the CPU and RAM. ([REQ-T06-06](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
10. **Given** a run stopped by hand, **when** the person records it (`hscaffold ticket status --stopped`, Proposed), **then** the journal holds the stop and the next report shows it. ([REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md))
11. **Given** a ticket awaiting code review, **when** the person runs `hscaffold ticket review <ID> --start` and then `--end`, **then** the review time is written in `docs/tickets/<ID>/PROGRESS.md`. ([UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md))
12. **Given** the built watch, progress source, review timer and hand stop, **when** the parity checklist is read, **then** the rows `TKT-9`, `progress-review`, `progress-stop` and `.claude/scripts/reports/progress.py` are `carried` and their `xfail` marks are removed. ([REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md))
13. **Given** a stand-in run whose one agent stays inside a tool call past the stall time, a run stopped, recorded and resumed, a killed session process, a worktree removed between two reads, and a pull request of a stand-in host with a cancelled check and one with a conflict, **when** the tests run on Windows, macOS and Linux, **then** they pass, with no healthy run whose watch ends before it and no report cut short by a source that changes under it. ([REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md))
14. **Given** the volume that holds a run's temporary folder, **when** the machine meter reads the machine, **then** the reading holds that volume's free and total inodes and its free and total bytes, read with `os.statvfs` through a reader that a test can replace, as the CPU and memory readers are, and each figure is `None` where the system cannot tell, as on Windows. ([REQ-T06-08](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md))
15. **Given** the free inodes or the free bytes of that volume below 10% of the volume's inodes or bytes, **when** a task is ready to start, **then** no new agent starts and the engine logs why, a running agent is never stopped for it, and agents start again once both are back at 10% or more. ([REQ-T06-08](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md))
16. **Given** a report printed during a run or once by `hscaffold ticket status`, **when** its machine line is built, **then** it shows the temporary folder's free inodes and free space beside the CPU and RAM, each marked with a warning while below 10%, and `not known` when the system cannot tell. ([REQ-T06-06](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))

## 🚫 Out of scope

- The machine throttle and the heavy checks, their parity rows included, see [T9.53](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- Re-runs after a material change and the plan checks, see [T9.55](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The new Git host operations of the pull request watch, see [T9.31](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The removal of the bootstrap harness, a step of its own outside [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- REQ-T06-29 is proposed: the key `orchestrator.stall-after-s`, its default 1,200 and the command `ticket status --watch` are Proposed, as is `ticket status --stopped` of REQ-T06-13. The ticket takes them as written.
- The roadmap row's paths are `engine/orchestrator/run/progress/`, `module/ticket/progress/`, `module/ticket/timing/` and their tests. The command classes, the configuration key, the models, the parity tests and `docs/technical/parity.md` are outside them. The plan lists each file it changes there.
- The parity tests look for commands with the options `--start` and `--end`, and `--run` and `--reason`. The specifications name `ticket review <ID> --start|--end` and `ticket status --stopped`, and do not name `--run` or `--reason`. The most conservative option is to keep the specified names and add `--run` and `--reason` as the options the hand stop takes.
- The parity row of `TKT-10`, "the overall time of a ticket and between its runs", is left out: no specification states that figure, and neither the roadmap row nor D63 names it.
- The row "the done, next and watch commands of a ticket" of `.claude/scripts/tickets/tickets.py` is left out: the roadmap row does not say which ticket carries it.
- Criteria 5 and 6 read what the Git host adapters already report. Neither the roadmap row nor REQ-T06-29 gives this ticket a change to an adapter.
- Criteria 14 to 16 are the person's request of 2026-12-30. That morning, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes: one pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, REQ-T06-31), but cannot see the room left on that folder's volume. REQ-T06-06 and REQ-T06-08 do not say it yet: a doc-writer task of the plan writes it in them, with that date, that request and these numbers.
- The threshold is 10% of the volume's inodes and 10% of its bytes, held as `ClassVar` constants `TEMP_FREE_INODES_PERCENT_MIN` and `TEMP_FREE_BYTES_PERCENT_MIN` of `MachineReading`, which the gate and the report both read, since `core/` may not import `engine/`. No key is added to `src/hscaffold/conf/app.yaml`, which another running ticket holds. The names end in `_MIN`, as AGENT.md names a bound.
- The volume read is the one of the folder that holds the ticket's worktrees (`WorktreeFolder.path`), in which every run's scratch folder sits. The nearest folder that exists is read when that one is not made yet. A meter built with no folder reads the system's temporary folder. The gates of the group run, the start rule and the board keep that default: their files are in the areas of T9.57 and of the board, not this ticket's.
- A volume that reports no inodes (a total of 0, as btrfs does) has its inode figures `not known`, never counted as full.
- The change touches files outside the roadmap row's paths: `src/hscaffold/engine/orchestrator/limit/machine/meter.py`, `src/hscaffold/engine/orchestrator/limit/gate.py`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/`, `src/hscaffold/core/terminal/progress/report.py`, `src/hscaffold/module/ticket/run/run.py`, their tests, the two specification pages and `src/hscaffold/core/terminal/README.md`. The plan lists each file.
