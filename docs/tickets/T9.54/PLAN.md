# 🎫 T9.54: The watch and the progress report

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-29](../../specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)
- [📌 REQ-T06-06](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)
- [parity checklist](../../technical/parity.md#the-checklist)
- [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
- [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📌 REQ-T06-08](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)
- [📝 UC-F5-10: Follow the progress of the runs](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [🗃️ E-F5-03: Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [🖥️ S-F5-01: Progress report](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.54 builds the watch and the progress report from the run journal, in four layers. Model: journal events (`JournalEvent`, `JournalEventKind`, `RunJournal.events`), the state of a run (`RunStatus`, `RunWatchState`), the pull-request line (`PullRequestLine`) and the key `orchestrator.stall-after-s`. Engine: `JournalRecorder.record_event`, a reader that leaves out an entry that disappears while it is read (`ProgressEntryReader`), a session probe built on psutil (`SessionProbe`), the judge of a run (`RunTimeline`) and `JournalProgressSource`, the first engine `ProgressSource`. Also in the engine: the pull-request counter and its abstract source, and `ProgressWatch`, an AsyncRunnable built by `ProgressWatchFactory`. Module: `TicketStatus` (status once, `--watch`, the hand stop), `TicketReviewTimer` with `TicketProgressFile.moments`, and the launch and end events of `TicketRun`. Command: `ticket review --start|--end` and `ticket status [--watch] [--stopped --run --reason]`. Last: the parity rows turned to carried, and the READMEs. On the person's request of 2026-12-30, the machine meter also reads the free inodes and free bytes of the volume of the run's temporary folder (`MachineReading`, `MachineMeter`), the limit gate holds new agents while either is below 10 percent, the machine line of the report shows both, and the meters of `TicketRun` and `TicketStatus` read the volume of the worktrees. REQ-T06-06 and REQ-T06-08 are written to say so (K32 to K40). The first wave has 17 test-writer tasks, and each of the 17 implementer tasks pins the same interface as its tests. There are 6 doc-writer tasks. No task touches `frontend/`, `.graphify/` or `backend/models/importers.yaml`.

## 🧐 Assumptions

- REQ-T06-29 is proposed: the key `orchestrator.stall-after-s`, its default 1,200 and the command `ticket status --watch` are Proposed, as is `ticket status --stopped` of REQ-T06-13. The ticket takes them as written.
- The roadmap row's paths are `engine/orchestrator/run/progress/`, `module/ticket/progress/`, `module/ticket/timing/` and their tests. The command classes, the configuration key, the models, the parity tests and `docs/technical/parity.md` are outside them. The plan lists each file it changes there.
- The parity tests look for commands with the options `--start` and `--end`, and `--run` and `--reason`. The specifications name `ticket review <ID> --start|--end` and `ticket status --stopped`, and do not name `--run` or `--reason`. The most conservative option is to keep the specified names and add `--run` and `--reason` as the options the hand stop takes.
- The parity row of `TKT-10`, "the overall time of a ticket and between its runs", is left out: no specification states that figure, and neither the roadmap row nor D63 names it.
- The row "the done, next and watch commands of a ticket" of `.claude/scripts/tickets/tickets.py` is left out: the roadmap row does not say which ticket carries it.
- Criteria 5 and 6 read what the Git host adapters already report. Neither the roadmap row nor REQ-T06-29 gives this ticket a change to an adapter.
- REQ-T06-29 is proposed: the key `orchestrator.stall-after-s`, its default 1,200 and the command `ticket status --watch` are Proposed, as is `ticket status --stopped` of REQ-T06-13. The ticket takes them as written.
- The roadmap row's paths are `engine/orchestrator/run/progress/`, `module/ticket/progress/`, `module/ticket/timing/` and their tests. The command classes, the configuration key, the models, the parity tests and `docs/technical/parity.md` are outside them. The plan lists each file it changes there.
- The parity tests look for commands with the options `--start` and `--end`, and `--run` and `--reason`. The specifications name `ticket review <ID> --start|--end` and `ticket status --stopped`, and do not name `--run` or `--reason`. The most conservative option is to keep the specified names and add `--run` and `--reason` as the options the hand stop takes.
- The parity row of `TKT-10`, "the overall time of a ticket and between its runs", is left out: no specification states that figure, and neither the roadmap row nor D63 names it.
- The row "the done, next and watch commands of a ticket" of `.claude/scripts/tickets/tickets.py` is left out: the roadmap row does not say which ticket carries it.
- Criteria 5 and 6 read what the Git host adapters already report. Neither the roadmap row nor REQ-T06-29 gives this ticket a change to an adapter.
- S-F5-01 is a terminal screen and the ticket changes nothing in `frontend/`, so no Playwright task is planned (TKT-21 does not apply). The screen's states are covered by the engine and module tests.
- E-F5-03 lists the journal `events` (time, event, by, result) without fixing their shape. The plan adds `RunJournal.events` of `JournalEvent` with the keys `time`, `kind` (end, launch, start, stop), `by`, `reason` and `pid`. A journal without events is written byte for byte as before.
- The session process of a run is known by the pid of its last LAUNCH or START event, written by `TicketRun` with `os.getpid()`, and is probed with psutil, never with a signal. A journal with no such event cannot prove its session live, so its run is shown stopped (REQ-T06-29 criterion 3, the most conservative reading).
- An agent "works" when its task is `running` in the journal of a live session. The journal holds no per-agent rows, so the source sets no `last_row_at`, and an agent inside a long tool call is never shown silent (criterion 1). A run is stalled only when no task runs and `state.json` has not changed for `orchestrator.stall-after-s`. The watch goes on through a stall and says so.
- A run is ended when an END event follows its last launch, or when its session is gone and every task is integrated. It is failed when it ended with a task in state `failed`, and merged when `DoneTickets.merged()` lists its ticket. A journal that vanishes during the watch counts as over, with a warning.
- "The stop counts only for the time before the resume" is read as: the stopped time runs from each STOP event to the next LAUNCH or START event, and the elapsed time of the report leaves it out.
- The Git host adapters report checks (`CheckState`, with cancelled and timed out mapped to failure by the readers) but not whether a pull request conflicts. The plan adds `PullRequestLine.conflicts` and an abstract `PullRequestSource` that a stand-in host fills in the tests. `TicketStatus` takes no Git host by default: reading pull requests from a host is left to T9.31, the pull-request watch, and no adapter is changed.
- `hscaffold ticket status [REFS]` takes ticket IDs as refs. A group of tickets (epic or phase) is not resolved here. `--run` names the ticket whose run was stopped by hand, and `--reason` is optional, written as `no reason given` when left out.
- The review timer keeps its start and end as timed events of `PROGRESS.md` ("Code review started.", "Code review ended after HH:MM:SS (N s)."), since UC-F5-07 names that file for the review time. It refuses a second start while one runs, and an end with no start.
- Wiring the progress reporter into `hscaffold ticket run` itself is not in the roadmap row of T9.54 and is left out. `ticket status` uses the same `ProgressReporter` and printer, so its report is the one of REQ-T06-06.
- `src/hscaffold/conf/app.yaml` gets `orchestrator.stall-after-s` in its setup interview topic only if a test requires every orchestrator key to be listed there. Otherwise it is left unchanged.
- The READMEs of `src/hscaffold/`, `engine/`, `model/` and `module/` are containers with no project of their own and are left to the run. `engine/orchestrator/` and `model/engine/orchestrator/` hold no module of their own either, but their READMEs are given to a doc-writer task to be safe.
- K32 to K40 are the person's request of 2026-12-30, after `/tmp` (a tmpfs of 1,048,576 inodes) ran out of inodes between about 05:08 and 05:13, one pytest run's base temporary folder holding 407,750 files: no command of the session could start and a worker agent failed. REQ-T06-06 and REQ-T06-08 do not say it yet, so K40 writes it in them.
- The thresholds are `TEMP_FREE_INODES_PERCENT_MIN` and `TEMP_FREE_BYTES_PERCENT_MIN` (10.0) of `MachineReading`, read by the gate and by the report, since `core/` may not import `engine/`. Their names end in `_MIN`, as AGENT.md names a bound and as the `unit-names` convention test wants. No key is added to `src/hscaffold/conf/app.yaml`, which T9.39 holds.
- The default volume reader is `os.statvfs`, so the figures are `None` on Windows. A volume that reports a total of 0 inodes (btrfs) has its inodes `not known`. A figure not known never holds a start.
- The meter reads the nearest existing folder of the folder that holds the ticket's worktrees (`WorktreeFolder.path`), in which each run's scratch folder (`<worktree>.tmp/`) sits. A meter built with no folder reads `tempfile.gettempdir()`. The gates of the group run, the start rule and the board keep that default: their files are in the areas of T9.57 and of the board.
- K39 changes `run.py` after K25 and `status.py` after K24, in a later wave, so no file has two owners in one wave. K29 waits for K39 and moves to wave 8.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K32](#k32), [K33](#k33), [K34](#k34), [K35](#k35) | 8 of 17 |
| 2 | [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18), [K23](#k23), [K36](#k36) | 6 of 6 |
| 3 | [K17](#k17), [K19](#k19), [K21](#k21), [K30](#k30), [K37](#k37), [K38](#k38) | 6 of 6 |
| 4 | [K20](#k20), [K25](#k25), [K40](#k40) | 3 of 3 |
| 5 | [K22](#k22) | 1 of 1 |
| 6 | [K24](#k24), [K28](#k28) | 2 of 2 |
| 7 | [K26](#k26), [K39](#k39) | 2 of 2 |
| 8 | [K27](#k27), [K29](#k29), [K31](#k31) | 3 of 3 |
| 9 | [K41](#k41) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the journal event model and of RunJournal events | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K02](#k02) Tests of the run status and pull-request line models | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K03](#k03) Tests of the orchestrator.stall-after-s key | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K04](#k04) Tests of JournalRecorder.record_event | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K05](#k05) Tests of the entry reader and the session probe | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K06](#k06) Tests of RunTimeline, the judge of a run | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K07](#k07) Tests of JournalProgressSource | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K08](#k08) Tests of the pull-request counter and source | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K09](#k09) Tests of ProgressWatch and its factory | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K10](#k10) Tests of the review timer and of the event moments | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K11](#k11) Tests of TicketStatus: the status once, the watch and the hand stop | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K12](#k12) Tests of the launch and end events of a ticket run | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K13](#k13) Tests of the ticket review and ticket status commands, and the parity rows | 🧪 test-writer | none | [K26](#k26) |
| 1 | [K32](#k32) Tests of the temporary folder's volume in MachineReading and MachineMeter | 🧪 test-writer | none | [K36](#k36) |
| 1 | [K33](#k33) Tests of the gate's hold while the temporary folder's volume is nearly full | 🧪 test-writer | none | [K37](#k37) |
| 1 | [K34](#k34) Tests of the temporary folder's figures on the report's machine line | 🧪 test-writer | none | [K38](#k38) |
| 1 | [K35](#k35) Tests that a ticket run and ticket status read the volume of the worktrees | 🧪 test-writer | none | [K39](#k39) |
| 2 | [K14](#k14) Build the journal event model and RunJournal events | 🐍 implementer | [K01](#k01) | [K17](#k17), [K19](#k19), [K30](#k30) |
| 2 | [K15](#k15) Build the RunStatus and PullRequestLine models | 🐍 implementer | [K02](#k02) | [K19](#k19), [K21](#k21), [K30](#k30) |
| 2 | [K16](#k16) Add the orchestrator.stall-after-s key | 🐍 implementer | [K03](#k03) | [K30](#k30), [K20](#k20), [K22](#k22) |
| 2 | [K18](#k18) Build ProgressEntryReader and SessionProbe | 🐍 implementer | [K05](#k05) | [K20](#k20) |
| 2 | [K23](#k23) Build the review timer and TicketProgressFile.moments | 🐍 implementer | [K10](#k10) | [K26](#k26), [K29](#k29) |
| 2 | [K36](#k36) Read the temporary folder's volume in MachineReading and MachineMeter | 🐍 implementer | [K32](#k32) | [K30](#k30), [K37](#k37), [K38](#k38), [K40](#k40), [K28](#k28), [K39](#k39) |
| 3 | [K17](#k17) Record journal events in JournalRecorder | 🐍 implementer | [K04](#k04), [K14](#k14) | [K20](#k20), [K25](#k25), [K24](#k24), [K28](#k28) |
| 3 | [K19](#k19) Build RunTimeline, the judge of a run | 🐍 implementer | [K06](#k06), [K14](#k14), [K15](#k15) | [K20](#k20) |
| 3 | [K21](#k21) Build the pull-request counter and its abstract source | 🐍 implementer | [K08](#k08), [K15](#k15) | [K22](#k22) |
| 3 | [K30](#k30) Update the READMEs of the orchestrator models, model/core/config and conf/ | 📝 doc-writer | [K14](#k14), [K15](#k15), [K16](#k16), [K36](#k36) | none |
| 3 | [K37](#k37) Hold new agents while the temporary folder's volume is nearly full | 🐍 implementer | [K33](#k33), [K36](#k36) | [K40](#k40), [K28](#k28) |
| 3 | [K38](#k38) Show the temporary folder's free inodes and space on the machine line | 🐍 implementer | [K34](#k34), [K36](#k36) | [K40](#k40) |
| 4 | [K20](#k20) Build JournalProgressSource, the progress source of a run's journal | 🐍 implementer | [K07](#k07), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | [K22](#k22) |
| 4 | [K25](#k25) Record the launch and end events of a ticket run | 🐍 implementer | [K12](#k12), [K17](#k17) | [K39](#k39), [K29](#k29) |
| 4 | [K40](#k40) Write the temporary folder's volume into REQ-T06-06 and REQ-T06-08, and the README of core/terminal | 📝 doc-writer | [K36](#k36), [K37](#k37), [K38](#k38) | none |
| 5 | [K22](#k22) Build ProgressWatch and ProgressWatchFactory | 🐍 implementer | [K09](#k09), [K16](#k16), [K20](#k20), [K21](#k21) | [K24](#k24), [K28](#k28) |
| 6 | [K24](#k24) Build TicketStatus: the status once, the watch and the hand stop | 🐍 implementer | [K11](#k11), [K17](#k17), [K22](#k22) | [K26](#k26), [K39](#k39), [K29](#k29) |
| 6 | [K28](#k28) Update the README of engine/orchestrator | 📝 doc-writer | [K17](#k17), [K22](#k22), [K36](#k36), [K37](#k37) | none |
| 7 | [K26](#k26) Add the ticket review and ticket status sub-commands | 🐍 implementer | [K13](#k13), [K23](#k23), [K24](#k24) | [K27](#k27), [K31](#k31), [K41](#k41) |
| 7 | [K39](#k39) Point the meters of a ticket run and of ticket status at the volume of the worktrees | 🐍 implementer | [K24](#k24), [K25](#k25), [K35](#k35), [K36](#k36) | [K29](#k29) |
| 8 | [K27](#k27) Turn the four parity rows to carried | 📝 doc-writer | [K26](#k26) | [K41](#k41) |
| 8 | [K29](#k29) Update the README of module/ticket | 📝 doc-writer | [K23](#k23), [K24](#k24), [K25](#k25), [K39](#k39) | [K41](#k41) |
| 8 | [K31](#k31) Update the README of command/ | 📝 doc-writer | [K26](#k26) | [K41](#k41) |
| 9 | [K41](#k41) Document ticket review and ticket status in the user manual | 📝 doc-writer | [K26](#k26), [K27](#k27), [K29](#k29), [K31](#k31) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the journal event model and of RunJournal events"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the run status and pull-request line models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the orchestrator.stall-after-s key"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of JournalRecorder.record_event"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the entry reader and the session probe"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of RunTimeline, the judge of a run"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of JournalProgressSource"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the pull-request counter and source"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of ProgressWatch and its factory"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the review timer and of the event moments"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of TicketStatus: the status once, the watch and the hand stop"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests of the launch and end events of a ticket run"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests of the ticket review and ticket status commands, and the parity rows"]:::test_writer
    K32["K32 · 🧪 test-writer<br/>Tests of the temporary folder's volume in MachineReading and MachineMeter"]:::test_writer
    K33["K33 · 🧪 test-writer<br/>Tests of the gate's hold while the temporary folder's volume is nearly full"]:::test_writer
    K34["K34 · 🧪 test-writer<br/>Tests of the temporary folder's figures on the report's machine line"]:::test_writer
    K35["K35 · 🧪 test-writer<br/>Tests that a ticket run and ticket status read the volume of the worktrees"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Build the journal event model and RunJournal events"]:::implementer
    K15["K15 · 🐍 implementer<br/>Build the RunStatus and PullRequestLine models"]:::implementer
    K16["K16 · 🐍 implementer<br/>Add the orchestrator.stall-after-s key"]:::implementer
    K18["K18 · 🐍 implementer<br/>Build ProgressEntryReader and SessionProbe"]:::implementer
    K23["K23 · 🐍 implementer<br/>Build the review timer and TicketProgressFile.moments"]:::implementer
    K36["K36 · 🐍 implementer<br/>Read the temporary folder's volume in MachineReading and MachineMeter"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Record journal events in JournalRecorder"]:::implementer
    K19["K19 · 🐍 implementer<br/>Build RunTimeline, the judge of a run"]:::implementer
    K21["K21 · 🐍 implementer<br/>Build the pull-request counter and its abstract source"]:::implementer
    K30["K30 · 📝 doc-writer<br/>Update the READMEs of the orchestrator models, model/core/config and conf/"]:::doc_writer
    K37["K37 · 🐍 implementer<br/>Hold new agents while the temporary folder's volume is nearly full"]:::implementer
    K38["K38 · 🐍 implementer<br/>Show the temporary folder's free inodes and space on the machine line"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K20["K20 · 🐍 implementer<br/>Build JournalProgressSource, the progress source of a run's journal"]:::implementer
    K25["K25 · 🐍 implementer<br/>Record the launch and end events of a ticket run"]:::implementer
    K40["K40 · 📝 doc-writer<br/>Write the temporary folder's volume into REQ-T06-06 and REQ-T06-08, and the README of core/terminal"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K22["K22 · 🐍 implementer<br/>Build ProgressWatch and ProgressWatchFactory"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K24["K24 · 🐍 implementer<br/>Build TicketStatus: the status once, the watch and the hand stop"]:::implementer
    K28["K28 · 📝 doc-writer<br/>Update the README of engine/orchestrator"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K26["K26 · 🐍 implementer<br/>Add the ticket review and ticket status sub-commands"]:::implementer
    K39["K39 · 🐍 implementer<br/>Point the meters of a ticket run and of ticket status at the volume of the worktrees"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K27["K27 · 📝 doc-writer<br/>Turn the four parity rows to carried"]:::doc_writer
    K29["K29 · 📝 doc-writer<br/>Update the README of module/ticket"]:::doc_writer
    K31["K31 · 📝 doc-writer<br/>Update the README of command/"]:::doc_writer
  end
  subgraph W9["Wave 9"]
    direction TB
    K41["K41 · 📝 doc-writer<br/>Document ticket review and ticket status in the user manual"]:::doc_writer
  end
  K01 --> K14
  K02 --> K15
  K03 --> K16
  K05 --> K18
  K10 --> K23
  K32 --> K36
  K04 --> K17
  K14 --> K17
  K06 --> K19
  K14 --> K19
  K15 --> K19
  K08 --> K21
  K15 --> K21
  K14 --> K30
  K15 --> K30
  K16 --> K30
  K36 --> K30
  K33 --> K37
  K36 --> K37
  K34 --> K38
  K36 --> K38
  K07 --> K20
  K16 --> K20
  K17 --> K20
  K18 --> K20
  K19 --> K20
  K12 --> K25
  K17 --> K25
  K36 --> K40
  K37 --> K40
  K38 --> K40
  K09 --> K22
  K16 --> K22
  K20 --> K22
  K21 --> K22
  K11 --> K24
  K17 --> K24
  K22 --> K24
  K17 --> K28
  K22 --> K28
  K36 --> K28
  K37 --> K28
  K13 --> K26
  K23 --> K26
  K24 --> K26
  K24 --> K39
  K25 --> K39
  K35 --> K39
  K36 --> K39
  K26 --> K27
  K23 --> K29
  K24 --> K29
  K25 --> K29
  K39 --> K29
  K26 --> K31
  K26 --> K41
  K27 --> K41
  K29 --> K41
  K31 --> K41
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the journal event model and of RunJournal events

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/journal/event/test_event.py`
- `tests/model/engine/orchestrator/run/journal/event/test_enums.py`
- `tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py`
- `tests/model/engine/orchestrator/run/journal/test_journal.py`

**Done when:** `uv run ruff check tests/model/engine/orchestrator/run/journal` passes. `uv run pytest tests/model/engine/orchestrator/run/journal -n 2` fails only because the pinned modules or members do not exist yet.

**Brief:**

Write the tests, written before the code, of the journal events that E-F5-03 lists (`events`: time, event, by, result) and that REQ-T06-13 and REQ-T06-29 read (a hand stop, then a start or launch event after it).

Specs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [repository layout](docs/specs/03-technical/repository-layout.md).

What to write:
- `test_event.py`: one `TestJournalEvent` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Use kebab-case keys and parametrise the refusals. Each refusal asserts its own exception: a naive time, a bool or a zero pid, an empty `by` or `reason`, an unknown kind.
- `test_enums.py`: one `TestEnums` class covering the four values of `JournalEventKind` and their kebab-case form.
- `exception/test_journal_event_exceptions.py`: every exception subclasses `SEInvalidJournalEventException`, which subclasses `SEInvalidModelException`, and the `__all__` of the package is sorted.
- `test_journal.py`: add tests to its existing class without changing the others. A journal without `events` dumps exactly as before, with no `events` key. A journal with events round-trips. `with_task` keeps the events. `with_event` appends one and leaves the original unchanged. `last_event` gives the latest event of the given kinds, or `None`. Bad `events` raise `SERunJournalInvalidEvents`.

Tests follow AGENT.md, Tests: no `__init__.py`, sentence names, no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.event.enums`:
- `@unique class JournalEventKind(StrEnum)`, sorted by name: `END = "end"`, `LAUNCH = "launch"`, `START = "start"`, `STOP = "stop"`.

Module `hscaffold.model.engine.orchestrator.run.journal.event.event`:
- `class JournalEvent(BaseModel)`. Its `model_config` is `ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)`.
- `PID_MIN: ClassVar[int] = 1`.
- `time: datetime`: required and timezone-aware, converted to UTC. An ISO 8601 string is accepted. A naive time, or anything that is not a datetime or an ISO string, raises `SEJournalEventInvalidTime`.
- `kind: JournalEventKind`: required. An enum member or its value is accepted. Anything else raises `SEJournalEventInvalidKind`.
- `by: str = "engine"`: stripped. `None` becomes `"engine"`. An empty string or a non-string raises `SEJournalEventInvalidBy`.
- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SEJournalEventInvalidReason`.
- `pid: Optional[int] = None`: an int of at least `PID_MIN`. A bool, a non-int or a lower value raises `SEJournalEventInvalidPid`.

Package `hscaffold.model.engine.orchestrator.run.journal.event.exception`:
- The classes are defined in `journal_event_exceptions.py` and re-exported through a sorted `__all__`.
- `SEInvalidJournalEventException(SEInvalidModelException)` comes first. `SEInvalidModelException` is in `hscaffold.core.exception`.
- The others subclass it: `SEJournalEventInvalidBy`, `SEJournalEventInvalidKind`, `SEJournalEventInvalidPid`, `SEJournalEventInvalidReason`, `SEJournalEventInvalidTime`.
- Every exception takes `(message: str, action: str)`, as the other model exceptions do.

Changed `hscaffold.model.engine.orchestrator.run.journal.journal.RunJournal`:
- New field `events: List[JournalEvent] = []` (key `events`), validated by `validate_events` (mode before). `None` becomes `[]`. A list of `JournalEvent` or of dictionaries is accepted. Anything else, or an item that is refused, raises `SERunJournalInvalidEvents`. This new exception subclasses `SEInvalidRunJournalException`, sits in `run_journal_exceptions.py` and is re-exported by `hscaffold.model.engine.orchestrator.run.journal.exception`.
- `@model_serializer(mode="wrap") def serialize_journal(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: leaves the `events` key out when the list is empty, so a journal without events dumps as before.
- `with_task(self, task: JournalTask) -> RunJournal`: unchanged, except that it keeps `events`.
- New `with_event(self, event: JournalEvent) -> RunJournal`: a new journal with the event appended. This journal is unchanged.
- New `last_event(self, kinds: List[JournalEventKind]) -> Optional[JournalEvent]`: the last event, in list order, whose kind is in `kinds`, or `None`.

### <a id="k02"></a>K02: Tests of the run status and pull-request line models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/progress/run/status/test_status.py`
- `tests/model/engine/orchestrator/run/progress/run/status/test_enums.py`
- `tests/model/engine/orchestrator/run/progress/pull/line/test_line.py`

**Done when:** `uv run ruff check tests/model/engine/orchestrator/run/progress` passes. `uv run pytest tests/model/engine/orchestrator/run/progress/run/status tests/model/engine/orchestrator/run/progress/pull -n 2` fails only because the pinned modules do not exist yet.

**Brief:**

Write the tests, written before the code, of two models. `RunStatus` is the state the watch gives each run: live, stalled, stopped, ended, failed or merged (REQ-T06-29, criteria 1, 2, 3 and 7). `PullRequestLine` is the line of a ticket's pull request: its checks counted, and whether it conflicts (REQ-T06-29, criteria 5 and 6).

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).

What to write:
- `test_status.py`: one `TestRunStatus` class with the six model tests of AGENT.md. Add a parametrised test that `is_over()` is `True` exactly for ended, failed, merged and stopped.
- `test_enums.py`: one `TestEnums` class covering the six values of `RunWatchState`.
- `test_line.py`: one `TestPullRequestLine` class with the six model tests. The refusals cover a bool count, a negative count, a zero number, an empty ticket id or base, and a non-bool `conflicts`. Each asserts its own exception.

Use snake_case field names, since these models have no aliases.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.progress.run.status.enums`:
- `@unique class RunWatchState(StrEnum)`: `ENDED = "ended"`, `FAILED = "failed"`, `LIVE = "live"`, `MERGED = "merged"`, `STALLED = "stalled"`, `STOPPED = "stopped"`.

Module `hscaffold.model.engine.orchestrator.run.progress.run.status.status`:
- `class RunStatus(BaseModel)`, with `model_config = ConfigDict(extra="forbid", frozen=True)`.
- `ticket_id: str`: stripped and non-empty, else `SERunStatusInvalidTicketId`.
- `state: RunWatchState`: a member or its value, else `SERunStatusInvalidState`.
- `stopped_s: float = 0.0`: `None` becomes `0.0`. An int or float of at least 0 is returned as a float. A bool or a negative value raises `SERunStatusInvalidStopped`.
- `silent_s: Optional[float] = None`: `None`, or a number of at least 0 returned as a float. A bool or a negative value raises `SERunStatusInvalidSilent`.
- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SERunStatusInvalidReason`.
- Public method `is_over(self) -> bool`: `True` when the state is `ENDED`, `FAILED`, `MERGED` or `STOPPED`.

Package `hscaffold.model.engine.orchestrator.run.progress.run.status.exception`:
- Defined in `run_status_exceptions.py`, re-exported through a sorted `__all__`.
- `SEInvalidRunStatusException(SEInvalidModelException)` comes first. The others subclass it: `SERunStatusInvalidReason`, `SERunStatusInvalidSilent`, `SERunStatusInvalidState`, `SERunStatusInvalidStopped`, `SERunStatusInvalidTicketId`.
- Each takes `(message: str, action: str)`.

Module `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`:
- `class PullRequestLine(BaseModel)`, with `model_config = ConfigDict(extra="forbid", frozen=True)` and `NUMBER_MIN: ClassVar[int] = 1`.
- `ticket_id: str`: stripped and non-empty, else `SEPullRequestLineInvalidTicketId`.
- `number: int`: an int of at least `NUMBER_MIN`, with bools refused, else `SEPullRequestLineInvalidNumber`.
- `base: str`: stripped and non-empty, else `SEPullRequestLineInvalidBase`.
- `passed: int = 0`, `failed: int = 0`, `pending: int = 0`: `None` becomes 0. An int of at least 0 is accepted. A bool, a non-int or a negative value raises `SEPullRequestLineInvalidCount`, one validator for the three fields.
- `conflicts: bool = False`: `None` becomes `False`. A non-bool raises `SEPullRequestLineInvalidConflicts`.

Package `hscaffold.model.engine.orchestrator.run.progress.pull.line.exception`:
- Defined in `pull_request_line_exceptions.py`, re-exported through a sorted `__all__`.
- `SEInvalidPullRequestLineException(SEInvalidModelException)` comes first. The others subclass it: `SEPullRequestLineInvalidBase`, `SEPullRequestLineInvalidConflicts`, `SEPullRequestLineInvalidCount`, `SEPullRequestLineInvalidNumber`, `SEPullRequestLineInvalidTicketId`.

### <a id="k03"></a>K03: Tests of the orchestrator.stall-after-s key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/orchestrator/test_config.py`

**Done when:** `uv run ruff check tests/model/core/config/orchestrator/test_config.py` passes. `uv run pytest tests/model/core/config/orchestrator -n 2` fails only on the missing field and exception.

**Brief:**

Extend the tests of `OrchestratorConfig` with the key `orchestrator.stall-after-s` of REQ-T06-29. The key is Proposed and defaults to 1,200 seconds. It is the time without a change of the journal after which a run in which no agent works is shown stalled.

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), criterion 1.

Add to the existing test class of `test_config.py`, without changing the other tests:
- the default is 1200;
- `None` becomes 1200;
- 1 and a large int are accepted;
- 0, -5, a bool, a float and a string each raise `SEOrchestratorConfigInvalidStallAfter`;
- the key reads and dumps as `stall-after-s`, the way the other keys of the section do.

Interface (the tests and the code meet on it): Changed `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`:
- New `STALL_AFTER_S_MIN: ClassVar[int] = 1`.
- New field `stall_after_s: int = Field(default=1200, description="The seconds without a change of the journal after which a run in which no agent works is stalled.")`. In harness.yaml its key is `stall-after-s`, through the aliases the section already uses.
- `@field_validator("stall_after_s", mode="before") def validate_stall_after_s(cls, value: JsonValue) -> int`: `None` becomes 1200. An int that is no bool and is at least `STALL_AFTER_S_MIN` is returned. Anything else raises `SEOrchestratorConfigInvalidStallAfter("Invalid orchestrator.stall-after-s: {value!r}.", "Must be an integer of at least 1.")`.

New exception `SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException)`:
- In `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, sorted by name with the others.
- Re-exported, sorted, by `hscaffold.model.core.config.orchestrator.exception`.

### <a id="k04"></a>K04: Tests of JournalRecorder.record_event

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/journal/test_event.py`
- `tests/engine/orchestrator/run/journal/event/test_event.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/journal/test_event.py` passes. `uv run pytest tests/engine/orchestrator/run/journal/test_event.py -n 2` fails only because the pinned methods do not exist yet.

**Brief:**

Write the tests, written before the code, of the recording of journal events by `JournalRecorder` (E-F5-03 `events`). The hand stop of REQ-T06-13 is recorded this way, and so are the launch and end of each run that REQ-T06-29 reads.

Specs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md).

Write one `TestJournalRecorderEvents` class. Use a real temporary Git folder, as `tests/engine/orchestrator/run/journal/test_recorder.py` does, and a fixed clock passed to the recorder. Cover:
- a stop with its reason is saved, stamped by the clock in UTC, with `by` given;
- a launch keeps its pid;
- several events keep their order;
- `events()` is empty without a journal;
- `record_event` without a journal raises `SEJournalMissing`;
- a task transition after an event keeps the events;
- `adopt_plan` keeps the events;
- a journal without events is written byte for byte as before.

No mocks.

Interface (the tests and the code meet on it): Changed `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`. Its constructor is unchanged: `(git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None)`.

New public method `record_event(self, kind: JournalEventKind, by: str = "engine", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal`:
- Reads the journal and builds `JournalEvent(time=self.clock() in UTC, kind, by, reason, pid)`.
- Appends it with `RunJournal.with_event`, saves the journal atomically with `save` and returns it.
- Raises `SEJournalMissing` when there is no journal and `SEJournalUnreadable` when it cannot be read.
- Raises `SEJournalTransitionRefused` when the model refuses the event (`SEInvalidJournalEventException` or `ValidationError`), and `SEJournalUnwritable` when the journal cannot be written.
- Logs the kind and the ticket, never the reason.

New public method `events(self) -> List[JournalEvent]`: the events of the journal, oldest first, `[]` when there is no journal. Raises `SEJournalUnreadable`.

Changed `adopt_plan`: the new journal keeps the events of the existing one. Every task transition keeps the events, through `RunJournal.with_task`.

Types:
- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.
- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.
- `RunJournal.events: List[JournalEvent]`, `RunJournal.with_event(event) -> RunJournal` and `RunJournal.last_event(kinds) -> Optional[JournalEvent]` are in `hscaffold.model.engine.orchestrator.run.journal.journal`.
- The errors come from `hscaffold.engine.orchestrator.run.journal.exception`.

### <a id="k05"></a>K05: Tests of the entry reader and the session probe

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/progress/entry/test_entry.py`
- `tests/engine/orchestrator/run/progress/session/test_session.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/progress/entry tests/engine/orchestrator/run/progress/session` passes. `uv run pytest` on both folders fails only because the pinned modules do not exist yet.

**Brief:**

Write the tests, written before the code, of two helpers of the report.

1. `ProgressEntryReader` leaves out, with a warning, a worktree, a branch or a file that disappears while the report reads it, and the rest is read (REQ-T06-29 criterion 4, lesson L-138).
2. `SessionProbe` tells whether the session process of a run is still alive, so that a killed session is never shown live (REQ-T06-29 criterion 3, L-66).

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [platforms](docs/specs/05-non-functional/platforms.md). The tests must pass on Windows, macOS and Linux.

`test_entry.py`, one `TestProgressEntryReader` class:
- `read` returns the reader's value;
- `read` returns `None`, with one WARNING record (caplog) that names the entry, when the reader raises `FileNotFoundError`, `NotADirectoryError` or `SEJournalUnreadable`;
- another exception, such as `ValueError`, propagates;
- `folders` lists the sub-folders sorted, gives `[]` with a warning for a folder that is gone, and leaves out a file;
- a worktree folder removed between two reads: the first read lists it, the second returns `None` or `[]`;
- `text` reads UTF-8, or gives `None` for a removed file;
- `modified_at` gives a UTC datetime, or `None` for a removed file.

`test_session.py`, one `TestSessionProbe` class:
- `alive(os.getpid())` is `True`;
- `alive(None)` is `False`;
- a child process started with `subprocess.Popen([sys.executable, "-c", "pass"])`, waited for and reaped, is `False`.

No mocks.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.entry.entry`:
- `EntryT = TypeVar("EntryT")`.
- `class ProgressEntryReader`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.
- `read(self, entry: str, reader: Callable[[], EntryT]) -> Optional[EntryT]`:
  - Returns `reader()`.
  - When `reader()` raises `OSError` (`FileNotFoundError`, `NotADirectoryError` and the rest) or `SEJournalUnreadable` (from `hscaffold.engine.orchestrator.run.journal.exception`), it logs at WARNING `Left out %s: it changed while the report read it (%s).` with the entry and `type(error).__name__`, and returns `None`.
  - Any other exception propagates.
- `folders(self, folder: Path) -> List[Path]`: the sub-folders of the folder, sorted. A file is left out. `[]` with a warning when the folder is gone. A sub-folder that is gone by the time it is checked is left out.
- `text(self, path: Path) -> Optional[str]`: the UTF-8 text, `None` with a warning when the file is gone.
- `modified_at(self, path: Path) -> Optional[datetime]`: the modification time as a timezone-aware UTC datetime, `None` with a warning when the file is gone.

Module `hscaffold.engine.orchestrator.run.progress.session.session`:
- `class SessionProbe`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.
- `alive(self, pid: Optional[int]) -> bool`:
  - `False` for `None`.
  - Otherwise `psutil.pid_exists(pid)` and a status that is not `psutil.STATUS_ZOMBIE`.
  - `psutil.NoSuchProcess` gives `False`. `psutil.AccessDenied` gives `True`, since the process exists.
  - **It never sends a signal.** `os.kill(pid, 0)` ends the process on Windows.

### <a id="k06"></a>K06: Tests of RunTimeline, the judge of a run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/progress/timeline/test_timeline.py`
- `tests/engine/orchestrator/run/progress/timeline/probe_stand_in.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/progress/timeline` passes. `uv run pytest tests/engine/orchestrator/run/progress/timeline -n 2` fails only because the pinned module does not exist yet.

**Brief:**

Write the tests, written before the code, of `RunTimeline`. It tells from the journal, its events, the time it last changed and the session probe whether a run is live, stalled, stopped, ended, failed or merged. It also gives the time spent stopped.

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criteria 1, 2, 3, 7 and 8 (lessons L-197, L-194, L-66), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).

Files:
- `probe_stand_in.py`: a `SessionProbeStandIn(SessionProbe)` whose `alive` returns `pid in self.alive_pids`.
- `test_timeline.py`: one `TestRunTimeline` class. Build `RunJournal` models directly, with a valid `plan-digest` (`sha256:` and 64 hex characters), and fixed datetimes.

Cases, parametrised where they share a shape:
- A live session, a running task and a journal unchanged for 30 minutes past `stall_after_s=1200`, as inside a long tool call: LIVE.
- The same with no running task: STALLED, with `silent_s` of about 1800.
- Launch, stop with a reason, then launch again: LIVE, and `stopped_s` is only the time from the stop to the resume.
- Launch, then stop: STOPPED with the stop's reason, and `stopped_s` runs up to now.
- A launch pid that is not alive and a journal not finished: STOPPED, with reason `SESSION_GONE_TEXT`.
- No launch or start event: STOPPED.
- An END event after the launch: ENDED, or FAILED when a task is failed.
- A dead session with every task integrated: ENDED.
- `merged=True`: MERGED, whatever the rest says.
- A healthy live run: LIVE, with `silent_s` `None` or below the limit and no reason.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.timeline.timeline`:
- `class RunTimeline`, constructor `__init__(self, probe: Optional[SessionProbe] = None, logger: Optional[Logger] = None) -> None`. `probe` defaults to `SessionProbe()`. Attributes: `probe`, `logger`.
- `RESUME_KINDS: ClassVar[List[JournalEventKind]] = [JournalEventKind.LAUNCH, JournalEventKind.START]`.
- `SESSION_GONE_TEXT: ClassVar[str] = "the session process is gone"`.

`stopped_s(self, journal: RunJournal, now: datetime) -> float`: the sum, over each STOP event, of the time from it to the first LAUNCH or START event after it, or to `now` when there is none. 0.0 without a stop.

`state(self, journal: RunJournal, changed_at: Optional[datetime], now: datetime, stall_after_s: int, merged: bool = False) -> RunStatus`. The rules, applied in this order ("last resume" is the last LAUNCH or START event):
1. `merged`: MERGED.
2. An END event after the last resume, or with no resume at all: FAILED when a task is in state `failed`, else ENDED.
3. A STOP event after the last resume: STOPPED, with `reason` the stop's reason.
4. No resume event, or `probe.alive(pid of the last resume)` is `False`: ENDED when `journal.is_finished()`, else STOPPED with `reason=SESSION_GONE_TEXT`.
5. A task in state `running`: LIVE.
6. `changed_at` known and `now - changed_at` above `stall_after_s` seconds: STALLED, with `silent_s` that time.
7. Otherwise LIVE.

Every result carries `ticket_id=journal.ticket` and `stopped_s=self.stopped_s(journal, now)`. `silent_s` is `now - changed_at` in seconds when `changed_at` is known.

Types:
- `SessionProbe.alive(pid: Optional[int]) -> bool` is in `hscaffold.engine.orchestrator.run.progress.session.session`.
- `RunStatus` (`ticket_id`, `state`, `stopped_s`, `silent_s`, `reason`, `is_over()`) is in `hscaffold.model.engine.orchestrator.run.progress.run.status.status`.
- `RunWatchState` (ENDED, FAILED, LIVE, MERGED, STALLED, STOPPED) is in `...run.progress.run.status.enums`.
- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) and `JournalEventKind` (END, LAUNCH, START, STOP) are in `hscaffold.model.engine.orchestrator.run.journal.event`.
- `RunJournal.events`, `RunJournal.last_event(kinds)`, `is_finished()` and `tasks` come from the model, and `JournalTaskState` from `hscaffold.model.engine.orchestrator.run.journal.enums`.

### <a id="k07"></a>K07: Tests of JournalProgressSource

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/progress/source/journal/test_journal.py`
- `tests/engine/orchestrator/run/progress/source/journal/helpers.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/progress/source` passes. `uv run pytest tests/engine/orchestrator/run/progress/source -n 2` fails only because the pinned module does not exist yet.

**Brief:**

Write the tests, written before the code, of `JournalProgressSource`. It is the progress source that reads the journal of a run into the report of REQ-T06-06, which the parity checklist finds missing (rows `TKT-9` and `.claude/scripts/reports/progress.py`).

Specs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criteria 1 to 4 and 8, [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).

Files:
- `helpers.py`: functions that build a real journal in a temporary Git folder with `JournalRecorder` (`begin`, `task_started`, `record_event`) and the matching `PlanTask` list and waves. Read `tests/engine/orchestrator/run/journal/test_recorder.py` for the plan payload.
- `test_journal.py`: one `TestJournalProgressSource` class, with a fixed `now`.

Cases:
- `read` gives `ticket_id`, `title`, the wave being run, `waves`, `integrated` and `tasks`, and one RUNNING line for a running task, whose `doing` is its title.
- `elapsed_s` leaves out the stopped time.
- A handed-off task's result is `N files handed off`, counted from its patch. When the patch is removed before the read, the result is `-` and a warning is logged, while the other lines are still there.
- `evidence().live` is `False` for a dead session or a hand stop, and `True` after a resume.
- `evidence` never sets `last_row_at`, so an agent inside a long tool call is never read as silent.
- `status()` gives the `RunTimeline` state and uses `config.stall_after_s`.
- `merged=True` gives MERGED.
- `read` and `status` raise `SEProgressSourceError` when the journal is missing, or is removed between two reads.
- A `ProgressReporter` over this source prints the report of REQ-T06-06 unchanged for a healthy run.

Use `SessionProbeStandIn` from `tests/engine/orchestrator/run/progress/timeline/probe_stand_in.py`, which another task writes, or build a `RunTimeline` with a probe subclass of your own in `helpers.py`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.source.journal.journal`:
- `class JournalProgressSource(ProgressSource)`. `ProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.source` and has `read() -> RunSnapshot` (abstract) and `evidence() -> Optional[RunEvidence]`.
- `HANDED_OFF_TEXT: ClassVar[str] = "{count} files handed off"`.
- `WAITING_TEXT: ClassVar[str] = "waiting"`.
- Constructor `__init__(self, recorder: JournalRecorder, title: str, tasks: Sequence[PlanTask], waves: Sequence[Sequence[PlanTask]], config: Optional[OrchestratorConfig] = None, timeline: Optional[RunTimeline] = None, reader: Optional[ProgressEntryReader] = None, now: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. Attributes: `recorder`, `title`, `tasks`, `waves`, `config` (defaults to `OrchestratorConfig()`), `timeline` (defaults to `RunTimeline()`), `reader` (defaults to `ProgressEntryReader()`), `now` (defaults to the UTC clock), `logger`, and `merged: bool = False`, which the watch sets before each round.

`read(self) -> RunSnapshot`:
- `ticket_id=recorder.ticket`, `title`.
- `wave`: the 1-based index of the first wave holding a task that is not integrated, the last wave when all are integrated. `waves=max(1, len(waves))`.
- `elapsed_s`: from the earliest of the first LAUNCH or START event and the first task `started`, to `now()`, less `timeline.stopped_s`. `None` when no time is known.
- `agents`: one `ProgressAgentLine` per task of the current wave that is not integrated, in plan order, with `agent=task.agent` and `tier="-"`. A running task is RUNNING with `doing=task.title`. A failed task is FAILED with `doing="failed"`. Any other task is WAITING with `doing=WAITING_TEXT`.
- `result`: `HANDED_OFF_TEXT` with the count of `diff --git` lines of the task's patch, read through `reader.text`. The `handoff` path is resolved against `recorder.location().parent` when relative. `-` when there is no patch or it is gone.
- `integrated=len(journal.integrated_ids())`, `tasks=len(journal.tasks)`.
- Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the journal is missing, unreadable or gone.

`evidence(self) -> RunEvidence`:
- `live` is `True` exactly when `status().state` is LIVE or STALLED.
- `agents`: one `AgentEvidence(task_id, failed=task state is failed)` per line, with `last_row_at` left `None`.
- Raises `SEProgressSourceError` as `read` does.

`status(self) -> RunStatus`: `timeline.state(journal, reader.modified_at(recorder.location()), now(), config.stall_after_s, self.merged)`. Raises `SEProgressSourceError` as `read` does.

Types:
- `JournalRecorder` (`ticket`, `location()`, `journal()`, `events()`) is in `hscaffold.engine.orchestrator.run.journal.journal`.
- `PlanTask` (`id`, `title`, `agent`) is in `hscaffold.model.engine.orchestrator.run.graph.task.task`.
- `OrchestratorConfig.stall_after_s: int = 1200`.
- `RunTimeline.state(journal, changed_at, now, stall_after_s, merged=False) -> RunStatus` and `RunTimeline.stopped_s(journal, now) -> float` are in `hscaffold.engine.orchestrator.run.progress.timeline.timeline`.
- `ProgressEntryReader` (`read`, `folders`, `text`, `modified_at`) is in `hscaffold.engine.orchestrator.run.progress.entry.entry`.
- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.

### <a id="k08"></a>K08: Tests of the pull-request counter and source

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/progress/pull/test_pull.py`
- `tests/engine/orchestrator/run/progress/pull/host_stand_in.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/progress/pull` passes. `uv run pytest tests/engine/orchestrator/run/progress/pull -n 2` fails only because the pinned modules do not exist yet.

**Brief:**

Write the tests, written before the code, of `PullRequestCounter` and of the abstract `PullRequestSource`.

- A check that was cancelled or timed out counts as failed, never as passed or pending (REQ-T06-29 criterion 5, L-143).
- A pull request that conflicts with the development branch says so, whatever its checks say (criterion 6, L-110).

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).

Files:
- `host_stand_in.py`: `PullRequestSourceStandIn(PullRequestSource)`, a stand-in host whose `read` returns the lines it was given, or raises `SEProgressSourceError` when it is built with `fail=True`.
- `test_pull.py`: one `TestPullRequestCounter` class.

Cases:
- `count` maps SUCCESS to passed, PENDING to pending and FAILURE to failed.
- A check the GitHub reader maps from a `cancelled` or `timed_out` conclusion is FAILURE and counts as failed. Read `src/hscaffold/extension/adapter/git/github/reader/reader.py` for how it maps them, and build the `CheckRun` with that state.
- `conflicts=True` is kept on the line.
- `text` of a conflicting line says `conflicts with <base>` even when every check passed.
- `text` of a clean line gives the three counts.
- The stand-in source returns its lines.

Build `PullRequest` and `CheckRun` models from `hscaffold.model.extension.adapter.git`, reading their fields there.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.pull.source.source`:
- `class PullRequestSource(ABC)`.
- `@abstractmethod read(self) -> List[PullRequestLine]`: the line of each ticket's pull request. Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the host cannot be read.

Module `hscaffold.engine.orchestrator.run.progress.pull.pull`:
- `class PullRequestCounter`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.
- `CONFLICT_TEXT: ClassVar[str] = "PR #{number} of {ticket}: conflicts with {base}"`.
- `CHECKS_TEXT: ClassVar[str] = "PR #{number} of {ticket}: {passed} passed, {failed} failed, {pending} pending"`.
- `count(self, ticket_id: str, request: PullRequest, conflicts: bool = False) -> PullRequestLine`: `number=request.number`, `base=request.base`. Each `request.checks` item whose `state` is `CheckState.SUCCESS` counts as passed, `CheckState.PENDING` as pending, and any other state as failed: FAILURE, and any state a host maps from cancelled or timed out. Logs the counts at DEBUG.
- `text(self, line: PullRequestLine) -> str`: `CONFLICT_TEXT` when `line.conflicts`, whatever the counts, else `CHECKS_TEXT`.

Types:
- `PullRequestLine` (`ticket_id`, `number`, `base`, `passed`, `failed`, `pending`, `conflicts`) is in `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`.
- `PullRequest` (`number`, `base`, `checks: List[CheckRun]`) is in `hscaffold.model.extension.adapter.git.pull.request.request`.
- `CheckRun` (with its `state`) is in `hscaffold.model.extension.adapter.git.run.check.run`.
- `CheckState` (FAILURE, PENDING, SUCCESS) is in `hscaffold.model.extension.adapter.git.enums`.

### <a id="k09"></a>K09: Tests of ProgressWatch and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/progress/watch/test_watch.py`
- `tests/engine/orchestrator/run/progress/watch/factory/test_factory.py`
- `tests/engine/orchestrator/run/progress/exception/test_progress_errors.py`
- `tests/engine/orchestrator/run/progress/watch/helpers.py`
- `tests/engine/orchestrator/run/progress/watch/pull_stand_in.py`
- `tests/engine/orchestrator/run/progress/watch/scripted_source.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/progress/watch tests/engine/orchestrator/run/progress/exception` passes. `uv run pytest` on them fails only because the pinned modules do not exist yet.

**Brief:**

Write the tests, written before the code, of `ProgressWatch`. It is the watch behind `hscaffold ticket status --watch` (Proposed), and it follows each run until it really ends.

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criteria 1, 6, 7 and 8 and its Measure, [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).

Run the coroutines through `asyncio.run`, with no async test. Use a plain `TerminalConsole(ModeProbe(plain=True, stdout=StringIO()))` and the `MachineMeter` with fixed readers of `tests/e2e/parity/progress/conftest.py`. Give the watch a `sleep` that records its delays and returns at once. Its sources are subclasses of `JournalProgressSource` whose `status()` follows a script, and whose `read` and `evidence` return fixed values, or real sources over temporary journals.

`test_watch.py`, one `TestProgressWatch` class:
- A run whose script goes LIVE, LIVE, ENDED: three rounds, three reports, two sleeps of `report_interval_s`, `exit_code` SUCCESS and `OVER_TEXT` printed once.
- A run that stays STALLED for a while: the watch goes on, never ends, and prints `STALLED_TEXT` with the ticket each round.
- Several runs, one STOPPED, one MERGED, one ENDED: the watch ends with SUCCESS.
- One FAILED: the watch ends with FAILURE.
- A source whose `status` raises `SEProgressSourceError` is left out of the round with a warning and counts as over.
- A pull-request source line with a conflict prints `conflicts with`. A failing pull-request source logs a warning and the reports still print.
- `initialize` with reporters and sources of different lengths raises `SEProgressWatchInvalid`.

`factory/test_factory.py`, one `TestProgressWatchFactory` class: `create()` returns a new, not yet initialised `ProgressWatch` holding the given inputs.

`exception/test_progress_errors.py`: extend the existing class so that `SEProgressWatchError` subclasses `SEProgressError` and `SEProgressWatchInvalid` subclasses `SEProgressWatchError`.

Interface (the tests and the code meet on it): Errors, in `hscaffold.engine.orchestrator.run.progress.exception` (file `progress_errors.py`, re-exported in a sorted `__all__`):
- New `SEProgressWatchError(SEProgressError)`, "Base class for every error raised while watching runs."
- New `SEProgressWatchInvalid(SEProgressWatchError)`, "Raised when the watch is given reporters and sources that do not match."
- `SEProgressError` and `SEProgressSourceError` are unchanged.

Module `hscaffold.engine.orchestrator.run.progress.watch.watch`:
- `class ProgressWatch(AsyncRunnable)`. `AsyncRunnable` is in `hscaffold.core.runnable.asynchronous`.
- `STALLED_TEXT: ClassVar[str] = "Run {ticket} is stalled: its journal has not changed for {minutes} minutes and no agent of it works."`.
- `OVER_TEXT: ClassVar[str] = "Every run has ended, been stopped or been merged."`.
- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, counter: Optional[PullRequestCounter] = None, logger: Optional[Logger] = None) -> None`. `reporters[i]` reports `sources[i]`. `config` defaults to `OrchestratorConfig()`, `sleep` to `asyncio.sleep` and `counter` to `PullRequestCounter()`.
- Result attributes: `exit_code: ExitCode = ExitCode.SUCCESS`, `rounds: int = 0`, `statuses: List[RunStatus] = []`.

`async initialize(self) -> None`: raises `SEProgressWatchInvalid` when `len(reporters) != len(sources)`, after logging at ERROR. Then calls `arm()` on each reporter.

`async run(self) -> None` loops on rounds. Each round:
1. Read the merged ids, `await merged()`, or an empty set.
2. For each source: set `source.merged = source.recorder.ticket in ids`, then read `source.status()`. A `SEProgressSourceError` logs a WARNING, and that run counts as over and is not reported.
3. Print a report for each run left with `reporter.report_now()`.
4. Print `counter.text(line)` through `console.write` for each line of `pulls.read()`. A `SEProgressSourceError` from it logs a WARNING and leaves the section out.
5. Print `STALLED_TEXT` for each STALLED status, with the minutes from `silent_s`.
6. Set `statuses` and add 1 to `rounds`.
7. When every run is over (`RunStatus.is_over()`, or left out): print `OVER_TEXT`, set `exit_code` to `ExitCode.FAILURE` when a status is FAILED, else `ExitCode.SUCCESS`, and return.
8. Otherwise `await sleep(config.report_interval_s)`.

**It never ends while a run is LIVE or STALLED.**

`async close(self) -> None`: releases nothing and logs at DEBUG. It is safe after a failed `initialize`.

Module `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`:
- `class ProgressWatchFactory(RunnableFactory[ProgressWatch])`. `RunnableFactory` is in `hscaffold.core.runnable.factory.factory`.
- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, logger: Optional[Logger] = None) -> None`.
- `create(self) -> ProgressWatch`: a new watch built with those inputs.

Types:
- `ProgressReporter` (`arm()`, `report_now() -> ProgressReport`) is in `hscaffold.engine.orchestrator.run.progress.progress`.
- `JournalProgressSource` (`recorder`, `merged`, `status() -> RunStatus`) is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.
- `PullRequestSource.read() -> List[PullRequestLine]` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.
- `PullRequestCounter.text(line) -> str` is in `hscaffold.engine.orchestrator.run.progress.pull.pull`.
- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.
- `ExitCode` is in `hscaffold.core.exception.enums`.
- `TerminalConsole.write(text: str)` is in `hscaffold.core.terminal.output.console.console`.
- `OrchestratorConfig.report_interval_s` is in `hscaffold.model.core.config.orchestrator.config`.

### <a id="k10"></a>K10: Tests of the review timer and of the event moments

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/progress/test_moment.py`
- `tests/module/ticket/timing/review/test_review.py`
- `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`

**Done when:** `uv run ruff check tests/module/ticket/progress/test_moment.py tests/module/ticket/timing` passes. `uv run pytest` on those files fails only because the pinned members do not exist yet.

**Brief:**

Write the tests, written before the code, of the timer of the person's code review. `hscaffold ticket review <ID> --start`, then `--end`, writes the review time in `docs/tickets/<ID>/PROGRESS.md` (UC-F5-07 steps 2 and 4, criterion 11 of the ticket, parity row `progress-review`).

Specs: [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [security](docs/specs/05-non-functional/security.md) (NFR-SEC-02: no secret in PROGRESS.md).

Files:
- `tests/module/ticket/progress/test_moment.py`: one `TestTicketProgressFileMoments` class. `moments(prefix)` gives the UTC times of the events whose text starts with the prefix, oldest first. It gives `[]` for an absent file or section, and skips an event whose time cannot be read, with a warning.
- `tests/module/ticket/timing/review/test_review.py`: one `TestTicketReviewTimer` class, over a temporary project with `docs/tickets/T1.01/`, a fixed clock and a plain console.
  - `begin` writes `STARTED_EVENT`. `end` 754 seconds later returns 754 and writes `Code review ended after 00:12:34 (754 s).`
  - `end` with no start raises `SETicketTimingReviewNotStarted`, and `begin` twice raises `SETicketTimingReviewRunning`.
  - An absent ticket folder raises `SETicketTimingReviewNoTicket`.
  - `asyncio.run(time(...))` returns SUCCESS for start alone and for end alone, USAGE for both or neither, and FAILURE with a printed message for a timing error.
  - A second review after a first one is timed apart.
- `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`: extend the existing class with the three new errors, each a subclass of `SETicketTimingError`.

No mocks. Coroutines run through `asyncio.run`.

Interface (the tests and the code meet on it): Changed `hscaffold.module.ticket.progress.progress.TicketProgressFile`. New public method `moments(self, prefix: str) -> List[datetime]`:
- Gives the UTC times (timezone-aware) of the events of the events section whose text, after its time, starts with `prefix`, oldest first.
- `[]` when the file or the section is absent.
- An event whose time does not parse with `MOMENT_FORMAT` is skipped, with a WARNING.

Module `hscaffold.module.ticket.timing.review.review`:
- `class TicketReviewTimer(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id) -> Path` and `ticket_id(text) -> str`.
- `STARTED_EVENT: ClassVar[str] = "Code review started."`.
- `ENDED_PREFIX: ClassVar[str] = "Code review ended"`.
- `ENDED_EVENT: ClassVar[str] = "Code review ended after {duration} ({seconds} s)."`, with the duration written `HH:MM:SS`.
- `STARTED_TEXT: ClassVar[str] = "Review timer of {ticket} started."`.
- `ENDED_TEXT: ClassVar[str] = "Review of {ticket} took {duration}."`.
- `USAGE_TEXT: ClassVar[str] = "Give exactly one of --start and --end."`.
- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `clock` defaults to the UTC clock.

Methods:
- `begin(self, ticket_id: str) -> None`: adds `STARTED_EVENT`, stamped `clock()`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.
  - Raises `SETicketTimingReviewNoTicket` when `folder(ticket_id)` does not exist.
  - Raises `SETicketTimingReviewRunning` when the last `STARTED_EVENT` moment is later than the last `ENDED_PREFIX` moment, or there is no end.
- `end(self, ticket_id: str) -> int`: the whole seconds from the last start without an end to `clock()`, written as `ENDED_EVENT`.
  - Raises `SETicketTimingReviewNoTicket` as `begin` does.
  - Raises `SETicketTimingReviewNotStarted` when no start is open.
- `async time(self, ticket_id: str, start: bool, end: bool) -> ExitCode`:
  - Prints `USAGE_TEXT` and returns `ExitCode.USAGE` unless exactly one of `start` and `end` is `True`.
  - Calls `begin` or `end`, prints `STARTED_TEXT` or `ENDED_TEXT` and returns `ExitCode.SUCCESS`.
  - On a `SETicketTimingError` it prints the error's message and returns `ExitCode.FAILURE`.
  - It never logs a ticket text.

New errors in `hscaffold.module.ticket.timing.exception` (file `ticket_timing_errors.py`, re-exported in a sorted `__all__`), each subclassing `SETicketTimingError` and taking `(message: str, action: str)`:
- `SETicketTimingReviewNoTicket`: "Raised when the ticket of a review has no folder."
- `SETicketTimingReviewNotStarted`: "Raised when a review ends without a start."
- `SETicketTimingReviewRunning`: "Raised when a review starts while one is running."

`ExitCode` (SUCCESS 0, FAILURE 1, USAGE 2) is in `hscaffold.core.exception.enums`.

### <a id="k11"></a>K11: Tests of TicketStatus: the status once, the watch and the hand stop

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/progress/status/test_status.py`
- `tests/module/ticket/progress/status/helpers.py`
- `tests/module/ticket/progress/exception/test_ticket_progress_errors.py`

**Done when:** `uv run ruff check tests/module/ticket/progress` passes. `uv run pytest tests/module/ticket/progress/status tests/module/ticket/progress/exception -n 2` fails only because the pinned modules do not exist yet.

**Brief:**

Write the tests, written before the code, of `TicketStatus`, the flow of `hscaffold ticket status`.

- It prints once the same report as the one printed during the run, with one line per agent and the CPU and RAM (UC-F5-10 alternative flow 3, REQ-T06-06, criterion 9).
- With `--watch` it follows the runs until each ends (REQ-T06-29 criterion 7).
- With `--stopped --run <ID> --reason <text>` it records a hand stop in the journal, and the next report shows it (REQ-T06-13, criterion 10, parity row `progress-stop`).

Specs: [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).

Files:
- `helpers.py`: build a temporary Git project with `docs/tickets/<ID>/TICKET.md`, an approved `PLAN.md` and a journal under the Git common folder. Read `tests/module/ticket/run/helpers.py` and `tests/engine/orchestrator/run/journal/test_recorder.py`.
- `test_status.py`: one `TestTicketStatus` class, with a plain console on a `StringIO` and a `MachineMeter` with fixed readers. Run the coroutines through `asyncio.run`.
- `tests/module/ticket/progress/exception/test_ticket_progress_errors.py`: one class checking the error hierarchy.

Cases:
- One report per run, with its agent lines, `CPU` and `RAM`, and SUCCESS.
- No journal: `NO_RUN_TEXT` and SUCCESS.
- `--stopped` without `--run`, or `--run` without `--stopped`: USAGE.
- `--stopped --run T1.01 --reason ...`: the journal holds a STOP event by `person` with the reason, `PROGRESS.md` holds the stop event, and the report shows the run stopped.
- `--stopped` on a ticket with no journal: FAILURE with a message.
- Only the given refs are reported.
- A journal folder removed while it is listed is left out with a warning, and the others are printed.
- `--watch` with a `sleep` stand-in on a run that ends returns SUCCESS.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.progress.status.status`:
- `class TicketStatus(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id)`, `harness() -> HarnessConfig` and `ticket_id(text) -> str`.
- `STOPPED_EVENT: ClassVar[str] = "Run stopped by hand: {reason}"`.
- `NO_REASON: ClassVar[str] = "no reason given"`.
- `NO_RUN_TEXT: ClassVar[str] = "No run has a journal."`.
- `USAGE_TEXT: ClassVar[str] = "Give --run with --stopped, and --run only with --stopped."`.
- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, meter: Optional[MachineMeter] = None, pulls: Optional[PullRequestSource] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `meter` defaults to `MachineMeter()`. `pulls` stays `None`, so no pull-request section, unless one is given. `sleep` defaults to `asyncio.sleep` and `clock` to the UTC clock.

`record_stop(self, ticket_id: str, reason: Optional[str]) -> None`:
- Calls `JournalRecorder(<git common folder>, ticket_id, clock=clock).record_event(JournalEventKind.STOP, by="person", reason=reason)`.
- Adds `STOPPED_EVENT`, with the reason or `NO_REASON`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.
- Raises `SETicketProgressNoJournal` when the ticket has no journal.
- Never logs the reason.

`sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]`:
- One source per ticket ID of `refs`, each checked by `ticket_id()`. With no refs, one per journal folder of `<git common folder>/hscaffold/`, listed through `ProgressEntryReader.folders` and sorted.
- A ticket with no journal, or whose journal vanishes, is left out with a warning.
- Each source has the ticket's title (the text after `<ID>: ` on the first line of `TICKET.md`, the ID when absent), the plan tasks and waves of `TicketPlanFile`, and `harness().orchestrator`.

`async status(self, refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode`:
- `stopped` without `run`, or `run` without `stopped`: prints `USAGE_TEXT` and returns `ExitCode.USAGE`.
- `stopped`: calls `record_stop(run, reason)` and reports that run. A `SETicketProgressError` prints its message and returns `ExitCode.FAILURE`.
- No source: prints `NO_RUN_TEXT` and returns SUCCESS.
- Not `watch`: one `ProgressReporter(source, meter, ProgressReportPrinter(console), config).report_now()` per source, then SUCCESS.
- `watch`: `ProgressWatchFactory(reporters, sources, console, pulls, DoneTickets(root).merged, config, sleep).create()`, then `await watch.execute()`, and returns `watch.exit_code`.

Package `hscaffold.module.ticket.progress.exception` (file `ticket_progress_errors.py`, sorted `__all__`):
- `SETicketProgressError(SETicketError)`, "Base class for every error raised while reporting the progress of a ticket." `SETicketError` is the base the module's ticket errors use, as `SETicketTimingError` does.
- `SETicketProgressNoJournal(SETicketProgressError)`, "Raised when a stop is recorded for a ticket that has no journal."
- Each takes `(message: str, action: str)`.

Types:
- `JournalProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.
- `ProgressWatchFactory` (`create() -> ProgressWatch`, `exit_code`) is in `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`.
- `ProgressReporter` is in `hscaffold.engine.orchestrator.run.progress.progress`.
- `ProgressReportPrinter` is in `hscaffold.core.terminal.progress.report`.
- `MachineMeter` is in `hscaffold.engine.orchestrator.limit.machine.meter`.
- `PullRequestSource` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.
- `JournalRecorder.record_event(kind, by, reason, pid) -> RunJournal` is in `hscaffold.engine.orchestrator.run.journal.journal`.
- `JournalEventKind` is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.
- `DoneTickets(root).merged() -> Set[str]` (async) is in `hscaffold.module.ticket.start.rule.done.done`.
- `TicketPlanFile(folder).tasks()` and `.waves()` are in `hscaffold.module.ticket.plan.document.document`.
- `TicketProgressFile` is in `hscaffold.module.ticket.progress.progress`.

### <a id="k12"></a>K12: Tests of the launch and end events of a ticket run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/test_journal_event.py`

**Done when:** `uv run ruff check tests/module/ticket/run/test_journal_event.py` passes. `uv run pytest tests/module/ticket/run/test_journal_event.py -n 2` fails only because `TicketRun` does not record the events yet.

**Brief:**

Write the tests, written before the code, of the events `TicketRun` writes in the journal.

- A LAUNCH event with the pid of its session process when it initialises, so that a resume after a hand stop reads as running (REQ-T06-29 criterion 2) and a run whose session died reads as stopped (criterion 3).
- An END event when it closes.

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md).

Write one `TestTicketRunJournalEvents` class with the stand-ins of `tests/module/ticket/run/` (`helpers.py`, `stand_in_worker.py`): read how the existing run tests build a `TicketRun` through `TicketRunFactory`, and run it through `asyncio.run`. Cases:
- After a run, `JournalRecorder.events()` starts with a LAUNCH whose `pid` is `os.getpid()` and ends with an END.
- A second run after a recorded STOP adds a new LAUNCH after the stop.
- A run refused by its gate before the journal exists writes no event and raises nothing from `close`.

Interface (the tests and the code meet on it): Changed `hscaffold.module.ticket.run.run.TicketRun`, an AsyncRunnable built by `TicketRunFactory`. Its constructor and public signatures are unchanged.

- `initialize()`: right after the journal is begun or adopted, it calls `self.recorder.record_event(JournalEventKind.LAUNCH, by="engine", pid=os.getpid())`.
- `close()`: when `self.recorder` was built and `self.recorder.exists()`, it calls `self.recorder.record_event(JournalEventKind.END, by="engine")`. A `SEJournalError` from it is logged at WARNING with `type(error).__name__` and never raised. `close` stays safe after a failed or partial `initialize`.

Types:
- `JournalRecorder.record_event(self, kind: JournalEventKind, by: str = "engine", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal` and `JournalRecorder.events(self) -> List[JournalEvent]` are in `hscaffold.engine.orchestrator.run.journal.journal`.
- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.
- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.
- The journal errors come from `hscaffold.engine.orchestrator.run.journal.exception`. Use their common base, as the run already does for its other journal errors.

### <a id="k13"></a>K13: Tests of the ticket review and ticket status commands, and the parity rows

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/command/ticket/ticket/test_review.py`
- `tests/command/ticket/ticket/test_status.py`
- `tests/e2e/parity/progress/test_report.py`

**Done when:** `uv run ruff check tests/command/ticket/ticket tests/e2e/parity/progress/test_report.py` passes. `uv run pytest tests/command/ticket/ticket tests/e2e/parity/progress -n 2` fails only because the sub-commands and the source do not exist yet.

**Brief:**

Write the tests, written before the code, of the two new sub-commands of `hscaffold ticket`, and remove the `xfail` marks of the three parity tests the ticket turns `carried`.

- `review <ID> --start|--end` (UC-F5-07, I-T01-01).
- `status [REFS] [--watch] [--stopped --run <ID> --reason <text>]` (UC-F5-10, REQ-T06-29, REQ-T06-13).

Specs: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-19](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [parity checklist](docs/technical/parity.md).

Files:
- `tests/command/ticket/ticket/test_review.py`: one `TestTicketReviewCommand` class. Use Typer's `CliRunner` on `HscaffoldCommand().application()` in a temporary project, and reuse `tests/command/ticket/conftest.py` and `helpers.py`, read first.
  - `ticket review T1.01 --start`, then `--end`, exit 0 and write the review time in `PROGRESS.md`.
  - Both flags, or neither, exit 2.
  - `--end` first exits 1.
- `tests/command/ticket/ticket/test_status.py`: one `TestTicketStatusCommand` class.
  - `ticket status` with no journal exits 0 and prints `No run has a journal.`
  - `ticket status --stopped --run T1.01 --reason halted` on a project with a journal exits 0 and the journal holds the stop.
  - `--stopped` alone exits 2.
  - `ticket status --help` lists `--watch`, `--stopped`, `--run` and `--reason`.
- `tests/e2e/parity/progress/test_report.py`: remove only the three `@pytest.mark.xfail(strict=True, ...)` decorators of `test_the_journal_of_a_run_can_be_reported`, `test_the_code_review_of_the_person_can_be_timed` and `test_a_run_stopped_by_hand_can_be_recorded`, and change nothing else.

Interface (the tests and the code meet on it): Changed `hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand)`. It holds no logic: no branch, loop, `try`, `with` or comprehension.

New ClassVars:
- `REVIEW_HELP: ClassVar[str] = "Time the person's code review of a ticket, with --start then --end."`
- `STATUS_HELP: ClassVar[str] = "Print the progress report of the runs once, or watch them until they end."`
- `START_HELP: ClassVar[str] = "Start the review timer."`
- `END_HELP: ClassVar[str] = "Stop the review timer and write the review time in PROGRESS.md."`
- `WATCH_HELP: ClassVar[str] = "Print the report every interval until every run has ended, been stopped or been merged."`
- `STOPPED_HELP: ClassVar[str] = "Record that the run given by --run was stopped by hand."`
- `RUN_OPTION_HELP: ClassVar[str] = "Id of the ticket whose run was stopped by hand."`
- `REASON_HELP: ClassVar[str] = "Why the run was stopped by hand."`

`register(self, app: typer.Typer) -> None` also adds `group.command(name="review", help=REVIEW_HELP)(self.review_ticket)` and `group.command(name="status", help=STATUS_HELP)(self.status_tickets)`.

`review_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)], start: Annotated[bool, typer.Option("--start", help=TicketCommand.START_HELP)] = False, end: Annotated[bool, typer.Option("--end", help=TicketCommand.END_HELP)] = False) -> None`. Its body is `code = asyncio.run(TicketReviewTimer(self._roots().project).time(ticket_id, start, end))`, then `self._leave(ctx, code)`.

`status_tickets(self, ctx: typer.Context, refs: Annotated[Optional[List[str]], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)] = None, watch: Annotated[bool, typer.Option("--watch", help=TicketCommand.WATCH_HELP)] = False, stopped: Annotated[bool, typer.Option("--stopped", help=TicketCommand.STOPPED_HELP)] = False, run: Annotated[Optional[str], typer.Option("--run", help=TicketCommand.RUN_OPTION_HELP)] = None, reason: Annotated[Optional[str], typer.Option("--reason", help=TicketCommand.REASON_HELP)] = None) -> None`. Its body is `code = asyncio.run(TicketStatus(self._roots().project).status(refs, watch, stopped, run, reason))`, then `self._leave(ctx, code)`.

Called modules:
- `TicketReviewTimer(root).time(ticket_id: str, start: bool, end: bool) -> ExitCode` (async) is in `hscaffold.module.ticket.timing.review.review`. It returns SUCCESS, USAGE when not exactly one flag is given, and FAILURE on a timing error.
- `TicketStatus(root).status(refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode` (async) is in `hscaffold.module.ticket.progress.status.status`. With no journal it prints `No run has a journal.` and returns SUCCESS. `--stopped` without `--run` returns USAGE.
- `JournalProgressSource(ProgressSource)` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`. It is imported through `TicketStatus`, so `ProgressSource.__subclasses__()` holds it once the application is built.

### <a id="k32"></a>K32: Tests of the temporary folder's volume in MachineReading and MachineMeter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K36](#k36) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py`
- `tests/engine/orchestrator/limit/machine/test_meter.py`

**Done when:** `uv run ruff check tests/model/engine/orchestrator/run/progress/machine tests/engine/orchestrator/limit/machine` passes. `uv run pytest tests/model/engine/orchestrator/run/progress/machine tests/engine/orchestrator/limit/machine -n 2` fails only because the pinned members do not exist yet.

**Brief:**

Write the tests, written before the code, of the free inodes and the free space of the volume that holds a run's temporary folder: the four new figures of `MachineReading` and the volume reader of `MachineMeter` (criterion 14).

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Specs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [repository layout](docs/specs/03-technical/repository-layout.md).

What to write:
- `tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py`: add to its existing `TestMachineReading` class without changing what the other tests check. Extend the six model tests of AGENT.md with the four fields (defaults `None`, a full valid construction, `None` stays `None`, the round trip). Parametrise the refusals, each asserting its own exception: a bool, a float, a string or a negative value for each figure, a total of 0, a free figure above its total for the inodes and for the bytes. Check the two percent methods (known, and `None` when a figure is missing) and the two `low` methods (below, exactly at and above 10 percent, and `False` when not known).
- `tests/engine/orchestrator/limit/machine/test_meter.py`: add to its existing class. A stand-in `volume_reader` giving fixed figures fills the reading. A reader that raises `OSError`, or `NotImplementedError` as on Windows, gives four `None` and the CPU and memory still read. A reader giving three values, a bool or a string gives four `None`. An inode total of 0 gives `None` inodes and keeps the bytes. A free figure above its total gives `None` for that pair only. A `temp_folder` under `tmp_path` that does not exist yet is read through its closest existing parent (the stand-in records the folder it was given). With no `temp_folder`, `meter.temp_folder == Path(tempfile.gettempdir())`. The real reader on `tmp_path` gives four ints where `os` has `statvfs`, and four `None` where it has not (choose the assertion with `hasattr(os, "statvfs")`, never skip a system).

Tests follow AGENT.md, Tests: no `__init__.py`, sentence names, no mocks, real files in `tmp_path`.

Interface (the tests and the code meet on it): Changed `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading.MachineReading` (keys are the field names, as now, with `extra="forbid"` and `frozen=True`):
- New `TEMP_FREE_INODES_PERCENT_MIN: ClassVar[float] = 10.0` and `TEMP_FREE_BYTES_PERCENT_MIN: ClassVar[float] = 10.0`: below these shares of its volume's inodes or bytes, the run's temporary folder is nearly full. They are the only definition of the thresholds: the gate and the report read them here.
- New fields, each `Optional[int] = Field(default=None, description=...)` with its own `validate_<field>` (mode before). `None` stays `None`, and means the system cannot tell:
  - `temp_free_inodes`: the inodes free on the volume of the run's temporary folder. An int of at least 0. A bool, a non-int or a negative value raises `SEMachineReadingInvalidTempFreeInodes`.
  - `temp_total_inodes`: the inodes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalInodes`.
  - `temp_free_bytes`: the bytes free on that volume for an unprivileged user. An int of at least 0. Otherwise `SEMachineReadingInvalidTempFreeBytes`.
  - `temp_total_bytes`: the bytes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalBytes`.
- New `@model_validator(mode="after") def validate_temp_volume(self) -> MachineReading`: when both inode figures are known and the free one is above the total, raises `SEMachineReadingTempFreeInodesAboveTotal`, and when both byte figures are known and the free one is above the total, raises `SEMachineReadingTempFreeBytesAboveTotal`. `validate_memory` is unchanged.
- New public methods, under the "Publicly Exposed Methods" banner after `memory_percent`:
  - `temp_free_inodes_percent(self) -> Optional[float]`: `temp_free_inodes * 100 / temp_total_inodes`, or `None` when either is not known.
  - `temp_free_bytes_percent(self) -> Optional[float]`: `temp_free_bytes * 100 / temp_total_bytes`, or `None` when either is not known.
  - `temp_inodes_low(self) -> bool`: `True` when `temp_free_inodes_percent()` is known and below `TEMP_FREE_INODES_PERCENT_MIN`.
  - `temp_bytes_low(self) -> bool`: `True` when `temp_free_bytes_percent()` is known and below `TEMP_FREE_BYTES_PERCENT_MIN`.
- A reading built without the four fields, as every existing caller does, stays valid, its four figures `None` and neither `low` method `True`.

Package `hscaffold.model.engine.orchestrator.run.progress.machine.reading.exception`:
- New classes in `machine_reading_exceptions.py`, each subclassing `SEInvalidMachineReadingException` and taking `(message: str, action: str)` as the others do: `SEMachineReadingInvalidTempFreeBytes`, `SEMachineReadingInvalidTempFreeInodes`, `SEMachineReadingInvalidTempTotalBytes`, `SEMachineReadingInvalidTempTotalInodes`, `SEMachineReadingTempFreeBytesAboveTotal`, `SEMachineReadingTempFreeInodesAboveTotal`.
- They are re-exported by the package's `__init__.py`, its `__all__` kept sorted.

Changed `hscaffold.engine.orchestrator.limit.machine.meter.MachineMeter`:
- Constructor `__init__(self, cpu_reader: Optional[Callable[[], float]] = None, memory_reader: Optional[Callable[[], Tuple[int, int]]] = None, volume_reader: Optional[Callable[[Path], Tuple[int, int, int, int]]] = None, temp_folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. Every existing call, which passes `cpu_reader` and `memory_reader` by keyword, is unchanged.
- Attribute `temp_folder (Path)`: the given folder, or `Path(tempfile.gettempdir())` when `None`.
- Attribute `volume_reader (Callable[[Path], Tuple[int, int, int, int]])`: given a folder that exists, gives `(free inodes, total inodes, free bytes, total bytes)` of its volume. The default, the private `_default_volume(folder)`, calls `os.statvfs(folder)` and gives `(f_favail, f_files, f_bavail * f_frsize, f_blocks * f_frsize)`. Where `os` has no `statvfs` (Windows), it raises `NotImplementedError`.
- New `read_volume(self) -> Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]`: calls the reader on the nearest folder that exists of `temp_folder`, itself or its closest parent, since the run's folder may not be made yet.
  - A `NotImplementedError` gives `(None, None, None, None)`, logged at DEBUG. An `OSError`, `RuntimeError`, `ValueError`, `TypeError` or `psutil.Error` gives the same, logged at WARNING with `type(error).__name__`.
  - Something that is not a tuple of four ints (a bool is no int) gives `(None, None, None, None)`, logged at WARNING.
  - Each pair is judged alone. An inode pair whose total is 0, as btrfs reports, or whose free figure is negative or above the total, gives `None, None` for the inodes, and likewise for the bytes.
  - The figures it keeps are logged at DEBUG.
- `read(self) -> MachineReading`: as now, and also fills `temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes` and `temp_total_bytes` from `read_volume()`.

### <a id="k33"></a>K33: Tests of the gate's hold while the temporary folder's volume is nearly full

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K37](#k37) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/limit/test_gate.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/limit/test_gate.py` passes. `uv run pytest tests/engine/orchestrator/limit/test_gate.py -n 2` fails only because the pinned members do not exist yet.

**Brief:**

Write the tests, written before the code, of the hold the limit gate puts on a new agent's start while the volume of the run's temporary folder is nearly full (criterion 15).

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Specs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) (criterion 2: no new agent starts while a limit is reached, and a running agent is never stopped for it), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md).

What to write, in the existing `TestLimitGate` class of `tests/engine/orchestrator/limit/test_gate.py`, without changing what the other tests check:
- Give the helper `a_gate` a stand-in `volume_reader` with plenty of room by default (for instance 50 percent free inodes and bytes), so that no test depends on the disk of the machine it runs on, and parameters to set the free shares.
- Free inodes at 5 percent: `over_machine_limit()` is `True`, `startable(10, 0) == 0` and `may_start(0)` is `False`. The same for free bytes at 5 percent.
- Exactly 10 percent free, and above it: no hold.
- A volume reader that raises `OSError` or `NotImplementedError`: no hold, the CPU and memory limits still apply.
- A reader whose figures go from 5 to 50 percent free between two calls: the starts resume.
- With `caplog` at INFO, a hold logs a record naming the inodes or the space of the temporary folder's volume and the threshold.
- The gate has no method that stops an agent (no public name other than `over_machine_limit`, `startable` and `may_start` beside its attributes), as the existing tests may already check.

Tests follow AGENT.md, Tests: sentence names, no mocks.

Interface (the tests and the code meet on it): Changed `hscaffold.engine.orchestrator.limit.gate.LimitGate`. Its constructor and its signatures are unchanged.
- `over_machine_limit(self) -> bool`: as now for the CPU and the memory, and also `True` when `reading.temp_inodes_low()` or `reading.temp_bytes_low()` of the meter's `MachineReading`: the free inodes or the free bytes of the volume of the run's temporary folder are known and below `MachineReading.TEMP_FREE_INODES_PERCENT_MIN` or `MachineReading.TEMP_FREE_BYTES_PERCENT_MIN` (10 percent).
  - Each hold is logged at INFO with its figure and the threshold, with lazy arguments: `"Free inodes of the temporary folder's volume at %.1f percent are below %s percent, so no agent starts."` and `"Free space of the temporary folder's volume at %.1f percent is below %s percent, so no agent starts."`.
  - A volume figure that is not known never counts as a hold, and is logged at DEBUG, since Windows never gives the inodes.
  - Exactly at the threshold is no hold: only below it.
- `startable(self, ready_tasks: int, running_agents: int) -> int` and `may_start(self, running_agents: int) -> bool` are unchanged, so a hold gives 0 starts and the starts resume once both figures are back at the threshold or above. The gate still has no method that stops a running agent.
- The gate defines no threshold of its own and adds no key to `OrchestratorConfig` or `src/hscaffold/conf/app.yaml`.

Types:
- `MachineMeter(cpu_reader=..., memory_reader=..., volume_reader=..., temp_folder=...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`. `volume_reader` is a `Callable[[Path], Tuple[int, int, int, int]]` giving `(free inodes, total inodes, free bytes, total bytes)`.
- `MachineReading` (`temp_inodes_low()`, `temp_bytes_low()`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`.

### <a id="k34"></a>K34: Tests of the temporary folder's figures on the report's machine line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K38](#k38) |

**Files** (only this task may change them in its wave):

- `tests/core/terminal/progress/test_report.py`

**Done when:** `uv run ruff check tests/core/terminal/progress/test_report.py` passes. `uv run pytest tests/core/terminal/progress/test_report.py -n 2` fails only because the pinned members do not exist yet.

**Brief:**

Write the tests, written before the code, of the temporary folder's free inodes and free space on the machine line of the progress report, beside the CPU and RAM, marked with a warning while below the threshold (criterion 16).

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Specs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) (criterion 3, the machine line), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).

What to write, in the existing class of `tests/core/terminal/progress/test_report.py`, without changing what the other tests check (the existing parts must still be on the line):
- A reading with 40 percent free inodes and 12.5 of 100.0 GB free: the machine line holds `Temp inodes 40.0% free (min 10%)` and `Temp space 12.5 of 100.0 GB free (min 10%)`, after the RAM part and before `Integrated`, joined by three spaces.
- A reading with 5 percent free inodes: the inodes part starts with the warning badge the theme gives in that mode, then one space. The same for 5 percent free bytes. A part at 10 percent has no badge.
- A reading without the figures: `Temp inodes not known (min 10%)` and `Temp space not known (min 10%)`, and the report still prints.
- In plain mode the line holds no escape code. In rich mode the report prints without error.

Build the readings with `MachineReading(...)` and the printer with the console fixtures of `tests/core/terminal/progress/conftest.py`. Tests follow AGENT.md, Tests: sentence names, no mocks.

Interface (the tests and the code meet on it): Changed `hscaffold.core.terminal.progress.report.ProgressReportPrinter`. Its constructor and its public signatures are unchanged.
- The private `_machine(self, report: ProgressReport) -> str` builds six parts joined by three spaces, in this order: agents, CPU, RAM (all three as now), the temporary folder's inodes, its space, and the integrated tasks (as now).
- The inodes part, with `percent = report.machine.temp_free_inodes_percent()` and `minimum = MachineReading.TEMP_FREE_INODES_PERCENT_MIN`: `f"Temp inodes {percent:.1f}% free (min {minimum:.0f}%)"`, or `f"Temp inodes not known (min {minimum:.0f}%)"` when `percent` is `None`.
- The space part, with `free = report.machine.temp_free_bytes`, `total = report.machine.temp_total_bytes` and `minimum = MachineReading.TEMP_FREE_BYTES_PERCENT_MIN`: `f"Temp space {free / GIB_BYTES:.1f} of {total / GIB_BYTES:.1f} GB free (min {minimum:.0f}%)"`, or `f"Temp space not known (min {minimum:.0f}%)"` when either is `None`.
- While `report.machine.temp_inodes_low()` is `True`, the inodes part starts with the warning badge, `self.console.theme.badge(LineKind.WARNING, self.console.probe.is_plain())`, and one space. Likewise the space part while `report.machine.temp_bytes_low()` is `True`.
- `lines(report)` and `print_report(report)` are unchanged otherwise: the plain form holds no escape, return or box drawing, and the report printed once by `hscaffold ticket status` is the same.

Types:
- `MachineReading` (`temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes`, `temp_total_bytes`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `temp_inodes_low()`, `temp_bytes_low()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`. Each new figure is `Optional[int]`, `None` when not known.
- `LineKind` is in `hscaffold.core.terminal.output.theme.enums`.

### <a id="k35"></a>K35: Tests that a ticket run and ticket status read the volume of the worktrees

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K39](#k39) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/run/volume/test_volume.py`
- `tests/module/ticket/progress/status/test_volume.py`

**Done when:** `uv run ruff check tests/module/ticket/run/run/volume tests/module/ticket/progress/status/test_volume.py` passes. `uv run pytest tests/module/ticket/run/run/volume tests/module/ticket/progress/status/test_volume.py -n 2` fails only because the pinned members, or `TicketStatus` itself, do not exist yet.

**Brief:**

Write the tests, written before the code, that the meters a ticket run and `hscaffold ticket status` build by default read the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits, and not the system's temporary folder (criteria 14 to 16).

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Specs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).

What to write:
- `tests/module/ticket/run/run/volume/test_volume.py`: one `TestTicketRunVolume` class. `TicketRun(tmp_path, "T1.01").limit.meter.temp_folder == WorktreeFolder(tmp_path, "T1.01").path`. A `LimitGate` given as `limit` is kept as it is.
- `tests/module/ticket/progress/status/test_volume.py`: one `TestTicketStatusVolume` class. `TicketStatus(tmp_path).meter.temp_folder == WorktreeFolder(tmp_path, "T1.01").path`. A `MachineMeter` given as `meter` is kept as it is.

Build nothing on disk beyond `tmp_path`: both constructors touch no disk. Tests follow AGENT.md, Tests: no `__init__.py`, one class per file, sentence names, no mocks.

Interface (the tests and the code meet on it): Changed `hscaffold.module.ticket.run.run.TicketRun`. Its constructor and its public signatures are unchanged.
- When no `limit` is given, `self.limit = LimitGate(MachineMeter(temp_folder=WorktreeFolder(root, ticket_id).path))`: the gate reads the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits (`<worktree>.tmp/`). A given `limit` is kept as it is.

Changed `hscaffold.module.ticket.progress.status.status.TicketStatus`. Its constructor and its public signatures are unchanged.
- The meter is stored as the attribute `meter`. When no `meter` is given, `self.meter = MachineMeter(temp_folder=WorktreeFolder(root, "").path)`, so the report printed once by `hscaffold ticket status` reads the same volume as the run. A given `meter` is kept as it is.

Types:
- `WorktreeFolder(checkout: Path, ticket: str)` is in `hscaffold.engine.orchestrator.worktree.worktree`. Its property `path` is `.<checkout name>-hscaffold` in the resolved checkout's parent folder, whatever the ticket, and the constructor touches no disk.
- `MachineMeter(..., temp_folder: Optional[Path] = None, ...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`, with the attribute `temp_folder (Path)`.
- `LimitGate(meter, config=None)` is in `hscaffold.engine.orchestrator.limit.gate`, with the attribute `meter`.
- `TicketRun(root, ticket_id, ...)` keeps its gate as the attribute `limit`.

### <a id="k14"></a>K14: Build the journal event model and RunJournal events

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K17](#k17), [K19](#k19), [K30](#k30) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/journal/event/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/event/event.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/journal_event_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/journal.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/exception/run_journal_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/journal tests/engine/orchestrator/run/journal -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/engine/orchestrator/run/journal` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/journal` all pass.

**Brief:**

Build the `events` of the run journal that E-F5-03 lists: a new `JournalEvent` model, its kind enum and exceptions, and `RunJournal.events` with `with_event` and `last_event`. The hand stop (REQ-T06-13) and the launches, starts and ends that REQ-T06-29 reads are recorded as events.

Specs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [repository layout](docs/specs/03-technical/repository-layout.md), [architecture](docs/technical/architecture.md).

Rules:
- Follow AGENT.md's Pydantic models: a `Field(description=...)` and a `validate_<field>` (mode before) raising its own exception for every field, `extra="forbid"` and `frozen=True`.
- Models import only `hscaffold.model` and `hscaffold.core.exception`, and never log.
- Write each message as `Invalid <field>: {value!r}.` then `Must ...`.
- **A journal without events must dump byte for byte as before** (the wrap serialiser leaves `events` out when it is empty), so existing state.json files and tests do not change.
- Keep `with_task` passing the events on.

The tests of K01 are in `tests/model/engine/orchestrator/run/journal/`.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.event.enums`:
- `@unique class JournalEventKind(StrEnum)`, sorted by name: `END = "end"`, `LAUNCH = "launch"`, `START = "start"`, `STOP = "stop"`.

Module `hscaffold.model.engine.orchestrator.run.journal.event.event`:
- `class JournalEvent(BaseModel)`. Its `model_config` is `ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)`.
- `PID_MIN: ClassVar[int] = 1`.
- `time: datetime`: required and timezone-aware, converted to UTC. An ISO 8601 string is accepted. A naive time, or anything that is not a datetime or an ISO string, raises `SEJournalEventInvalidTime`.
- `kind: JournalEventKind`: required. An enum member or its value is accepted. Anything else raises `SEJournalEventInvalidKind`.
- `by: str = "engine"`: stripped. `None` becomes `"engine"`. An empty string or a non-string raises `SEJournalEventInvalidBy`.
- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SEJournalEventInvalidReason`.
- `pid: Optional[int] = None`: an int of at least `PID_MIN`. A bool, a non-int or a lower value raises `SEJournalEventInvalidPid`.

Package `hscaffold.model.engine.orchestrator.run.journal.event.exception`:
- The classes are defined in `journal_event_exceptions.py` and re-exported through a sorted `__all__`.
- `SEInvalidJournalEventException(SEInvalidModelException)` comes first. `SEInvalidModelException` is in `hscaffold.core.exception`.
- The others subclass it: `SEJournalEventInvalidBy`, `SEJournalEventInvalidKind`, `SEJournalEventInvalidPid`, `SEJournalEventInvalidReason`, `SEJournalEventInvalidTime`.
- Every exception takes `(message: str, action: str)`, as the other model exceptions do.

Changed `hscaffold.model.engine.orchestrator.run.journal.journal.RunJournal`:
- New field `events: List[JournalEvent] = []` (key `events`), validated by `validate_events` (mode before). `None` becomes `[]`. A list of `JournalEvent` or of dictionaries is accepted. Anything else, or an item that is refused, raises `SERunJournalInvalidEvents`. This new exception subclasses `SEInvalidRunJournalException`, sits in `run_journal_exceptions.py` and is re-exported by `hscaffold.model.engine.orchestrator.run.journal.exception`.
- `@model_serializer(mode="wrap") def serialize_journal(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: leaves the `events` key out when the list is empty, so a journal without events dumps as before.
- `with_task(self, task: JournalTask) -> RunJournal`: unchanged, except that it keeps `events`.
- New `with_event(self, event: JournalEvent) -> RunJournal`: a new journal with the event appended. This journal is unchanged.
- New `last_event(self, kinds: List[JournalEventKind]) -> Optional[JournalEvent]`: the last event, in list order, whose kind is in `kinds`, or `None`.

### <a id="k15"></a>K15: Build the RunStatus and PullRequestLine models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K19](#k19), [K21](#k21), [K30](#k30) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/progress/run/status/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/status/enums.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/status/status.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/run_status_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/pull/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/line.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/pull_request_line_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/progress` all pass.

**Brief:**

Build two models: `RunStatus`, the state the watch gives a run, with its `RunWatchState` enum, and `PullRequestLine`, the counted checks of a ticket's pull request and whether it conflicts.

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criteria 1 to 3 and 5 to 7, [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [architecture](docs/technical/architecture.md).

Follow AGENT.md's Pydantic models: a `Field(description=...)` and a `validate_<field>` (mode before) for every field, bools refused where a number is expected, `extra="forbid"` and `frozen=True`. The models never log. The tests of K02 are in `tests/model/engine/orchestrator/run/progress/run/status/` and `tests/model/engine/orchestrator/run/progress/pull/line/`.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.progress.run.status.enums`:
- `@unique class RunWatchState(StrEnum)`: `ENDED = "ended"`, `FAILED = "failed"`, `LIVE = "live"`, `MERGED = "merged"`, `STALLED = "stalled"`, `STOPPED = "stopped"`.

Module `hscaffold.model.engine.orchestrator.run.progress.run.status.status`:
- `class RunStatus(BaseModel)`, with `model_config = ConfigDict(extra="forbid", frozen=True)`.
- `ticket_id: str`: stripped and non-empty, else `SERunStatusInvalidTicketId`.
- `state: RunWatchState`: a member or its value, else `SERunStatusInvalidState`.
- `stopped_s: float = 0.0`: `None` becomes `0.0`. An int or float of at least 0 is returned as a float. A bool or a negative value raises `SERunStatusInvalidStopped`.
- `silent_s: Optional[float] = None`: `None`, or a number of at least 0 returned as a float. A bool or a negative value raises `SERunStatusInvalidSilent`.
- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SERunStatusInvalidReason`.
- Public method `is_over(self) -> bool`: `True` when the state is `ENDED`, `FAILED`, `MERGED` or `STOPPED`.

Package `hscaffold.model.engine.orchestrator.run.progress.run.status.exception`:
- Defined in `run_status_exceptions.py`, re-exported through a sorted `__all__`.
- `SEInvalidRunStatusException(SEInvalidModelException)` comes first. The others subclass it: `SERunStatusInvalidReason`, `SERunStatusInvalidSilent`, `SERunStatusInvalidState`, `SERunStatusInvalidStopped`, `SERunStatusInvalidTicketId`.
- Each takes `(message: str, action: str)`.

Module `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`:
- `class PullRequestLine(BaseModel)`, with `model_config = ConfigDict(extra="forbid", frozen=True)` and `NUMBER_MIN: ClassVar[int] = 1`.
- `ticket_id: str`: stripped and non-empty, else `SEPullRequestLineInvalidTicketId`.
- `number: int`: an int of at least `NUMBER_MIN`, with bools refused, else `SEPullRequestLineInvalidNumber`.
- `base: str`: stripped and non-empty, else `SEPullRequestLineInvalidBase`.
- `passed: int = 0`, `failed: int = 0`, `pending: int = 0`: `None` becomes 0. An int of at least 0 is accepted. A bool, a non-int or a negative value raises `SEPullRequestLineInvalidCount`, one validator for the three fields.
- `conflicts: bool = False`: `None` becomes `False`. A non-bool raises `SEPullRequestLineInvalidConflicts`.

Package `hscaffold.model.engine.orchestrator.run.progress.pull.line.exception`:
- Defined in `pull_request_line_exceptions.py`, re-exported through a sorted `__all__`.
- `SEInvalidPullRequestLineException(SEInvalidModelException)` comes first. The others subclass it: `SEPullRequestLineInvalidBase`, `SEPullRequestLineInvalidConflicts`, `SEPullRequestLineInvalidCount`, `SEPullRequestLineInvalidNumber`, `SEPullRequestLineInvalidTicketId`.

### <a id="k16"></a>K16: Add the orchestrator.stall-after-s key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K30](#k30), [K20](#k20), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/orchestrator/config.py`
- `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`
- `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`
- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run pytest tests/model/core/config -n 2`, `uv run pytest tests/model/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config/orchestrator` and `uv run mypy src/hscaffold/model/core/config/orchestrator` all pass.

**Brief:**

Add the key `orchestrator.stall-after-s` of REQ-T06-29 (Proposed, default 1,200) to `OrchestratorConfig`, with its validator and exception.

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criterion 1, [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).

Write the field, validator and exception the same way as `report_interval_s`. In `src/hscaffold/conf/app.yaml`, the setup interview topic "Orchestration of agents" lists the orchestrator keys it sets. Add `orchestrator.stall-after-s` after `orchestrator.report-interval-s` only if the tests of `tests/module/setup` or `tests/conf` require every orchestrator key to be listed there. Otherwise leave app.yaml unchanged, and say which in your hand-off. Check that `tests/model/engine/orchestrator/run/progress/report/test_report.py` still passes with the new field in the dumped limits. The tests of K03 are in `tests/model/core/config/orchestrator/test_config.py`.

Interface (the tests and the code meet on it): Changed `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`:
- New `STALL_AFTER_S_MIN: ClassVar[int] = 1`.
- New field `stall_after_s: int = Field(default=1200, description="The seconds without a change of the journal after which a run in which no agent works is stalled.")`. In harness.yaml its key is `stall-after-s`, through the aliases the section already uses.
- `@field_validator("stall_after_s", mode="before") def validate_stall_after_s(cls, value: JsonValue) -> int`: `None` becomes 1200. An int that is no bool and is at least `STALL_AFTER_S_MIN` is returned. Anything else raises `SEOrchestratorConfigInvalidStallAfter("Invalid orchestrator.stall-after-s: {value!r}.", "Must be an integer of at least 1.")`.

New exception `SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException)`:
- In `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, sorted by name with the others.
- Re-exported, sorted, by `hscaffold.model.core.config.orchestrator.exception`.

### <a id="k18"></a>K18: Build ProgressEntryReader and SessionProbe

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/progress/entry/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/entry/entry.py`
- `src/hscaffold/engine/orchestrator/run/progress/session/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/session/session.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress/entry tests/engine/orchestrator/run/progress/session -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress` all pass.

**Brief:**

Build two helpers of the report.

- `ProgressEntryReader` reads an entry (a journal, a worktree, a branch, a file). When the entry disappears while it is read, it is left out with a WARNING and the rest is read (REQ-T06-29 criterion 4, L-138).
- `SessionProbe` tells whether the session process of a run is alive, with psutil (a dependency already) and never a signal (criterion 3, L-66).

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [platforms](docs/specs/05-non-functional/platforms.md) (Windows, macOS and Linux), [architecture](docs/technical/architecture.md).

Rules:
- Each class takes its logger last and stores it itself.
- Use lazy log arguments, and log `type(error).__name__`, never the error text.
- Open files with `encoding="utf-8"`.
- The only module-level code is the TypeVar `EntryT`.

The tests of K05 are in `tests/engine/orchestrator/run/progress/entry/` and `tests/engine/orchestrator/run/progress/session/`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.entry.entry`:
- `EntryT = TypeVar("EntryT")`.
- `class ProgressEntryReader`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.
- `read(self, entry: str, reader: Callable[[], EntryT]) -> Optional[EntryT]`:
  - Returns `reader()`.
  - When `reader()` raises `OSError` (`FileNotFoundError`, `NotADirectoryError` and the rest) or `SEJournalUnreadable` (from `hscaffold.engine.orchestrator.run.journal.exception`), it logs at WARNING `Left out %s: it changed while the report read it (%s).` with the entry and `type(error).__name__`, and returns `None`.
  - Any other exception propagates.
- `folders(self, folder: Path) -> List[Path]`: the sub-folders of the folder, sorted. A file is left out. `[]` with a warning when the folder is gone. A sub-folder that is gone by the time it is checked is left out.
- `text(self, path: Path) -> Optional[str]`: the UTF-8 text, `None` with a warning when the file is gone.
- `modified_at(self, path: Path) -> Optional[datetime]`: the modification time as a timezone-aware UTC datetime, `None` with a warning when the file is gone.

Module `hscaffold.engine.orchestrator.run.progress.session.session`:
- `class SessionProbe`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.
- `alive(self, pid: Optional[int]) -> bool`:
  - `False` for `None`.
  - Otherwise `psutil.pid_exists(pid)` and a status that is not `psutil.STATUS_ZOMBIE`.
  - `psutil.NoSuchProcess` gives `False`. `psutil.AccessDenied` gives `True`, since the process exists.
  - **It never sends a signal.** `os.kill(pid, 0)` ends the process on Windows.

### <a id="k23"></a>K23: Build the review timer and TicketProgressFile.moments

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K10](#k10) | [K26](#k26), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/progress/progress.py`
- `src/hscaffold/module/ticket/timing/review/__init__.py`
- `src/hscaffold/module/ticket/timing/review/review.py`
- `src/hscaffold/module/ticket/timing/exception/ticket_timing_errors.py`
- `src/hscaffold/module/ticket/timing/exception/__init__.py`
- `tests/module/ticket/timing/review/test_review.py`

**Done when:** `uv run pytest tests/module/ticket/progress tests/module/ticket/timing -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/progress src/hscaffold/module/ticket/timing` and `uv run mypy src/hscaffold/module/ticket/progress src/hscaffold/module/ticket/timing` all pass.

**Brief:**

Build the timer of the person's code review (UC-F5-07 steps 2 and 4, ticket criterion 11, parity row `progress-review`). `begin` and `end` write timed events in `docs/tickets/<ID>/PROGRESS.md`, and the end gives the review time. Add `moments(prefix)` to `TicketProgressFile` so that the timer reads the times of its events back.

Specs: [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [security](docs/specs/05-non-functional/security.md), [architecture](docs/technical/architecture.md).

Rules:
- The review needs no network and no Git host.
- **Never log ticket text**, only IDs, counts and paths.
- Log at ERROR before each raise.
- Keep every other line of `PROGRESS.md` as it is.
- Async methods come after the sync ones.

The tests of K10 are `tests/module/ticket/progress/test_moment.py`, `tests/module/ticket/timing/review/test_review.py` and `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`. The existing tests of both folders must still pass.
The method that opens a review is `begin`, not `start`: the runnable-lifecycle convention rule refuses any method named start or stop. K10's tests/module/ticket/timing/review/test_review.py is integrated with `timer.start(TICKET)`: in it, replace every `timer.start(TICKET)` with `timer.begin(TICKET)`, the parametrised method names ["start", "end"] with ["begin", "end"], and the test names that say start where they mean the method. The `start` and `end` flags of `time(ticket_id, start, end)` and the event texts stay as they are.

Interface (the tests and the code meet on it): Changed `hscaffold.module.ticket.progress.progress.TicketProgressFile`. New public method `moments(self, prefix: str) -> List[datetime]`:
- Gives the UTC times (timezone-aware) of the events of the events section whose text, after its time, starts with `prefix`, oldest first.
- `[]` when the file or the section is absent.
- An event whose time does not parse with `MOMENT_FORMAT` is skipped, with a WARNING.

Module `hscaffold.module.ticket.timing.review.review`:
- `class TicketReviewTimer(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id) -> Path` and `ticket_id(text) -> str`.
- `STARTED_EVENT: ClassVar[str] = "Code review started."`.
- `ENDED_PREFIX: ClassVar[str] = "Code review ended"`.
- `ENDED_EVENT: ClassVar[str] = "Code review ended after {duration} ({seconds} s)."`, with the duration written `HH:MM:SS`.
- `STARTED_TEXT: ClassVar[str] = "Review timer of {ticket} started."`.
- `ENDED_TEXT: ClassVar[str] = "Review of {ticket} took {duration}."`.
- `USAGE_TEXT: ClassVar[str] = "Give exactly one of --start and --end."`.
- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `clock` defaults to the UTC clock.

Methods:
- `begin(self, ticket_id: str) -> None`: adds `STARTED_EVENT`, stamped `clock()`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.
  - Raises `SETicketTimingReviewNoTicket` when `folder(ticket_id)` does not exist.
  - Raises `SETicketTimingReviewRunning` when the last `STARTED_EVENT` moment is later than the last `ENDED_PREFIX` moment, or there is no end.
- `end(self, ticket_id: str) -> int`: the whole seconds from the last start without an end to `clock()`, written as `ENDED_EVENT`.
  - Raises `SETicketTimingReviewNoTicket` as `begin` does.
  - Raises `SETicketTimingReviewNotStarted` when no start is open.
- `async time(self, ticket_id: str, start: bool, end: bool) -> ExitCode`:
  - Prints `USAGE_TEXT` and returns `ExitCode.USAGE` unless exactly one of `start` and `end` is `True`.
  - Calls `begin` or `end`, prints `STARTED_TEXT` or `ENDED_TEXT` and returns `ExitCode.SUCCESS`.
  - On a `SETicketTimingError` it prints the error's message and returns `ExitCode.FAILURE`.
  - It never logs a ticket text.

New errors in `hscaffold.module.ticket.timing.exception` (file `ticket_timing_errors.py`, re-exported in a sorted `__all__`), each subclassing `SETicketTimingError` and taking `(message: str, action: str)`:
- `SETicketTimingReviewNoTicket`: "Raised when the ticket of a review has no folder."
- `SETicketTimingReviewNotStarted`: "Raised when a review ends without a start."
- `SETicketTimingReviewRunning`: "Raised when a review starts while one is running."

`ExitCode` (SUCCESS 0, FAILURE 1, USAGE 2) is in `hscaffold.core.exception.enums`.

### <a id="k36"></a>K36: Read the temporary folder's volume in MachineReading and MachineMeter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K32](#k32) | [K30](#k30), [K37](#k37), [K38](#k38), [K40](#k40), [K28](#k28), [K39](#k39) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/reading.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/machine_reading_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/limit/machine/meter.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/progress tests/engine/orchestrator/limit tests/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/engine/orchestrator/run/progress/machine src/hscaffold/engine/orchestrator/limit/machine` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/progress/machine src/hscaffold/engine/orchestrator/limit/machine` all pass.

**Brief:**

Make the machine meter read the free and total inodes and bytes of the volume that holds the run's temporary folder, and add those four figures to `MachineReading` (criterion 14).

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Specs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) (criterion 6: figures `not known` only if the system gives none), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [architecture](docs/technical/architecture.md).

Rules:
- Follow AGENT.md's Pydantic models: a `Field(description=...)` and a `validate_<field>` (mode before) raising its own exception for every field, written as `Invalid <field>: {value!r}.` then `Must ...`, as the existing fields of `MachineReading` do. Models never log.
- The meter takes its new reader and folder before `logger`, which stays last. Log with lazy arguments, `type(error).__name__` for a failure, and never a path's contents.
- Read the volume the way the CPU and memory are read: an injectable reader, and `None` where the system cannot tell.
- Add no key to `OrchestratorConfig` or `src/hscaffold/conf/app.yaml`.
- Every existing test of `tests/engine/orchestrator/limit`, `tests/engine/orchestrator/run/progress`, `tests/model/engine/orchestrator/run/progress` and `tests/e2e/parity/progress` must still pass.

The tests of K32 are in `tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py` and `tests/engine/orchestrator/limit/machine/test_meter.py`.

Interface (the tests and the code meet on it): Changed `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading.MachineReading` (keys are the field names, as now, with `extra="forbid"` and `frozen=True`):
- New `TEMP_FREE_INODES_PERCENT_MIN: ClassVar[float] = 10.0` and `TEMP_FREE_BYTES_PERCENT_MIN: ClassVar[float] = 10.0`: below these shares of its volume's inodes or bytes, the run's temporary folder is nearly full. They are the only definition of the thresholds: the gate and the report read them here.
- New fields, each `Optional[int] = Field(default=None, description=...)` with its own `validate_<field>` (mode before). `None` stays `None`, and means the system cannot tell:
  - `temp_free_inodes`: the inodes free on the volume of the run's temporary folder. An int of at least 0. A bool, a non-int or a negative value raises `SEMachineReadingInvalidTempFreeInodes`.
  - `temp_total_inodes`: the inodes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalInodes`.
  - `temp_free_bytes`: the bytes free on that volume for an unprivileged user. An int of at least 0. Otherwise `SEMachineReadingInvalidTempFreeBytes`.
  - `temp_total_bytes`: the bytes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalBytes`.
- New `@model_validator(mode="after") def validate_temp_volume(self) -> MachineReading`: when both inode figures are known and the free one is above the total, raises `SEMachineReadingTempFreeInodesAboveTotal`, and when both byte figures are known and the free one is above the total, raises `SEMachineReadingTempFreeBytesAboveTotal`. `validate_memory` is unchanged.
- New public methods, under the "Publicly Exposed Methods" banner after `memory_percent`:
  - `temp_free_inodes_percent(self) -> Optional[float]`: `temp_free_inodes * 100 / temp_total_inodes`, or `None` when either is not known.
  - `temp_free_bytes_percent(self) -> Optional[float]`: `temp_free_bytes * 100 / temp_total_bytes`, or `None` when either is not known.
  - `temp_inodes_low(self) -> bool`: `True` when `temp_free_inodes_percent()` is known and below `TEMP_FREE_INODES_PERCENT_MIN`.
  - `temp_bytes_low(self) -> bool`: `True` when `temp_free_bytes_percent()` is known and below `TEMP_FREE_BYTES_PERCENT_MIN`.
- A reading built without the four fields, as every existing caller does, stays valid, its four figures `None` and neither `low` method `True`.

Package `hscaffold.model.engine.orchestrator.run.progress.machine.reading.exception`:
- New classes in `machine_reading_exceptions.py`, each subclassing `SEInvalidMachineReadingException` and taking `(message: str, action: str)` as the others do: `SEMachineReadingInvalidTempFreeBytes`, `SEMachineReadingInvalidTempFreeInodes`, `SEMachineReadingInvalidTempTotalBytes`, `SEMachineReadingInvalidTempTotalInodes`, `SEMachineReadingTempFreeBytesAboveTotal`, `SEMachineReadingTempFreeInodesAboveTotal`.
- They are re-exported by the package's `__init__.py`, its `__all__` kept sorted.

Changed `hscaffold.engine.orchestrator.limit.machine.meter.MachineMeter`:
- Constructor `__init__(self, cpu_reader: Optional[Callable[[], float]] = None, memory_reader: Optional[Callable[[], Tuple[int, int]]] = None, volume_reader: Optional[Callable[[Path], Tuple[int, int, int, int]]] = None, temp_folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. Every existing call, which passes `cpu_reader` and `memory_reader` by keyword, is unchanged.
- Attribute `temp_folder (Path)`: the given folder, or `Path(tempfile.gettempdir())` when `None`.
- Attribute `volume_reader (Callable[[Path], Tuple[int, int, int, int]])`: given a folder that exists, gives `(free inodes, total inodes, free bytes, total bytes)` of its volume. The default, the private `_default_volume(folder)`, calls `os.statvfs(folder)` and gives `(f_favail, f_files, f_bavail * f_frsize, f_blocks * f_frsize)`. Where `os` has no `statvfs` (Windows), it raises `NotImplementedError`.
- New `read_volume(self) -> Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]`: calls the reader on the nearest folder that exists of `temp_folder`, itself or its closest parent, since the run's folder may not be made yet.
  - A `NotImplementedError` gives `(None, None, None, None)`, logged at DEBUG. An `OSError`, `RuntimeError`, `ValueError`, `TypeError` or `psutil.Error` gives the same, logged at WARNING with `type(error).__name__`.
  - Something that is not a tuple of four ints (a bool is no int) gives `(None, None, None, None)`, logged at WARNING.
  - Each pair is judged alone. An inode pair whose total is 0, as btrfs reports, or whose free figure is negative or above the total, gives `None, None` for the inodes, and likewise for the bytes.
  - The figures it keeps are logged at DEBUG.
- `read(self) -> MachineReading`: as now, and also fills `temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes` and `temp_total_bytes` from `read_volume()`.

### <a id="k17"></a>K17: Record journal events in JournalRecorder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K14](#k14) | [K20](#k20), [K25](#k25), [K24](#k24), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/journal/journal.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/journal -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/journal` and `uv run mypy src/hscaffold/engine/orchestrator/run/journal` all pass.

**Brief:**

Add `record_event` and `events` to `JournalRecorder`, and keep the events through `adopt_plan` and every task transition. The journal then holds the hand stop of REQ-T06-13 and the launch and end of each run that REQ-T06-29 reads.

Specs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [architecture](docs/technical/architecture.md).

Rules:
- The write goes through `save`, which is atomic.
- **Never log the reason**, only the kind, the ticket and the type names.
- Log at ERROR before each raise, with the multi-sentence message shape of AGENT.md.
- `_build_journal` must carry over the events of the `kept` journal when it adopts a plan. Pass them in explicitly. Do not invent a helper module.

The tests of K04 are in `tests/engine/orchestrator/run/journal/test_event.py`. The existing tests of the folder must still pass.

Interface (the tests and the code meet on it): Changed `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`. Its constructor is unchanged: `(git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None)`.

New public method `record_event(self, kind: JournalEventKind, by: str = "engine", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal`:
- Reads the journal and builds `JournalEvent(time=self.clock() in UTC, kind, by, reason, pid)`.
- Appends it with `RunJournal.with_event`, saves the journal atomically with `save` and returns it.
- Raises `SEJournalMissing` when there is no journal and `SEJournalUnreadable` when it cannot be read.
- Raises `SEJournalTransitionRefused` when the model refuses the event (`SEInvalidJournalEventException` or `ValidationError`), and `SEJournalUnwritable` when the journal cannot be written.
- Logs the kind and the ticket, never the reason.

New public method `events(self) -> List[JournalEvent]`: the events of the journal, oldest first, `[]` when there is no journal. Raises `SEJournalUnreadable`.

Changed `adopt_plan`: the new journal keeps the events of the existing one. Every task transition keeps the events, through `RunJournal.with_task`.

Types:
- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.
- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.
- `RunJournal.events: List[JournalEvent]`, `RunJournal.with_event(event) -> RunJournal` and `RunJournal.last_event(kinds) -> Optional[JournalEvent]` are in `hscaffold.model.engine.orchestrator.run.journal.journal`.
- The errors come from `hscaffold.engine.orchestrator.run.journal.exception`.

### <a id="k19"></a>K19: Build RunTimeline, the judge of a run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K14](#k14), [K15](#k15) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/progress/timeline/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/timeline/timeline.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress/timeline -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress/timeline` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress/timeline` all pass.

**Brief:**

Build `RunTimeline`, which tells a run's state from its journal events, the time the journal last changed and its session. Each rule closes one lesson of REQ-T06-29.

- A healthy run inside a long tool call is never stalled (L-197).
- A run resumed after a hand stop is running again (L-194).
- A run whose session died is stopped (L-66).
- A run that ended, failed or was merged is over (criterion 7).

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [architecture](docs/technical/architecture.md).

Rules:
- Apply the rules in exactly the pinned order, and log each decision at DEBUG and the result at INFO, never a reason text.
- Use `match`/`case` on enums where it branches on one.

The tests of K06 are in `tests/engine/orchestrator/run/progress/timeline/`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.timeline.timeline`:
- `class RunTimeline`, constructor `__init__(self, probe: Optional[SessionProbe] = None, logger: Optional[Logger] = None) -> None`. `probe` defaults to `SessionProbe()`. Attributes: `probe`, `logger`.
- `RESUME_KINDS: ClassVar[List[JournalEventKind]] = [JournalEventKind.LAUNCH, JournalEventKind.START]`.
- `SESSION_GONE_TEXT: ClassVar[str] = "the session process is gone"`.

`stopped_s(self, journal: RunJournal, now: datetime) -> float`: the sum, over each STOP event, of the time from it to the first LAUNCH or START event after it, or to `now` when there is none. 0.0 without a stop.

`state(self, journal: RunJournal, changed_at: Optional[datetime], now: datetime, stall_after_s: int, merged: bool = False) -> RunStatus`. The rules, applied in this order ("last resume" is the last LAUNCH or START event):
1. `merged`: MERGED.
2. An END event after the last resume, or with no resume at all: FAILED when a task is in state `failed`, else ENDED.
3. A STOP event after the last resume: STOPPED, with `reason` the stop's reason.
4. No resume event, or `probe.alive(pid of the last resume)` is `False`: ENDED when `journal.is_finished()`, else STOPPED with `reason=SESSION_GONE_TEXT`.
5. A task in state `running`: LIVE.
6. `changed_at` known and `now - changed_at` above `stall_after_s` seconds: STALLED, with `silent_s` that time.
7. Otherwise LIVE.

Every result carries `ticket_id=journal.ticket` and `stopped_s=self.stopped_s(journal, now)`. `silent_s` is `now - changed_at` in seconds when `changed_at` is known.

Types:
- `SessionProbe.alive(pid: Optional[int]) -> bool` is in `hscaffold.engine.orchestrator.run.progress.session.session`.
- `RunStatus` (`ticket_id`, `state`, `stopped_s`, `silent_s`, `reason`, `is_over()`) is in `hscaffold.model.engine.orchestrator.run.progress.run.status.status`.
- `RunWatchState` (ENDED, FAILED, LIVE, MERGED, STALLED, STOPPED) is in `...run.progress.run.status.enums`.
- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) and `JournalEventKind` (END, LAUNCH, START, STOP) are in `hscaffold.model.engine.orchestrator.run.journal.event`.
- `RunJournal.events`, `RunJournal.last_event(kinds)`, `is_finished()` and `tasks` come from the model, and `JournalTaskState` from `hscaffold.model.engine.orchestrator.run.journal.enums`.

### <a id="k21"></a>K21: Build the pull-request counter and its abstract source

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K15](#k15) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/progress/pull/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/pull/pull.py`
- `src/hscaffold/engine/orchestrator/run/progress/pull/source/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/pull/source/source.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress/pull -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress/pull` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress/pull` all pass.

**Brief:**

Build `PullRequestCounter` and the abstract `PullRequestSource` of the report's pull-request lines.

- A check that was cancelled or timed out counts as failed, never as passed or pending (REQ-T06-29 criterion 5, L-143).
- A pull request that conflicts with the development branch says so, whatever its checks (criterion 6, L-110).

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [architecture](docs/technical/architecture.md).

Rules:
- The counter reads what the Git host adapters already report (`PullRequest.checks`), and no adapter is changed.
- Count any state other than SUCCESS and PENDING as failed, so that a state a host adds later is never counted as passed.
- Use `match`/`case` on `CheckState`.

The tests of K08 are in `tests/engine/orchestrator/run/progress/pull/`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.pull.source.source`:
- `class PullRequestSource(ABC)`.
- `@abstractmethod read(self) -> List[PullRequestLine]`: the line of each ticket's pull request. Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the host cannot be read.

Module `hscaffold.engine.orchestrator.run.progress.pull.pull`:
- `class PullRequestCounter`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.
- `CONFLICT_TEXT: ClassVar[str] = "PR #{number} of {ticket}: conflicts with {base}"`.
- `CHECKS_TEXT: ClassVar[str] = "PR #{number} of {ticket}: {passed} passed, {failed} failed, {pending} pending"`.
- `count(self, ticket_id: str, request: PullRequest, conflicts: bool = False) -> PullRequestLine`: `number=request.number`, `base=request.base`. Each `request.checks` item whose `state` is `CheckState.SUCCESS` counts as passed, `CheckState.PENDING` as pending, and any other state as failed: FAILURE, and any state a host maps from cancelled or timed out. Logs the counts at DEBUG.
- `text(self, line: PullRequestLine) -> str`: `CONFLICT_TEXT` when `line.conflicts`, whatever the counts, else `CHECKS_TEXT`.

Types:
- `PullRequestLine` (`ticket_id`, `number`, `base`, `passed`, `failed`, `pending`, `conflicts`) is in `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`.
- `PullRequest` (`number`, `base`, `checks: List[CheckRun]`) is in `hscaffold.model.extension.adapter.git.pull.request.request`.
- `CheckRun` (with its `state`) is in `hscaffold.model.extension.adapter.git.run.check.run`.
- `CheckState` (FAILURE, PENDING, SUCCESS) is in `hscaffold.model.extension.adapter.git.enums`.

### <a id="k30"></a>K30: Update the READMEs of the orchestrator models, model/core/config and conf/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K14](#k14), [K15](#k15), [K16](#k16), [K36](#k36) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/README.md`
- `src/hscaffold/model/engine/orchestrator/run/journal/README.md`
- `src/hscaffold/model/engine/orchestrator/run/progress/README.md`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of `src/hscaffold/model/engine/orchestrator`, `src/hscaffold/model/engine/orchestrator/run/journal`, `src/hscaffold/model/engine/orchestrator/run/progress`, `src/hscaffold/model/core/config` and `src/hscaffold/conf`.

**Brief:**

Update five READMEs (TKT-29, the `readme` skill):
- `src/hscaffold/model/engine/orchestrator/README.md`: the new models `JournalEvent` and `JournalEventKind` with `RunJournal.events` (E-F5-03), `RunStatus` and `RunWatchState`, and `PullRequestLine`.
- `src/hscaffold/model/engine/orchestrator/run/journal/README.md`: the new `event/` package (`JournalEvent`, `JournalEventKind` and their exceptions), `RunJournal.events`, `with_event`, `last_event` and `SERunJournalInvalidEvents`, and that a journal without events is written as before (E-F5-03).
- `src/hscaffold/model/engine/orchestrator/run/progress/README.md`: the new `run/status/` package (`RunStatus`, `RunWatchState`, `is_over()`) and `pull/line/` package (`PullRequestLine`, with its counts and `conflicts`), and their exceptions (REQ-T06-29). Also the four new figures of `MachineReading` (`temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes`, `temp_total_bytes`), its thresholds `TEMP_FREE_INODES_PERCENT_MIN` and `TEMP_FREE_BYTES_PERCENT_MIN` (10 percent), its methods `temp_free_inodes_percent`, `temp_free_bytes_percent`, `temp_inodes_low` and `temp_bytes_low`, and their exceptions, written by K36: in the table of folders, the class diagram, the prose on how the machine is read and the table of fields (REQ-T06-08, the person's request of 2026-12-30).
- `src/hscaffold/model/core/config/README.md`: the key `orchestrator.stall-after-s` (Proposed, default 1,200), beside `report-interval-s`.
- `src/hscaffold/conf/README.md`: if `src/hscaffold/conf/app.yaml` now lists `orchestrator.stall-after-s` in the setup interview topic "Orchestration of agents", say so where the README describes that topic. Otherwise check the README still matches `app.yaml` and leave it as it is.

Keep their shape and draw no code graph: no task touches `.graphify/`.

Specs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md). Write British English with no em dash.

### <a id="k37"></a>K37: Hold new agents while the temporary folder's volume is nearly full

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K33](#k33), [K36](#k36) | [K40](#k40), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/limit/gate.py`

**Done when:** `uv run pytest tests/engine/orchestrator/limit tests/e2e/parity/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/limit` and `uv run mypy src/hscaffold/engine/orchestrator/limit` all pass.

**Brief:**

Make the limit gate hold a new agent's start, and log why, while the free inodes or the free bytes of the volume of the run's temporary folder are below 10 percent of that volume's (criterion 15). A running agent is never stopped for it.

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Specs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) (criterion 2), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [architecture](docs/technical/architecture.md).

Rules:
- Read the thresholds and the `low` predicates from `MachineReading`, written by K36: define none in the gate and add no configuration key.
- Keep the gate's docstring `Notes:` true: it only decides starts, and a figure that is not known never counts as over its limit.
- Log with lazy arguments.
- Every existing test of `tests/engine/orchestrator/limit`, `tests/module/ticket/run` and `tests/e2e/parity` must still pass.

The tests of K33 are in `tests/engine/orchestrator/limit/test_gate.py`.

Interface (the tests and the code meet on it): Changed `hscaffold.engine.orchestrator.limit.gate.LimitGate`. Its constructor and its signatures are unchanged.
- `over_machine_limit(self) -> bool`: as now for the CPU and the memory, and also `True` when `reading.temp_inodes_low()` or `reading.temp_bytes_low()` of the meter's `MachineReading`: the free inodes or the free bytes of the volume of the run's temporary folder are known and below `MachineReading.TEMP_FREE_INODES_PERCENT_MIN` or `MachineReading.TEMP_FREE_BYTES_PERCENT_MIN` (10 percent).
  - Each hold is logged at INFO with its figure and the threshold, with lazy arguments: `"Free inodes of the temporary folder's volume at %.1f percent are below %s percent, so no agent starts."` and `"Free space of the temporary folder's volume at %.1f percent is below %s percent, so no agent starts."`.
  - A volume figure that is not known never counts as a hold, and is logged at DEBUG, since Windows never gives the inodes.
  - Exactly at the threshold is no hold: only below it.
- `startable(self, ready_tasks: int, running_agents: int) -> int` and `may_start(self, running_agents: int) -> bool` are unchanged, so a hold gives 0 starts and the starts resume once both figures are back at the threshold or above. The gate still has no method that stops a running agent.
- The gate defines no threshold of its own and adds no key to `OrchestratorConfig` or `src/hscaffold/conf/app.yaml`.

Types:
- `MachineMeter(cpu_reader=..., memory_reader=..., volume_reader=..., temp_folder=...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`. `volume_reader` is a `Callable[[Path], Tuple[int, int, int, int]]` giving `(free inodes, total inodes, free bytes, total bytes)`.
- `MachineReading` (`temp_inodes_low()`, `temp_bytes_low()`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`.

### <a id="k38"></a>K38: Show the temporary folder's free inodes and space on the machine line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K34](#k34), [K36](#k36) | [K40](#k40) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/terminal/progress/report.py`

**Done when:** `uv run pytest tests/core/terminal/progress tests/engine/orchestrator/run/progress tests/e2e/parity/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/core/terminal/progress` and `uv run mypy src/hscaffold/core/terminal/progress` all pass.

**Brief:**

Make the machine line of the progress report show the temporary folder's free inodes and free space beside the CPU and RAM, marked with a warning while below the threshold (criterion 16). The live report and the one `hscaffold ticket status` prints once both use this printer.

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Specs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) (criterion 3), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [architecture](docs/technical/architecture.md).

Rules:
- `core/` may not import `engine/`: read the thresholds from `MachineReading`, written by K36.
- Keep the plain form free of escapes, returns and box drawing, and add the new texts under `Attributes:` if they become constants.
- Update the docstring of `_machine` to name the new parts.
- Every existing test of `tests/core/terminal`, `tests/engine/orchestrator/run/progress` and `tests/e2e/parity/progress` must still pass.

The tests of K34 are in `tests/core/terminal/progress/test_report.py`.

Interface (the tests and the code meet on it): Changed `hscaffold.core.terminal.progress.report.ProgressReportPrinter`. Its constructor and its public signatures are unchanged.
- The private `_machine(self, report: ProgressReport) -> str` builds six parts joined by three spaces, in this order: agents, CPU, RAM (all three as now), the temporary folder's inodes, its space, and the integrated tasks (as now).
- The inodes part, with `percent = report.machine.temp_free_inodes_percent()` and `minimum = MachineReading.TEMP_FREE_INODES_PERCENT_MIN`: `f"Temp inodes {percent:.1f}% free (min {minimum:.0f}%)"`, or `f"Temp inodes not known (min {minimum:.0f}%)"` when `percent` is `None`.
- The space part, with `free = report.machine.temp_free_bytes`, `total = report.machine.temp_total_bytes` and `minimum = MachineReading.TEMP_FREE_BYTES_PERCENT_MIN`: `f"Temp space {free / GIB_BYTES:.1f} of {total / GIB_BYTES:.1f} GB free (min {minimum:.0f}%)"`, or `f"Temp space not known (min {minimum:.0f}%)"` when either is `None`.
- While `report.machine.temp_inodes_low()` is `True`, the inodes part starts with the warning badge, `self.console.theme.badge(LineKind.WARNING, self.console.probe.is_plain())`, and one space. Likewise the space part while `report.machine.temp_bytes_low()` is `True`.
- `lines(report)` and `print_report(report)` are unchanged otherwise: the plain form holds no escape, return or box drawing, and the report printed once by `hscaffold ticket status` is the same.

Types:
- `MachineReading` (`temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes`, `temp_total_bytes`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `temp_inodes_low()`, `temp_bytes_low()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`. Each new figure is `Optional[int]`, `None` when not known.
- `LineKind` is in `hscaffold.core.terminal.output.theme.enums`.

### <a id="k20"></a>K20: Build JournalProgressSource, the progress source of a run's journal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/progress/source/journal/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress/source` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress/source` all pass.

**Brief:**

Build `JournalProgressSource`, the first `ProgressSource` of the engine. It reads the journal of a run into the snapshot and evidence of the report of REQ-T06-06, and into the `RunStatus` of the watch (REQ-T06-29). The parity rows `TKT-9` and `.claude/scripts/reports/progress.py` find it missing.

Specs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [security](docs/specs/05-non-functional/security.md) (no secret in a report), [architecture](docs/technical/architecture.md).

Rules:
- It reads only the journal and its files, and costs no model call.
- Every read of a file goes through `ProgressEntryReader`, so that a file that disappears is left out with a warning and the rest is read.
- **Evidence never sets `last_row_at`**, so that an agent inside a long tool call is never shown silent.
- Turn a journal that is missing, unreadable or gone into `SEProgressSourceError`, logged at ERROR before the raise.

The tests of K07 are in `tests/engine/orchestrator/run/progress/source/journal/`. `tests/engine/orchestrator/run/progress/test_reporter.py` must still pass.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.source.journal.journal`:
- `class JournalProgressSource(ProgressSource)`. `ProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.source` and has `read() -> RunSnapshot` (abstract) and `evidence() -> Optional[RunEvidence]`.
- `HANDED_OFF_TEXT: ClassVar[str] = "{count} files handed off"`.
- `WAITING_TEXT: ClassVar[str] = "waiting"`.
- Constructor `__init__(self, recorder: JournalRecorder, title: str, tasks: Sequence[PlanTask], waves: Sequence[Sequence[PlanTask]], config: Optional[OrchestratorConfig] = None, timeline: Optional[RunTimeline] = None, reader: Optional[ProgressEntryReader] = None, now: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. Attributes: `recorder`, `title`, `tasks`, `waves`, `config` (defaults to `OrchestratorConfig()`), `timeline` (defaults to `RunTimeline()`), `reader` (defaults to `ProgressEntryReader()`), `now` (defaults to the UTC clock), `logger`, and `merged: bool = False`, which the watch sets before each round.

`read(self) -> RunSnapshot`:
- `ticket_id=recorder.ticket`, `title`.
- `wave`: the 1-based index of the first wave holding a task that is not integrated, the last wave when all are integrated. `waves=max(1, len(waves))`.
- `elapsed_s`: from the earliest of the first LAUNCH or START event and the first task `started`, to `now()`, less `timeline.stopped_s`. `None` when no time is known.
- `agents`: one `ProgressAgentLine` per task of the current wave that is not integrated, in plan order, with `agent=task.agent` and `tier="-"`. A running task is RUNNING with `doing=task.title`. A failed task is FAILED with `doing="failed"`. Any other task is WAITING with `doing=WAITING_TEXT`.
- `result`: `HANDED_OFF_TEXT` with the count of `diff --git` lines of the task's patch, read through `reader.text`. The `handoff` path is resolved against `recorder.location().parent` when relative. `-` when there is no patch or it is gone.
- `integrated=len(journal.integrated_ids())`, `tasks=len(journal.tasks)`.
- Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the journal is missing, unreadable or gone.

`evidence(self) -> RunEvidence`:
- `live` is `True` exactly when `status().state` is LIVE or STALLED.
- `agents`: one `AgentEvidence(task_id, failed=task state is failed)` per line, with `last_row_at` left `None`.
- Raises `SEProgressSourceError` as `read` does.

`status(self) -> RunStatus`: `timeline.state(journal, reader.modified_at(recorder.location()), now(), config.stall_after_s, self.merged)`. Raises `SEProgressSourceError` as `read` does.

Types:
- `JournalRecorder` (`ticket`, `location()`, `journal()`, `events()`) is in `hscaffold.engine.orchestrator.run.journal.journal`.
- `PlanTask` (`id`, `title`, `agent`) is in `hscaffold.model.engine.orchestrator.run.graph.task.task`.
- `OrchestratorConfig.stall_after_s: int = 1200`.
- `RunTimeline.state(journal, changed_at, now, stall_after_s, merged=False) -> RunStatus` and `RunTimeline.stopped_s(journal, now) -> float` are in `hscaffold.engine.orchestrator.run.progress.timeline.timeline`.
- `ProgressEntryReader` (`read`, `folders`, `text`, `modified_at`) is in `hscaffold.engine.orchestrator.run.progress.entry.entry`.
- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.

### <a id="k25"></a>K25: Record the launch and end events of a ticket run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K12](#k12), [K17](#k17) | [K39](#k39), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/run.py`

**Done when:** `uv run pytest tests/module/ticket/run -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/run` and `uv run mypy src/hscaffold/module/ticket/run` all pass.

**Brief:**

Make `TicketRun` write a LAUNCH event with its session's pid when it initialises, and an END event when it closes. Then a resume after a hand stop reads as running (REQ-T06-29 criterion 2), and a run whose session died, with no END, reads as stopped (criterion 3).

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [architecture](docs/technical/architecture.md).

Rules:
- Change only what the interface says.
- `close` must stay safe after a failed or partial `initialize`, and never raise for the END event.
- Log with lazy arguments and `type(error).__name__`.

The tests of K12 are in `tests/module/ticket/run/test_journal_event.py`. Every existing test of `tests/module/ticket/run` must still pass.

Interface (the tests and the code meet on it): Changed `hscaffold.module.ticket.run.run.TicketRun`, an AsyncRunnable built by `TicketRunFactory`. Its constructor and public signatures are unchanged.

- `initialize()`: right after the journal is begun or adopted, it calls `self.recorder.record_event(JournalEventKind.LAUNCH, by="engine", pid=os.getpid())`.
- `close()`: when `self.recorder` was built and `self.recorder.exists()`, it calls `self.recorder.record_event(JournalEventKind.END, by="engine")`. A `SEJournalError` from it is logged at WARNING with `type(error).__name__` and never raised. `close` stays safe after a failed or partial `initialize`.

Types:
- `JournalRecorder.record_event(self, kind: JournalEventKind, by: str = "engine", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal` and `JournalRecorder.events(self) -> List[JournalEvent]` are in `hscaffold.engine.orchestrator.run.journal.journal`.
- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.
- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.
- The journal errors come from `hscaffold.engine.orchestrator.run.journal.exception`. Use their common base, as the run already does for its other journal errors.

### <a id="k40"></a>K40: Write the temporary folder's volume into REQ-T06-06 and REQ-T06-08, and the README of core/terminal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K36](#k36), [K37](#k37), [K38](#k38) | none |

**Files** (only this task may change them in its wave):

- `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md`
- `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md`
- `src/hscaffold/core/terminal/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/terminal` prints nothing, and `git diff` of the two specification pages shows only added lines.

**Brief:**

Keep the specifications up to date with the person's request of 2026-12-30, and the README of `core/terminal`.

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Write the added text plainly, with the date 2026-12-30, the person's request as its source and the numbers above as its reason. **Change nothing else in the two pages**: add, never rewrite. British English, no em dash, one sentence per idea.

- `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md`: add one paragraph at the end of its Why section, dated 2026-12-30, saying that the report also shows the free inodes and the free space of the volume that holds the run's temporary folder, at the person's request, and why (the numbers above). Add one acceptance criterion after the last: given the machine line, when a report is printed, then it also shows that volume's free inodes and free space, each marked with a warning while below 10 percent of the volume's, and `not known` when the system cannot tell (linking [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) as criterion 3 does).
- `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md`: add one paragraph at the end of its Why section, dated 2026-12-30, saying that the orchestrator also holds new agents while the volume of the run's temporary folder is nearly full, at the person's request, and why (the numbers above). Add one acceptance criterion after the last: given the free inodes or the free bytes of the volume that holds the run's temporary folder below 10 percent of that volume's, when a task is ready, then no new agent starts and the engine logs why, a running agent is never stopped for it, and figures the system cannot give (the inodes on Windows) never hold a start. The threshold is a constant of the engine, not a key of the configuration.
- `src/hscaffold/core/terminal/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`): where it describes the machine line of `ProgressReportPrinter`, name the temporary folder's free inodes and free space and their warning. Keep its shape and draw no code graph: no task touches `.graphify/`.

Specs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).

### <a id="k22"></a>K22: Build ProgressWatch and ProgressWatchFactory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K09](#k09), [K16](#k16), [K20](#k20), [K21](#k21) | [K24](#k24), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/progress/watch/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/watch/watch.py`
- `src/hscaffold/engine/orchestrator/run/progress/watch/factory/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/watch/factory/factory.py`
- `src/hscaffold/engine/orchestrator/run/progress/exception/progress_errors.py`
- `src/hscaffold/engine/orchestrator/run/progress/exception/__init__.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress` all pass.

**Brief:**

Build `ProgressWatch`, an AsyncRunnable built only by `ProgressWatchFactory`, and its two errors. The watch prints the report of each run every `report_interval_s` and follows each run until it really ends. It never ends while a run is live or stalled. It says when a run is stalled, prints the pull-request lines, then one last report, and leaves 0, or 1 when a run failed.

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) and its Measure (0 healthy runs whose watch ends before them, 0 reports cut short), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [architecture](docs/technical/architecture.md).

Rules:
- AGENT.md, Lifecycle and factories: exactly `initialize`, `run` and `close`, no arguments, results read from attributes.
- The watch is built only in `factory/`.
- The async methods come after the sync ones in each banner section.
- Log at ERROR before each raise. Log a degraded source at WARNING with `type(error).__name__`.

The tests of K09 are in `tests/engine/orchestrator/run/progress/watch/` and `tests/engine/orchestrator/run/progress/exception/`.

Interface (the tests and the code meet on it): Errors, in `hscaffold.engine.orchestrator.run.progress.exception` (file `progress_errors.py`, re-exported in a sorted `__all__`):
- New `SEProgressWatchError(SEProgressError)`, "Base class for every error raised while watching runs."
- New `SEProgressWatchInvalid(SEProgressWatchError)`, "Raised when the watch is given reporters and sources that do not match."
- `SEProgressError` and `SEProgressSourceError` are unchanged.

Module `hscaffold.engine.orchestrator.run.progress.watch.watch`:
- `class ProgressWatch(AsyncRunnable)`. `AsyncRunnable` is in `hscaffold.core.runnable.asynchronous`.
- `STALLED_TEXT: ClassVar[str] = "Run {ticket} is stalled: its journal has not changed for {minutes} minutes and no agent of it works."`.
- `OVER_TEXT: ClassVar[str] = "Every run has ended, been stopped or been merged."`.
- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, counter: Optional[PullRequestCounter] = None, logger: Optional[Logger] = None) -> None`. `reporters[i]` reports `sources[i]`. `config` defaults to `OrchestratorConfig()`, `sleep` to `asyncio.sleep` and `counter` to `PullRequestCounter()`.
- Result attributes: `exit_code: ExitCode = ExitCode.SUCCESS`, `rounds: int = 0`, `statuses: List[RunStatus] = []`.

`async initialize(self) -> None`: raises `SEProgressWatchInvalid` when `len(reporters) != len(sources)`, after logging at ERROR. Then calls `arm()` on each reporter.

`async run(self) -> None` loops on rounds. Each round:
1. Read the merged ids, `await merged()`, or an empty set.
2. For each source: set `source.merged = source.recorder.ticket in ids`, then read `source.status()`. A `SEProgressSourceError` logs a WARNING, and that run counts as over and is not reported.
3. Print a report for each run left with `reporter.report_now()`.
4. Print `counter.text(line)` through `console.write` for each line of `pulls.read()`. A `SEProgressSourceError` from it logs a WARNING and leaves the section out.
5. Print `STALLED_TEXT` for each STALLED status, with the minutes from `silent_s`.
6. Set `statuses` and add 1 to `rounds`.
7. When every run is over (`RunStatus.is_over()`, or left out): print `OVER_TEXT`, set `exit_code` to `ExitCode.FAILURE` when a status is FAILED, else `ExitCode.SUCCESS`, and return.
8. Otherwise `await sleep(config.report_interval_s)`.

**It never ends while a run is LIVE or STALLED.**

`async close(self) -> None`: releases nothing and logs at DEBUG. It is safe after a failed `initialize`.

Module `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`:
- `class ProgressWatchFactory(RunnableFactory[ProgressWatch])`. `RunnableFactory` is in `hscaffold.core.runnable.factory.factory`.
- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, logger: Optional[Logger] = None) -> None`.
- `create(self) -> ProgressWatch`: a new watch built with those inputs.

Types:
- `ProgressReporter` (`arm()`, `report_now() -> ProgressReport`) is in `hscaffold.engine.orchestrator.run.progress.progress`.
- `JournalProgressSource` (`recorder`, `merged`, `status() -> RunStatus`) is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.
- `PullRequestSource.read() -> List[PullRequestLine]` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.
- `PullRequestCounter.text(line) -> str` is in `hscaffold.engine.orchestrator.run.progress.pull.pull`.
- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.
- `ExitCode` is in `hscaffold.core.exception.enums`.
- `TerminalConsole.write(text: str)` is in `hscaffold.core.terminal.output.console.console`.
- `OrchestratorConfig.report_interval_s` is in `hscaffold.model.core.config.orchestrator.config`.

### <a id="k24"></a>K24: Build TicketStatus: the status once, the watch and the hand stop

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K11](#k11), [K17](#k17), [K22](#k22) | [K26](#k26), [K39](#k39), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/progress/status/__init__.py`
- `src/hscaffold/module/ticket/progress/status/status.py`
- `src/hscaffold/module/ticket/progress/exception/__init__.py`
- `src/hscaffold/module/ticket/progress/exception/ticket_progress_errors.py`

**Done when:** `uv run pytest tests/module/ticket/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/progress` and `uv run mypy src/hscaffold/module/ticket/progress` all pass.

**Brief:**

Build `TicketStatus`, the flow of `hscaffold ticket status`.

- It prints once, for runs started in another terminal, the same report as the one printed during the run (UC-F5-10 alternative flow 3, REQ-T06-06).
- With `watch` it runs the `ProgressWatch` (REQ-T06-29 criterion 7).
- With `stopped` and `run` it records the hand stop in the journal and in `PROGRESS.md`, then reports that run (REQ-T06-13, criterion 10).

Specs: [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [security](docs/specs/05-non-functional/security.md), [architecture](docs/technical/architecture.md).

Rules:
- Find the Git common folder that holds `hscaffold/<ID>/state.json` the way `TicketRun` does in `src/hscaffold/module/ticket/run/run.py`, through `HandoffFile` or `git rev-parse --git-common-dir`, in a private helper.
- A journal that vanishes is left out with a warning (`ProgressEntryReader`).
- The watch is built only through `ProgressWatchFactory`.
- Never log the reason or ticket text.
- Async methods come after the sync ones.

The tests of K11 are in `tests/module/ticket/progress/status/` and `tests/module/ticket/progress/exception/`.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.progress.status.status`:
- `class TicketStatus(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id)`, `harness() -> HarnessConfig` and `ticket_id(text) -> str`.
- `STOPPED_EVENT: ClassVar[str] = "Run stopped by hand: {reason}"`.
- `NO_REASON: ClassVar[str] = "no reason given"`.
- `NO_RUN_TEXT: ClassVar[str] = "No run has a journal."`.
- `USAGE_TEXT: ClassVar[str] = "Give --run with --stopped, and --run only with --stopped."`.
- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, meter: Optional[MachineMeter] = None, pulls: Optional[PullRequestSource] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `meter` defaults to `MachineMeter()`. `pulls` stays `None`, so no pull-request section, unless one is given. `sleep` defaults to `asyncio.sleep` and `clock` to the UTC clock.

`record_stop(self, ticket_id: str, reason: Optional[str]) -> None`:
- Calls `JournalRecorder(<git common folder>, ticket_id, clock=clock).record_event(JournalEventKind.STOP, by="person", reason=reason)`.
- Adds `STOPPED_EVENT`, with the reason or `NO_REASON`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.
- Raises `SETicketProgressNoJournal` when the ticket has no journal.
- Never logs the reason.

`sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]`:
- One source per ticket ID of `refs`, each checked by `ticket_id()`. With no refs, one per journal folder of `<git common folder>/hscaffold/`, listed through `ProgressEntryReader.folders` and sorted.
- A ticket with no journal, or whose journal vanishes, is left out with a warning.
- Each source has the ticket's title (the text after `<ID>: ` on the first line of `TICKET.md`, the ID when absent), the plan tasks and waves of `TicketPlanFile`, and `harness().orchestrator`.

`async status(self, refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode`:
- `stopped` without `run`, or `run` without `stopped`: prints `USAGE_TEXT` and returns `ExitCode.USAGE`.
- `stopped`: calls `record_stop(run, reason)` and reports that run. A `SETicketProgressError` prints its message and returns `ExitCode.FAILURE`.
- No source: prints `NO_RUN_TEXT` and returns SUCCESS.
- Not `watch`: one `ProgressReporter(source, meter, ProgressReportPrinter(console), config).report_now()` per source, then SUCCESS.
- `watch`: `ProgressWatchFactory(reporters, sources, console, pulls, DoneTickets(root).merged, config, sleep).create()`, then `await watch.execute()`, and returns `watch.exit_code`.

Package `hscaffold.module.ticket.progress.exception` (file `ticket_progress_errors.py`, sorted `__all__`):
- `SETicketProgressError(SETicketError)`, "Base class for every error raised while reporting the progress of a ticket." `SETicketError` is the base the module's ticket errors use, as `SETicketTimingError` does.
- `SETicketProgressNoJournal(SETicketProgressError)`, "Raised when a stop is recorded for a ticket that has no journal."
- Each takes `(message: str, action: str)`.

Types:
- `JournalProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.
- `ProgressWatchFactory` (`create() -> ProgressWatch`, `exit_code`) is in `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`.
- `ProgressReporter` is in `hscaffold.engine.orchestrator.run.progress.progress`.
- `ProgressReportPrinter` is in `hscaffold.core.terminal.progress.report`.
- `MachineMeter` is in `hscaffold.engine.orchestrator.limit.machine.meter`.
- `PullRequestSource` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.
- `JournalRecorder.record_event(kind, by, reason, pid) -> RunJournal` is in `hscaffold.engine.orchestrator.run.journal.journal`.
- `JournalEventKind` is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.
- `DoneTickets(root).merged() -> Set[str]` (async) is in `hscaffold.module.ticket.start.rule.done.done`.
- `TicketPlanFile(folder).tasks()` and `.waves()` are in `hscaffold.module.ticket.plan.document.document`.
- `TicketProgressFile` is in `hscaffold.module.ticket.progress.progress`.

### <a id="k28"></a>K28: Update the README of engine/orchestrator

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K17](#k17), [K22](#k22), [K36](#k36), [K37](#k37) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.

**Brief:**

Update `src/hscaffold/engine/orchestrator/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`) with what T9.54 adds:
- `JournalRecorder.record_event` and the events of the journal;
- `ProgressEntryReader`, which leaves out an entry that disappears;
- `SessionProbe`;
- `RunTimeline`, which tells live, stalled, stopped, ended, failed and merged apart;
- `JournalProgressSource`;
- `PullRequestCounter` and `PullRequestSource`;
- `ProgressWatch` and its factory;
- `MachineMeter`, which also reads the free and total inodes and bytes of the volume of the run's temporary folder through an injectable `volume_reader` (`os.statvfs`, `None` where the system cannot tell, as on Windows), and `LimitGate`, which holds a new agent's start, and logs why, while that volume's free inodes or free bytes are below 10 percent, and never stops a running agent (K36 and K37, REQ-T06-08, the person's request of 2026-12-30).

Write the prose on how the watch follows a run until it really ends, and extend the Mermaid diagram with the watch's loop. Keep the shape of the root README and draw no code graph: no task touches `.graphify/`.

Specs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md). Write British English with no em dash.

### <a id="k26"></a>K26: Add the ticket review and ticket status sub-commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K13](#k13), [K23](#k23), [K24](#k24) | [K27](#k27), [K31](#k31), [K41](#k41) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/ticket/ticket.py`

**Done when:** `uv run pytest tests/command/ticket tests/e2e/parity/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command/ticket` and `uv run mypy src/hscaffold/command/ticket` all pass.

**Brief:**

Add two sub-commands to `TicketCommand`: `review <ID> --start|--end`, which calls `TicketReviewTimer`, and `status [REFS] [--watch] [--stopped --run <ID> --reason <text>]`, which calls `TicketStatus`. The command class holds no logic and only calls the modules (layout rule, AGENT.md "Reversed").

Specs: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [repository layout](docs/specs/03-technical/repository-layout.md).

Rules:
- No `if`, `or`, loop, `try`, `with` or comprehension in the command: `TicketStatus.status` takes the optional `refs` as it comes.
- Update the class docstring's Attributes with the new ClassVars.

The tests of K13 are in `tests/command/ticket/ticket/` and `tests/e2e/parity/progress/test_report.py`. Every test of `tests/command/ticket` must still pass.

Interface (the tests and the code meet on it): Changed `hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand)`. It holds no logic: no branch, loop, `try`, `with` or comprehension.

New ClassVars:
- `REVIEW_HELP: ClassVar[str] = "Time the person's code review of a ticket, with --start then --end."`
- `STATUS_HELP: ClassVar[str] = "Print the progress report of the runs once, or watch them until they end."`
- `START_HELP: ClassVar[str] = "Start the review timer."`
- `END_HELP: ClassVar[str] = "Stop the review timer and write the review time in PROGRESS.md."`
- `WATCH_HELP: ClassVar[str] = "Print the report every interval until every run has ended, been stopped or been merged."`
- `STOPPED_HELP: ClassVar[str] = "Record that the run given by --run was stopped by hand."`
- `RUN_OPTION_HELP: ClassVar[str] = "Id of the ticket whose run was stopped by hand."`
- `REASON_HELP: ClassVar[str] = "Why the run was stopped by hand."`

`register(self, app: typer.Typer) -> None` also adds `group.command(name="review", help=REVIEW_HELP)(self.review_ticket)` and `group.command(name="status", help=STATUS_HELP)(self.status_tickets)`.

`review_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)], start: Annotated[bool, typer.Option("--start", help=TicketCommand.START_HELP)] = False, end: Annotated[bool, typer.Option("--end", help=TicketCommand.END_HELP)] = False) -> None`. Its body is `code = asyncio.run(TicketReviewTimer(self._roots().project).time(ticket_id, start, end))`, then `self._leave(ctx, code)`.

`status_tickets(self, ctx: typer.Context, refs: Annotated[Optional[List[str]], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)] = None, watch: Annotated[bool, typer.Option("--watch", help=TicketCommand.WATCH_HELP)] = False, stopped: Annotated[bool, typer.Option("--stopped", help=TicketCommand.STOPPED_HELP)] = False, run: Annotated[Optional[str], typer.Option("--run", help=TicketCommand.RUN_OPTION_HELP)] = None, reason: Annotated[Optional[str], typer.Option("--reason", help=TicketCommand.REASON_HELP)] = None) -> None`. Its body is `code = asyncio.run(TicketStatus(self._roots().project).status(refs, watch, stopped, run, reason))`, then `self._leave(ctx, code)`.

Called modules:
- `TicketReviewTimer(root).time(ticket_id: str, start: bool, end: bool) -> ExitCode` (async) is in `hscaffold.module.ticket.timing.review.review`. It returns SUCCESS, USAGE when not exactly one flag is given, and FAILURE on a timing error.
- `TicketStatus(root).status(refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode` (async) is in `hscaffold.module.ticket.progress.status.status`. With no journal it prints `No run has a journal.` and returns SUCCESS. `--stopped` without `--run` returns USAGE.
- `JournalProgressSource(ProgressSource)` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`. It is imported through `TicketStatus`, so `ProgressSource.__subclasses__()` holds it once the application is built.

### <a id="k39"></a>K39: Point the meters of a ticket run and of ticket status at the volume of the worktrees

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K24](#k24), [K25](#k25), [K35](#k35), [K36](#k36) | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/run.py`
- `src/hscaffold/module/ticket/progress/status/status.py`

**Done when:** `uv run pytest tests/module/ticket/run tests/module/ticket/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/run src/hscaffold/module/ticket/progress` and `uv run mypy src/hscaffold/module/ticket/run src/hscaffold/module/ticket/progress` all pass.

**Brief:**

Make the meters `TicketRun` and `TicketStatus` build by default read the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits, so that the gate's hold and the report's figures are those of the run's temporary folder (criteria 14 to 16).

Why: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).

Specs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [architecture](docs/technical/architecture.md).

Rules:
- Change only the defaults the interface names. K25 changed `run.py` and K24 wrote `status.py` before this task: keep what they did.
- The gates of the group run (`src/hscaffold/module/ticket/group/run/run.py`), of the start rule and of the board are left as they are: their files belong to other tickets.
- Every existing test of `tests/module/ticket/run` and `tests/module/ticket/progress` must still pass.

The tests of K35 are in `tests/module/ticket/run/run/volume/test_volume.py` and `tests/module/ticket/progress/status/test_volume.py`.

Interface (the tests and the code meet on it): Changed `hscaffold.module.ticket.run.run.TicketRun`. Its constructor and its public signatures are unchanged.
- When no `limit` is given, `self.limit = LimitGate(MachineMeter(temp_folder=WorktreeFolder(root, ticket_id).path))`: the gate reads the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits (`<worktree>.tmp/`). A given `limit` is kept as it is.

Changed `hscaffold.module.ticket.progress.status.status.TicketStatus`. Its constructor and its public signatures are unchanged.
- The meter is stored as the attribute `meter`. When no `meter` is given, `self.meter = MachineMeter(temp_folder=WorktreeFolder(root, "").path)`, so the report printed once by `hscaffold ticket status` reads the same volume as the run. A given `meter` is kept as it is.

Types:
- `WorktreeFolder(checkout: Path, ticket: str)` is in `hscaffold.engine.orchestrator.worktree.worktree`. Its property `path` is `.<checkout name>-hscaffold` in the resolved checkout's parent folder, whatever the ticket, and the constructor touches no disk.
- `MachineMeter(..., temp_folder: Optional[Path] = None, ...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`, with the attribute `temp_folder (Path)`.
- `LimitGate(meter, config=None)` is in `hscaffold.engine.orchestrator.limit.gate`, with the attribute `meter`.
- `TicketRun(root, ticket_id, ...)` keeps its gate as the attribute `limit`.

### <a id="k27"></a>K27: Turn the four parity rows to carried

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K26](#k26) | [K41](#k41) |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`

**Done when:** `docs/technical/parity.md` shows the four rows as `carried` and no longer lists them as missing. `uv run pytest tests/e2e/parity -n 2` passes.

**Brief:**

In the parity checklist, turn the rows `TKT-9`, `progress-review`, `progress-stop` and `.claude/scripts/reports/progress.py` from `failing` to `carried`. Fill their remaining columns the way the rows already carried are filled: read the page's header and a carried row first. Remove the four matching bullets from the list of what the engine lacks.

The engine pieces that carry them:
- `JournalProgressSource` in `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`.
- `ProgressWatch` in `src/hscaffold/engine/orchestrator/run/progress/watch/watch.py`.
- `hscaffold ticket review <ID> --start|--end`, through `TicketReviewTimer` in `src/hscaffold/module/ticket/timing/review/review.py`.
- `hscaffold ticket status --stopped --run <ID> --reason <text>`, through `TicketStatus` in `src/hscaffold/module/ticket/progress/status/status.py`.

Leave the `TKT-10` row of the overall time of a ticket, and the `tickets.py` row of the done, next and watch commands, as they are: the ticket's assumptions leave them out.

Specs: [REQ-T06-19](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [parity checklist](docs/technical/parity.md#the-checklist). Write plain British English with no em dash.

### <a id="k29"></a>K29: Update the README of module/ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K23](#k23), [K24](#k24), [K25](#k25), [K39](#k39) | [K41](#k41) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update `src/hscaffold/module/ticket/README.md` (TKT-29, the `readme` skill) with what T9.54 adds:
- in the Status note and in How it works: `TicketStatus` (`ticket status` once, `--watch`, the hand stop with `--stopped --run --reason`), `TicketReviewTimer` (`ticket review <ID> --start|--end`, the review time in `PROGRESS.md`), `TicketProgressFile.moments`, and the LAUNCH and END events `TicketRun` writes in the journal;
- in Usage: the commands;
- in Configuration: the key `orchestrator.stall-after-s`;
- in How it works: the meters `TicketRun` and `TicketStatus` build by default read the volume of the folder that holds the ticket's worktrees (`WorktreeFolder.path`), so that the gate holds new agents, and the report warns, while that volume's free inodes or free space are below 10 percent (K39, REQ-T06-08, the person's request of 2026-12-30).

Keep the existing shape and draw no code graph: no task touches `.graphify/`.

Specs: [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md). Write British English with no em dash.

### <a id="k31"></a>K31: Update the README of command/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K26](#k26) | [K41](#k41) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update `src/hscaffold/command/README.md` (TKT-29, the `readme` skill) with the two new sub-commands of `hscaffold ticket`:
- `review <ID> --start|--end` (UC-F5-07);
- `status [REFS] [--watch] [--stopped --run <ID> --reason <text>]` (UC-F5-10, REQ-T06-29, REQ-T06-13).

Say what each calls (`TicketReviewTimer`, `TicketStatus`) and its exit codes: 0, 1 for a failure or a failed run in `--watch`, 2 for a usage error. Draw no code graph: no task touches `.graphify/`.

Specs: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md). Write British English with no em dash.

### <a id="k41"></a>K41: Document ticket review and ticket status in the user manual

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K26](#k26), [K27](#k27), [K29](#k29), [K31](#k31) | none |

**Files** (only this task may change them in its wave):

- `docs/manual/f05-tickets.md`

**Done when:** `uv run pytest tests/layout/documentation/manual -n 2` passes.

**Brief:**

Document the two commands this ticket adds in the user manual, so that the manual tests pass (verification round 2 of 2026-12-30 failed on them).

Why: `tests/layout/documentation/manual/help/test_coverage.py` wants every command of `hscaffold --help` and each of its options on a page of `docs/manual/`, and `hscaffold ticket review` (`--start`, `--end`) and `hscaffold ticket status` (`--run`, `--stopped`, `--reason`, `--watch`) are on none. `tests/layout/documentation/manual/run/test_run.py` runs every `$ ` command of a page and compares what it prints with the page, and the `$ hscaffold ticket --help` block of `docs/manual/f05-tickets.md` (near line 223) no longer matches, since its command list now holds `review` and `status`.

- In `docs/manual/f05-tickets.md`, replace the output under `$ hscaffold ticket --help` with exactly what `uv run hscaffold ticket --help` prints now in your worktree, in the page's existing block format.
- Add, in the same page and in its existing style, a short section for `hscaffold ticket review` (time the person's code review: `--start` when they begin reading, `--end` when they are done) and one for `hscaffold ticket status` (the status of a ticket's runs; `--run`, `--stopped` with `--reason`, `--watch`), each naming every option and each with its `$ hscaffold ticket <command> --help` block holding exactly what that command prints. Take every fact from the commands' help and from `src/hscaffold/command/ticket/ticket.py` and `src/hscaffold/module/ticket/progress/`, never from memory.
- Change nothing else in the page, and never change a test. British English, no em dash, one sentence per idea.

Interface: none: documentation only.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the journal event model and of RunJournal events",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/journal/event/test_event.py",
      "tests/model/engine/orchestrator/run/journal/event/test_enums.py",
      "tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py",
      "tests/model/engine/orchestrator/run/journal/test_journal.py"
    ],
    "brief": "Write the tests, written before the code, of the journal events that E-F5-03 lists (`events`: time, event, by, result) and that REQ-T06-13 and REQ-T06-29 read (a hand stop, then a start or launch event after it).\n\nSpecs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [repository layout](docs/specs/03-technical/repository-layout.md).\n\nWhat to write:\n- `test_event.py`: one `TestJournalEvent` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Use kebab-case keys and parametrise the refusals. Each refusal asserts its own exception: a naive time, a bool or a zero pid, an empty `by` or `reason`, an unknown kind.\n- `test_enums.py`: one `TestEnums` class covering the four values of `JournalEventKind` and their kebab-case form.\n- `exception/test_journal_event_exceptions.py`: every exception subclasses `SEInvalidJournalEventException`, which subclasses `SEInvalidModelException`, and the `__all__` of the package is sorted.\n- `test_journal.py`: add tests to its existing class without changing the others. A journal without `events` dumps exactly as before, with no `events` key. A journal with events round-trips. `with_task` keeps the events. `with_event` appends one and leaves the original unchanged. `last_event` gives the latest event of the given kinds, or `None`. Bad `events` raise `SERunJournalInvalidEvents`.\n\nTests follow AGENT.md, Tests: no `__init__.py`, sentence names, no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.event.enums`:\n- `@unique class JournalEventKind(StrEnum)`, sorted by name: `END = \"end\"`, `LAUNCH = \"launch\"`, `START = \"start\"`, `STOP = \"stop\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.event.event`:\n- `class JournalEvent(BaseModel)`. Its `model_config` is `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)`.\n- `PID_MIN: ClassVar[int] = 1`.\n- `time: datetime`: required and timezone-aware, converted to UTC. An ISO 8601 string is accepted. A naive time, or anything that is not a datetime or an ISO string, raises `SEJournalEventInvalidTime`.\n- `kind: JournalEventKind`: required. An enum member or its value is accepted. Anything else raises `SEJournalEventInvalidKind`.\n- `by: str = \"engine\"`: stripped. `None` becomes `\"engine\"`. An empty string or a non-string raises `SEJournalEventInvalidBy`.\n- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SEJournalEventInvalidReason`.\n- `pid: Optional[int] = None`: an int of at least `PID_MIN`. A bool, a non-int or a lower value raises `SEJournalEventInvalidPid`.\n\nPackage `hscaffold.model.engine.orchestrator.run.journal.event.exception`:\n- The classes are defined in `journal_event_exceptions.py` and re-exported through a sorted `__all__`.\n- `SEInvalidJournalEventException(SEInvalidModelException)` comes first. `SEInvalidModelException` is in `hscaffold.core.exception`.\n- The others subclass it: `SEJournalEventInvalidBy`, `SEJournalEventInvalidKind`, `SEJournalEventInvalidPid`, `SEJournalEventInvalidReason`, `SEJournalEventInvalidTime`.\n- Every exception takes `(message: str, action: str)`, as the other model exceptions do.\n\nChanged `hscaffold.model.engine.orchestrator.run.journal.journal.RunJournal`:\n- New field `events: List[JournalEvent] = []` (key `events`), validated by `validate_events` (mode before). `None` becomes `[]`. A list of `JournalEvent` or of dictionaries is accepted. Anything else, or an item that is refused, raises `SERunJournalInvalidEvents`. This new exception subclasses `SEInvalidRunJournalException`, sits in `run_journal_exceptions.py` and is re-exported by `hscaffold.model.engine.orchestrator.run.journal.exception`.\n- `@model_serializer(mode=\"wrap\") def serialize_journal(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: leaves the `events` key out when the list is empty, so a journal without events dumps as before.\n- `with_task(self, task: JournalTask) -> RunJournal`: unchanged, except that it keeps `events`.\n- New `with_event(self, event: JournalEvent) -> RunJournal`: a new journal with the event appended. This journal is unchanged.\n- New `last_event(self, kinds: List[JournalEventKind]) -> Optional[JournalEvent]`: the last event, in list order, whose kind is in `kinds`, or `None`.",
    "done_when": "`uv run ruff check tests/model/engine/orchestrator/run/journal` passes. `uv run pytest tests/model/engine/orchestrator/run/journal -n 2` fails only because the pinned modules or members do not exist yet.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.event.enums`:\n- `@unique class JournalEventKind(StrEnum)`, sorted by name: `END = \"end\"`, `LAUNCH = \"launch\"`, `START = \"start\"`, `STOP = \"stop\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.event.event`:\n- `class JournalEvent(BaseModel)`. Its `model_config` is `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)`.\n- `PID_MIN: ClassVar[int] = 1`.\n- `time: datetime`: required and timezone-aware, converted to UTC. An ISO 8601 string is accepted. A naive time, or anything that is not a datetime or an ISO string, raises `SEJournalEventInvalidTime`.\n- `kind: JournalEventKind`: required. An enum member or its value is accepted. Anything else raises `SEJournalEventInvalidKind`.\n- `by: str = \"engine\"`: stripped. `None` becomes `\"engine\"`. An empty string or a non-string raises `SEJournalEventInvalidBy`.\n- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SEJournalEventInvalidReason`.\n- `pid: Optional[int] = None`: an int of at least `PID_MIN`. A bool, a non-int or a lower value raises `SEJournalEventInvalidPid`.\n\nPackage `hscaffold.model.engine.orchestrator.run.journal.event.exception`:\n- The classes are defined in `journal_event_exceptions.py` and re-exported through a sorted `__all__`.\n- `SEInvalidJournalEventException(SEInvalidModelException)` comes first. `SEInvalidModelException` is in `hscaffold.core.exception`.\n- The others subclass it: `SEJournalEventInvalidBy`, `SEJournalEventInvalidKind`, `SEJournalEventInvalidPid`, `SEJournalEventInvalidReason`, `SEJournalEventInvalidTime`.\n- Every exception takes `(message: str, action: str)`, as the other model exceptions do.\n\nChanged `hscaffold.model.engine.orchestrator.run.journal.journal.RunJournal`:\n- New field `events: List[JournalEvent] = []` (key `events`), validated by `validate_events` (mode before). `None` becomes `[]`. A list of `JournalEvent` or of dictionaries is accepted. Anything else, or an item that is refused, raises `SERunJournalInvalidEvents`. This new exception subclasses `SEInvalidRunJournalException`, sits in `run_journal_exceptions.py` and is re-exported by `hscaffold.model.engine.orchestrator.run.journal.exception`.\n- `@model_serializer(mode=\"wrap\") def serialize_journal(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: leaves the `events` key out when the list is empty, so a journal without events dumps as before.\n- `with_task(self, task: JournalTask) -> RunJournal`: unchanged, except that it keeps `events`.\n- New `with_event(self, event: JournalEvent) -> RunJournal`: a new journal with the event appended. This journal is unchanged.\n- New `last_event(self, kinds: List[JournalEventKind]) -> Optional[JournalEvent]`: the last event, in list order, whose kind is in `kinds`, or `None`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the run status and pull-request line models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/progress/run/status/test_status.py",
      "tests/model/engine/orchestrator/run/progress/run/status/test_enums.py",
      "tests/model/engine/orchestrator/run/progress/pull/line/test_line.py"
    ],
    "brief": "Write the tests, written before the code, of two models. `RunStatus` is the state the watch gives each run: live, stalled, stopped, ended, failed or merged (REQ-T06-29, criteria 1, 2, 3 and 7). `PullRequestLine` is the line of a ticket's pull request: its checks counted, and whether it conflicts (REQ-T06-29, criteria 5 and 6).\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).\n\nWhat to write:\n- `test_status.py`: one `TestRunStatus` class with the six model tests of AGENT.md. Add a parametrised test that `is_over()` is `True` exactly for ended, failed, merged and stopped.\n- `test_enums.py`: one `TestEnums` class covering the six values of `RunWatchState`.\n- `test_line.py`: one `TestPullRequestLine` class with the six model tests. The refusals cover a bool count, a negative count, a zero number, an empty ticket id or base, and a non-bool `conflicts`. Each asserts its own exception.\n\nUse snake_case field names, since these models have no aliases.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.progress.run.status.enums`:\n- `@unique class RunWatchState(StrEnum)`: `ENDED = \"ended\"`, `FAILED = \"failed\"`, `LIVE = \"live\"`, `MERGED = \"merged\"`, `STALLED = \"stalled\"`, `STOPPED = \"stopped\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.progress.run.status.status`:\n- `class RunStatus(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- `ticket_id: str`: stripped and non-empty, else `SERunStatusInvalidTicketId`.\n- `state: RunWatchState`: a member or its value, else `SERunStatusInvalidState`.\n- `stopped_s: float = 0.0`: `None` becomes `0.0`. An int or float of at least 0 is returned as a float. A bool or a negative value raises `SERunStatusInvalidStopped`.\n- `silent_s: Optional[float] = None`: `None`, or a number of at least 0 returned as a float. A bool or a negative value raises `SERunStatusInvalidSilent`.\n- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SERunStatusInvalidReason`.\n- Public method `is_over(self) -> bool`: `True` when the state is `ENDED`, `FAILED`, `MERGED` or `STOPPED`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.run.status.exception`:\n- Defined in `run_status_exceptions.py`, re-exported through a sorted `__all__`.\n- `SEInvalidRunStatusException(SEInvalidModelException)` comes first. The others subclass it: `SERunStatusInvalidReason`, `SERunStatusInvalidSilent`, `SERunStatusInvalidState`, `SERunStatusInvalidStopped`, `SERunStatusInvalidTicketId`.\n- Each takes `(message: str, action: str)`.\n\nModule `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`:\n- `class PullRequestLine(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True)` and `NUMBER_MIN: ClassVar[int] = 1`.\n- `ticket_id: str`: stripped and non-empty, else `SEPullRequestLineInvalidTicketId`.\n- `number: int`: an int of at least `NUMBER_MIN`, with bools refused, else `SEPullRequestLineInvalidNumber`.\n- `base: str`: stripped and non-empty, else `SEPullRequestLineInvalidBase`.\n- `passed: int = 0`, `failed: int = 0`, `pending: int = 0`: `None` becomes 0. An int of at least 0 is accepted. A bool, a non-int or a negative value raises `SEPullRequestLineInvalidCount`, one validator for the three fields.\n- `conflicts: bool = False`: `None` becomes `False`. A non-bool raises `SEPullRequestLineInvalidConflicts`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.pull.line.exception`:\n- Defined in `pull_request_line_exceptions.py`, re-exported through a sorted `__all__`.\n- `SEInvalidPullRequestLineException(SEInvalidModelException)` comes first. The others subclass it: `SEPullRequestLineInvalidBase`, `SEPullRequestLineInvalidConflicts`, `SEPullRequestLineInvalidCount`, `SEPullRequestLineInvalidNumber`, `SEPullRequestLineInvalidTicketId`.",
    "done_when": "`uv run ruff check tests/model/engine/orchestrator/run/progress` passes. `uv run pytest tests/model/engine/orchestrator/run/progress/run/status tests/model/engine/orchestrator/run/progress/pull -n 2` fails only because the pinned modules do not exist yet.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.progress.run.status.enums`:\n- `@unique class RunWatchState(StrEnum)`: `ENDED = \"ended\"`, `FAILED = \"failed\"`, `LIVE = \"live\"`, `MERGED = \"merged\"`, `STALLED = \"stalled\"`, `STOPPED = \"stopped\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.progress.run.status.status`:\n- `class RunStatus(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- `ticket_id: str`: stripped and non-empty, else `SERunStatusInvalidTicketId`.\n- `state: RunWatchState`: a member or its value, else `SERunStatusInvalidState`.\n- `stopped_s: float = 0.0`: `None` becomes `0.0`. An int or float of at least 0 is returned as a float. A bool or a negative value raises `SERunStatusInvalidStopped`.\n- `silent_s: Optional[float] = None`: `None`, or a number of at least 0 returned as a float. A bool or a negative value raises `SERunStatusInvalidSilent`.\n- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SERunStatusInvalidReason`.\n- Public method `is_over(self) -> bool`: `True` when the state is `ENDED`, `FAILED`, `MERGED` or `STOPPED`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.run.status.exception`:\n- Defined in `run_status_exceptions.py`, re-exported through a sorted `__all__`.\n- `SEInvalidRunStatusException(SEInvalidModelException)` comes first. The others subclass it: `SERunStatusInvalidReason`, `SERunStatusInvalidSilent`, `SERunStatusInvalidState`, `SERunStatusInvalidStopped`, `SERunStatusInvalidTicketId`.\n- Each takes `(message: str, action: str)`.\n\nModule `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`:\n- `class PullRequestLine(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True)` and `NUMBER_MIN: ClassVar[int] = 1`.\n- `ticket_id: str`: stripped and non-empty, else `SEPullRequestLineInvalidTicketId`.\n- `number: int`: an int of at least `NUMBER_MIN`, with bools refused, else `SEPullRequestLineInvalidNumber`.\n- `base: str`: stripped and non-empty, else `SEPullRequestLineInvalidBase`.\n- `passed: int = 0`, `failed: int = 0`, `pending: int = 0`: `None` becomes 0. An int of at least 0 is accepted. A bool, a non-int or a negative value raises `SEPullRequestLineInvalidCount`, one validator for the three fields.\n- `conflicts: bool = False`: `None` becomes `False`. A non-bool raises `SEPullRequestLineInvalidConflicts`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.pull.line.exception`:\n- Defined in `pull_request_line_exceptions.py`, re-exported through a sorted `__all__`.\n- `SEInvalidPullRequestLineException(SEInvalidModelException)` comes first. The others subclass it: `SEPullRequestLineInvalidBase`, `SEPullRequestLineInvalidConflicts`, `SEPullRequestLineInvalidCount`, `SEPullRequestLineInvalidNumber`, `SEPullRequestLineInvalidTicketId`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the orchestrator.stall-after-s key",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/orchestrator/test_config.py"
    ],
    "brief": "Extend the tests of `OrchestratorConfig` with the key `orchestrator.stall-after-s` of REQ-T06-29. The key is Proposed and defaults to 1,200 seconds. It is the time without a change of the journal after which a run in which no agent works is shown stalled.\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), criterion 1.\n\nAdd to the existing test class of `test_config.py`, without changing the other tests:\n- the default is 1200;\n- `None` becomes 1200;\n- 1 and a large int are accepted;\n- 0, -5, a bool, a float and a string each raise `SEOrchestratorConfigInvalidStallAfter`;\n- the key reads and dumps as `stall-after-s`, the way the other keys of the section do.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`:\n- New `STALL_AFTER_S_MIN: ClassVar[int] = 1`.\n- New field `stall_after_s: int = Field(default=1200, description=\"The seconds without a change of the journal after which a run in which no agent works is stalled.\")`. In harness.yaml its key is `stall-after-s`, through the aliases the section already uses.\n- `@field_validator(\"stall_after_s\", mode=\"before\") def validate_stall_after_s(cls, value: JsonValue) -> int`: `None` becomes 1200. An int that is no bool and is at least `STALL_AFTER_S_MIN` is returned. Anything else raises `SEOrchestratorConfigInvalidStallAfter(\"Invalid orchestrator.stall-after-s: {value!r}.\", \"Must be an integer of at least 1.\")`.\n\nNew exception `SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException)`:\n- In `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, sorted by name with the others.\n- Re-exported, sorted, by `hscaffold.model.core.config.orchestrator.exception`.",
    "done_when": "`uv run ruff check tests/model/core/config/orchestrator/test_config.py` passes. `uv run pytest tests/model/core/config/orchestrator -n 2` fails only on the missing field and exception.",
    "interface": "Changed `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`:\n- New `STALL_AFTER_S_MIN: ClassVar[int] = 1`.\n- New field `stall_after_s: int = Field(default=1200, description=\"The seconds without a change of the journal after which a run in which no agent works is stalled.\")`. In harness.yaml its key is `stall-after-s`, through the aliases the section already uses.\n- `@field_validator(\"stall_after_s\", mode=\"before\") def validate_stall_after_s(cls, value: JsonValue) -> int`: `None` becomes 1200. An int that is no bool and is at least `STALL_AFTER_S_MIN` is returned. Anything else raises `SEOrchestratorConfigInvalidStallAfter(\"Invalid orchestrator.stall-after-s: {value!r}.\", \"Must be an integer of at least 1.\")`.\n\nNew exception `SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException)`:\n- In `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, sorted by name with the others.\n- Re-exported, sorted, by `hscaffold.model.core.config.orchestrator.exception`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of JournalRecorder.record_event",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/journal/test_event.py",
      "tests/engine/orchestrator/run/journal/event/test_event.py"
    ],
    "brief": "Write the tests, written before the code, of the recording of journal events by `JournalRecorder` (E-F5-03 `events`). The hand stop of REQ-T06-13 is recorded this way, and so are the launch and end of each run that REQ-T06-29 reads.\n\nSpecs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md).\n\nWrite one `TestJournalRecorderEvents` class. Use a real temporary Git folder, as `tests/engine/orchestrator/run/journal/test_recorder.py` does, and a fixed clock passed to the recorder. Cover:\n- a stop with its reason is saved, stamped by the clock in UTC, with `by` given;\n- a launch keeps its pid;\n- several events keep their order;\n- `events()` is empty without a journal;\n- `record_event` without a journal raises `SEJournalMissing`;\n- a task transition after an event keeps the events;\n- `adopt_plan` keeps the events;\n- a journal without events is written byte for byte as before.\n\nNo mocks.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`. Its constructor is unchanged: `(git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None)`.\n\nNew public method `record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal`:\n- Reads the journal and builds `JournalEvent(time=self.clock() in UTC, kind, by, reason, pid)`.\n- Appends it with `RunJournal.with_event`, saves the journal atomically with `save` and returns it.\n- Raises `SEJournalMissing` when there is no journal and `SEJournalUnreadable` when it cannot be read.\n- Raises `SEJournalTransitionRefused` when the model refuses the event (`SEInvalidJournalEventException` or `ValidationError`), and `SEJournalUnwritable` when the journal cannot be written.\n- Logs the kind and the ticket, never the reason.\n\nNew public method `events(self) -> List[JournalEvent]`: the events of the journal, oldest first, `[]` when there is no journal. Raises `SEJournalUnreadable`.\n\nChanged `adopt_plan`: the new journal keeps the events of the existing one. Every task transition keeps the events, through `RunJournal.with_task`.\n\nTypes:\n- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.\n- `RunJournal.events: List[JournalEvent]`, `RunJournal.with_event(event) -> RunJournal` and `RunJournal.last_event(kinds) -> Optional[JournalEvent]` are in `hscaffold.model.engine.orchestrator.run.journal.journal`.\n- The errors come from `hscaffold.engine.orchestrator.run.journal.exception`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/journal/test_event.py` passes. `uv run pytest tests/engine/orchestrator/run/journal/test_event.py -n 2` fails only because the pinned methods do not exist yet.",
    "interface": "Changed `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`. Its constructor is unchanged: `(git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None)`.\n\nNew public method `record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal`:\n- Reads the journal and builds `JournalEvent(time=self.clock() in UTC, kind, by, reason, pid)`.\n- Appends it with `RunJournal.with_event`, saves the journal atomically with `save` and returns it.\n- Raises `SEJournalMissing` when there is no journal and `SEJournalUnreadable` when it cannot be read.\n- Raises `SEJournalTransitionRefused` when the model refuses the event (`SEInvalidJournalEventException` or `ValidationError`), and `SEJournalUnwritable` when the journal cannot be written.\n- Logs the kind and the ticket, never the reason.\n\nNew public method `events(self) -> List[JournalEvent]`: the events of the journal, oldest first, `[]` when there is no journal. Raises `SEJournalUnreadable`.\n\nChanged `adopt_plan`: the new journal keeps the events of the existing one. Every task transition keeps the events, through `RunJournal.with_task`.\n\nTypes:\n- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.\n- `RunJournal.events: List[JournalEvent]`, `RunJournal.with_event(event) -> RunJournal` and `RunJournal.last_event(kinds) -> Optional[JournalEvent]` are in `hscaffold.model.engine.orchestrator.run.journal.journal`.\n- The errors come from `hscaffold.engine.orchestrator.run.journal.exception`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the entry reader and the session probe",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/progress/entry/test_entry.py",
      "tests/engine/orchestrator/run/progress/session/test_session.py"
    ],
    "brief": "Write the tests, written before the code, of two helpers of the report.\n\n1. `ProgressEntryReader` leaves out, with a warning, a worktree, a branch or a file that disappears while the report reads it, and the rest is read (REQ-T06-29 criterion 4, lesson L-138).\n2. `SessionProbe` tells whether the session process of a run is still alive, so that a killed session is never shown live (REQ-T06-29 criterion 3, L-66).\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [platforms](docs/specs/05-non-functional/platforms.md). The tests must pass on Windows, macOS and Linux.\n\n`test_entry.py`, one `TestProgressEntryReader` class:\n- `read` returns the reader's value;\n- `read` returns `None`, with one WARNING record (caplog) that names the entry, when the reader raises `FileNotFoundError`, `NotADirectoryError` or `SEJournalUnreadable`;\n- another exception, such as `ValueError`, propagates;\n- `folders` lists the sub-folders sorted, gives `[]` with a warning for a folder that is gone, and leaves out a file;\n- a worktree folder removed between two reads: the first read lists it, the second returns `None` or `[]`;\n- `text` reads UTF-8, or gives `None` for a removed file;\n- `modified_at` gives a UTC datetime, or `None` for a removed file.\n\n`test_session.py`, one `TestSessionProbe` class:\n- `alive(os.getpid())` is `True`;\n- `alive(None)` is `False`;\n- a child process started with `subprocess.Popen([sys.executable, \"-c\", \"pass\"])`, waited for and reaped, is `False`.\n\nNo mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.entry.entry`:\n- `EntryT = TypeVar(\"EntryT\")`.\n- `class ProgressEntryReader`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `read(self, entry: str, reader: Callable[[], EntryT]) -> Optional[EntryT]`:\n  - Returns `reader()`.\n  - When `reader()` raises `OSError` (`FileNotFoundError`, `NotADirectoryError` and the rest) or `SEJournalUnreadable` (from `hscaffold.engine.orchestrator.run.journal.exception`), it logs at WARNING `Left out %s: it changed while the report read it (%s).` with the entry and `type(error).__name__`, and returns `None`.\n  - Any other exception propagates.\n- `folders(self, folder: Path) -> List[Path]`: the sub-folders of the folder, sorted. A file is left out. `[]` with a warning when the folder is gone. A sub-folder that is gone by the time it is checked is left out.\n- `text(self, path: Path) -> Optional[str]`: the UTF-8 text, `None` with a warning when the file is gone.\n- `modified_at(self, path: Path) -> Optional[datetime]`: the modification time as a timezone-aware UTC datetime, `None` with a warning when the file is gone.\n\nModule `hscaffold.engine.orchestrator.run.progress.session.session`:\n- `class SessionProbe`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `alive(self, pid: Optional[int]) -> bool`:\n  - `False` for `None`.\n  - Otherwise `psutil.pid_exists(pid)` and a status that is not `psutil.STATUS_ZOMBIE`.\n  - `psutil.NoSuchProcess` gives `False`. `psutil.AccessDenied` gives `True`, since the process exists.\n  - **It never sends a signal.** `os.kill(pid, 0)` ends the process on Windows.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/progress/entry tests/engine/orchestrator/run/progress/session` passes. `uv run pytest` on both folders fails only because the pinned modules do not exist yet.",
    "interface": "Module `hscaffold.engine.orchestrator.run.progress.entry.entry`:\n- `EntryT = TypeVar(\"EntryT\")`.\n- `class ProgressEntryReader`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `read(self, entry: str, reader: Callable[[], EntryT]) -> Optional[EntryT]`:\n  - Returns `reader()`.\n  - When `reader()` raises `OSError` (`FileNotFoundError`, `NotADirectoryError` and the rest) or `SEJournalUnreadable` (from `hscaffold.engine.orchestrator.run.journal.exception`), it logs at WARNING `Left out %s: it changed while the report read it (%s).` with the entry and `type(error).__name__`, and returns `None`.\n  - Any other exception propagates.\n- `folders(self, folder: Path) -> List[Path]`: the sub-folders of the folder, sorted. A file is left out. `[]` with a warning when the folder is gone. A sub-folder that is gone by the time it is checked is left out.\n- `text(self, path: Path) -> Optional[str]`: the UTF-8 text, `None` with a warning when the file is gone.\n- `modified_at(self, path: Path) -> Optional[datetime]`: the modification time as a timezone-aware UTC datetime, `None` with a warning when the file is gone.\n\nModule `hscaffold.engine.orchestrator.run.progress.session.session`:\n- `class SessionProbe`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `alive(self, pid: Optional[int]) -> bool`:\n  - `False` for `None`.\n  - Otherwise `psutil.pid_exists(pid)` and a status that is not `psutil.STATUS_ZOMBIE`.\n  - `psutil.NoSuchProcess` gives `False`. `psutil.AccessDenied` gives `True`, since the process exists.\n  - **It never sends a signal.** `os.kill(pid, 0)` ends the process on Windows.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of RunTimeline, the judge of a run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/progress/timeline/test_timeline.py",
      "tests/engine/orchestrator/run/progress/timeline/probe_stand_in.py"
    ],
    "brief": "Write the tests, written before the code, of `RunTimeline`. It tells from the journal, its events, the time it last changed and the session probe whether a run is live, stalled, stopped, ended, failed or merged. It also gives the time spent stopped.\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criteria 1, 2, 3, 7 and 8 (lessons L-197, L-194, L-66), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).\n\nFiles:\n- `probe_stand_in.py`: a `SessionProbeStandIn(SessionProbe)` whose `alive` returns `pid in self.alive_pids`.\n- `test_timeline.py`: one `TestRunTimeline` class. Build `RunJournal` models directly, with a valid `plan-digest` (`sha256:` and 64 hex characters), and fixed datetimes.\n\nCases, parametrised where they share a shape:\n- A live session, a running task and a journal unchanged for 30 minutes past `stall_after_s=1200`, as inside a long tool call: LIVE.\n- The same with no running task: STALLED, with `silent_s` of about 1800.\n- Launch, stop with a reason, then launch again: LIVE, and `stopped_s` is only the time from the stop to the resume.\n- Launch, then stop: STOPPED with the stop's reason, and `stopped_s` runs up to now.\n- A launch pid that is not alive and a journal not finished: STOPPED, with reason `SESSION_GONE_TEXT`.\n- No launch or start event: STOPPED.\n- An END event after the launch: ENDED, or FAILED when a task is failed.\n- A dead session with every task integrated: ENDED.\n- `merged=True`: MERGED, whatever the rest says.\n- A healthy live run: LIVE, with `silent_s` `None` or below the limit and no reason.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.timeline.timeline`:\n- `class RunTimeline`, constructor `__init__(self, probe: Optional[SessionProbe] = None, logger: Optional[Logger] = None) -> None`. `probe` defaults to `SessionProbe()`. Attributes: `probe`, `logger`.\n- `RESUME_KINDS: ClassVar[List[JournalEventKind]] = [JournalEventKind.LAUNCH, JournalEventKind.START]`.\n- `SESSION_GONE_TEXT: ClassVar[str] = \"the session process is gone\"`.\n\n`stopped_s(self, journal: RunJournal, now: datetime) -> float`: the sum, over each STOP event, of the time from it to the first LAUNCH or START event after it, or to `now` when there is none. 0.0 without a stop.\n\n`state(self, journal: RunJournal, changed_at: Optional[datetime], now: datetime, stall_after_s: int, merged: bool = False) -> RunStatus`. The rules, applied in this order (\"last resume\" is the last LAUNCH or START event):\n1. `merged`: MERGED.\n2. An END event after the last resume, or with no resume at all: FAILED when a task is in state `failed`, else ENDED.\n3. A STOP event after the last resume: STOPPED, with `reason` the stop's reason.\n4. No resume event, or `probe.alive(pid of the last resume)` is `False`: ENDED when `journal.is_finished()`, else STOPPED with `reason=SESSION_GONE_TEXT`.\n5. A task in state `running`: LIVE.\n6. `changed_at` known and `now - changed_at` above `stall_after_s` seconds: STALLED, with `silent_s` that time.\n7. Otherwise LIVE.\n\nEvery result carries `ticket_id=journal.ticket` and `stopped_s=self.stopped_s(journal, now)`. `silent_s` is `now - changed_at` in seconds when `changed_at` is known.\n\nTypes:\n- `SessionProbe.alive(pid: Optional[int]) -> bool` is in `hscaffold.engine.orchestrator.run.progress.session.session`.\n- `RunStatus` (`ticket_id`, `state`, `stopped_s`, `silent_s`, `reason`, `is_over()`) is in `hscaffold.model.engine.orchestrator.run.progress.run.status.status`.\n- `RunWatchState` (ENDED, FAILED, LIVE, MERGED, STALLED, STOPPED) is in `...run.progress.run.status.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) and `JournalEventKind` (END, LAUNCH, START, STOP) are in `hscaffold.model.engine.orchestrator.run.journal.event`.\n- `RunJournal.events`, `RunJournal.last_event(kinds)`, `is_finished()` and `tasks` come from the model, and `JournalTaskState` from `hscaffold.model.engine.orchestrator.run.journal.enums`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/progress/timeline` passes. `uv run pytest tests/engine/orchestrator/run/progress/timeline -n 2` fails only because the pinned module does not exist yet.",
    "interface": "Module `hscaffold.engine.orchestrator.run.progress.timeline.timeline`:\n- `class RunTimeline`, constructor `__init__(self, probe: Optional[SessionProbe] = None, logger: Optional[Logger] = None) -> None`. `probe` defaults to `SessionProbe()`. Attributes: `probe`, `logger`.\n- `RESUME_KINDS: ClassVar[List[JournalEventKind]] = [JournalEventKind.LAUNCH, JournalEventKind.START]`.\n- `SESSION_GONE_TEXT: ClassVar[str] = \"the session process is gone\"`.\n\n`stopped_s(self, journal: RunJournal, now: datetime) -> float`: the sum, over each STOP event, of the time from it to the first LAUNCH or START event after it, or to `now` when there is none. 0.0 without a stop.\n\n`state(self, journal: RunJournal, changed_at: Optional[datetime], now: datetime, stall_after_s: int, merged: bool = False) -> RunStatus`. The rules, applied in this order (\"last resume\" is the last LAUNCH or START event):\n1. `merged`: MERGED.\n2. An END event after the last resume, or with no resume at all: FAILED when a task is in state `failed`, else ENDED.\n3. A STOP event after the last resume: STOPPED, with `reason` the stop's reason.\n4. No resume event, or `probe.alive(pid of the last resume)` is `False`: ENDED when `journal.is_finished()`, else STOPPED with `reason=SESSION_GONE_TEXT`.\n5. A task in state `running`: LIVE.\n6. `changed_at` known and `now - changed_at` above `stall_after_s` seconds: STALLED, with `silent_s` that time.\n7. Otherwise LIVE.\n\nEvery result carries `ticket_id=journal.ticket` and `stopped_s=self.stopped_s(journal, now)`. `silent_s` is `now - changed_at` in seconds when `changed_at` is known.\n\nTypes:\n- `SessionProbe.alive(pid: Optional[int]) -> bool` is in `hscaffold.engine.orchestrator.run.progress.session.session`.\n- `RunStatus` (`ticket_id`, `state`, `stopped_s`, `silent_s`, `reason`, `is_over()`) is in `hscaffold.model.engine.orchestrator.run.progress.run.status.status`.\n- `RunWatchState` (ENDED, FAILED, LIVE, MERGED, STALLED, STOPPED) is in `...run.progress.run.status.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) and `JournalEventKind` (END, LAUNCH, START, STOP) are in `hscaffold.model.engine.orchestrator.run.journal.event`.\n- `RunJournal.events`, `RunJournal.last_event(kinds)`, `is_finished()` and `tasks` come from the model, and `JournalTaskState` from `hscaffold.model.engine.orchestrator.run.journal.enums`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of JournalProgressSource",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/progress/source/journal/test_journal.py",
      "tests/engine/orchestrator/run/progress/source/journal/helpers.py"
    ],
    "brief": "Write the tests, written before the code, of `JournalProgressSource`. It is the progress source that reads the journal of a run into the report of REQ-T06-06, which the parity checklist finds missing (rows `TKT-9` and `.claude/scripts/reports/progress.py`).\n\nSpecs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criteria 1 to 4 and 8, [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).\n\nFiles:\n- `helpers.py`: functions that build a real journal in a temporary Git folder with `JournalRecorder` (`begin`, `task_started`, `record_event`) and the matching `PlanTask` list and waves. Read `tests/engine/orchestrator/run/journal/test_recorder.py` for the plan payload.\n- `test_journal.py`: one `TestJournalProgressSource` class, with a fixed `now`.\n\nCases:\n- `read` gives `ticket_id`, `title`, the wave being run, `waves`, `integrated` and `tasks`, and one RUNNING line for a running task, whose `doing` is its title.\n- `elapsed_s` leaves out the stopped time.\n- A handed-off task's result is `N files handed off`, counted from its patch. When the patch is removed before the read, the result is `-` and a warning is logged, while the other lines are still there.\n- `evidence().live` is `False` for a dead session or a hand stop, and `True` after a resume.\n- `evidence` never sets `last_row_at`, so an agent inside a long tool call is never read as silent.\n- `status()` gives the `RunTimeline` state and uses `config.stall_after_s`.\n- `merged=True` gives MERGED.\n- `read` and `status` raise `SEProgressSourceError` when the journal is missing, or is removed between two reads.\n- A `ProgressReporter` over this source prints the report of REQ-T06-06 unchanged for a healthy run.\n\nUse `SessionProbeStandIn` from `tests/engine/orchestrator/run/progress/timeline/probe_stand_in.py`, which another task writes, or build a `RunTimeline` with a probe subclass of your own in `helpers.py`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.source.journal.journal`:\n- `class JournalProgressSource(ProgressSource)`. `ProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.source` and has `read() -> RunSnapshot` (abstract) and `evidence() -> Optional[RunEvidence]`.\n- `HANDED_OFF_TEXT: ClassVar[str] = \"{count} files handed off\"`.\n- `WAITING_TEXT: ClassVar[str] = \"waiting\"`.\n- Constructor `__init__(self, recorder: JournalRecorder, title: str, tasks: Sequence[PlanTask], waves: Sequence[Sequence[PlanTask]], config: Optional[OrchestratorConfig] = None, timeline: Optional[RunTimeline] = None, reader: Optional[ProgressEntryReader] = None, now: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. Attributes: `recorder`, `title`, `tasks`, `waves`, `config` (defaults to `OrchestratorConfig()`), `timeline` (defaults to `RunTimeline()`), `reader` (defaults to `ProgressEntryReader()`), `now` (defaults to the UTC clock), `logger`, and `merged: bool = False`, which the watch sets before each round.\n\n`read(self) -> RunSnapshot`:\n- `ticket_id=recorder.ticket`, `title`.\n- `wave`: the 1-based index of the first wave holding a task that is not integrated, the last wave when all are integrated. `waves=max(1, len(waves))`.\n- `elapsed_s`: from the earliest of the first LAUNCH or START event and the first task `started`, to `now()`, less `timeline.stopped_s`. `None` when no time is known.\n- `agents`: one `ProgressAgentLine` per task of the current wave that is not integrated, in plan order, with `agent=task.agent` and `tier=\"-\"`. A running task is RUNNING with `doing=task.title`. A failed task is FAILED with `doing=\"failed\"`. Any other task is WAITING with `doing=WAITING_TEXT`.\n- `result`: `HANDED_OFF_TEXT` with the count of `diff --git` lines of the task's patch, read through `reader.text`. The `handoff` path is resolved against `recorder.location().parent` when relative. `-` when there is no patch or it is gone.\n- `integrated=len(journal.integrated_ids())`, `tasks=len(journal.tasks)`.\n- Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the journal is missing, unreadable or gone.\n\n`evidence(self) -> RunEvidence`:\n- `live` is `True` exactly when `status().state` is LIVE or STALLED.\n- `agents`: one `AgentEvidence(task_id, failed=task state is failed)` per line, with `last_row_at` left `None`.\n- Raises `SEProgressSourceError` as `read` does.\n\n`status(self) -> RunStatus`: `timeline.state(journal, reader.modified_at(recorder.location()), now(), config.stall_after_s, self.merged)`. Raises `SEProgressSourceError` as `read` does.\n\nTypes:\n- `JournalRecorder` (`ticket`, `location()`, `journal()`, `events()`) is in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `PlanTask` (`id`, `title`, `agent`) is in `hscaffold.model.engine.orchestrator.run.graph.task.task`.\n- `OrchestratorConfig.stall_after_s: int = 1200`.\n- `RunTimeline.state(journal, changed_at, now, stall_after_s, merged=False) -> RunStatus` and `RunTimeline.stopped_s(journal, now) -> float` are in `hscaffold.engine.orchestrator.run.progress.timeline.timeline`.\n- `ProgressEntryReader` (`read`, `folders`, `text`, `modified_at`) is in `hscaffold.engine.orchestrator.run.progress.entry.entry`.\n- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/progress/source` passes. `uv run pytest tests/engine/orchestrator/run/progress/source -n 2` fails only because the pinned module does not exist yet.",
    "interface": "Module `hscaffold.engine.orchestrator.run.progress.source.journal.journal`:\n- `class JournalProgressSource(ProgressSource)`. `ProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.source` and has `read() -> RunSnapshot` (abstract) and `evidence() -> Optional[RunEvidence]`.\n- `HANDED_OFF_TEXT: ClassVar[str] = \"{count} files handed off\"`.\n- `WAITING_TEXT: ClassVar[str] = \"waiting\"`.\n- Constructor `__init__(self, recorder: JournalRecorder, title: str, tasks: Sequence[PlanTask], waves: Sequence[Sequence[PlanTask]], config: Optional[OrchestratorConfig] = None, timeline: Optional[RunTimeline] = None, reader: Optional[ProgressEntryReader] = None, now: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. Attributes: `recorder`, `title`, `tasks`, `waves`, `config` (defaults to `OrchestratorConfig()`), `timeline` (defaults to `RunTimeline()`), `reader` (defaults to `ProgressEntryReader()`), `now` (defaults to the UTC clock), `logger`, and `merged: bool = False`, which the watch sets before each round.\n\n`read(self) -> RunSnapshot`:\n- `ticket_id=recorder.ticket`, `title`.\n- `wave`: the 1-based index of the first wave holding a task that is not integrated, the last wave when all are integrated. `waves=max(1, len(waves))`.\n- `elapsed_s`: from the earliest of the first LAUNCH or START event and the first task `started`, to `now()`, less `timeline.stopped_s`. `None` when no time is known.\n- `agents`: one `ProgressAgentLine` per task of the current wave that is not integrated, in plan order, with `agent=task.agent` and `tier=\"-\"`. A running task is RUNNING with `doing=task.title`. A failed task is FAILED with `doing=\"failed\"`. Any other task is WAITING with `doing=WAITING_TEXT`.\n- `result`: `HANDED_OFF_TEXT` with the count of `diff --git` lines of the task's patch, read through `reader.text`. The `handoff` path is resolved against `recorder.location().parent` when relative. `-` when there is no patch or it is gone.\n- `integrated=len(journal.integrated_ids())`, `tasks=len(journal.tasks)`.\n- Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the journal is missing, unreadable or gone.\n\n`evidence(self) -> RunEvidence`:\n- `live` is `True` exactly when `status().state` is LIVE or STALLED.\n- `agents`: one `AgentEvidence(task_id, failed=task state is failed)` per line, with `last_row_at` left `None`.\n- Raises `SEProgressSourceError` as `read` does.\n\n`status(self) -> RunStatus`: `timeline.state(journal, reader.modified_at(recorder.location()), now(), config.stall_after_s, self.merged)`. Raises `SEProgressSourceError` as `read` does.\n\nTypes:\n- `JournalRecorder` (`ticket`, `location()`, `journal()`, `events()`) is in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `PlanTask` (`id`, `title`, `agent`) is in `hscaffold.model.engine.orchestrator.run.graph.task.task`.\n- `OrchestratorConfig.stall_after_s: int = 1200`.\n- `RunTimeline.state(journal, changed_at, now, stall_after_s, merged=False) -> RunStatus` and `RunTimeline.stopped_s(journal, now) -> float` are in `hscaffold.engine.orchestrator.run.progress.timeline.timeline`.\n- `ProgressEntryReader` (`read`, `folders`, `text`, `modified_at`) is in `hscaffold.engine.orchestrator.run.progress.entry.entry`.\n- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the pull-request counter and source",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/progress/pull/test_pull.py",
      "tests/engine/orchestrator/run/progress/pull/host_stand_in.py"
    ],
    "brief": "Write the tests, written before the code, of `PullRequestCounter` and of the abstract `PullRequestSource`.\n\n- A check that was cancelled or timed out counts as failed, never as passed or pending (REQ-T06-29 criterion 5, L-143).\n- A pull request that conflicts with the development branch says so, whatever its checks say (criterion 6, L-110).\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).\n\nFiles:\n- `host_stand_in.py`: `PullRequestSourceStandIn(PullRequestSource)`, a stand-in host whose `read` returns the lines it was given, or raises `SEProgressSourceError` when it is built with `fail=True`.\n- `test_pull.py`: one `TestPullRequestCounter` class.\n\nCases:\n- `count` maps SUCCESS to passed, PENDING to pending and FAILURE to failed.\n- A check the GitHub reader maps from a `cancelled` or `timed_out` conclusion is FAILURE and counts as failed. Read `src/hscaffold/extension/adapter/git/github/reader/reader.py` for how it maps them, and build the `CheckRun` with that state.\n- `conflicts=True` is kept on the line.\n- `text` of a conflicting line says `conflicts with <base>` even when every check passed.\n- `text` of a clean line gives the three counts.\n- The stand-in source returns its lines.\n\nBuild `PullRequest` and `CheckRun` models from `hscaffold.model.extension.adapter.git`, reading their fields there.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.pull.source.source`:\n- `class PullRequestSource(ABC)`.\n- `@abstractmethod read(self) -> List[PullRequestLine]`: the line of each ticket's pull request. Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the host cannot be read.\n\nModule `hscaffold.engine.orchestrator.run.progress.pull.pull`:\n- `class PullRequestCounter`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `CONFLICT_TEXT: ClassVar[str] = \"PR #{number} of {ticket}: conflicts with {base}\"`.\n- `CHECKS_TEXT: ClassVar[str] = \"PR #{number} of {ticket}: {passed} passed, {failed} failed, {pending} pending\"`.\n- `count(self, ticket_id: str, request: PullRequest, conflicts: bool = False) -> PullRequestLine`: `number=request.number`, `base=request.base`. Each `request.checks` item whose `state` is `CheckState.SUCCESS` counts as passed, `CheckState.PENDING` as pending, and any other state as failed: FAILURE, and any state a host maps from cancelled or timed out. Logs the counts at DEBUG.\n- `text(self, line: PullRequestLine) -> str`: `CONFLICT_TEXT` when `line.conflicts`, whatever the counts, else `CHECKS_TEXT`.\n\nTypes:\n- `PullRequestLine` (`ticket_id`, `number`, `base`, `passed`, `failed`, `pending`, `conflicts`) is in `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`.\n- `PullRequest` (`number`, `base`, `checks: List[CheckRun]`) is in `hscaffold.model.extension.adapter.git.pull.request.request`.\n- `CheckRun` (with its `state`) is in `hscaffold.model.extension.adapter.git.run.check.run`.\n- `CheckState` (FAILURE, PENDING, SUCCESS) is in `hscaffold.model.extension.adapter.git.enums`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/progress/pull` passes. `uv run pytest tests/engine/orchestrator/run/progress/pull -n 2` fails only because the pinned modules do not exist yet.",
    "interface": "Module `hscaffold.engine.orchestrator.run.progress.pull.source.source`:\n- `class PullRequestSource(ABC)`.\n- `@abstractmethod read(self) -> List[PullRequestLine]`: the line of each ticket's pull request. Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the host cannot be read.\n\nModule `hscaffold.engine.orchestrator.run.progress.pull.pull`:\n- `class PullRequestCounter`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `CONFLICT_TEXT: ClassVar[str] = \"PR #{number} of {ticket}: conflicts with {base}\"`.\n- `CHECKS_TEXT: ClassVar[str] = \"PR #{number} of {ticket}: {passed} passed, {failed} failed, {pending} pending\"`.\n- `count(self, ticket_id: str, request: PullRequest, conflicts: bool = False) -> PullRequestLine`: `number=request.number`, `base=request.base`. Each `request.checks` item whose `state` is `CheckState.SUCCESS` counts as passed, `CheckState.PENDING` as pending, and any other state as failed: FAILURE, and any state a host maps from cancelled or timed out. Logs the counts at DEBUG.\n- `text(self, line: PullRequestLine) -> str`: `CONFLICT_TEXT` when `line.conflicts`, whatever the counts, else `CHECKS_TEXT`.\n\nTypes:\n- `PullRequestLine` (`ticket_id`, `number`, `base`, `passed`, `failed`, `pending`, `conflicts`) is in `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`.\n- `PullRequest` (`number`, `base`, `checks: List[CheckRun]`) is in `hscaffold.model.extension.adapter.git.pull.request.request`.\n- `CheckRun` (with its `state`) is in `hscaffold.model.extension.adapter.git.run.check.run`.\n- `CheckState` (FAILURE, PENDING, SUCCESS) is in `hscaffold.model.extension.adapter.git.enums`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of ProgressWatch and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/progress/watch/test_watch.py",
      "tests/engine/orchestrator/run/progress/watch/factory/test_factory.py",
      "tests/engine/orchestrator/run/progress/exception/test_progress_errors.py",
      "tests/engine/orchestrator/run/progress/watch/helpers.py",
      "tests/engine/orchestrator/run/progress/watch/pull_stand_in.py",
      "tests/engine/orchestrator/run/progress/watch/scripted_source.py"
    ],
    "brief": "Write the tests, written before the code, of `ProgressWatch`. It is the watch behind `hscaffold ticket status --watch` (Proposed), and it follows each run until it really ends.\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criteria 1, 6, 7 and 8 and its Measure, [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).\n\nRun the coroutines through `asyncio.run`, with no async test. Use a plain `TerminalConsole(ModeProbe(plain=True, stdout=StringIO()))` and the `MachineMeter` with fixed readers of `tests/e2e/parity/progress/conftest.py`. Give the watch a `sleep` that records its delays and returns at once. Its sources are subclasses of `JournalProgressSource` whose `status()` follows a script, and whose `read` and `evidence` return fixed values, or real sources over temporary journals.\n\n`test_watch.py`, one `TestProgressWatch` class:\n- A run whose script goes LIVE, LIVE, ENDED: three rounds, three reports, two sleeps of `report_interval_s`, `exit_code` SUCCESS and `OVER_TEXT` printed once.\n- A run that stays STALLED for a while: the watch goes on, never ends, and prints `STALLED_TEXT` with the ticket each round.\n- Several runs, one STOPPED, one MERGED, one ENDED: the watch ends with SUCCESS.\n- One FAILED: the watch ends with FAILURE.\n- A source whose `status` raises `SEProgressSourceError` is left out of the round with a warning and counts as over.\n- A pull-request source line with a conflict prints `conflicts with`. A failing pull-request source logs a warning and the reports still print.\n- `initialize` with reporters and sources of different lengths raises `SEProgressWatchInvalid`.\n\n`factory/test_factory.py`, one `TestProgressWatchFactory` class: `create()` returns a new, not yet initialised `ProgressWatch` holding the given inputs.\n\n`exception/test_progress_errors.py`: extend the existing class so that `SEProgressWatchError` subclasses `SEProgressError` and `SEProgressWatchInvalid` subclasses `SEProgressWatchError`.\n\nInterface (the tests and the code meet on it): Errors, in `hscaffold.engine.orchestrator.run.progress.exception` (file `progress_errors.py`, re-exported in a sorted `__all__`):\n- New `SEProgressWatchError(SEProgressError)`, \"Base class for every error raised while watching runs.\"\n- New `SEProgressWatchInvalid(SEProgressWatchError)`, \"Raised when the watch is given reporters and sources that do not match.\"\n- `SEProgressError` and `SEProgressSourceError` are unchanged.\n\nModule `hscaffold.engine.orchestrator.run.progress.watch.watch`:\n- `class ProgressWatch(AsyncRunnable)`. `AsyncRunnable` is in `hscaffold.core.runnable.asynchronous`.\n- `STALLED_TEXT: ClassVar[str] = \"Run {ticket} is stalled: its journal has not changed for {minutes} minutes and no agent of it works.\"`.\n- `OVER_TEXT: ClassVar[str] = \"Every run has ended, been stopped or been merged.\"`.\n- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, counter: Optional[PullRequestCounter] = None, logger: Optional[Logger] = None) -> None`. `reporters[i]` reports `sources[i]`. `config` defaults to `OrchestratorConfig()`, `sleep` to `asyncio.sleep` and `counter` to `PullRequestCounter()`.\n- Result attributes: `exit_code: ExitCode = ExitCode.SUCCESS`, `rounds: int = 0`, `statuses: List[RunStatus] = []`.\n\n`async initialize(self) -> None`: raises `SEProgressWatchInvalid` when `len(reporters) != len(sources)`, after logging at ERROR. Then calls `arm()` on each reporter.\n\n`async run(self) -> None` loops on rounds. Each round:\n1. Read the merged ids, `await merged()`, or an empty set.\n2. For each source: set `source.merged = source.recorder.ticket in ids`, then read `source.status()`. A `SEProgressSourceError` logs a WARNING, and that run counts as over and is not reported.\n3. Print a report for each run left with `reporter.report_now()`.\n4. Print `counter.text(line)` through `console.write` for each line of `pulls.read()`. A `SEProgressSourceError` from it logs a WARNING and leaves the section out.\n5. Print `STALLED_TEXT` for each STALLED status, with the minutes from `silent_s`.\n6. Set `statuses` and add 1 to `rounds`.\n7. When every run is over (`RunStatus.is_over()`, or left out): print `OVER_TEXT`, set `exit_code` to `ExitCode.FAILURE` when a status is FAILED, else `ExitCode.SUCCESS`, and return.\n8. Otherwise `await sleep(config.report_interval_s)`.\n\n**It never ends while a run is LIVE or STALLED.**\n\n`async close(self) -> None`: releases nothing and logs at DEBUG. It is safe after a failed `initialize`.\n\nModule `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`:\n- `class ProgressWatchFactory(RunnableFactory[ProgressWatch])`. `RunnableFactory` is in `hscaffold.core.runnable.factory.factory`.\n- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, logger: Optional[Logger] = None) -> None`.\n- `create(self) -> ProgressWatch`: a new watch built with those inputs.\n\nTypes:\n- `ProgressReporter` (`arm()`, `report_now() -> ProgressReport`) is in `hscaffold.engine.orchestrator.run.progress.progress`.\n- `JournalProgressSource` (`recorder`, `merged`, `status() -> RunStatus`) is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.\n- `PullRequestSource.read() -> List[PullRequestLine]` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.\n- `PullRequestCounter.text(line) -> str` is in `hscaffold.engine.orchestrator.run.progress.pull.pull`.\n- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.\n- `ExitCode` is in `hscaffold.core.exception.enums`.\n- `TerminalConsole.write(text: str)` is in `hscaffold.core.terminal.output.console.console`.\n- `OrchestratorConfig.report_interval_s` is in `hscaffold.model.core.config.orchestrator.config`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/progress/watch tests/engine/orchestrator/run/progress/exception` passes. `uv run pytest` on them fails only because the pinned modules do not exist yet.",
    "interface": "Errors, in `hscaffold.engine.orchestrator.run.progress.exception` (file `progress_errors.py`, re-exported in a sorted `__all__`):\n- New `SEProgressWatchError(SEProgressError)`, \"Base class for every error raised while watching runs.\"\n- New `SEProgressWatchInvalid(SEProgressWatchError)`, \"Raised when the watch is given reporters and sources that do not match.\"\n- `SEProgressError` and `SEProgressSourceError` are unchanged.\n\nModule `hscaffold.engine.orchestrator.run.progress.watch.watch`:\n- `class ProgressWatch(AsyncRunnable)`. `AsyncRunnable` is in `hscaffold.core.runnable.asynchronous`.\n- `STALLED_TEXT: ClassVar[str] = \"Run {ticket} is stalled: its journal has not changed for {minutes} minutes and no agent of it works.\"`.\n- `OVER_TEXT: ClassVar[str] = \"Every run has ended, been stopped or been merged.\"`.\n- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, counter: Optional[PullRequestCounter] = None, logger: Optional[Logger] = None) -> None`. `reporters[i]` reports `sources[i]`. `config` defaults to `OrchestratorConfig()`, `sleep` to `asyncio.sleep` and `counter` to `PullRequestCounter()`.\n- Result attributes: `exit_code: ExitCode = ExitCode.SUCCESS`, `rounds: int = 0`, `statuses: List[RunStatus] = []`.\n\n`async initialize(self) -> None`: raises `SEProgressWatchInvalid` when `len(reporters) != len(sources)`, after logging at ERROR. Then calls `arm()` on each reporter.\n\n`async run(self) -> None` loops on rounds. Each round:\n1. Read the merged ids, `await merged()`, or an empty set.\n2. For each source: set `source.merged = source.recorder.ticket in ids`, then read `source.status()`. A `SEProgressSourceError` logs a WARNING, and that run counts as over and is not reported.\n3. Print a report for each run left with `reporter.report_now()`.\n4. Print `counter.text(line)` through `console.write` for each line of `pulls.read()`. A `SEProgressSourceError` from it logs a WARNING and leaves the section out.\n5. Print `STALLED_TEXT` for each STALLED status, with the minutes from `silent_s`.\n6. Set `statuses` and add 1 to `rounds`.\n7. When every run is over (`RunStatus.is_over()`, or left out): print `OVER_TEXT`, set `exit_code` to `ExitCode.FAILURE` when a status is FAILED, else `ExitCode.SUCCESS`, and return.\n8. Otherwise `await sleep(config.report_interval_s)`.\n\n**It never ends while a run is LIVE or STALLED.**\n\n`async close(self) -> None`: releases nothing and logs at DEBUG. It is safe after a failed `initialize`.\n\nModule `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`:\n- `class ProgressWatchFactory(RunnableFactory[ProgressWatch])`. `RunnableFactory` is in `hscaffold.core.runnable.factory.factory`.\n- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, logger: Optional[Logger] = None) -> None`.\n- `create(self) -> ProgressWatch`: a new watch built with those inputs.\n\nTypes:\n- `ProgressReporter` (`arm()`, `report_now() -> ProgressReport`) is in `hscaffold.engine.orchestrator.run.progress.progress`.\n- `JournalProgressSource` (`recorder`, `merged`, `status() -> RunStatus`) is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.\n- `PullRequestSource.read() -> List[PullRequestLine]` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.\n- `PullRequestCounter.text(line) -> str` is in `hscaffold.engine.orchestrator.run.progress.pull.pull`.\n- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.\n- `ExitCode` is in `hscaffold.core.exception.enums`.\n- `TerminalConsole.write(text: str)` is in `hscaffold.core.terminal.output.console.console`.\n- `OrchestratorConfig.report_interval_s` is in `hscaffold.model.core.config.orchestrator.config`.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the review timer and of the event moments",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/progress/test_moment.py",
      "tests/module/ticket/timing/review/test_review.py",
      "tests/module/ticket/timing/exception/test_ticket_timing_errors.py"
    ],
    "brief": "Write the tests, written before the code, of the timer of the person's code review. `hscaffold ticket review <ID> --start`, then `--end`, writes the review time in `docs/tickets/<ID>/PROGRESS.md` (UC-F5-07 steps 2 and 4, criterion 11 of the ticket, parity row `progress-review`).\n\nSpecs: [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [security](docs/specs/05-non-functional/security.md) (NFR-SEC-02: no secret in PROGRESS.md).\n\nFiles:\n- `tests/module/ticket/progress/test_moment.py`: one `TestTicketProgressFileMoments` class. `moments(prefix)` gives the UTC times of the events whose text starts with the prefix, oldest first. It gives `[]` for an absent file or section, and skips an event whose time cannot be read, with a warning.\n- `tests/module/ticket/timing/review/test_review.py`: one `TestTicketReviewTimer` class, over a temporary project with `docs/tickets/T1.01/`, a fixed clock and a plain console.\n  - `begin` writes `STARTED_EVENT`. `end` 754 seconds later returns 754 and writes `Code review ended after 00:12:34 (754 s).`\n  - `end` with no start raises `SETicketTimingReviewNotStarted`, and `begin` twice raises `SETicketTimingReviewRunning`.\n  - An absent ticket folder raises `SETicketTimingReviewNoTicket`.\n  - `asyncio.run(time(...))` returns SUCCESS for start alone and for end alone, USAGE for both or neither, and FAILURE with a printed message for a timing error.\n  - A second review after a first one is timed apart.\n- `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`: extend the existing class with the three new errors, each a subclass of `SETicketTimingError`.\n\nNo mocks. Coroutines run through `asyncio.run`.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.module.ticket.progress.progress.TicketProgressFile`. New public method `moments(self, prefix: str) -> List[datetime]`:\n- Gives the UTC times (timezone-aware) of the events of the events section whose text, after its time, starts with `prefix`, oldest first.\n- `[]` when the file or the section is absent.\n- An event whose time does not parse with `MOMENT_FORMAT` is skipped, with a WARNING.\n\nModule `hscaffold.module.ticket.timing.review.review`:\n- `class TicketReviewTimer(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id) -> Path` and `ticket_id(text) -> str`.\n- `STARTED_EVENT: ClassVar[str] = \"Code review started.\"`.\n- `ENDED_PREFIX: ClassVar[str] = \"Code review ended\"`.\n- `ENDED_EVENT: ClassVar[str] = \"Code review ended after {duration} ({seconds} s).\"`, with the duration written `HH:MM:SS`.\n- `STARTED_TEXT: ClassVar[str] = \"Review timer of {ticket} started.\"`.\n- `ENDED_TEXT: ClassVar[str] = \"Review of {ticket} took {duration}.\"`.\n- `USAGE_TEXT: ClassVar[str] = \"Give exactly one of --start and --end.\"`.\n- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `clock` defaults to the UTC clock.\n\nMethods:\n- `begin(self, ticket_id: str) -> None`: adds `STARTED_EVENT`, stamped `clock()`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.\n  - Raises `SETicketTimingReviewNoTicket` when `folder(ticket_id)` does not exist.\n  - Raises `SETicketTimingReviewRunning` when the last `STARTED_EVENT` moment is later than the last `ENDED_PREFIX` moment, or there is no end.\n- `end(self, ticket_id: str) -> int`: the whole seconds from the last start without an end to `clock()`, written as `ENDED_EVENT`.\n  - Raises `SETicketTimingReviewNoTicket` as `begin` does.\n  - Raises `SETicketTimingReviewNotStarted` when no start is open.\n- `async time(self, ticket_id: str, start: bool, end: bool) -> ExitCode`:\n  - Prints `USAGE_TEXT` and returns `ExitCode.USAGE` unless exactly one of `start` and `end` is `True`.\n  - Calls `begin` or `end`, prints `STARTED_TEXT` or `ENDED_TEXT` and returns `ExitCode.SUCCESS`.\n  - On a `SETicketTimingError` it prints the error's message and returns `ExitCode.FAILURE`.\n  - It never logs a ticket text.\n\nNew errors in `hscaffold.module.ticket.timing.exception` (file `ticket_timing_errors.py`, re-exported in a sorted `__all__`), each subclassing `SETicketTimingError` and taking `(message: str, action: str)`:\n- `SETicketTimingReviewNoTicket`: \"Raised when the ticket of a review has no folder.\"\n- `SETicketTimingReviewNotStarted`: \"Raised when a review ends without a start.\"\n- `SETicketTimingReviewRunning`: \"Raised when a review starts while one is running.\"\n\n`ExitCode` (SUCCESS 0, FAILURE 1, USAGE 2) is in `hscaffold.core.exception.enums`.",
    "done_when": "`uv run ruff check tests/module/ticket/progress/test_moment.py tests/module/ticket/timing` passes. `uv run pytest` on those files fails only because the pinned members do not exist yet.",
    "interface": "Changed `hscaffold.module.ticket.progress.progress.TicketProgressFile`. New public method `moments(self, prefix: str) -> List[datetime]`:\n- Gives the UTC times (timezone-aware) of the events of the events section whose text, after its time, starts with `prefix`, oldest first.\n- `[]` when the file or the section is absent.\n- An event whose time does not parse with `MOMENT_FORMAT` is skipped, with a WARNING.\n\nModule `hscaffold.module.ticket.timing.review.review`:\n- `class TicketReviewTimer(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id) -> Path` and `ticket_id(text) -> str`.\n- `STARTED_EVENT: ClassVar[str] = \"Code review started.\"`.\n- `ENDED_PREFIX: ClassVar[str] = \"Code review ended\"`.\n- `ENDED_EVENT: ClassVar[str] = \"Code review ended after {duration} ({seconds} s).\"`, with the duration written `HH:MM:SS`.\n- `STARTED_TEXT: ClassVar[str] = \"Review timer of {ticket} started.\"`.\n- `ENDED_TEXT: ClassVar[str] = \"Review of {ticket} took {duration}.\"`.\n- `USAGE_TEXT: ClassVar[str] = \"Give exactly one of --start and --end.\"`.\n- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `clock` defaults to the UTC clock.\n\nMethods:\n- `begin(self, ticket_id: str) -> None`: adds `STARTED_EVENT`, stamped `clock()`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.\n  - Raises `SETicketTimingReviewNoTicket` when `folder(ticket_id)` does not exist.\n  - Raises `SETicketTimingReviewRunning` when the last `STARTED_EVENT` moment is later than the last `ENDED_PREFIX` moment, or there is no end.\n- `end(self, ticket_id: str) -> int`: the whole seconds from the last start without an end to `clock()`, written as `ENDED_EVENT`.\n  - Raises `SETicketTimingReviewNoTicket` as `begin` does.\n  - Raises `SETicketTimingReviewNotStarted` when no start is open.\n- `async time(self, ticket_id: str, start: bool, end: bool) -> ExitCode`:\n  - Prints `USAGE_TEXT` and returns `ExitCode.USAGE` unless exactly one of `start` and `end` is `True`.\n  - Calls `begin` or `end`, prints `STARTED_TEXT` or `ENDED_TEXT` and returns `ExitCode.SUCCESS`.\n  - On a `SETicketTimingError` it prints the error's message and returns `ExitCode.FAILURE`.\n  - It never logs a ticket text.\n\nNew errors in `hscaffold.module.ticket.timing.exception` (file `ticket_timing_errors.py`, re-exported in a sorted `__all__`), each subclassing `SETicketTimingError` and taking `(message: str, action: str)`:\n- `SETicketTimingReviewNoTicket`: \"Raised when the ticket of a review has no folder.\"\n- `SETicketTimingReviewNotStarted`: \"Raised when a review ends without a start.\"\n- `SETicketTimingReviewRunning`: \"Raised when a review starts while one is running.\"\n\n`ExitCode` (SUCCESS 0, FAILURE 1, USAGE 2) is in `hscaffold.core.exception.enums`.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of TicketStatus: the status once, the watch and the hand stop",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/progress/status/test_status.py",
      "tests/module/ticket/progress/status/helpers.py",
      "tests/module/ticket/progress/exception/test_ticket_progress_errors.py"
    ],
    "brief": "Write the tests, written before the code, of `TicketStatus`, the flow of `hscaffold ticket status`.\n\n- It prints once the same report as the one printed during the run, with one line per agent and the CPU and RAM (UC-F5-10 alternative flow 3, REQ-T06-06, criterion 9).\n- With `--watch` it follows the runs until each ends (REQ-T06-29 criterion 7).\n- With `--stopped --run <ID> --reason <text>` it records a hand stop in the journal, and the next report shows it (REQ-T06-13, criterion 10, parity row `progress-stop`).\n\nSpecs: [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).\n\nFiles:\n- `helpers.py`: build a temporary Git project with `docs/tickets/<ID>/TICKET.md`, an approved `PLAN.md` and a journal under the Git common folder. Read `tests/module/ticket/run/helpers.py` and `tests/engine/orchestrator/run/journal/test_recorder.py`.\n- `test_status.py`: one `TestTicketStatus` class, with a plain console on a `StringIO` and a `MachineMeter` with fixed readers. Run the coroutines through `asyncio.run`.\n- `tests/module/ticket/progress/exception/test_ticket_progress_errors.py`: one class checking the error hierarchy.\n\nCases:\n- One report per run, with its agent lines, `CPU` and `RAM`, and SUCCESS.\n- No journal: `NO_RUN_TEXT` and SUCCESS.\n- `--stopped` without `--run`, or `--run` without `--stopped`: USAGE.\n- `--stopped --run T1.01 --reason ...`: the journal holds a STOP event by `person` with the reason, `PROGRESS.md` holds the stop event, and the report shows the run stopped.\n- `--stopped` on a ticket with no journal: FAILURE with a message.\n- Only the given refs are reported.\n- A journal folder removed while it is listed is left out with a warning, and the others are printed.\n- `--watch` with a `sleep` stand-in on a run that ends returns SUCCESS.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.progress.status.status`:\n- `class TicketStatus(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id)`, `harness() -> HarnessConfig` and `ticket_id(text) -> str`.\n- `STOPPED_EVENT: ClassVar[str] = \"Run stopped by hand: {reason}\"`.\n- `NO_REASON: ClassVar[str] = \"no reason given\"`.\n- `NO_RUN_TEXT: ClassVar[str] = \"No run has a journal.\"`.\n- `USAGE_TEXT: ClassVar[str] = \"Give --run with --stopped, and --run only with --stopped.\"`.\n- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, meter: Optional[MachineMeter] = None, pulls: Optional[PullRequestSource] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `meter` defaults to `MachineMeter()`. `pulls` stays `None`, so no pull-request section, unless one is given. `sleep` defaults to `asyncio.sleep` and `clock` to the UTC clock.\n\n`record_stop(self, ticket_id: str, reason: Optional[str]) -> None`:\n- Calls `JournalRecorder(<git common folder>, ticket_id, clock=clock).record_event(JournalEventKind.STOP, by=\"person\", reason=reason)`.\n- Adds `STOPPED_EVENT`, with the reason or `NO_REASON`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.\n- Raises `SETicketProgressNoJournal` when the ticket has no journal.\n- Never logs the reason.\n\n`sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]`:\n- One source per ticket ID of `refs`, each checked by `ticket_id()`. With no refs, one per journal folder of `<git common folder>/hscaffold/`, listed through `ProgressEntryReader.folders` and sorted.\n- A ticket with no journal, or whose journal vanishes, is left out with a warning.\n- Each source has the ticket's title (the text after `<ID>: ` on the first line of `TICKET.md`, the ID when absent), the plan tasks and waves of `TicketPlanFile`, and `harness().orchestrator`.\n\n`async status(self, refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode`:\n- `stopped` without `run`, or `run` without `stopped`: prints `USAGE_TEXT` and returns `ExitCode.USAGE`.\n- `stopped`: calls `record_stop(run, reason)` and reports that run. A `SETicketProgressError` prints its message and returns `ExitCode.FAILURE`.\n- No source: prints `NO_RUN_TEXT` and returns SUCCESS.\n- Not `watch`: one `ProgressReporter(source, meter, ProgressReportPrinter(console), config).report_now()` per source, then SUCCESS.\n- `watch`: `ProgressWatchFactory(reporters, sources, console, pulls, DoneTickets(root).merged, config, sleep).create()`, then `await watch.execute()`, and returns `watch.exit_code`.\n\nPackage `hscaffold.module.ticket.progress.exception` (file `ticket_progress_errors.py`, sorted `__all__`):\n- `SETicketProgressError(SETicketError)`, \"Base class for every error raised while reporting the progress of a ticket.\" `SETicketError` is the base the module's ticket errors use, as `SETicketTimingError` does.\n- `SETicketProgressNoJournal(SETicketProgressError)`, \"Raised when a stop is recorded for a ticket that has no journal.\"\n- Each takes `(message: str, action: str)`.\n\nTypes:\n- `JournalProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.\n- `ProgressWatchFactory` (`create() -> ProgressWatch`, `exit_code`) is in `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`.\n- `ProgressReporter` is in `hscaffold.engine.orchestrator.run.progress.progress`.\n- `ProgressReportPrinter` is in `hscaffold.core.terminal.progress.report`.\n- `MachineMeter` is in `hscaffold.engine.orchestrator.limit.machine.meter`.\n- `PullRequestSource` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.\n- `JournalRecorder.record_event(kind, by, reason, pid) -> RunJournal` is in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `JournalEventKind` is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `DoneTickets(root).merged() -> Set[str]` (async) is in `hscaffold.module.ticket.start.rule.done.done`.\n- `TicketPlanFile(folder).tasks()` and `.waves()` are in `hscaffold.module.ticket.plan.document.document`.\n- `TicketProgressFile` is in `hscaffold.module.ticket.progress.progress`.",
    "done_when": "`uv run ruff check tests/module/ticket/progress` passes. `uv run pytest tests/module/ticket/progress/status tests/module/ticket/progress/exception -n 2` fails only because the pinned modules do not exist yet.",
    "interface": "Module `hscaffold.module.ticket.progress.status.status`:\n- `class TicketStatus(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id)`, `harness() -> HarnessConfig` and `ticket_id(text) -> str`.\n- `STOPPED_EVENT: ClassVar[str] = \"Run stopped by hand: {reason}\"`.\n- `NO_REASON: ClassVar[str] = \"no reason given\"`.\n- `NO_RUN_TEXT: ClassVar[str] = \"No run has a journal.\"`.\n- `USAGE_TEXT: ClassVar[str] = \"Give --run with --stopped, and --run only with --stopped.\"`.\n- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, meter: Optional[MachineMeter] = None, pulls: Optional[PullRequestSource] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `meter` defaults to `MachineMeter()`. `pulls` stays `None`, so no pull-request section, unless one is given. `sleep` defaults to `asyncio.sleep` and `clock` to the UTC clock.\n\n`record_stop(self, ticket_id: str, reason: Optional[str]) -> None`:\n- Calls `JournalRecorder(<git common folder>, ticket_id, clock=clock).record_event(JournalEventKind.STOP, by=\"person\", reason=reason)`.\n- Adds `STOPPED_EVENT`, with the reason or `NO_REASON`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.\n- Raises `SETicketProgressNoJournal` when the ticket has no journal.\n- Never logs the reason.\n\n`sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]`:\n- One source per ticket ID of `refs`, each checked by `ticket_id()`. With no refs, one per journal folder of `<git common folder>/hscaffold/`, listed through `ProgressEntryReader.folders` and sorted.\n- A ticket with no journal, or whose journal vanishes, is left out with a warning.\n- Each source has the ticket's title (the text after `<ID>: ` on the first line of `TICKET.md`, the ID when absent), the plan tasks and waves of `TicketPlanFile`, and `harness().orchestrator`.\n\n`async status(self, refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode`:\n- `stopped` without `run`, or `run` without `stopped`: prints `USAGE_TEXT` and returns `ExitCode.USAGE`.\n- `stopped`: calls `record_stop(run, reason)` and reports that run. A `SETicketProgressError` prints its message and returns `ExitCode.FAILURE`.\n- No source: prints `NO_RUN_TEXT` and returns SUCCESS.\n- Not `watch`: one `ProgressReporter(source, meter, ProgressReportPrinter(console), config).report_now()` per source, then SUCCESS.\n- `watch`: `ProgressWatchFactory(reporters, sources, console, pulls, DoneTickets(root).merged, config, sleep).create()`, then `await watch.execute()`, and returns `watch.exit_code`.\n\nPackage `hscaffold.module.ticket.progress.exception` (file `ticket_progress_errors.py`, sorted `__all__`):\n- `SETicketProgressError(SETicketError)`, \"Base class for every error raised while reporting the progress of a ticket.\" `SETicketError` is the base the module's ticket errors use, as `SETicketTimingError` does.\n- `SETicketProgressNoJournal(SETicketProgressError)`, \"Raised when a stop is recorded for a ticket that has no journal.\"\n- Each takes `(message: str, action: str)`.\n\nTypes:\n- `JournalProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.\n- `ProgressWatchFactory` (`create() -> ProgressWatch`, `exit_code`) is in `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`.\n- `ProgressReporter` is in `hscaffold.engine.orchestrator.run.progress.progress`.\n- `ProgressReportPrinter` is in `hscaffold.core.terminal.progress.report`.\n- `MachineMeter` is in `hscaffold.engine.orchestrator.limit.machine.meter`.\n- `PullRequestSource` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.\n- `JournalRecorder.record_event(kind, by, reason, pid) -> RunJournal` is in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `JournalEventKind` is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `DoneTickets(root).merged() -> Set[str]` (async) is in `hscaffold.module.ticket.start.rule.done.done`.\n- `TicketPlanFile(folder).tasks()` and `.waves()` are in `hscaffold.module.ticket.plan.document.document`.\n- `TicketProgressFile` is in `hscaffold.module.ticket.progress.progress`.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests of the launch and end events of a ticket run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/test_journal_event.py"
    ],
    "brief": "Write the tests, written before the code, of the events `TicketRun` writes in the journal.\n\n- A LAUNCH event with the pid of its session process when it initialises, so that a resume after a hand stop reads as running (REQ-T06-29 criterion 2) and a run whose session died reads as stopped (criterion 3).\n- An END event when it closes.\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md).\n\nWrite one `TestTicketRunJournalEvents` class with the stand-ins of `tests/module/ticket/run/` (`helpers.py`, `stand_in_worker.py`): read how the existing run tests build a `TicketRun` through `TicketRunFactory`, and run it through `asyncio.run`. Cases:\n- After a run, `JournalRecorder.events()` starts with a LAUNCH whose `pid` is `os.getpid()` and ends with an END.\n- A second run after a recorded STOP adds a new LAUNCH after the stop.\n- A run refused by its gate before the journal exists writes no event and raises nothing from `close`.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.module.ticket.run.run.TicketRun`, an AsyncRunnable built by `TicketRunFactory`. Its constructor and public signatures are unchanged.\n\n- `initialize()`: right after the journal is begun or adopted, it calls `self.recorder.record_event(JournalEventKind.LAUNCH, by=\"engine\", pid=os.getpid())`.\n- `close()`: when `self.recorder` was built and `self.recorder.exists()`, it calls `self.recorder.record_event(JournalEventKind.END, by=\"engine\")`. A `SEJournalError` from it is logged at WARNING with `type(error).__name__` and never raised. `close` stays safe after a failed or partial `initialize`.\n\nTypes:\n- `JournalRecorder.record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal` and `JournalRecorder.events(self) -> List[JournalEvent]` are in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.\n- The journal errors come from `hscaffold.engine.orchestrator.run.journal.exception`. Use their common base, as the run already does for its other journal errors.",
    "done_when": "`uv run ruff check tests/module/ticket/run/test_journal_event.py` passes. `uv run pytest tests/module/ticket/run/test_journal_event.py -n 2` fails only because `TicketRun` does not record the events yet.",
    "interface": "Changed `hscaffold.module.ticket.run.run.TicketRun`, an AsyncRunnable built by `TicketRunFactory`. Its constructor and public signatures are unchanged.\n\n- `initialize()`: right after the journal is begun or adopted, it calls `self.recorder.record_event(JournalEventKind.LAUNCH, by=\"engine\", pid=os.getpid())`.\n- `close()`: when `self.recorder` was built and `self.recorder.exists()`, it calls `self.recorder.record_event(JournalEventKind.END, by=\"engine\")`. A `SEJournalError` from it is logged at WARNING with `type(error).__name__` and never raised. `close` stays safe after a failed or partial `initialize`.\n\nTypes:\n- `JournalRecorder.record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal` and `JournalRecorder.events(self) -> List[JournalEvent]` are in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.\n- The journal errors come from `hscaffold.engine.orchestrator.run.journal.exception`. Use their common base, as the run already does for its other journal errors.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests of the ticket review and ticket status commands, and the parity rows",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/ticket/ticket/test_review.py",
      "tests/command/ticket/ticket/test_status.py",
      "tests/e2e/parity/progress/test_report.py"
    ],
    "brief": "Write the tests, written before the code, of the two new sub-commands of `hscaffold ticket`, and remove the `xfail` marks of the three parity tests the ticket turns `carried`.\n\n- `review <ID> --start|--end` (UC-F5-07, I-T01-01).\n- `status [REFS] [--watch] [--stopped --run <ID> --reason <text>]` (UC-F5-10, REQ-T06-29, REQ-T06-13).\n\nSpecs: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-19](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [parity checklist](docs/technical/parity.md).\n\nFiles:\n- `tests/command/ticket/ticket/test_review.py`: one `TestTicketReviewCommand` class. Use Typer's `CliRunner` on `HscaffoldCommand().application()` in a temporary project, and reuse `tests/command/ticket/conftest.py` and `helpers.py`, read first.\n  - `ticket review T1.01 --start`, then `--end`, exit 0 and write the review time in `PROGRESS.md`.\n  - Both flags, or neither, exit 2.\n  - `--end` first exits 1.\n- `tests/command/ticket/ticket/test_status.py`: one `TestTicketStatusCommand` class.\n  - `ticket status` with no journal exits 0 and prints `No run has a journal.`\n  - `ticket status --stopped --run T1.01 --reason halted` on a project with a journal exits 0 and the journal holds the stop.\n  - `--stopped` alone exits 2.\n  - `ticket status --help` lists `--watch`, `--stopped`, `--run` and `--reason`.\n- `tests/e2e/parity/progress/test_report.py`: remove only the three `@pytest.mark.xfail(strict=True, ...)` decorators of `test_the_journal_of_a_run_can_be_reported`, `test_the_code_review_of_the_person_can_be_timed` and `test_a_run_stopped_by_hand_can_be_recorded`, and change nothing else.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand)`. It holds no logic: no branch, loop, `try`, `with` or comprehension.\n\nNew ClassVars:\n- `REVIEW_HELP: ClassVar[str] = \"Time the person's code review of a ticket, with --start then --end.\"`\n- `STATUS_HELP: ClassVar[str] = \"Print the progress report of the runs once, or watch them until they end.\"`\n- `START_HELP: ClassVar[str] = \"Start the review timer.\"`\n- `END_HELP: ClassVar[str] = \"Stop the review timer and write the review time in PROGRESS.md.\"`\n- `WATCH_HELP: ClassVar[str] = \"Print the report every interval until every run has ended, been stopped or been merged.\"`\n- `STOPPED_HELP: ClassVar[str] = \"Record that the run given by --run was stopped by hand.\"`\n- `RUN_OPTION_HELP: ClassVar[str] = \"Id of the ticket whose run was stopped by hand.\"`\n- `REASON_HELP: ClassVar[str] = \"Why the run was stopped by hand.\"`\n\n`register(self, app: typer.Typer) -> None` also adds `group.command(name=\"review\", help=REVIEW_HELP)(self.review_ticket)` and `group.command(name=\"status\", help=STATUS_HELP)(self.status_tickets)`.\n\n`review_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)], start: Annotated[bool, typer.Option(\"--start\", help=TicketCommand.START_HELP)] = False, end: Annotated[bool, typer.Option(\"--end\", help=TicketCommand.END_HELP)] = False) -> None`. Its body is `code = asyncio.run(TicketReviewTimer(self._roots().project).time(ticket_id, start, end))`, then `self._leave(ctx, code)`.\n\n`status_tickets(self, ctx: typer.Context, refs: Annotated[Optional[List[str]], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)] = None, watch: Annotated[bool, typer.Option(\"--watch\", help=TicketCommand.WATCH_HELP)] = False, stopped: Annotated[bool, typer.Option(\"--stopped\", help=TicketCommand.STOPPED_HELP)] = False, run: Annotated[Optional[str], typer.Option(\"--run\", help=TicketCommand.RUN_OPTION_HELP)] = None, reason: Annotated[Optional[str], typer.Option(\"--reason\", help=TicketCommand.REASON_HELP)] = None) -> None`. Its body is `code = asyncio.run(TicketStatus(self._roots().project).status(refs, watch, stopped, run, reason))`, then `self._leave(ctx, code)`.\n\nCalled modules:\n- `TicketReviewTimer(root).time(ticket_id: str, start: bool, end: bool) -> ExitCode` (async) is in `hscaffold.module.ticket.timing.review.review`. It returns SUCCESS, USAGE when not exactly one flag is given, and FAILURE on a timing error.\n- `TicketStatus(root).status(refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode` (async) is in `hscaffold.module.ticket.progress.status.status`. With no journal it prints `No run has a journal.` and returns SUCCESS. `--stopped` without `--run` returns USAGE.\n- `JournalProgressSource(ProgressSource)` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`. It is imported through `TicketStatus`, so `ProgressSource.__subclasses__()` holds it once the application is built.",
    "done_when": "`uv run ruff check tests/command/ticket/ticket tests/e2e/parity/progress/test_report.py` passes. `uv run pytest tests/command/ticket/ticket tests/e2e/parity/progress -n 2` fails only because the sub-commands and the source do not exist yet.",
    "interface": "Changed `hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand)`. It holds no logic: no branch, loop, `try`, `with` or comprehension.\n\nNew ClassVars:\n- `REVIEW_HELP: ClassVar[str] = \"Time the person's code review of a ticket, with --start then --end.\"`\n- `STATUS_HELP: ClassVar[str] = \"Print the progress report of the runs once, or watch them until they end.\"`\n- `START_HELP: ClassVar[str] = \"Start the review timer.\"`\n- `END_HELP: ClassVar[str] = \"Stop the review timer and write the review time in PROGRESS.md.\"`\n- `WATCH_HELP: ClassVar[str] = \"Print the report every interval until every run has ended, been stopped or been merged.\"`\n- `STOPPED_HELP: ClassVar[str] = \"Record that the run given by --run was stopped by hand.\"`\n- `RUN_OPTION_HELP: ClassVar[str] = \"Id of the ticket whose run was stopped by hand.\"`\n- `REASON_HELP: ClassVar[str] = \"Why the run was stopped by hand.\"`\n\n`register(self, app: typer.Typer) -> None` also adds `group.command(name=\"review\", help=REVIEW_HELP)(self.review_ticket)` and `group.command(name=\"status\", help=STATUS_HELP)(self.status_tickets)`.\n\n`review_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)], start: Annotated[bool, typer.Option(\"--start\", help=TicketCommand.START_HELP)] = False, end: Annotated[bool, typer.Option(\"--end\", help=TicketCommand.END_HELP)] = False) -> None`. Its body is `code = asyncio.run(TicketReviewTimer(self._roots().project).time(ticket_id, start, end))`, then `self._leave(ctx, code)`.\n\n`status_tickets(self, ctx: typer.Context, refs: Annotated[Optional[List[str]], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)] = None, watch: Annotated[bool, typer.Option(\"--watch\", help=TicketCommand.WATCH_HELP)] = False, stopped: Annotated[bool, typer.Option(\"--stopped\", help=TicketCommand.STOPPED_HELP)] = False, run: Annotated[Optional[str], typer.Option(\"--run\", help=TicketCommand.RUN_OPTION_HELP)] = None, reason: Annotated[Optional[str], typer.Option(\"--reason\", help=TicketCommand.REASON_HELP)] = None) -> None`. Its body is `code = asyncio.run(TicketStatus(self._roots().project).status(refs, watch, stopped, run, reason))`, then `self._leave(ctx, code)`.\n\nCalled modules:\n- `TicketReviewTimer(root).time(ticket_id: str, start: bool, end: bool) -> ExitCode` (async) is in `hscaffold.module.ticket.timing.review.review`. It returns SUCCESS, USAGE when not exactly one flag is given, and FAILURE on a timing error.\n- `TicketStatus(root).status(refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode` (async) is in `hscaffold.module.ticket.progress.status.status`. With no journal it prints `No run has a journal.` and returns SUCCESS. `--stopped` without `--run` returns USAGE.\n- `JournalProgressSource(ProgressSource)` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`. It is imported through `TicketStatus`, so `ProgressSource.__subclasses__()` holds it once the application is built.",
    "wave": 1
  },
  {
    "id": "K32",
    "title": "Tests of the temporary folder's volume in MachineReading and MachineMeter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py",
      "tests/engine/orchestrator/limit/machine/test_meter.py"
    ],
    "brief": "Write the tests, written before the code, of the free inodes and the free space of the volume that holds a run's temporary folder: the four new figures of `MachineReading` and the volume reader of `MachineMeter` (criterion 14).\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nSpecs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [repository layout](docs/specs/03-technical/repository-layout.md).\n\nWhat to write:\n- `tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py`: add to its existing `TestMachineReading` class without changing what the other tests check. Extend the six model tests of AGENT.md with the four fields (defaults `None`, a full valid construction, `None` stays `None`, the round trip). Parametrise the refusals, each asserting its own exception: a bool, a float, a string or a negative value for each figure, a total of 0, a free figure above its total for the inodes and for the bytes. Check the two percent methods (known, and `None` when a figure is missing) and the two `low` methods (below, exactly at and above 10 percent, and `False` when not known).\n- `tests/engine/orchestrator/limit/machine/test_meter.py`: add to its existing class. A stand-in `volume_reader` giving fixed figures fills the reading. A reader that raises `OSError`, or `NotImplementedError` as on Windows, gives four `None` and the CPU and memory still read. A reader giving three values, a bool or a string gives four `None`. An inode total of 0 gives `None` inodes and keeps the bytes. A free figure above its total gives `None` for that pair only. A `temp_folder` under `tmp_path` that does not exist yet is read through its closest existing parent (the stand-in records the folder it was given). With no `temp_folder`, `meter.temp_folder == Path(tempfile.gettempdir())`. The real reader on `tmp_path` gives four ints where `os` has `statvfs`, and four `None` where it has not (choose the assertion with `hasattr(os, \"statvfs\")`, never skip a system).\n\nTests follow AGENT.md, Tests: no `__init__.py`, sentence names, no mocks, real files in `tmp_path`.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading.MachineReading` (keys are the field names, as now, with `extra=\"forbid\"` and `frozen=True`):\n- New `TEMP_FREE_INODES_PERCENT_MIN: ClassVar[float] = 10.0` and `TEMP_FREE_BYTES_PERCENT_MIN: ClassVar[float] = 10.0`: below these shares of its volume's inodes or bytes, the run's temporary folder is nearly full. They are the only definition of the thresholds: the gate and the report read them here.\n- New fields, each `Optional[int] = Field(default=None, description=...)` with its own `validate_<field>` (mode before). `None` stays `None`, and means the system cannot tell:\n  - `temp_free_inodes`: the inodes free on the volume of the run's temporary folder. An int of at least 0. A bool, a non-int or a negative value raises `SEMachineReadingInvalidTempFreeInodes`.\n  - `temp_total_inodes`: the inodes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalInodes`.\n  - `temp_free_bytes`: the bytes free on that volume for an unprivileged user. An int of at least 0. Otherwise `SEMachineReadingInvalidTempFreeBytes`.\n  - `temp_total_bytes`: the bytes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalBytes`.\n- New `@model_validator(mode=\"after\") def validate_temp_volume(self) -> MachineReading`: when both inode figures are known and the free one is above the total, raises `SEMachineReadingTempFreeInodesAboveTotal`, and when both byte figures are known and the free one is above the total, raises `SEMachineReadingTempFreeBytesAboveTotal`. `validate_memory` is unchanged.\n- New public methods, under the \"Publicly Exposed Methods\" banner after `memory_percent`:\n  - `temp_free_inodes_percent(self) -> Optional[float]`: `temp_free_inodes * 100 / temp_total_inodes`, or `None` when either is not known.\n  - `temp_free_bytes_percent(self) -> Optional[float]`: `temp_free_bytes * 100 / temp_total_bytes`, or `None` when either is not known.\n  - `temp_inodes_low(self) -> bool`: `True` when `temp_free_inodes_percent()` is known and below `TEMP_FREE_INODES_PERCENT_MIN`.\n  - `temp_bytes_low(self) -> bool`: `True` when `temp_free_bytes_percent()` is known and below `TEMP_FREE_BYTES_PERCENT_MIN`.\n- A reading built without the four fields, as every existing caller does, stays valid, its four figures `None` and neither `low` method `True`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.machine.reading.exception`:\n- New classes in `machine_reading_exceptions.py`, each subclassing `SEInvalidMachineReadingException` and taking `(message: str, action: str)` as the others do: `SEMachineReadingInvalidTempFreeBytes`, `SEMachineReadingInvalidTempFreeInodes`, `SEMachineReadingInvalidTempTotalBytes`, `SEMachineReadingInvalidTempTotalInodes`, `SEMachineReadingTempFreeBytesAboveTotal`, `SEMachineReadingTempFreeInodesAboveTotal`.\n- They are re-exported by the package's `__init__.py`, its `__all__` kept sorted.\n\nChanged `hscaffold.engine.orchestrator.limit.machine.meter.MachineMeter`:\n- Constructor `__init__(self, cpu_reader: Optional[Callable[[], float]] = None, memory_reader: Optional[Callable[[], Tuple[int, int]]] = None, volume_reader: Optional[Callable[[Path], Tuple[int, int, int, int]]] = None, temp_folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. Every existing call, which passes `cpu_reader` and `memory_reader` by keyword, is unchanged.\n- Attribute `temp_folder (Path)`: the given folder, or `Path(tempfile.gettempdir())` when `None`.\n- Attribute `volume_reader (Callable[[Path], Tuple[int, int, int, int]])`: given a folder that exists, gives `(free inodes, total inodes, free bytes, total bytes)` of its volume. The default, the private `_default_volume(folder)`, calls `os.statvfs(folder)` and gives `(f_favail, f_files, f_bavail * f_frsize, f_blocks * f_frsize)`. Where `os` has no `statvfs` (Windows), it raises `NotImplementedError`.\n- New `read_volume(self) -> Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]`: calls the reader on the nearest folder that exists of `temp_folder`, itself or its closest parent, since the run's folder may not be made yet.\n  - A `NotImplementedError` gives `(None, None, None, None)`, logged at DEBUG. An `OSError`, `RuntimeError`, `ValueError`, `TypeError` or `psutil.Error` gives the same, logged at WARNING with `type(error).__name__`.\n  - Something that is not a tuple of four ints (a bool is no int) gives `(None, None, None, None)`, logged at WARNING.\n  - Each pair is judged alone. An inode pair whose total is 0, as btrfs reports, or whose free figure is negative or above the total, gives `None, None` for the inodes, and likewise for the bytes.\n  - The figures it keeps are logged at DEBUG.\n- `read(self) -> MachineReading`: as now, and also fills `temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes` and `temp_total_bytes` from `read_volume()`.",
    "done_when": "`uv run ruff check tests/model/engine/orchestrator/run/progress/machine tests/engine/orchestrator/limit/machine` passes. `uv run pytest tests/model/engine/orchestrator/run/progress/machine tests/engine/orchestrator/limit/machine -n 2` fails only because the pinned members do not exist yet.",
    "interface": "Changed `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading.MachineReading` (keys are the field names, as now, with `extra=\"forbid\"` and `frozen=True`):\n- New `TEMP_FREE_INODES_PERCENT_MIN: ClassVar[float] = 10.0` and `TEMP_FREE_BYTES_PERCENT_MIN: ClassVar[float] = 10.0`: below these shares of its volume's inodes or bytes, the run's temporary folder is nearly full. They are the only definition of the thresholds: the gate and the report read them here.\n- New fields, each `Optional[int] = Field(default=None, description=...)` with its own `validate_<field>` (mode before). `None` stays `None`, and means the system cannot tell:\n  - `temp_free_inodes`: the inodes free on the volume of the run's temporary folder. An int of at least 0. A bool, a non-int or a negative value raises `SEMachineReadingInvalidTempFreeInodes`.\n  - `temp_total_inodes`: the inodes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalInodes`.\n  - `temp_free_bytes`: the bytes free on that volume for an unprivileged user. An int of at least 0. Otherwise `SEMachineReadingInvalidTempFreeBytes`.\n  - `temp_total_bytes`: the bytes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalBytes`.\n- New `@model_validator(mode=\"after\") def validate_temp_volume(self) -> MachineReading`: when both inode figures are known and the free one is above the total, raises `SEMachineReadingTempFreeInodesAboveTotal`, and when both byte figures are known and the free one is above the total, raises `SEMachineReadingTempFreeBytesAboveTotal`. `validate_memory` is unchanged.\n- New public methods, under the \"Publicly Exposed Methods\" banner after `memory_percent`:\n  - `temp_free_inodes_percent(self) -> Optional[float]`: `temp_free_inodes * 100 / temp_total_inodes`, or `None` when either is not known.\n  - `temp_free_bytes_percent(self) -> Optional[float]`: `temp_free_bytes * 100 / temp_total_bytes`, or `None` when either is not known.\n  - `temp_inodes_low(self) -> bool`: `True` when `temp_free_inodes_percent()` is known and below `TEMP_FREE_INODES_PERCENT_MIN`.\n  - `temp_bytes_low(self) -> bool`: `True` when `temp_free_bytes_percent()` is known and below `TEMP_FREE_BYTES_PERCENT_MIN`.\n- A reading built without the four fields, as every existing caller does, stays valid, its four figures `None` and neither `low` method `True`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.machine.reading.exception`:\n- New classes in `machine_reading_exceptions.py`, each subclassing `SEInvalidMachineReadingException` and taking `(message: str, action: str)` as the others do: `SEMachineReadingInvalidTempFreeBytes`, `SEMachineReadingInvalidTempFreeInodes`, `SEMachineReadingInvalidTempTotalBytes`, `SEMachineReadingInvalidTempTotalInodes`, `SEMachineReadingTempFreeBytesAboveTotal`, `SEMachineReadingTempFreeInodesAboveTotal`.\n- They are re-exported by the package's `__init__.py`, its `__all__` kept sorted.\n\nChanged `hscaffold.engine.orchestrator.limit.machine.meter.MachineMeter`:\n- Constructor `__init__(self, cpu_reader: Optional[Callable[[], float]] = None, memory_reader: Optional[Callable[[], Tuple[int, int]]] = None, volume_reader: Optional[Callable[[Path], Tuple[int, int, int, int]]] = None, temp_folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. Every existing call, which passes `cpu_reader` and `memory_reader` by keyword, is unchanged.\n- Attribute `temp_folder (Path)`: the given folder, or `Path(tempfile.gettempdir())` when `None`.\n- Attribute `volume_reader (Callable[[Path], Tuple[int, int, int, int]])`: given a folder that exists, gives `(free inodes, total inodes, free bytes, total bytes)` of its volume. The default, the private `_default_volume(folder)`, calls `os.statvfs(folder)` and gives `(f_favail, f_files, f_bavail * f_frsize, f_blocks * f_frsize)`. Where `os` has no `statvfs` (Windows), it raises `NotImplementedError`.\n- New `read_volume(self) -> Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]`: calls the reader on the nearest folder that exists of `temp_folder`, itself or its closest parent, since the run's folder may not be made yet.\n  - A `NotImplementedError` gives `(None, None, None, None)`, logged at DEBUG. An `OSError`, `RuntimeError`, `ValueError`, `TypeError` or `psutil.Error` gives the same, logged at WARNING with `type(error).__name__`.\n  - Something that is not a tuple of four ints (a bool is no int) gives `(None, None, None, None)`, logged at WARNING.\n  - Each pair is judged alone. An inode pair whose total is 0, as btrfs reports, or whose free figure is negative or above the total, gives `None, None` for the inodes, and likewise for the bytes.\n  - The figures it keeps are logged at DEBUG.\n- `read(self) -> MachineReading`: as now, and also fills `temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes` and `temp_total_bytes` from `read_volume()`.",
    "wave": 1
  },
  {
    "id": "K33",
    "title": "Tests of the gate's hold while the temporary folder's volume is nearly full",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/limit/test_gate.py"
    ],
    "brief": "Write the tests, written before the code, of the hold the limit gate puts on a new agent's start while the volume of the run's temporary folder is nearly full (criterion 15).\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nSpecs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) (criterion 2: no new agent starts while a limit is reached, and a running agent is never stopped for it), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md).\n\nWhat to write, in the existing `TestLimitGate` class of `tests/engine/orchestrator/limit/test_gate.py`, without changing what the other tests check:\n- Give the helper `a_gate` a stand-in `volume_reader` with plenty of room by default (for instance 50 percent free inodes and bytes), so that no test depends on the disk of the machine it runs on, and parameters to set the free shares.\n- Free inodes at 5 percent: `over_machine_limit()` is `True`, `startable(10, 0) == 0` and `may_start(0)` is `False`. The same for free bytes at 5 percent.\n- Exactly 10 percent free, and above it: no hold.\n- A volume reader that raises `OSError` or `NotImplementedError`: no hold, the CPU and memory limits still apply.\n- A reader whose figures go from 5 to 50 percent free between two calls: the starts resume.\n- With `caplog` at INFO, a hold logs a record naming the inodes or the space of the temporary folder's volume and the threshold.\n- The gate has no method that stops an agent (no public name other than `over_machine_limit`, `startable` and `may_start` beside its attributes), as the existing tests may already check.\n\nTests follow AGENT.md, Tests: sentence names, no mocks.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.engine.orchestrator.limit.gate.LimitGate`. Its constructor and its signatures are unchanged.\n- `over_machine_limit(self) -> bool`: as now for the CPU and the memory, and also `True` when `reading.temp_inodes_low()` or `reading.temp_bytes_low()` of the meter's `MachineReading`: the free inodes or the free bytes of the volume of the run's temporary folder are known and below `MachineReading.TEMP_FREE_INODES_PERCENT_MIN` or `MachineReading.TEMP_FREE_BYTES_PERCENT_MIN` (10 percent).\n  - Each hold is logged at INFO with its figure and the threshold, with lazy arguments: `\"Free inodes of the temporary folder's volume at %.1f percent are below %s percent, so no agent starts.\"` and `\"Free space of the temporary folder's volume at %.1f percent is below %s percent, so no agent starts.\"`.\n  - A volume figure that is not known never counts as a hold, and is logged at DEBUG, since Windows never gives the inodes.\n  - Exactly at the threshold is no hold: only below it.\n- `startable(self, ready_tasks: int, running_agents: int) -> int` and `may_start(self, running_agents: int) -> bool` are unchanged, so a hold gives 0 starts and the starts resume once both figures are back at the threshold or above. The gate still has no method that stops a running agent.\n- The gate defines no threshold of its own and adds no key to `OrchestratorConfig` or `src/hscaffold/conf/app.yaml`.\n\nTypes:\n- `MachineMeter(cpu_reader=..., memory_reader=..., volume_reader=..., temp_folder=...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`. `volume_reader` is a `Callable[[Path], Tuple[int, int, int, int]]` giving `(free inodes, total inodes, free bytes, total bytes)`.\n- `MachineReading` (`temp_inodes_low()`, `temp_bytes_low()`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/limit/test_gate.py` passes. `uv run pytest tests/engine/orchestrator/limit/test_gate.py -n 2` fails only because the pinned members do not exist yet.",
    "interface": "Changed `hscaffold.engine.orchestrator.limit.gate.LimitGate`. Its constructor and its signatures are unchanged.\n- `over_machine_limit(self) -> bool`: as now for the CPU and the memory, and also `True` when `reading.temp_inodes_low()` or `reading.temp_bytes_low()` of the meter's `MachineReading`: the free inodes or the free bytes of the volume of the run's temporary folder are known and below `MachineReading.TEMP_FREE_INODES_PERCENT_MIN` or `MachineReading.TEMP_FREE_BYTES_PERCENT_MIN` (10 percent).\n  - Each hold is logged at INFO with its figure and the threshold, with lazy arguments: `\"Free inodes of the temporary folder's volume at %.1f percent are below %s percent, so no agent starts.\"` and `\"Free space of the temporary folder's volume at %.1f percent is below %s percent, so no agent starts.\"`.\n  - A volume figure that is not known never counts as a hold, and is logged at DEBUG, since Windows never gives the inodes.\n  - Exactly at the threshold is no hold: only below it.\n- `startable(self, ready_tasks: int, running_agents: int) -> int` and `may_start(self, running_agents: int) -> bool` are unchanged, so a hold gives 0 starts and the starts resume once both figures are back at the threshold or above. The gate still has no method that stops a running agent.\n- The gate defines no threshold of its own and adds no key to `OrchestratorConfig` or `src/hscaffold/conf/app.yaml`.\n\nTypes:\n- `MachineMeter(cpu_reader=..., memory_reader=..., volume_reader=..., temp_folder=...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`. `volume_reader` is a `Callable[[Path], Tuple[int, int, int, int]]` giving `(free inodes, total inodes, free bytes, total bytes)`.\n- `MachineReading` (`temp_inodes_low()`, `temp_bytes_low()`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`.",
    "wave": 1
  },
  {
    "id": "K34",
    "title": "Tests of the temporary folder's figures on the report's machine line",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/terminal/progress/test_report.py"
    ],
    "brief": "Write the tests, written before the code, of the temporary folder's free inodes and free space on the machine line of the progress report, beside the CPU and RAM, marked with a warning while below the threshold (criterion 16).\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nSpecs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) (criterion 3, the machine line), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).\n\nWhat to write, in the existing class of `tests/core/terminal/progress/test_report.py`, without changing what the other tests check (the existing parts must still be on the line):\n- A reading with 40 percent free inodes and 12.5 of 100.0 GB free: the machine line holds `Temp inodes 40.0% free (min 10%)` and `Temp space 12.5 of 100.0 GB free (min 10%)`, after the RAM part and before `Integrated`, joined by three spaces.\n- A reading with 5 percent free inodes: the inodes part starts with the warning badge the theme gives in that mode, then one space. The same for 5 percent free bytes. A part at 10 percent has no badge.\n- A reading without the figures: `Temp inodes not known (min 10%)` and `Temp space not known (min 10%)`, and the report still prints.\n- In plain mode the line holds no escape code. In rich mode the report prints without error.\n\nBuild the readings with `MachineReading(...)` and the printer with the console fixtures of `tests/core/terminal/progress/conftest.py`. Tests follow AGENT.md, Tests: sentence names, no mocks.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.core.terminal.progress.report.ProgressReportPrinter`. Its constructor and its public signatures are unchanged.\n- The private `_machine(self, report: ProgressReport) -> str` builds six parts joined by three spaces, in this order: agents, CPU, RAM (all three as now), the temporary folder's inodes, its space, and the integrated tasks (as now).\n- The inodes part, with `percent = report.machine.temp_free_inodes_percent()` and `minimum = MachineReading.TEMP_FREE_INODES_PERCENT_MIN`: `f\"Temp inodes {percent:.1f}% free (min {minimum:.0f}%)\"`, or `f\"Temp inodes not known (min {minimum:.0f}%)\"` when `percent` is `None`.\n- The space part, with `free = report.machine.temp_free_bytes`, `total = report.machine.temp_total_bytes` and `minimum = MachineReading.TEMP_FREE_BYTES_PERCENT_MIN`: `f\"Temp space {free / GIB_BYTES:.1f} of {total / GIB_BYTES:.1f} GB free (min {minimum:.0f}%)\"`, or `f\"Temp space not known (min {minimum:.0f}%)\"` when either is `None`.\n- While `report.machine.temp_inodes_low()` is `True`, the inodes part starts with the warning badge, `self.console.theme.badge(LineKind.WARNING, self.console.probe.is_plain())`, and one space. Likewise the space part while `report.machine.temp_bytes_low()` is `True`.\n- `lines(report)` and `print_report(report)` are unchanged otherwise: the plain form holds no escape, return or box drawing, and the report printed once by `hscaffold ticket status` is the same.\n\nTypes:\n- `MachineReading` (`temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes`, `temp_total_bytes`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `temp_inodes_low()`, `temp_bytes_low()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`. Each new figure is `Optional[int]`, `None` when not known.\n- `LineKind` is in `hscaffold.core.terminal.output.theme.enums`.",
    "done_when": "`uv run ruff check tests/core/terminal/progress/test_report.py` passes. `uv run pytest tests/core/terminal/progress/test_report.py -n 2` fails only because the pinned members do not exist yet.",
    "interface": "Changed `hscaffold.core.terminal.progress.report.ProgressReportPrinter`. Its constructor and its public signatures are unchanged.\n- The private `_machine(self, report: ProgressReport) -> str` builds six parts joined by three spaces, in this order: agents, CPU, RAM (all three as now), the temporary folder's inodes, its space, and the integrated tasks (as now).\n- The inodes part, with `percent = report.machine.temp_free_inodes_percent()` and `minimum = MachineReading.TEMP_FREE_INODES_PERCENT_MIN`: `f\"Temp inodes {percent:.1f}% free (min {minimum:.0f}%)\"`, or `f\"Temp inodes not known (min {minimum:.0f}%)\"` when `percent` is `None`.\n- The space part, with `free = report.machine.temp_free_bytes`, `total = report.machine.temp_total_bytes` and `minimum = MachineReading.TEMP_FREE_BYTES_PERCENT_MIN`: `f\"Temp space {free / GIB_BYTES:.1f} of {total / GIB_BYTES:.1f} GB free (min {minimum:.0f}%)\"`, or `f\"Temp space not known (min {minimum:.0f}%)\"` when either is `None`.\n- While `report.machine.temp_inodes_low()` is `True`, the inodes part starts with the warning badge, `self.console.theme.badge(LineKind.WARNING, self.console.probe.is_plain())`, and one space. Likewise the space part while `report.machine.temp_bytes_low()` is `True`.\n- `lines(report)` and `print_report(report)` are unchanged otherwise: the plain form holds no escape, return or box drawing, and the report printed once by `hscaffold ticket status` is the same.\n\nTypes:\n- `MachineReading` (`temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes`, `temp_total_bytes`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `temp_inodes_low()`, `temp_bytes_low()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`. Each new figure is `Optional[int]`, `None` when not known.\n- `LineKind` is in `hscaffold.core.terminal.output.theme.enums`.",
    "wave": 1
  },
  {
    "id": "K35",
    "title": "Tests that a ticket run and ticket status read the volume of the worktrees",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/run/volume/test_volume.py",
      "tests/module/ticket/progress/status/test_volume.py"
    ],
    "brief": "Write the tests, written before the code, that the meters a ticket run and `hscaffold ticket status` build by default read the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits, and not the system's temporary folder (criteria 14 to 16).\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nSpecs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).\n\nWhat to write:\n- `tests/module/ticket/run/run/volume/test_volume.py`: one `TestTicketRunVolume` class. `TicketRun(tmp_path, \"T1.01\").limit.meter.temp_folder == WorktreeFolder(tmp_path, \"T1.01\").path`. A `LimitGate` given as `limit` is kept as it is.\n- `tests/module/ticket/progress/status/test_volume.py`: one `TestTicketStatusVolume` class. `TicketStatus(tmp_path).meter.temp_folder == WorktreeFolder(tmp_path, \"T1.01\").path`. A `MachineMeter` given as `meter` is kept as it is.\n\nBuild nothing on disk beyond `tmp_path`: both constructors touch no disk. Tests follow AGENT.md, Tests: no `__init__.py`, one class per file, sentence names, no mocks.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.module.ticket.run.run.TicketRun`. Its constructor and its public signatures are unchanged.\n- When no `limit` is given, `self.limit = LimitGate(MachineMeter(temp_folder=WorktreeFolder(root, ticket_id).path))`: the gate reads the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits (`<worktree>.tmp/`). A given `limit` is kept as it is.\n\nChanged `hscaffold.module.ticket.progress.status.status.TicketStatus`. Its constructor and its public signatures are unchanged.\n- The meter is stored as the attribute `meter`. When no `meter` is given, `self.meter = MachineMeter(temp_folder=WorktreeFolder(root, \"\").path)`, so the report printed once by `hscaffold ticket status` reads the same volume as the run. A given `meter` is kept as it is.\n\nTypes:\n- `WorktreeFolder(checkout: Path, ticket: str)` is in `hscaffold.engine.orchestrator.worktree.worktree`. Its property `path` is `.<checkout name>-hscaffold` in the resolved checkout's parent folder, whatever the ticket, and the constructor touches no disk.\n- `MachineMeter(..., temp_folder: Optional[Path] = None, ...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`, with the attribute `temp_folder (Path)`.\n- `LimitGate(meter, config=None)` is in `hscaffold.engine.orchestrator.limit.gate`, with the attribute `meter`.\n- `TicketRun(root, ticket_id, ...)` keeps its gate as the attribute `limit`.",
    "done_when": "`uv run ruff check tests/module/ticket/run/run/volume tests/module/ticket/progress/status/test_volume.py` passes. `uv run pytest tests/module/ticket/run/run/volume tests/module/ticket/progress/status/test_volume.py -n 2` fails only because the pinned members, or `TicketStatus` itself, do not exist yet.",
    "interface": "Changed `hscaffold.module.ticket.run.run.TicketRun`. Its constructor and its public signatures are unchanged.\n- When no `limit` is given, `self.limit = LimitGate(MachineMeter(temp_folder=WorktreeFolder(root, ticket_id).path))`: the gate reads the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits (`<worktree>.tmp/`). A given `limit` is kept as it is.\n\nChanged `hscaffold.module.ticket.progress.status.status.TicketStatus`. Its constructor and its public signatures are unchanged.\n- The meter is stored as the attribute `meter`. When no `meter` is given, `self.meter = MachineMeter(temp_folder=WorktreeFolder(root, \"\").path)`, so the report printed once by `hscaffold ticket status` reads the same volume as the run. A given `meter` is kept as it is.\n\nTypes:\n- `WorktreeFolder(checkout: Path, ticket: str)` is in `hscaffold.engine.orchestrator.worktree.worktree`. Its property `path` is `.<checkout name>-hscaffold` in the resolved checkout's parent folder, whatever the ticket, and the constructor touches no disk.\n- `MachineMeter(..., temp_folder: Optional[Path] = None, ...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`, with the attribute `temp_folder (Path)`.\n- `LimitGate(meter, config=None)` is in `hscaffold.engine.orchestrator.limit.gate`, with the attribute `meter`.\n- `TicketRun(root, ticket_id, ...)` keeps its gate as the attribute `limit`.",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Build the journal event model and RunJournal events",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/journal/event/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/event/event.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/event/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/event/exception/journal_event_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/journal.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/exception/run_journal_exceptions.py"
    ],
    "brief": "Build the `events` of the run journal that E-F5-03 lists: a new `JournalEvent` model, its kind enum and exceptions, and `RunJournal.events` with `with_event` and `last_event`. The hand stop (REQ-T06-13) and the launches, starts and ends that REQ-T06-29 reads are recorded as events.\n\nSpecs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [repository layout](docs/specs/03-technical/repository-layout.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- Follow AGENT.md's Pydantic models: a `Field(description=...)` and a `validate_<field>` (mode before) raising its own exception for every field, `extra=\"forbid\"` and `frozen=True`.\n- Models import only `hscaffold.model` and `hscaffold.core.exception`, and never log.\n- Write each message as `Invalid <field>: {value!r}.` then `Must ...`.\n- **A journal without events must dump byte for byte as before** (the wrap serialiser leaves `events` out when it is empty), so existing state.json files and tests do not change.\n- Keep `with_task` passing the events on.\n\nThe tests of K01 are in `tests/model/engine/orchestrator/run/journal/`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.event.enums`:\n- `@unique class JournalEventKind(StrEnum)`, sorted by name: `END = \"end\"`, `LAUNCH = \"launch\"`, `START = \"start\"`, `STOP = \"stop\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.event.event`:\n- `class JournalEvent(BaseModel)`. Its `model_config` is `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)`.\n- `PID_MIN: ClassVar[int] = 1`.\n- `time: datetime`: required and timezone-aware, converted to UTC. An ISO 8601 string is accepted. A naive time, or anything that is not a datetime or an ISO string, raises `SEJournalEventInvalidTime`.\n- `kind: JournalEventKind`: required. An enum member or its value is accepted. Anything else raises `SEJournalEventInvalidKind`.\n- `by: str = \"engine\"`: stripped. `None` becomes `\"engine\"`. An empty string or a non-string raises `SEJournalEventInvalidBy`.\n- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SEJournalEventInvalidReason`.\n- `pid: Optional[int] = None`: an int of at least `PID_MIN`. A bool, a non-int or a lower value raises `SEJournalEventInvalidPid`.\n\nPackage `hscaffold.model.engine.orchestrator.run.journal.event.exception`:\n- The classes are defined in `journal_event_exceptions.py` and re-exported through a sorted `__all__`.\n- `SEInvalidJournalEventException(SEInvalidModelException)` comes first. `SEInvalidModelException` is in `hscaffold.core.exception`.\n- The others subclass it: `SEJournalEventInvalidBy`, `SEJournalEventInvalidKind`, `SEJournalEventInvalidPid`, `SEJournalEventInvalidReason`, `SEJournalEventInvalidTime`.\n- Every exception takes `(message: str, action: str)`, as the other model exceptions do.\n\nChanged `hscaffold.model.engine.orchestrator.run.journal.journal.RunJournal`:\n- New field `events: List[JournalEvent] = []` (key `events`), validated by `validate_events` (mode before). `None` becomes `[]`. A list of `JournalEvent` or of dictionaries is accepted. Anything else, or an item that is refused, raises `SERunJournalInvalidEvents`. This new exception subclasses `SEInvalidRunJournalException`, sits in `run_journal_exceptions.py` and is re-exported by `hscaffold.model.engine.orchestrator.run.journal.exception`.\n- `@model_serializer(mode=\"wrap\") def serialize_journal(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: leaves the `events` key out when the list is empty, so a journal without events dumps as before.\n- `with_task(self, task: JournalTask) -> RunJournal`: unchanged, except that it keeps `events`.\n- New `with_event(self, event: JournalEvent) -> RunJournal`: a new journal with the event appended. This journal is unchanged.\n- New `last_event(self, kinds: List[JournalEventKind]) -> Optional[JournalEvent]`: the last event, in list order, whose kind is in `kinds`, or `None`.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/journal tests/engine/orchestrator/run/journal -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/engine/orchestrator/run/journal` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/journal` all pass.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.event.enums`:\n- `@unique class JournalEventKind(StrEnum)`, sorted by name: `END = \"end\"`, `LAUNCH = \"launch\"`, `START = \"start\"`, `STOP = \"stop\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.event.event`:\n- `class JournalEvent(BaseModel)`. Its `model_config` is `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)`.\n- `PID_MIN: ClassVar[int] = 1`.\n- `time: datetime`: required and timezone-aware, converted to UTC. An ISO 8601 string is accepted. A naive time, or anything that is not a datetime or an ISO string, raises `SEJournalEventInvalidTime`.\n- `kind: JournalEventKind`: required. An enum member or its value is accepted. Anything else raises `SEJournalEventInvalidKind`.\n- `by: str = \"engine\"`: stripped. `None` becomes `\"engine\"`. An empty string or a non-string raises `SEJournalEventInvalidBy`.\n- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SEJournalEventInvalidReason`.\n- `pid: Optional[int] = None`: an int of at least `PID_MIN`. A bool, a non-int or a lower value raises `SEJournalEventInvalidPid`.\n\nPackage `hscaffold.model.engine.orchestrator.run.journal.event.exception`:\n- The classes are defined in `journal_event_exceptions.py` and re-exported through a sorted `__all__`.\n- `SEInvalidJournalEventException(SEInvalidModelException)` comes first. `SEInvalidModelException` is in `hscaffold.core.exception`.\n- The others subclass it: `SEJournalEventInvalidBy`, `SEJournalEventInvalidKind`, `SEJournalEventInvalidPid`, `SEJournalEventInvalidReason`, `SEJournalEventInvalidTime`.\n- Every exception takes `(message: str, action: str)`, as the other model exceptions do.\n\nChanged `hscaffold.model.engine.orchestrator.run.journal.journal.RunJournal`:\n- New field `events: List[JournalEvent] = []` (key `events`), validated by `validate_events` (mode before). `None` becomes `[]`. A list of `JournalEvent` or of dictionaries is accepted. Anything else, or an item that is refused, raises `SERunJournalInvalidEvents`. This new exception subclasses `SEInvalidRunJournalException`, sits in `run_journal_exceptions.py` and is re-exported by `hscaffold.model.engine.orchestrator.run.journal.exception`.\n- `@model_serializer(mode=\"wrap\") def serialize_journal(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: leaves the `events` key out when the list is empty, so a journal without events dumps as before.\n- `with_task(self, task: JournalTask) -> RunJournal`: unchanged, except that it keeps `events`.\n- New `with_event(self, event: JournalEvent) -> RunJournal`: a new journal with the event appended. This journal is unchanged.\n- New `last_event(self, kinds: List[JournalEventKind]) -> Optional[JournalEvent]`: the last event, in list order, whose kind is in `kinds`, or `None`.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Build the RunStatus and PullRequestLine models",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/progress/run/status/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/status/enums.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/status/status.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/run_status_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/pull/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/pull/line/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/pull/line/line.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/pull_request_line_exceptions.py"
    ],
    "brief": "Build two models: `RunStatus`, the state the watch gives a run, with its `RunWatchState` enum, and `PullRequestLine`, the counted checks of a ticket's pull request and whether it conflicts.\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criteria 1 to 3 and 5 to 7, [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [architecture](docs/technical/architecture.md).\n\nFollow AGENT.md's Pydantic models: a `Field(description=...)` and a `validate_<field>` (mode before) for every field, bools refused where a number is expected, `extra=\"forbid\"` and `frozen=True`. The models never log. The tests of K02 are in `tests/model/engine/orchestrator/run/progress/run/status/` and `tests/model/engine/orchestrator/run/progress/pull/line/`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.progress.run.status.enums`:\n- `@unique class RunWatchState(StrEnum)`: `ENDED = \"ended\"`, `FAILED = \"failed\"`, `LIVE = \"live\"`, `MERGED = \"merged\"`, `STALLED = \"stalled\"`, `STOPPED = \"stopped\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.progress.run.status.status`:\n- `class RunStatus(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- `ticket_id: str`: stripped and non-empty, else `SERunStatusInvalidTicketId`.\n- `state: RunWatchState`: a member or its value, else `SERunStatusInvalidState`.\n- `stopped_s: float = 0.0`: `None` becomes `0.0`. An int or float of at least 0 is returned as a float. A bool or a negative value raises `SERunStatusInvalidStopped`.\n- `silent_s: Optional[float] = None`: `None`, or a number of at least 0 returned as a float. A bool or a negative value raises `SERunStatusInvalidSilent`.\n- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SERunStatusInvalidReason`.\n- Public method `is_over(self) -> bool`: `True` when the state is `ENDED`, `FAILED`, `MERGED` or `STOPPED`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.run.status.exception`:\n- Defined in `run_status_exceptions.py`, re-exported through a sorted `__all__`.\n- `SEInvalidRunStatusException(SEInvalidModelException)` comes first. The others subclass it: `SERunStatusInvalidReason`, `SERunStatusInvalidSilent`, `SERunStatusInvalidState`, `SERunStatusInvalidStopped`, `SERunStatusInvalidTicketId`.\n- Each takes `(message: str, action: str)`.\n\nModule `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`:\n- `class PullRequestLine(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True)` and `NUMBER_MIN: ClassVar[int] = 1`.\n- `ticket_id: str`: stripped and non-empty, else `SEPullRequestLineInvalidTicketId`.\n- `number: int`: an int of at least `NUMBER_MIN`, with bools refused, else `SEPullRequestLineInvalidNumber`.\n- `base: str`: stripped and non-empty, else `SEPullRequestLineInvalidBase`.\n- `passed: int = 0`, `failed: int = 0`, `pending: int = 0`: `None` becomes 0. An int of at least 0 is accepted. A bool, a non-int or a negative value raises `SEPullRequestLineInvalidCount`, one validator for the three fields.\n- `conflicts: bool = False`: `None` becomes `False`. A non-bool raises `SEPullRequestLineInvalidConflicts`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.pull.line.exception`:\n- Defined in `pull_request_line_exceptions.py`, re-exported through a sorted `__all__`.\n- `SEInvalidPullRequestLineException(SEInvalidModelException)` comes first. The others subclass it: `SEPullRequestLineInvalidBase`, `SEPullRequestLineInvalidConflicts`, `SEPullRequestLineInvalidCount`, `SEPullRequestLineInvalidNumber`, `SEPullRequestLineInvalidTicketId`.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/progress` all pass.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.progress.run.status.enums`:\n- `@unique class RunWatchState(StrEnum)`: `ENDED = \"ended\"`, `FAILED = \"failed\"`, `LIVE = \"live\"`, `MERGED = \"merged\"`, `STALLED = \"stalled\"`, `STOPPED = \"stopped\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.progress.run.status.status`:\n- `class RunStatus(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- `ticket_id: str`: stripped and non-empty, else `SERunStatusInvalidTicketId`.\n- `state: RunWatchState`: a member or its value, else `SERunStatusInvalidState`.\n- `stopped_s: float = 0.0`: `None` becomes `0.0`. An int or float of at least 0 is returned as a float. A bool or a negative value raises `SERunStatusInvalidStopped`.\n- `silent_s: Optional[float] = None`: `None`, or a number of at least 0 returned as a float. A bool or a negative value raises `SERunStatusInvalidSilent`.\n- `reason: Optional[str] = None`: stripped. An empty string or a non-string raises `SERunStatusInvalidReason`.\n- Public method `is_over(self) -> bool`: `True` when the state is `ENDED`, `FAILED`, `MERGED` or `STOPPED`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.run.status.exception`:\n- Defined in `run_status_exceptions.py`, re-exported through a sorted `__all__`.\n- `SEInvalidRunStatusException(SEInvalidModelException)` comes first. The others subclass it: `SERunStatusInvalidReason`, `SERunStatusInvalidSilent`, `SERunStatusInvalidState`, `SERunStatusInvalidStopped`, `SERunStatusInvalidTicketId`.\n- Each takes `(message: str, action: str)`.\n\nModule `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`:\n- `class PullRequestLine(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True)` and `NUMBER_MIN: ClassVar[int] = 1`.\n- `ticket_id: str`: stripped and non-empty, else `SEPullRequestLineInvalidTicketId`.\n- `number: int`: an int of at least `NUMBER_MIN`, with bools refused, else `SEPullRequestLineInvalidNumber`.\n- `base: str`: stripped and non-empty, else `SEPullRequestLineInvalidBase`.\n- `passed: int = 0`, `failed: int = 0`, `pending: int = 0`: `None` becomes 0. An int of at least 0 is accepted. A bool, a non-int or a negative value raises `SEPullRequestLineInvalidCount`, one validator for the three fields.\n- `conflicts: bool = False`: `None` becomes `False`. A non-bool raises `SEPullRequestLineInvalidConflicts`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.pull.line.exception`:\n- Defined in `pull_request_line_exceptions.py`, re-exported through a sorted `__all__`.\n- `SEInvalidPullRequestLineException(SEInvalidModelException)` comes first. The others subclass it: `SEPullRequestLineInvalidBase`, `SEPullRequestLineInvalidConflicts`, `SEPullRequestLineInvalidCount`, `SEPullRequestLineInvalidNumber`, `SEPullRequestLineInvalidTicketId`.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "Add the orchestrator.stall-after-s key",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/core/config/orchestrator/config.py",
      "src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py",
      "src/hscaffold/model/core/config/orchestrator/exception/__init__.py",
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Add the key `orchestrator.stall-after-s` of REQ-T06-29 (Proposed, default 1,200) to `OrchestratorConfig`, with its validator and exception.\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) criterion 1, [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).\n\nWrite the field, validator and exception the same way as `report_interval_s`. In `src/hscaffold/conf/app.yaml`, the setup interview topic \"Orchestration of agents\" lists the orchestrator keys it sets. Add `orchestrator.stall-after-s` after `orchestrator.report-interval-s` only if the tests of `tests/module/setup` or `tests/conf` require every orchestrator key to be listed there. Otherwise leave app.yaml unchanged, and say which in your hand-off. Check that `tests/model/engine/orchestrator/run/progress/report/test_report.py` still passes with the new field in the dumped limits. The tests of K03 are in `tests/model/core/config/orchestrator/test_config.py`.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`:\n- New `STALL_AFTER_S_MIN: ClassVar[int] = 1`.\n- New field `stall_after_s: int = Field(default=1200, description=\"The seconds without a change of the journal after which a run in which no agent works is stalled.\")`. In harness.yaml its key is `stall-after-s`, through the aliases the section already uses.\n- `@field_validator(\"stall_after_s\", mode=\"before\") def validate_stall_after_s(cls, value: JsonValue) -> int`: `None` becomes 1200. An int that is no bool and is at least `STALL_AFTER_S_MIN` is returned. Anything else raises `SEOrchestratorConfigInvalidStallAfter(\"Invalid orchestrator.stall-after-s: {value!r}.\", \"Must be an integer of at least 1.\")`.\n\nNew exception `SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException)`:\n- In `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, sorted by name with the others.\n- Re-exported, sorted, by `hscaffold.model.core.config.orchestrator.exception`.",
    "done_when": "`uv run pytest tests/model/core/config -n 2`, `uv run pytest tests/model/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config/orchestrator` and `uv run mypy src/hscaffold/model/core/config/orchestrator` all pass.",
    "interface": "Changed `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`:\n- New `STALL_AFTER_S_MIN: ClassVar[int] = 1`.\n- New field `stall_after_s: int = Field(default=1200, description=\"The seconds without a change of the journal after which a run in which no agent works is stalled.\")`. In harness.yaml its key is `stall-after-s`, through the aliases the section already uses.\n- `@field_validator(\"stall_after_s\", mode=\"before\") def validate_stall_after_s(cls, value: JsonValue) -> int`: `None` becomes 1200. An int that is no bool and is at least `STALL_AFTER_S_MIN` is returned. Anything else raises `SEOrchestratorConfigInvalidStallAfter(\"Invalid orchestrator.stall-after-s: {value!r}.\", \"Must be an integer of at least 1.\")`.\n\nNew exception `SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException)`:\n- In `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, sorted by name with the others.\n- Re-exported, sorted, by `hscaffold.model.core.config.orchestrator.exception`.",
    "wave": 2
  },
  {
    "id": "K18",
    "title": "Build ProgressEntryReader and SessionProbe",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/progress/entry/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/entry/entry.py",
      "src/hscaffold/engine/orchestrator/run/progress/session/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/session/session.py"
    ],
    "brief": "Build two helpers of the report.\n\n- `ProgressEntryReader` reads an entry (a journal, a worktree, a branch, a file). When the entry disappears while it is read, it is left out with a WARNING and the rest is read (REQ-T06-29 criterion 4, L-138).\n- `SessionProbe` tells whether the session process of a run is alive, with psutil (a dependency already) and never a signal (criterion 3, L-66).\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [platforms](docs/specs/05-non-functional/platforms.md) (Windows, macOS and Linux), [architecture](docs/technical/architecture.md).\n\nRules:\n- Each class takes its logger last and stores it itself.\n- Use lazy log arguments, and log `type(error).__name__`, never the error text.\n- Open files with `encoding=\"utf-8\"`.\n- The only module-level code is the TypeVar `EntryT`.\n\nThe tests of K05 are in `tests/engine/orchestrator/run/progress/entry/` and `tests/engine/orchestrator/run/progress/session/`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.entry.entry`:\n- `EntryT = TypeVar(\"EntryT\")`.\n- `class ProgressEntryReader`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `read(self, entry: str, reader: Callable[[], EntryT]) -> Optional[EntryT]`:\n  - Returns `reader()`.\n  - When `reader()` raises `OSError` (`FileNotFoundError`, `NotADirectoryError` and the rest) or `SEJournalUnreadable` (from `hscaffold.engine.orchestrator.run.journal.exception`), it logs at WARNING `Left out %s: it changed while the report read it (%s).` with the entry and `type(error).__name__`, and returns `None`.\n  - Any other exception propagates.\n- `folders(self, folder: Path) -> List[Path]`: the sub-folders of the folder, sorted. A file is left out. `[]` with a warning when the folder is gone. A sub-folder that is gone by the time it is checked is left out.\n- `text(self, path: Path) -> Optional[str]`: the UTF-8 text, `None` with a warning when the file is gone.\n- `modified_at(self, path: Path) -> Optional[datetime]`: the modification time as a timezone-aware UTC datetime, `None` with a warning when the file is gone.\n\nModule `hscaffold.engine.orchestrator.run.progress.session.session`:\n- `class SessionProbe`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `alive(self, pid: Optional[int]) -> bool`:\n  - `False` for `None`.\n  - Otherwise `psutil.pid_exists(pid)` and a status that is not `psutil.STATUS_ZOMBIE`.\n  - `psutil.NoSuchProcess` gives `False`. `psutil.AccessDenied` gives `True`, since the process exists.\n  - **It never sends a signal.** `os.kill(pid, 0)` ends the process on Windows.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress/entry tests/engine/orchestrator/run/progress/session -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress` all pass.",
    "interface": "Module `hscaffold.engine.orchestrator.run.progress.entry.entry`:\n- `EntryT = TypeVar(\"EntryT\")`.\n- `class ProgressEntryReader`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `read(self, entry: str, reader: Callable[[], EntryT]) -> Optional[EntryT]`:\n  - Returns `reader()`.\n  - When `reader()` raises `OSError` (`FileNotFoundError`, `NotADirectoryError` and the rest) or `SEJournalUnreadable` (from `hscaffold.engine.orchestrator.run.journal.exception`), it logs at WARNING `Left out %s: it changed while the report read it (%s).` with the entry and `type(error).__name__`, and returns `None`.\n  - Any other exception propagates.\n- `folders(self, folder: Path) -> List[Path]`: the sub-folders of the folder, sorted. A file is left out. `[]` with a warning when the folder is gone. A sub-folder that is gone by the time it is checked is left out.\n- `text(self, path: Path) -> Optional[str]`: the UTF-8 text, `None` with a warning when the file is gone.\n- `modified_at(self, path: Path) -> Optional[datetime]`: the modification time as a timezone-aware UTC datetime, `None` with a warning when the file is gone.\n\nModule `hscaffold.engine.orchestrator.run.progress.session.session`:\n- `class SessionProbe`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `alive(self, pid: Optional[int]) -> bool`:\n  - `False` for `None`.\n  - Otherwise `psutil.pid_exists(pid)` and a status that is not `psutil.STATUS_ZOMBIE`.\n  - `psutil.NoSuchProcess` gives `False`. `psutil.AccessDenied` gives `True`, since the process exists.\n  - **It never sends a signal.** `os.kill(pid, 0)` ends the process on Windows.",
    "wave": 2
  },
  {
    "id": "K23",
    "title": "Build the review timer and TicketProgressFile.moments",
    "agent": "implementer",
    "depends_on": [
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/progress/progress.py",
      "src/hscaffold/module/ticket/timing/review/__init__.py",
      "src/hscaffold/module/ticket/timing/review/review.py",
      "src/hscaffold/module/ticket/timing/exception/ticket_timing_errors.py",
      "src/hscaffold/module/ticket/timing/exception/__init__.py",
      "tests/module/ticket/timing/review/test_review.py"
    ],
    "brief": "Build the timer of the person's code review (UC-F5-07 steps 2 and 4, ticket criterion 11, parity row `progress-review`). `begin` and `end` write timed events in `docs/tickets/<ID>/PROGRESS.md`, and the end gives the review time. Add `moments(prefix)` to `TicketProgressFile` so that the timer reads the times of its events back.\n\nSpecs: [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [security](docs/specs/05-non-functional/security.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- The review needs no network and no Git host.\n- **Never log ticket text**, only IDs, counts and paths.\n- Log at ERROR before each raise.\n- Keep every other line of `PROGRESS.md` as it is.\n- Async methods come after the sync ones.\n\nThe tests of K10 are `tests/module/ticket/progress/test_moment.py`, `tests/module/ticket/timing/review/test_review.py` and `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`. The existing tests of both folders must still pass.\nThe method that opens a review is `begin`, not `start`: the runnable-lifecycle convention rule refuses any method named start or stop. K10's tests/module/ticket/timing/review/test_review.py is integrated with `timer.start(TICKET)`: in it, replace every `timer.start(TICKET)` with `timer.begin(TICKET)`, the parametrised method names [\"start\", \"end\"] with [\"begin\", \"end\"], and the test names that say start where they mean the method. The `start` and `end` flags of `time(ticket_id, start, end)` and the event texts stay as they are.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.module.ticket.progress.progress.TicketProgressFile`. New public method `moments(self, prefix: str) -> List[datetime]`:\n- Gives the UTC times (timezone-aware) of the events of the events section whose text, after its time, starts with `prefix`, oldest first.\n- `[]` when the file or the section is absent.\n- An event whose time does not parse with `MOMENT_FORMAT` is skipped, with a WARNING.\n\nModule `hscaffold.module.ticket.timing.review.review`:\n- `class TicketReviewTimer(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id) -> Path` and `ticket_id(text) -> str`.\n- `STARTED_EVENT: ClassVar[str] = \"Code review started.\"`.\n- `ENDED_PREFIX: ClassVar[str] = \"Code review ended\"`.\n- `ENDED_EVENT: ClassVar[str] = \"Code review ended after {duration} ({seconds} s).\"`, with the duration written `HH:MM:SS`.\n- `STARTED_TEXT: ClassVar[str] = \"Review timer of {ticket} started.\"`.\n- `ENDED_TEXT: ClassVar[str] = \"Review of {ticket} took {duration}.\"`.\n- `USAGE_TEXT: ClassVar[str] = \"Give exactly one of --start and --end.\"`.\n- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `clock` defaults to the UTC clock.\n\nMethods:\n- `begin(self, ticket_id: str) -> None`: adds `STARTED_EVENT`, stamped `clock()`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.\n  - Raises `SETicketTimingReviewNoTicket` when `folder(ticket_id)` does not exist.\n  - Raises `SETicketTimingReviewRunning` when the last `STARTED_EVENT` moment is later than the last `ENDED_PREFIX` moment, or there is no end.\n- `end(self, ticket_id: str) -> int`: the whole seconds from the last start without an end to `clock()`, written as `ENDED_EVENT`.\n  - Raises `SETicketTimingReviewNoTicket` as `begin` does.\n  - Raises `SETicketTimingReviewNotStarted` when no start is open.\n- `async time(self, ticket_id: str, start: bool, end: bool) -> ExitCode`:\n  - Prints `USAGE_TEXT` and returns `ExitCode.USAGE` unless exactly one of `start` and `end` is `True`.\n  - Calls `begin` or `end`, prints `STARTED_TEXT` or `ENDED_TEXT` and returns `ExitCode.SUCCESS`.\n  - On a `SETicketTimingError` it prints the error's message and returns `ExitCode.FAILURE`.\n  - It never logs a ticket text.\n\nNew errors in `hscaffold.module.ticket.timing.exception` (file `ticket_timing_errors.py`, re-exported in a sorted `__all__`), each subclassing `SETicketTimingError` and taking `(message: str, action: str)`:\n- `SETicketTimingReviewNoTicket`: \"Raised when the ticket of a review has no folder.\"\n- `SETicketTimingReviewNotStarted`: \"Raised when a review ends without a start.\"\n- `SETicketTimingReviewRunning`: \"Raised when a review starts while one is running.\"\n\n`ExitCode` (SUCCESS 0, FAILURE 1, USAGE 2) is in `hscaffold.core.exception.enums`.",
    "done_when": "`uv run pytest tests/module/ticket/progress tests/module/ticket/timing -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/progress src/hscaffold/module/ticket/timing` and `uv run mypy src/hscaffold/module/ticket/progress src/hscaffold/module/ticket/timing` all pass.",
    "interface": "Changed `hscaffold.module.ticket.progress.progress.TicketProgressFile`. New public method `moments(self, prefix: str) -> List[datetime]`:\n- Gives the UTC times (timezone-aware) of the events of the events section whose text, after its time, starts with `prefix`, oldest first.\n- `[]` when the file or the section is absent.\n- An event whose time does not parse with `MOMENT_FORMAT` is skipped, with a WARNING.\n\nModule `hscaffold.module.ticket.timing.review.review`:\n- `class TicketReviewTimer(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id) -> Path` and `ticket_id(text) -> str`.\n- `STARTED_EVENT: ClassVar[str] = \"Code review started.\"`.\n- `ENDED_PREFIX: ClassVar[str] = \"Code review ended\"`.\n- `ENDED_EVENT: ClassVar[str] = \"Code review ended after {duration} ({seconds} s).\"`, with the duration written `HH:MM:SS`.\n- `STARTED_TEXT: ClassVar[str] = \"Review timer of {ticket} started.\"`.\n- `ENDED_TEXT: ClassVar[str] = \"Review of {ticket} took {duration}.\"`.\n- `USAGE_TEXT: ClassVar[str] = \"Give exactly one of --start and --end.\"`.\n- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `clock` defaults to the UTC clock.\n\nMethods:\n- `begin(self, ticket_id: str) -> None`: adds `STARTED_EVENT`, stamped `clock()`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.\n  - Raises `SETicketTimingReviewNoTicket` when `folder(ticket_id)` does not exist.\n  - Raises `SETicketTimingReviewRunning` when the last `STARTED_EVENT` moment is later than the last `ENDED_PREFIX` moment, or there is no end.\n- `end(self, ticket_id: str) -> int`: the whole seconds from the last start without an end to `clock()`, written as `ENDED_EVENT`.\n  - Raises `SETicketTimingReviewNoTicket` as `begin` does.\n  - Raises `SETicketTimingReviewNotStarted` when no start is open.\n- `async time(self, ticket_id: str, start: bool, end: bool) -> ExitCode`:\n  - Prints `USAGE_TEXT` and returns `ExitCode.USAGE` unless exactly one of `start` and `end` is `True`.\n  - Calls `begin` or `end`, prints `STARTED_TEXT` or `ENDED_TEXT` and returns `ExitCode.SUCCESS`.\n  - On a `SETicketTimingError` it prints the error's message and returns `ExitCode.FAILURE`.\n  - It never logs a ticket text.\n\nNew errors in `hscaffold.module.ticket.timing.exception` (file `ticket_timing_errors.py`, re-exported in a sorted `__all__`), each subclassing `SETicketTimingError` and taking `(message: str, action: str)`:\n- `SETicketTimingReviewNoTicket`: \"Raised when the ticket of a review has no folder.\"\n- `SETicketTimingReviewNotStarted`: \"Raised when a review ends without a start.\"\n- `SETicketTimingReviewRunning`: \"Raised when a review starts while one is running.\"\n\n`ExitCode` (SUCCESS 0, FAILURE 1, USAGE 2) is in `hscaffold.core.exception.enums`.",
    "wave": 2
  },
  {
    "id": "K36",
    "title": "Read the temporary folder's volume in MachineReading and MachineMeter",
    "agent": "implementer",
    "depends_on": [
      "K32"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/reading.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/machine_reading_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/limit/machine/meter.py"
    ],
    "brief": "Make the machine meter read the free and total inodes and bytes of the volume that holds the run's temporary folder, and add those four figures to `MachineReading` (criterion 14).\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nSpecs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) (criterion 6: figures `not known` only if the system gives none), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- Follow AGENT.md's Pydantic models: a `Field(description=...)` and a `validate_<field>` (mode before) raising its own exception for every field, written as `Invalid <field>: {value!r}.` then `Must ...`, as the existing fields of `MachineReading` do. Models never log.\n- The meter takes its new reader and folder before `logger`, which stays last. Log with lazy arguments, `type(error).__name__` for a failure, and never a path's contents.\n- Read the volume the way the CPU and memory are read: an injectable reader, and `None` where the system cannot tell.\n- Add no key to `OrchestratorConfig` or `src/hscaffold/conf/app.yaml`.\n- Every existing test of `tests/engine/orchestrator/limit`, `tests/engine/orchestrator/run/progress`, `tests/model/engine/orchestrator/run/progress` and `tests/e2e/parity/progress` must still pass.\n\nThe tests of K32 are in `tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py` and `tests/engine/orchestrator/limit/machine/test_meter.py`.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading.MachineReading` (keys are the field names, as now, with `extra=\"forbid\"` and `frozen=True`):\n- New `TEMP_FREE_INODES_PERCENT_MIN: ClassVar[float] = 10.0` and `TEMP_FREE_BYTES_PERCENT_MIN: ClassVar[float] = 10.0`: below these shares of its volume's inodes or bytes, the run's temporary folder is nearly full. They are the only definition of the thresholds: the gate and the report read them here.\n- New fields, each `Optional[int] = Field(default=None, description=...)` with its own `validate_<field>` (mode before). `None` stays `None`, and means the system cannot tell:\n  - `temp_free_inodes`: the inodes free on the volume of the run's temporary folder. An int of at least 0. A bool, a non-int or a negative value raises `SEMachineReadingInvalidTempFreeInodes`.\n  - `temp_total_inodes`: the inodes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalInodes`.\n  - `temp_free_bytes`: the bytes free on that volume for an unprivileged user. An int of at least 0. Otherwise `SEMachineReadingInvalidTempFreeBytes`.\n  - `temp_total_bytes`: the bytes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalBytes`.\n- New `@model_validator(mode=\"after\") def validate_temp_volume(self) -> MachineReading`: when both inode figures are known and the free one is above the total, raises `SEMachineReadingTempFreeInodesAboveTotal`, and when both byte figures are known and the free one is above the total, raises `SEMachineReadingTempFreeBytesAboveTotal`. `validate_memory` is unchanged.\n- New public methods, under the \"Publicly Exposed Methods\" banner after `memory_percent`:\n  - `temp_free_inodes_percent(self) -> Optional[float]`: `temp_free_inodes * 100 / temp_total_inodes`, or `None` when either is not known.\n  - `temp_free_bytes_percent(self) -> Optional[float]`: `temp_free_bytes * 100 / temp_total_bytes`, or `None` when either is not known.\n  - `temp_inodes_low(self) -> bool`: `True` when `temp_free_inodes_percent()` is known and below `TEMP_FREE_INODES_PERCENT_MIN`.\n  - `temp_bytes_low(self) -> bool`: `True` when `temp_free_bytes_percent()` is known and below `TEMP_FREE_BYTES_PERCENT_MIN`.\n- A reading built without the four fields, as every existing caller does, stays valid, its four figures `None` and neither `low` method `True`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.machine.reading.exception`:\n- New classes in `machine_reading_exceptions.py`, each subclassing `SEInvalidMachineReadingException` and taking `(message: str, action: str)` as the others do: `SEMachineReadingInvalidTempFreeBytes`, `SEMachineReadingInvalidTempFreeInodes`, `SEMachineReadingInvalidTempTotalBytes`, `SEMachineReadingInvalidTempTotalInodes`, `SEMachineReadingTempFreeBytesAboveTotal`, `SEMachineReadingTempFreeInodesAboveTotal`.\n- They are re-exported by the package's `__init__.py`, its `__all__` kept sorted.\n\nChanged `hscaffold.engine.orchestrator.limit.machine.meter.MachineMeter`:\n- Constructor `__init__(self, cpu_reader: Optional[Callable[[], float]] = None, memory_reader: Optional[Callable[[], Tuple[int, int]]] = None, volume_reader: Optional[Callable[[Path], Tuple[int, int, int, int]]] = None, temp_folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. Every existing call, which passes `cpu_reader` and `memory_reader` by keyword, is unchanged.\n- Attribute `temp_folder (Path)`: the given folder, or `Path(tempfile.gettempdir())` when `None`.\n- Attribute `volume_reader (Callable[[Path], Tuple[int, int, int, int]])`: given a folder that exists, gives `(free inodes, total inodes, free bytes, total bytes)` of its volume. The default, the private `_default_volume(folder)`, calls `os.statvfs(folder)` and gives `(f_favail, f_files, f_bavail * f_frsize, f_blocks * f_frsize)`. Where `os` has no `statvfs` (Windows), it raises `NotImplementedError`.\n- New `read_volume(self) -> Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]`: calls the reader on the nearest folder that exists of `temp_folder`, itself or its closest parent, since the run's folder may not be made yet.\n  - A `NotImplementedError` gives `(None, None, None, None)`, logged at DEBUG. An `OSError`, `RuntimeError`, `ValueError`, `TypeError` or `psutil.Error` gives the same, logged at WARNING with `type(error).__name__`.\n  - Something that is not a tuple of four ints (a bool is no int) gives `(None, None, None, None)`, logged at WARNING.\n  - Each pair is judged alone. An inode pair whose total is 0, as btrfs reports, or whose free figure is negative or above the total, gives `None, None` for the inodes, and likewise for the bytes.\n  - The figures it keeps are logged at DEBUG.\n- `read(self) -> MachineReading`: as now, and also fills `temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes` and `temp_total_bytes` from `read_volume()`.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/progress tests/engine/orchestrator/limit tests/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/engine/orchestrator/run/progress/machine src/hscaffold/engine/orchestrator/limit/machine` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/progress/machine src/hscaffold/engine/orchestrator/limit/machine` all pass.",
    "interface": "Changed `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading.MachineReading` (keys are the field names, as now, with `extra=\"forbid\"` and `frozen=True`):\n- New `TEMP_FREE_INODES_PERCENT_MIN: ClassVar[float] = 10.0` and `TEMP_FREE_BYTES_PERCENT_MIN: ClassVar[float] = 10.0`: below these shares of its volume's inodes or bytes, the run's temporary folder is nearly full. They are the only definition of the thresholds: the gate and the report read them here.\n- New fields, each `Optional[int] = Field(default=None, description=...)` with its own `validate_<field>` (mode before). `None` stays `None`, and means the system cannot tell:\n  - `temp_free_inodes`: the inodes free on the volume of the run's temporary folder. An int of at least 0. A bool, a non-int or a negative value raises `SEMachineReadingInvalidTempFreeInodes`.\n  - `temp_total_inodes`: the inodes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalInodes`.\n  - `temp_free_bytes`: the bytes free on that volume for an unprivileged user. An int of at least 0. Otherwise `SEMachineReadingInvalidTempFreeBytes`.\n  - `temp_total_bytes`: the bytes of that volume. An int above 0. Otherwise `SEMachineReadingInvalidTempTotalBytes`.\n- New `@model_validator(mode=\"after\") def validate_temp_volume(self) -> MachineReading`: when both inode figures are known and the free one is above the total, raises `SEMachineReadingTempFreeInodesAboveTotal`, and when both byte figures are known and the free one is above the total, raises `SEMachineReadingTempFreeBytesAboveTotal`. `validate_memory` is unchanged.\n- New public methods, under the \"Publicly Exposed Methods\" banner after `memory_percent`:\n  - `temp_free_inodes_percent(self) -> Optional[float]`: `temp_free_inodes * 100 / temp_total_inodes`, or `None` when either is not known.\n  - `temp_free_bytes_percent(self) -> Optional[float]`: `temp_free_bytes * 100 / temp_total_bytes`, or `None` when either is not known.\n  - `temp_inodes_low(self) -> bool`: `True` when `temp_free_inodes_percent()` is known and below `TEMP_FREE_INODES_PERCENT_MIN`.\n  - `temp_bytes_low(self) -> bool`: `True` when `temp_free_bytes_percent()` is known and below `TEMP_FREE_BYTES_PERCENT_MIN`.\n- A reading built without the four fields, as every existing caller does, stays valid, its four figures `None` and neither `low` method `True`.\n\nPackage `hscaffold.model.engine.orchestrator.run.progress.machine.reading.exception`:\n- New classes in `machine_reading_exceptions.py`, each subclassing `SEInvalidMachineReadingException` and taking `(message: str, action: str)` as the others do: `SEMachineReadingInvalidTempFreeBytes`, `SEMachineReadingInvalidTempFreeInodes`, `SEMachineReadingInvalidTempTotalBytes`, `SEMachineReadingInvalidTempTotalInodes`, `SEMachineReadingTempFreeBytesAboveTotal`, `SEMachineReadingTempFreeInodesAboveTotal`.\n- They are re-exported by the package's `__init__.py`, its `__all__` kept sorted.\n\nChanged `hscaffold.engine.orchestrator.limit.machine.meter.MachineMeter`:\n- Constructor `__init__(self, cpu_reader: Optional[Callable[[], float]] = None, memory_reader: Optional[Callable[[], Tuple[int, int]]] = None, volume_reader: Optional[Callable[[Path], Tuple[int, int, int, int]]] = None, temp_folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. Every existing call, which passes `cpu_reader` and `memory_reader` by keyword, is unchanged.\n- Attribute `temp_folder (Path)`: the given folder, or `Path(tempfile.gettempdir())` when `None`.\n- Attribute `volume_reader (Callable[[Path], Tuple[int, int, int, int]])`: given a folder that exists, gives `(free inodes, total inodes, free bytes, total bytes)` of its volume. The default, the private `_default_volume(folder)`, calls `os.statvfs(folder)` and gives `(f_favail, f_files, f_bavail * f_frsize, f_blocks * f_frsize)`. Where `os` has no `statvfs` (Windows), it raises `NotImplementedError`.\n- New `read_volume(self) -> Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]`: calls the reader on the nearest folder that exists of `temp_folder`, itself or its closest parent, since the run's folder may not be made yet.\n  - A `NotImplementedError` gives `(None, None, None, None)`, logged at DEBUG. An `OSError`, `RuntimeError`, `ValueError`, `TypeError` or `psutil.Error` gives the same, logged at WARNING with `type(error).__name__`.\n  - Something that is not a tuple of four ints (a bool is no int) gives `(None, None, None, None)`, logged at WARNING.\n  - Each pair is judged alone. An inode pair whose total is 0, as btrfs reports, or whose free figure is negative or above the total, gives `None, None` for the inodes, and likewise for the bytes.\n  - The figures it keeps are logged at DEBUG.\n- `read(self) -> MachineReading`: as now, and also fills `temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes` and `temp_total_bytes` from `read_volume()`.",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "Record journal events in JournalRecorder",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K14"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/journal/journal.py"
    ],
    "brief": "Add `record_event` and `events` to `JournalRecorder`, and keep the events through `adopt_plan` and every task transition. The journal then holds the hand stop of REQ-T06-13 and the launch and end of each run that REQ-T06-29 reads.\n\nSpecs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- The write goes through `save`, which is atomic.\n- **Never log the reason**, only the kind, the ticket and the type names.\n- Log at ERROR before each raise, with the multi-sentence message shape of AGENT.md.\n- `_build_journal` must carry over the events of the `kept` journal when it adopts a plan. Pass them in explicitly. Do not invent a helper module.\n\nThe tests of K04 are in `tests/engine/orchestrator/run/journal/test_event.py`. The existing tests of the folder must still pass.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`. Its constructor is unchanged: `(git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None)`.\n\nNew public method `record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal`:\n- Reads the journal and builds `JournalEvent(time=self.clock() in UTC, kind, by, reason, pid)`.\n- Appends it with `RunJournal.with_event`, saves the journal atomically with `save` and returns it.\n- Raises `SEJournalMissing` when there is no journal and `SEJournalUnreadable` when it cannot be read.\n- Raises `SEJournalTransitionRefused` when the model refuses the event (`SEInvalidJournalEventException` or `ValidationError`), and `SEJournalUnwritable` when the journal cannot be written.\n- Logs the kind and the ticket, never the reason.\n\nNew public method `events(self) -> List[JournalEvent]`: the events of the journal, oldest first, `[]` when there is no journal. Raises `SEJournalUnreadable`.\n\nChanged `adopt_plan`: the new journal keeps the events of the existing one. Every task transition keeps the events, through `RunJournal.with_task`.\n\nTypes:\n- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.\n- `RunJournal.events: List[JournalEvent]`, `RunJournal.with_event(event) -> RunJournal` and `RunJournal.last_event(kinds) -> Optional[JournalEvent]` are in `hscaffold.model.engine.orchestrator.run.journal.journal`.\n- The errors come from `hscaffold.engine.orchestrator.run.journal.exception`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/journal -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/journal` and `uv run mypy src/hscaffold/engine/orchestrator/run/journal` all pass.",
    "interface": "Changed `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`. Its constructor is unchanged: `(git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None)`.\n\nNew public method `record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal`:\n- Reads the journal and builds `JournalEvent(time=self.clock() in UTC, kind, by, reason, pid)`.\n- Appends it with `RunJournal.with_event`, saves the journal atomically with `save` and returns it.\n- Raises `SEJournalMissing` when there is no journal and `SEJournalUnreadable` when it cannot be read.\n- Raises `SEJournalTransitionRefused` when the model refuses the event (`SEInvalidJournalEventException` or `ValidationError`), and `SEJournalUnwritable` when the journal cannot be written.\n- Logs the kind and the ticket, never the reason.\n\nNew public method `events(self) -> List[JournalEvent]`: the events of the journal, oldest first, `[]` when there is no journal. Raises `SEJournalUnreadable`.\n\nChanged `adopt_plan`: the new journal keeps the events of the existing one. Every task transition keeps the events, through `RunJournal.with_task`.\n\nTypes:\n- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.\n- `RunJournal.events: List[JournalEvent]`, `RunJournal.with_event(event) -> RunJournal` and `RunJournal.last_event(kinds) -> Optional[JournalEvent]` are in `hscaffold.model.engine.orchestrator.run.journal.journal`.\n- The errors come from `hscaffold.engine.orchestrator.run.journal.exception`.",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "Build RunTimeline, the judge of a run",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/progress/timeline/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/timeline/timeline.py"
    ],
    "brief": "Build `RunTimeline`, which tells a run's state from its journal events, the time the journal last changed and its session. Each rule closes one lesson of REQ-T06-29.\n\n- A healthy run inside a long tool call is never stalled (L-197).\n- A run resumed after a hand stop is running again (L-194).\n- A run whose session died is stopped (L-66).\n- A run that ended, failed or was merged is over (criterion 7).\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- Apply the rules in exactly the pinned order, and log each decision at DEBUG and the result at INFO, never a reason text.\n- Use `match`/`case` on enums where it branches on one.\n\nThe tests of K06 are in `tests/engine/orchestrator/run/progress/timeline/`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.timeline.timeline`:\n- `class RunTimeline`, constructor `__init__(self, probe: Optional[SessionProbe] = None, logger: Optional[Logger] = None) -> None`. `probe` defaults to `SessionProbe()`. Attributes: `probe`, `logger`.\n- `RESUME_KINDS: ClassVar[List[JournalEventKind]] = [JournalEventKind.LAUNCH, JournalEventKind.START]`.\n- `SESSION_GONE_TEXT: ClassVar[str] = \"the session process is gone\"`.\n\n`stopped_s(self, journal: RunJournal, now: datetime) -> float`: the sum, over each STOP event, of the time from it to the first LAUNCH or START event after it, or to `now` when there is none. 0.0 without a stop.\n\n`state(self, journal: RunJournal, changed_at: Optional[datetime], now: datetime, stall_after_s: int, merged: bool = False) -> RunStatus`. The rules, applied in this order (\"last resume\" is the last LAUNCH or START event):\n1. `merged`: MERGED.\n2. An END event after the last resume, or with no resume at all: FAILED when a task is in state `failed`, else ENDED.\n3. A STOP event after the last resume: STOPPED, with `reason` the stop's reason.\n4. No resume event, or `probe.alive(pid of the last resume)` is `False`: ENDED when `journal.is_finished()`, else STOPPED with `reason=SESSION_GONE_TEXT`.\n5. A task in state `running`: LIVE.\n6. `changed_at` known and `now - changed_at` above `stall_after_s` seconds: STALLED, with `silent_s` that time.\n7. Otherwise LIVE.\n\nEvery result carries `ticket_id=journal.ticket` and `stopped_s=self.stopped_s(journal, now)`. `silent_s` is `now - changed_at` in seconds when `changed_at` is known.\n\nTypes:\n- `SessionProbe.alive(pid: Optional[int]) -> bool` is in `hscaffold.engine.orchestrator.run.progress.session.session`.\n- `RunStatus` (`ticket_id`, `state`, `stopped_s`, `silent_s`, `reason`, `is_over()`) is in `hscaffold.model.engine.orchestrator.run.progress.run.status.status`.\n- `RunWatchState` (ENDED, FAILED, LIVE, MERGED, STALLED, STOPPED) is in `...run.progress.run.status.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) and `JournalEventKind` (END, LAUNCH, START, STOP) are in `hscaffold.model.engine.orchestrator.run.journal.event`.\n- `RunJournal.events`, `RunJournal.last_event(kinds)`, `is_finished()` and `tasks` come from the model, and `JournalTaskState` from `hscaffold.model.engine.orchestrator.run.journal.enums`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress/timeline -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress/timeline` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress/timeline` all pass.",
    "interface": "Module `hscaffold.engine.orchestrator.run.progress.timeline.timeline`:\n- `class RunTimeline`, constructor `__init__(self, probe: Optional[SessionProbe] = None, logger: Optional[Logger] = None) -> None`. `probe` defaults to `SessionProbe()`. Attributes: `probe`, `logger`.\n- `RESUME_KINDS: ClassVar[List[JournalEventKind]] = [JournalEventKind.LAUNCH, JournalEventKind.START]`.\n- `SESSION_GONE_TEXT: ClassVar[str] = \"the session process is gone\"`.\n\n`stopped_s(self, journal: RunJournal, now: datetime) -> float`: the sum, over each STOP event, of the time from it to the first LAUNCH or START event after it, or to `now` when there is none. 0.0 without a stop.\n\n`state(self, journal: RunJournal, changed_at: Optional[datetime], now: datetime, stall_after_s: int, merged: bool = False) -> RunStatus`. The rules, applied in this order (\"last resume\" is the last LAUNCH or START event):\n1. `merged`: MERGED.\n2. An END event after the last resume, or with no resume at all: FAILED when a task is in state `failed`, else ENDED.\n3. A STOP event after the last resume: STOPPED, with `reason` the stop's reason.\n4. No resume event, or `probe.alive(pid of the last resume)` is `False`: ENDED when `journal.is_finished()`, else STOPPED with `reason=SESSION_GONE_TEXT`.\n5. A task in state `running`: LIVE.\n6. `changed_at` known and `now - changed_at` above `stall_after_s` seconds: STALLED, with `silent_s` that time.\n7. Otherwise LIVE.\n\nEvery result carries `ticket_id=journal.ticket` and `stopped_s=self.stopped_s(journal, now)`. `silent_s` is `now - changed_at` in seconds when `changed_at` is known.\n\nTypes:\n- `SessionProbe.alive(pid: Optional[int]) -> bool` is in `hscaffold.engine.orchestrator.run.progress.session.session`.\n- `RunStatus` (`ticket_id`, `state`, `stopped_s`, `silent_s`, `reason`, `is_over()`) is in `hscaffold.model.engine.orchestrator.run.progress.run.status.status`.\n- `RunWatchState` (ENDED, FAILED, LIVE, MERGED, STALLED, STOPPED) is in `...run.progress.run.status.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) and `JournalEventKind` (END, LAUNCH, START, STOP) are in `hscaffold.model.engine.orchestrator.run.journal.event`.\n- `RunJournal.events`, `RunJournal.last_event(kinds)`, `is_finished()` and `tasks` come from the model, and `JournalTaskState` from `hscaffold.model.engine.orchestrator.run.journal.enums`.",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "Build the pull-request counter and its abstract source",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K15"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/progress/pull/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/pull/pull.py",
      "src/hscaffold/engine/orchestrator/run/progress/pull/source/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/pull/source/source.py"
    ],
    "brief": "Build `PullRequestCounter` and the abstract `PullRequestSource` of the report's pull-request lines.\n\n- A check that was cancelled or timed out counts as failed, never as passed or pending (REQ-T06-29 criterion 5, L-143).\n- A pull request that conflicts with the development branch says so, whatever its checks (criterion 6, L-110).\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- The counter reads what the Git host adapters already report (`PullRequest.checks`), and no adapter is changed.\n- Count any state other than SUCCESS and PENDING as failed, so that a state a host adds later is never counted as passed.\n- Use `match`/`case` on `CheckState`.\n\nThe tests of K08 are in `tests/engine/orchestrator/run/progress/pull/`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.pull.source.source`:\n- `class PullRequestSource(ABC)`.\n- `@abstractmethod read(self) -> List[PullRequestLine]`: the line of each ticket's pull request. Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the host cannot be read.\n\nModule `hscaffold.engine.orchestrator.run.progress.pull.pull`:\n- `class PullRequestCounter`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `CONFLICT_TEXT: ClassVar[str] = \"PR #{number} of {ticket}: conflicts with {base}\"`.\n- `CHECKS_TEXT: ClassVar[str] = \"PR #{number} of {ticket}: {passed} passed, {failed} failed, {pending} pending\"`.\n- `count(self, ticket_id: str, request: PullRequest, conflicts: bool = False) -> PullRequestLine`: `number=request.number`, `base=request.base`. Each `request.checks` item whose `state` is `CheckState.SUCCESS` counts as passed, `CheckState.PENDING` as pending, and any other state as failed: FAILURE, and any state a host maps from cancelled or timed out. Logs the counts at DEBUG.\n- `text(self, line: PullRequestLine) -> str`: `CONFLICT_TEXT` when `line.conflicts`, whatever the counts, else `CHECKS_TEXT`.\n\nTypes:\n- `PullRequestLine` (`ticket_id`, `number`, `base`, `passed`, `failed`, `pending`, `conflicts`) is in `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`.\n- `PullRequest` (`number`, `base`, `checks: List[CheckRun]`) is in `hscaffold.model.extension.adapter.git.pull.request.request`.\n- `CheckRun` (with its `state`) is in `hscaffold.model.extension.adapter.git.run.check.run`.\n- `CheckState` (FAILURE, PENDING, SUCCESS) is in `hscaffold.model.extension.adapter.git.enums`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress/pull -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress/pull` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress/pull` all pass.",
    "interface": "Module `hscaffold.engine.orchestrator.run.progress.pull.source.source`:\n- `class PullRequestSource(ABC)`.\n- `@abstractmethod read(self) -> List[PullRequestLine]`: the line of each ticket's pull request. Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the host cannot be read.\n\nModule `hscaffold.engine.orchestrator.run.progress.pull.pull`:\n- `class PullRequestCounter`, constructor `__init__(self, logger: Optional[Logger] = None) -> None`.\n- `CONFLICT_TEXT: ClassVar[str] = \"PR #{number} of {ticket}: conflicts with {base}\"`.\n- `CHECKS_TEXT: ClassVar[str] = \"PR #{number} of {ticket}: {passed} passed, {failed} failed, {pending} pending\"`.\n- `count(self, ticket_id: str, request: PullRequest, conflicts: bool = False) -> PullRequestLine`: `number=request.number`, `base=request.base`. Each `request.checks` item whose `state` is `CheckState.SUCCESS` counts as passed, `CheckState.PENDING` as pending, and any other state as failed: FAILURE, and any state a host maps from cancelled or timed out. Logs the counts at DEBUG.\n- `text(self, line: PullRequestLine) -> str`: `CONFLICT_TEXT` when `line.conflicts`, whatever the counts, else `CHECKS_TEXT`.\n\nTypes:\n- `PullRequestLine` (`ticket_id`, `number`, `base`, `passed`, `failed`, `pending`, `conflicts`) is in `hscaffold.model.engine.orchestrator.run.progress.pull.line.line`.\n- `PullRequest` (`number`, `base`, `checks: List[CheckRun]`) is in `hscaffold.model.extension.adapter.git.pull.request.request`.\n- `CheckRun` (with its `state`) is in `hscaffold.model.extension.adapter.git.run.check.run`.\n- `CheckState` (FAILURE, PENDING, SUCCESS) is in `hscaffold.model.extension.adapter.git.enums`.",
    "wave": 3
  },
  {
    "id": "K30",
    "title": "Update the READMEs of the orchestrator models, model/core/config and conf/",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15",
      "K16",
      "K36"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/README.md",
      "src/hscaffold/model/engine/orchestrator/run/journal/README.md",
      "src/hscaffold/model/engine/orchestrator/run/progress/README.md",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update five READMEs (TKT-29, the `readme` skill):\n- `src/hscaffold/model/engine/orchestrator/README.md`: the new models `JournalEvent` and `JournalEventKind` with `RunJournal.events` (E-F5-03), `RunStatus` and `RunWatchState`, and `PullRequestLine`.\n- `src/hscaffold/model/engine/orchestrator/run/journal/README.md`: the new `event/` package (`JournalEvent`, `JournalEventKind` and their exceptions), `RunJournal.events`, `with_event`, `last_event` and `SERunJournalInvalidEvents`, and that a journal without events is written as before (E-F5-03).\n- `src/hscaffold/model/engine/orchestrator/run/progress/README.md`: the new `run/status/` package (`RunStatus`, `RunWatchState`, `is_over()`) and `pull/line/` package (`PullRequestLine`, with its counts and `conflicts`), and their exceptions (REQ-T06-29). Also the four new figures of `MachineReading` (`temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes`, `temp_total_bytes`), its thresholds `TEMP_FREE_INODES_PERCENT_MIN` and `TEMP_FREE_BYTES_PERCENT_MIN` (10 percent), its methods `temp_free_inodes_percent`, `temp_free_bytes_percent`, `temp_inodes_low` and `temp_bytes_low`, and their exceptions, written by K36: in the table of folders, the class diagram, the prose on how the machine is read and the table of fields (REQ-T06-08, the person's request of 2026-12-30).\n- `src/hscaffold/model/core/config/README.md`: the key `orchestrator.stall-after-s` (Proposed, default 1,200), beside `report-interval-s`.\n- `src/hscaffold/conf/README.md`: if `src/hscaffold/conf/app.yaml` now lists `orchestrator.stall-after-s` in the setup interview topic \"Orchestration of agents\", say so where the README describes that topic. Otherwise check the README still matches `app.yaml` and leave it as it is.\n\nKeep their shape and draw no code graph: no task touches `.graphify/`.\n\nSpecs: [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md). Write British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of `src/hscaffold/model/engine/orchestrator`, `src/hscaffold/model/engine/orchestrator/run/journal`, `src/hscaffold/model/engine/orchestrator/run/progress`, `src/hscaffold/model/core/config` and `src/hscaffold/conf`.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K37",
    "title": "Hold new agents while the temporary folder's volume is nearly full",
    "agent": "implementer",
    "depends_on": [
      "K33",
      "K36"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/limit/gate.py"
    ],
    "brief": "Make the limit gate hold a new agent's start, and log why, while the free inodes or the free bytes of the volume of the run's temporary folder are below 10 percent of that volume's (criterion 15). A running agent is never stopped for it.\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nSpecs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) (criterion 2), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- Read the thresholds and the `low` predicates from `MachineReading`, written by K36: define none in the gate and add no configuration key.\n- Keep the gate's docstring `Notes:` true: it only decides starts, and a figure that is not known never counts as over its limit.\n- Log with lazy arguments.\n- Every existing test of `tests/engine/orchestrator/limit`, `tests/module/ticket/run` and `tests/e2e/parity` must still pass.\n\nThe tests of K33 are in `tests/engine/orchestrator/limit/test_gate.py`.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.engine.orchestrator.limit.gate.LimitGate`. Its constructor and its signatures are unchanged.\n- `over_machine_limit(self) -> bool`: as now for the CPU and the memory, and also `True` when `reading.temp_inodes_low()` or `reading.temp_bytes_low()` of the meter's `MachineReading`: the free inodes or the free bytes of the volume of the run's temporary folder are known and below `MachineReading.TEMP_FREE_INODES_PERCENT_MIN` or `MachineReading.TEMP_FREE_BYTES_PERCENT_MIN` (10 percent).\n  - Each hold is logged at INFO with its figure and the threshold, with lazy arguments: `\"Free inodes of the temporary folder's volume at %.1f percent are below %s percent, so no agent starts.\"` and `\"Free space of the temporary folder's volume at %.1f percent is below %s percent, so no agent starts.\"`.\n  - A volume figure that is not known never counts as a hold, and is logged at DEBUG, since Windows never gives the inodes.\n  - Exactly at the threshold is no hold: only below it.\n- `startable(self, ready_tasks: int, running_agents: int) -> int` and `may_start(self, running_agents: int) -> bool` are unchanged, so a hold gives 0 starts and the starts resume once both figures are back at the threshold or above. The gate still has no method that stops a running agent.\n- The gate defines no threshold of its own and adds no key to `OrchestratorConfig` or `src/hscaffold/conf/app.yaml`.\n\nTypes:\n- `MachineMeter(cpu_reader=..., memory_reader=..., volume_reader=..., temp_folder=...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`. `volume_reader` is a `Callable[[Path], Tuple[int, int, int, int]]` giving `(free inodes, total inodes, free bytes, total bytes)`.\n- `MachineReading` (`temp_inodes_low()`, `temp_bytes_low()`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/limit tests/e2e/parity/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/limit` and `uv run mypy src/hscaffold/engine/orchestrator/limit` all pass.",
    "interface": "Changed `hscaffold.engine.orchestrator.limit.gate.LimitGate`. Its constructor and its signatures are unchanged.\n- `over_machine_limit(self) -> bool`: as now for the CPU and the memory, and also `True` when `reading.temp_inodes_low()` or `reading.temp_bytes_low()` of the meter's `MachineReading`: the free inodes or the free bytes of the volume of the run's temporary folder are known and below `MachineReading.TEMP_FREE_INODES_PERCENT_MIN` or `MachineReading.TEMP_FREE_BYTES_PERCENT_MIN` (10 percent).\n  - Each hold is logged at INFO with its figure and the threshold, with lazy arguments: `\"Free inodes of the temporary folder's volume at %.1f percent are below %s percent, so no agent starts.\"` and `\"Free space of the temporary folder's volume at %.1f percent is below %s percent, so no agent starts.\"`.\n  - A volume figure that is not known never counts as a hold, and is logged at DEBUG, since Windows never gives the inodes.\n  - Exactly at the threshold is no hold: only below it.\n- `startable(self, ready_tasks: int, running_agents: int) -> int` and `may_start(self, running_agents: int) -> bool` are unchanged, so a hold gives 0 starts and the starts resume once both figures are back at the threshold or above. The gate still has no method that stops a running agent.\n- The gate defines no threshold of its own and adds no key to `OrchestratorConfig` or `src/hscaffold/conf/app.yaml`.\n\nTypes:\n- `MachineMeter(cpu_reader=..., memory_reader=..., volume_reader=..., temp_folder=...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`. `volume_reader` is a `Callable[[Path], Tuple[int, int, int, int]]` giving `(free inodes, total inodes, free bytes, total bytes)`.\n- `MachineReading` (`temp_inodes_low()`, `temp_bytes_low()`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`.",
    "wave": 3
  },
  {
    "id": "K38",
    "title": "Show the temporary folder's free inodes and space on the machine line",
    "agent": "implementer",
    "depends_on": [
      "K34",
      "K36"
    ],
    "files": [
      "src/hscaffold/core/terminal/progress/report.py"
    ],
    "brief": "Make the machine line of the progress report show the temporary folder's free inodes and free space beside the CPU and RAM, marked with a warning while below the threshold (criterion 16). The live report and the one `hscaffold ticket status` prints once both use this printer.\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nSpecs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) (criterion 3), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- `core/` may not import `engine/`: read the thresholds from `MachineReading`, written by K36.\n- Keep the plain form free of escapes, returns and box drawing, and add the new texts under `Attributes:` if they become constants.\n- Update the docstring of `_machine` to name the new parts.\n- Every existing test of `tests/core/terminal`, `tests/engine/orchestrator/run/progress` and `tests/e2e/parity/progress` must still pass.\n\nThe tests of K34 are in `tests/core/terminal/progress/test_report.py`.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.core.terminal.progress.report.ProgressReportPrinter`. Its constructor and its public signatures are unchanged.\n- The private `_machine(self, report: ProgressReport) -> str` builds six parts joined by three spaces, in this order: agents, CPU, RAM (all three as now), the temporary folder's inodes, its space, and the integrated tasks (as now).\n- The inodes part, with `percent = report.machine.temp_free_inodes_percent()` and `minimum = MachineReading.TEMP_FREE_INODES_PERCENT_MIN`: `f\"Temp inodes {percent:.1f}% free (min {minimum:.0f}%)\"`, or `f\"Temp inodes not known (min {minimum:.0f}%)\"` when `percent` is `None`.\n- The space part, with `free = report.machine.temp_free_bytes`, `total = report.machine.temp_total_bytes` and `minimum = MachineReading.TEMP_FREE_BYTES_PERCENT_MIN`: `f\"Temp space {free / GIB_BYTES:.1f} of {total / GIB_BYTES:.1f} GB free (min {minimum:.0f}%)\"`, or `f\"Temp space not known (min {minimum:.0f}%)\"` when either is `None`.\n- While `report.machine.temp_inodes_low()` is `True`, the inodes part starts with the warning badge, `self.console.theme.badge(LineKind.WARNING, self.console.probe.is_plain())`, and one space. Likewise the space part while `report.machine.temp_bytes_low()` is `True`.\n- `lines(report)` and `print_report(report)` are unchanged otherwise: the plain form holds no escape, return or box drawing, and the report printed once by `hscaffold ticket status` is the same.\n\nTypes:\n- `MachineReading` (`temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes`, `temp_total_bytes`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `temp_inodes_low()`, `temp_bytes_low()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`. Each new figure is `Optional[int]`, `None` when not known.\n- `LineKind` is in `hscaffold.core.terminal.output.theme.enums`.",
    "done_when": "`uv run pytest tests/core/terminal/progress tests/engine/orchestrator/run/progress tests/e2e/parity/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/core/terminal/progress` and `uv run mypy src/hscaffold/core/terminal/progress` all pass.",
    "interface": "Changed `hscaffold.core.terminal.progress.report.ProgressReportPrinter`. Its constructor and its public signatures are unchanged.\n- The private `_machine(self, report: ProgressReport) -> str` builds six parts joined by three spaces, in this order: agents, CPU, RAM (all three as now), the temporary folder's inodes, its space, and the integrated tasks (as now).\n- The inodes part, with `percent = report.machine.temp_free_inodes_percent()` and `minimum = MachineReading.TEMP_FREE_INODES_PERCENT_MIN`: `f\"Temp inodes {percent:.1f}% free (min {minimum:.0f}%)\"`, or `f\"Temp inodes not known (min {minimum:.0f}%)\"` when `percent` is `None`.\n- The space part, with `free = report.machine.temp_free_bytes`, `total = report.machine.temp_total_bytes` and `minimum = MachineReading.TEMP_FREE_BYTES_PERCENT_MIN`: `f\"Temp space {free / GIB_BYTES:.1f} of {total / GIB_BYTES:.1f} GB free (min {minimum:.0f}%)\"`, or `f\"Temp space not known (min {minimum:.0f}%)\"` when either is `None`.\n- While `report.machine.temp_inodes_low()` is `True`, the inodes part starts with the warning badge, `self.console.theme.badge(LineKind.WARNING, self.console.probe.is_plain())`, and one space. Likewise the space part while `report.machine.temp_bytes_low()` is `True`.\n- `lines(report)` and `print_report(report)` are unchanged otherwise: the plain form holds no escape, return or box drawing, and the report printed once by `hscaffold ticket status` is the same.\n\nTypes:\n- `MachineReading` (`temp_free_inodes`, `temp_total_inodes`, `temp_free_bytes`, `temp_total_bytes`, `temp_free_inodes_percent()`, `temp_free_bytes_percent()`, `temp_inodes_low()`, `temp_bytes_low()`, `TEMP_FREE_INODES_PERCENT_MIN`, `TEMP_FREE_BYTES_PERCENT_MIN`) is in `hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading`. Each new figure is `Optional[int]`, `None` when not known.\n- `LineKind` is in `hscaffold.core.terminal.output.theme.enums`.",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Build JournalProgressSource, the progress source of a run's journal",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K16",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/progress/source/journal/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py"
    ],
    "brief": "Build `JournalProgressSource`, the first `ProgressSource` of the engine. It reads the journal of a run into the snapshot and evidence of the report of REQ-T06-06, and into the `RunStatus` of the watch (REQ-T06-29). The parity rows `TKT-9` and `.claude/scripts/reports/progress.py` find it missing.\n\nSpecs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [security](docs/specs/05-non-functional/security.md) (no secret in a report), [architecture](docs/technical/architecture.md).\n\nRules:\n- It reads only the journal and its files, and costs no model call.\n- Every read of a file goes through `ProgressEntryReader`, so that a file that disappears is left out with a warning and the rest is read.\n- **Evidence never sets `last_row_at`**, so that an agent inside a long tool call is never shown silent.\n- Turn a journal that is missing, unreadable or gone into `SEProgressSourceError`, logged at ERROR before the raise.\n\nThe tests of K07 are in `tests/engine/orchestrator/run/progress/source/journal/`. `tests/engine/orchestrator/run/progress/test_reporter.py` must still pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.progress.source.journal.journal`:\n- `class JournalProgressSource(ProgressSource)`. `ProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.source` and has `read() -> RunSnapshot` (abstract) and `evidence() -> Optional[RunEvidence]`.\n- `HANDED_OFF_TEXT: ClassVar[str] = \"{count} files handed off\"`.\n- `WAITING_TEXT: ClassVar[str] = \"waiting\"`.\n- Constructor `__init__(self, recorder: JournalRecorder, title: str, tasks: Sequence[PlanTask], waves: Sequence[Sequence[PlanTask]], config: Optional[OrchestratorConfig] = None, timeline: Optional[RunTimeline] = None, reader: Optional[ProgressEntryReader] = None, now: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. Attributes: `recorder`, `title`, `tasks`, `waves`, `config` (defaults to `OrchestratorConfig()`), `timeline` (defaults to `RunTimeline()`), `reader` (defaults to `ProgressEntryReader()`), `now` (defaults to the UTC clock), `logger`, and `merged: bool = False`, which the watch sets before each round.\n\n`read(self) -> RunSnapshot`:\n- `ticket_id=recorder.ticket`, `title`.\n- `wave`: the 1-based index of the first wave holding a task that is not integrated, the last wave when all are integrated. `waves=max(1, len(waves))`.\n- `elapsed_s`: from the earliest of the first LAUNCH or START event and the first task `started`, to `now()`, less `timeline.stopped_s`. `None` when no time is known.\n- `agents`: one `ProgressAgentLine` per task of the current wave that is not integrated, in plan order, with `agent=task.agent` and `tier=\"-\"`. A running task is RUNNING with `doing=task.title`. A failed task is FAILED with `doing=\"failed\"`. Any other task is WAITING with `doing=WAITING_TEXT`.\n- `result`: `HANDED_OFF_TEXT` with the count of `diff --git` lines of the task's patch, read through `reader.text`. The `handoff` path is resolved against `recorder.location().parent` when relative. `-` when there is no patch or it is gone.\n- `integrated=len(journal.integrated_ids())`, `tasks=len(journal.tasks)`.\n- Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the journal is missing, unreadable or gone.\n\n`evidence(self) -> RunEvidence`:\n- `live` is `True` exactly when `status().state` is LIVE or STALLED.\n- `agents`: one `AgentEvidence(task_id, failed=task state is failed)` per line, with `last_row_at` left `None`.\n- Raises `SEProgressSourceError` as `read` does.\n\n`status(self) -> RunStatus`: `timeline.state(journal, reader.modified_at(recorder.location()), now(), config.stall_after_s, self.merged)`. Raises `SEProgressSourceError` as `read` does.\n\nTypes:\n- `JournalRecorder` (`ticket`, `location()`, `journal()`, `events()`) is in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `PlanTask` (`id`, `title`, `agent`) is in `hscaffold.model.engine.orchestrator.run.graph.task.task`.\n- `OrchestratorConfig.stall_after_s: int = 1200`.\n- `RunTimeline.state(journal, changed_at, now, stall_after_s, merged=False) -> RunStatus` and `RunTimeline.stopped_s(journal, now) -> float` are in `hscaffold.engine.orchestrator.run.progress.timeline.timeline`.\n- `ProgressEntryReader` (`read`, `folders`, `text`, `modified_at`) is in `hscaffold.engine.orchestrator.run.progress.entry.entry`.\n- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress/source` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress/source` all pass.",
    "interface": "Module `hscaffold.engine.orchestrator.run.progress.source.journal.journal`:\n- `class JournalProgressSource(ProgressSource)`. `ProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.source` and has `read() -> RunSnapshot` (abstract) and `evidence() -> Optional[RunEvidence]`.\n- `HANDED_OFF_TEXT: ClassVar[str] = \"{count} files handed off\"`.\n- `WAITING_TEXT: ClassVar[str] = \"waiting\"`.\n- Constructor `__init__(self, recorder: JournalRecorder, title: str, tasks: Sequence[PlanTask], waves: Sequence[Sequence[PlanTask]], config: Optional[OrchestratorConfig] = None, timeline: Optional[RunTimeline] = None, reader: Optional[ProgressEntryReader] = None, now: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. Attributes: `recorder`, `title`, `tasks`, `waves`, `config` (defaults to `OrchestratorConfig()`), `timeline` (defaults to `RunTimeline()`), `reader` (defaults to `ProgressEntryReader()`), `now` (defaults to the UTC clock), `logger`, and `merged: bool = False`, which the watch sets before each round.\n\n`read(self) -> RunSnapshot`:\n- `ticket_id=recorder.ticket`, `title`.\n- `wave`: the 1-based index of the first wave holding a task that is not integrated, the last wave when all are integrated. `waves=max(1, len(waves))`.\n- `elapsed_s`: from the earliest of the first LAUNCH or START event and the first task `started`, to `now()`, less `timeline.stopped_s`. `None` when no time is known.\n- `agents`: one `ProgressAgentLine` per task of the current wave that is not integrated, in plan order, with `agent=task.agent` and `tier=\"-\"`. A running task is RUNNING with `doing=task.title`. A failed task is FAILED with `doing=\"failed\"`. Any other task is WAITING with `doing=WAITING_TEXT`.\n- `result`: `HANDED_OFF_TEXT` with the count of `diff --git` lines of the task's patch, read through `reader.text`. The `handoff` path is resolved against `recorder.location().parent` when relative. `-` when there is no patch or it is gone.\n- `integrated=len(journal.integrated_ids())`, `tasks=len(journal.tasks)`.\n- Raises `SEProgressSourceError` (from `hscaffold.engine.orchestrator.run.progress.exception`) when the journal is missing, unreadable or gone.\n\n`evidence(self) -> RunEvidence`:\n- `live` is `True` exactly when `status().state` is LIVE or STALLED.\n- `agents`: one `AgentEvidence(task_id, failed=task state is failed)` per line, with `last_row_at` left `None`.\n- Raises `SEProgressSourceError` as `read` does.\n\n`status(self) -> RunStatus`: `timeline.state(journal, reader.modified_at(recorder.location()), now(), config.stall_after_s, self.merged)`. Raises `SEProgressSourceError` as `read` does.\n\nTypes:\n- `JournalRecorder` (`ticket`, `location()`, `journal()`, `events()`) is in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `PlanTask` (`id`, `title`, `agent`) is in `hscaffold.model.engine.orchestrator.run.graph.task.task`.\n- `OrchestratorConfig.stall_after_s: int = 1200`.\n- `RunTimeline.state(journal, changed_at, now, stall_after_s, merged=False) -> RunStatus` and `RunTimeline.stopped_s(journal, now) -> float` are in `hscaffold.engine.orchestrator.run.progress.timeline.timeline`.\n- `ProgressEntryReader` (`read`, `folders`, `text`, `modified_at`) is in `hscaffold.engine.orchestrator.run.progress.entry.entry`.\n- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.",
    "wave": 4
  },
  {
    "id": "K25",
    "title": "Record the launch and end events of a ticket run",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/run.py"
    ],
    "brief": "Make `TicketRun` write a LAUNCH event with its session's pid when it initialises, and an END event when it closes. Then a resume after a hand stop reads as running (REQ-T06-29 criterion 2), and a run whose session died, with no END, reads as stopped (criterion 3).\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- Change only what the interface says.\n- `close` must stay safe after a failed or partial `initialize`, and never raise for the END event.\n- Log with lazy arguments and `type(error).__name__`.\n\nThe tests of K12 are in `tests/module/ticket/run/test_journal_event.py`. Every existing test of `tests/module/ticket/run` must still pass.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.module.ticket.run.run.TicketRun`, an AsyncRunnable built by `TicketRunFactory`. Its constructor and public signatures are unchanged.\n\n- `initialize()`: right after the journal is begun or adopted, it calls `self.recorder.record_event(JournalEventKind.LAUNCH, by=\"engine\", pid=os.getpid())`.\n- `close()`: when `self.recorder` was built and `self.recorder.exists()`, it calls `self.recorder.record_event(JournalEventKind.END, by=\"engine\")`. A `SEJournalError` from it is logged at WARNING with `type(error).__name__` and never raised. `close` stays safe after a failed or partial `initialize`.\n\nTypes:\n- `JournalRecorder.record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal` and `JournalRecorder.events(self) -> List[JournalEvent]` are in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.\n- The journal errors come from `hscaffold.engine.orchestrator.run.journal.exception`. Use their common base, as the run already does for its other journal errors.",
    "done_when": "`uv run pytest tests/module/ticket/run -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/run` and `uv run mypy src/hscaffold/module/ticket/run` all pass.",
    "interface": "Changed `hscaffold.module.ticket.run.run.TicketRun`, an AsyncRunnable built by `TicketRunFactory`. Its constructor and public signatures are unchanged.\n\n- `initialize()`: right after the journal is begun or adopted, it calls `self.recorder.record_event(JournalEventKind.LAUNCH, by=\"engine\", pid=os.getpid())`.\n- `close()`: when `self.recorder` was built and `self.recorder.exists()`, it calls `self.recorder.record_event(JournalEventKind.END, by=\"engine\")`. A `SEJournalError` from it is logged at WARNING with `type(error).__name__` and never raised. `close` stays safe after a failed or partial `initialize`.\n\nTypes:\n- `JournalRecorder.record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None) -> RunJournal` and `JournalRecorder.events(self) -> List[JournalEvent]` are in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `JournalEventKind` (END, LAUNCH, START, STOP) is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `JournalEvent` (`time`, `kind`, `by`, `reason`, `pid`) is in `hscaffold.model.engine.orchestrator.run.journal.event.event`.\n- The journal errors come from `hscaffold.engine.orchestrator.run.journal.exception`. Use their common base, as the run already does for its other journal errors.",
    "wave": 4
  },
  {
    "id": "K40",
    "title": "Write the temporary folder's volume into REQ-T06-06 and REQ-T06-08, and the README of core/terminal",
    "agent": "doc-writer",
    "depends_on": [
      "K36",
      "K37",
      "K38"
    ],
    "files": [
      "docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md",
      "docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md",
      "src/hscaffold/core/terminal/README.md"
    ],
    "brief": "Keep the specifications up to date with the person's request of 2026-12-30, and the README of `core/terminal`.\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nWrite the added text plainly, with the date 2026-12-30, the person's request as its source and the numbers above as its reason. **Change nothing else in the two pages**: add, never rewrite. British English, no em dash, one sentence per idea.\n\n- `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md`: add one paragraph at the end of its Why section, dated 2026-12-30, saying that the report also shows the free inodes and the free space of the volume that holds the run's temporary folder, at the person's request, and why (the numbers above). Add one acceptance criterion after the last: given the machine line, when a report is printed, then it also shows that volume's free inodes and free space, each marked with a warning while below 10 percent of the volume's, and `not known` when the system cannot tell (linking [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) as criterion 3 does).\n- `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md`: add one paragraph at the end of its Why section, dated 2026-12-30, saying that the orchestrator also holds new agents while the volume of the run's temporary folder is nearly full, at the person's request, and why (the numbers above). Add one acceptance criterion after the last: given the free inodes or the free bytes of the volume that holds the run's temporary folder below 10 percent of that volume's, when a task is ready, then no new agent starts and the engine logs why, a running agent is never stopped for it, and figures the system cannot give (the inodes on Windows) never hold a start. The threshold is a constant of the engine, not a key of the configuration.\n- `src/hscaffold/core/terminal/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`): where it describes the machine line of `ProgressReportPrinter`, name the temporary folder's free inodes and free space and their warning. Keep its shape and draw no code graph: no task touches `.graphify/`.\n\nSpecs: [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/terminal` prints nothing, and `git diff` of the two specification pages shows only added lines.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "Build ProgressWatch and ProgressWatchFactory",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K16",
      "K20",
      "K21"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/progress/watch/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/watch/watch.py",
      "src/hscaffold/engine/orchestrator/run/progress/watch/factory/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/watch/factory/factory.py",
      "src/hscaffold/engine/orchestrator/run/progress/exception/progress_errors.py",
      "src/hscaffold/engine/orchestrator/run/progress/exception/__init__.py"
    ],
    "brief": "Build `ProgressWatch`, an AsyncRunnable built only by `ProgressWatchFactory`, and its two errors. The watch prints the report of each run every `report_interval_s` and follows each run until it really ends. It never ends while a run is live or stalled. It says when a run is stalled, prints the pull-request lines, then one last report, and leaves 0, or 1 when a run failed.\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) and its Measure (0 healthy runs whose watch ends before them, 0 reports cut short), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- AGENT.md, Lifecycle and factories: exactly `initialize`, `run` and `close`, no arguments, results read from attributes.\n- The watch is built only in `factory/`.\n- The async methods come after the sync ones in each banner section.\n- Log at ERROR before each raise. Log a degraded source at WARNING with `type(error).__name__`.\n\nThe tests of K09 are in `tests/engine/orchestrator/run/progress/watch/` and `tests/engine/orchestrator/run/progress/exception/`.\n\nInterface (the tests and the code meet on it): Errors, in `hscaffold.engine.orchestrator.run.progress.exception` (file `progress_errors.py`, re-exported in a sorted `__all__`):\n- New `SEProgressWatchError(SEProgressError)`, \"Base class for every error raised while watching runs.\"\n- New `SEProgressWatchInvalid(SEProgressWatchError)`, \"Raised when the watch is given reporters and sources that do not match.\"\n- `SEProgressError` and `SEProgressSourceError` are unchanged.\n\nModule `hscaffold.engine.orchestrator.run.progress.watch.watch`:\n- `class ProgressWatch(AsyncRunnable)`. `AsyncRunnable` is in `hscaffold.core.runnable.asynchronous`.\n- `STALLED_TEXT: ClassVar[str] = \"Run {ticket} is stalled: its journal has not changed for {minutes} minutes and no agent of it works.\"`.\n- `OVER_TEXT: ClassVar[str] = \"Every run has ended, been stopped or been merged.\"`.\n- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, counter: Optional[PullRequestCounter] = None, logger: Optional[Logger] = None) -> None`. `reporters[i]` reports `sources[i]`. `config` defaults to `OrchestratorConfig()`, `sleep` to `asyncio.sleep` and `counter` to `PullRequestCounter()`.\n- Result attributes: `exit_code: ExitCode = ExitCode.SUCCESS`, `rounds: int = 0`, `statuses: List[RunStatus] = []`.\n\n`async initialize(self) -> None`: raises `SEProgressWatchInvalid` when `len(reporters) != len(sources)`, after logging at ERROR. Then calls `arm()` on each reporter.\n\n`async run(self) -> None` loops on rounds. Each round:\n1. Read the merged ids, `await merged()`, or an empty set.\n2. For each source: set `source.merged = source.recorder.ticket in ids`, then read `source.status()`. A `SEProgressSourceError` logs a WARNING, and that run counts as over and is not reported.\n3. Print a report for each run left with `reporter.report_now()`.\n4. Print `counter.text(line)` through `console.write` for each line of `pulls.read()`. A `SEProgressSourceError` from it logs a WARNING and leaves the section out.\n5. Print `STALLED_TEXT` for each STALLED status, with the minutes from `silent_s`.\n6. Set `statuses` and add 1 to `rounds`.\n7. When every run is over (`RunStatus.is_over()`, or left out): print `OVER_TEXT`, set `exit_code` to `ExitCode.FAILURE` when a status is FAILED, else `ExitCode.SUCCESS`, and return.\n8. Otherwise `await sleep(config.report_interval_s)`.\n\n**It never ends while a run is LIVE or STALLED.**\n\n`async close(self) -> None`: releases nothing and logs at DEBUG. It is safe after a failed `initialize`.\n\nModule `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`:\n- `class ProgressWatchFactory(RunnableFactory[ProgressWatch])`. `RunnableFactory` is in `hscaffold.core.runnable.factory.factory`.\n- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, logger: Optional[Logger] = None) -> None`.\n- `create(self) -> ProgressWatch`: a new watch built with those inputs.\n\nTypes:\n- `ProgressReporter` (`arm()`, `report_now() -> ProgressReport`) is in `hscaffold.engine.orchestrator.run.progress.progress`.\n- `JournalProgressSource` (`recorder`, `merged`, `status() -> RunStatus`) is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.\n- `PullRequestSource.read() -> List[PullRequestLine]` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.\n- `PullRequestCounter.text(line) -> str` is in `hscaffold.engine.orchestrator.run.progress.pull.pull`.\n- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.\n- `ExitCode` is in `hscaffold.core.exception.enums`.\n- `TerminalConsole.write(text: str)` is in `hscaffold.core.terminal.output.console.console`.\n- `OrchestratorConfig.report_interval_s` is in `hscaffold.model.core.config.orchestrator.config`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold/engine/orchestrator/run/progress` all pass.",
    "interface": "Errors, in `hscaffold.engine.orchestrator.run.progress.exception` (file `progress_errors.py`, re-exported in a sorted `__all__`):\n- New `SEProgressWatchError(SEProgressError)`, \"Base class for every error raised while watching runs.\"\n- New `SEProgressWatchInvalid(SEProgressWatchError)`, \"Raised when the watch is given reporters and sources that do not match.\"\n- `SEProgressError` and `SEProgressSourceError` are unchanged.\n\nModule `hscaffold.engine.orchestrator.run.progress.watch.watch`:\n- `class ProgressWatch(AsyncRunnable)`. `AsyncRunnable` is in `hscaffold.core.runnable.asynchronous`.\n- `STALLED_TEXT: ClassVar[str] = \"Run {ticket} is stalled: its journal has not changed for {minutes} minutes and no agent of it works.\"`.\n- `OVER_TEXT: ClassVar[str] = \"Every run has ended, been stopped or been merged.\"`.\n- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, counter: Optional[PullRequestCounter] = None, logger: Optional[Logger] = None) -> None`. `reporters[i]` reports `sources[i]`. `config` defaults to `OrchestratorConfig()`, `sleep` to `asyncio.sleep` and `counter` to `PullRequestCounter()`.\n- Result attributes: `exit_code: ExitCode = ExitCode.SUCCESS`, `rounds: int = 0`, `statuses: List[RunStatus] = []`.\n\n`async initialize(self) -> None`: raises `SEProgressWatchInvalid` when `len(reporters) != len(sources)`, after logging at ERROR. Then calls `arm()` on each reporter.\n\n`async run(self) -> None` loops on rounds. Each round:\n1. Read the merged ids, `await merged()`, or an empty set.\n2. For each source: set `source.merged = source.recorder.ticket in ids`, then read `source.status()`. A `SEProgressSourceError` logs a WARNING, and that run counts as over and is not reported.\n3. Print a report for each run left with `reporter.report_now()`.\n4. Print `counter.text(line)` through `console.write` for each line of `pulls.read()`. A `SEProgressSourceError` from it logs a WARNING and leaves the section out.\n5. Print `STALLED_TEXT` for each STALLED status, with the minutes from `silent_s`.\n6. Set `statuses` and add 1 to `rounds`.\n7. When every run is over (`RunStatus.is_over()`, or left out): print `OVER_TEXT`, set `exit_code` to `ExitCode.FAILURE` when a status is FAILED, else `ExitCode.SUCCESS`, and return.\n8. Otherwise `await sleep(config.report_interval_s)`.\n\n**It never ends while a run is LIVE or STALLED.**\n\n`async close(self) -> None`: releases nothing and logs at DEBUG. It is safe after a failed `initialize`.\n\nModule `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`:\n- `class ProgressWatchFactory(RunnableFactory[ProgressWatch])`. `RunnableFactory` is in `hscaffold.core.runnable.factory.factory`.\n- Constructor `__init__(self, reporters: Sequence[ProgressReporter], sources: Sequence[JournalProgressSource], console: TerminalConsole, pulls: Optional[PullRequestSource] = None, merged: Optional[Callable[[], Awaitable[Set[str]]]] = None, config: Optional[OrchestratorConfig] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, logger: Optional[Logger] = None) -> None`.\n- `create(self) -> ProgressWatch`: a new watch built with those inputs.\n\nTypes:\n- `ProgressReporter` (`arm()`, `report_now() -> ProgressReport`) is in `hscaffold.engine.orchestrator.run.progress.progress`.\n- `JournalProgressSource` (`recorder`, `merged`, `status() -> RunStatus`) is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.\n- `PullRequestSource.read() -> List[PullRequestLine]` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.\n- `PullRequestCounter.text(line) -> str` is in `hscaffold.engine.orchestrator.run.progress.pull.pull`.\n- `RunStatus` and `RunWatchState` are in `hscaffold.model.engine.orchestrator.run.progress.run.status`.\n- `ExitCode` is in `hscaffold.core.exception.enums`.\n- `TerminalConsole.write(text: str)` is in `hscaffold.core.terminal.output.console.console`.\n- `OrchestratorConfig.report_interval_s` is in `hscaffold.model.core.config.orchestrator.config`.",
    "wave": 5
  },
  {
    "id": "K24",
    "title": "Build TicketStatus: the status once, the watch and the hand stop",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K17",
      "K22"
    ],
    "files": [
      "src/hscaffold/module/ticket/progress/status/__init__.py",
      "src/hscaffold/module/ticket/progress/status/status.py",
      "src/hscaffold/module/ticket/progress/exception/__init__.py",
      "src/hscaffold/module/ticket/progress/exception/ticket_progress_errors.py"
    ],
    "brief": "Build `TicketStatus`, the flow of `hscaffold ticket status`.\n\n- It prints once, for runs started in another terminal, the same report as the one printed during the run (UC-F5-10 alternative flow 3, REQ-T06-06).\n- With `watch` it runs the `ProgressWatch` (REQ-T06-29 criterion 7).\n- With `stopped` and `run` it records the hand stop in the journal and in `PROGRESS.md`, then reports that run (REQ-T06-13, criterion 10).\n\nSpecs: [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [S-F5-01](docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [security](docs/specs/05-non-functional/security.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- Find the Git common folder that holds `hscaffold/<ID>/state.json` the way `TicketRun` does in `src/hscaffold/module/ticket/run/run.py`, through `HandoffFile` or `git rev-parse --git-common-dir`, in a private helper.\n- A journal that vanishes is left out with a warning (`ProgressEntryReader`).\n- The watch is built only through `ProgressWatchFactory`.\n- Never log the reason or ticket text.\n- Async methods come after the sync ones.\n\nThe tests of K11 are in `tests/module/ticket/progress/status/` and `tests/module/ticket/progress/exception/`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.progress.status.status`:\n- `class TicketStatus(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id)`, `harness() -> HarnessConfig` and `ticket_id(text) -> str`.\n- `STOPPED_EVENT: ClassVar[str] = \"Run stopped by hand: {reason}\"`.\n- `NO_REASON: ClassVar[str] = \"no reason given\"`.\n- `NO_RUN_TEXT: ClassVar[str] = \"No run has a journal.\"`.\n- `USAGE_TEXT: ClassVar[str] = \"Give --run with --stopped, and --run only with --stopped.\"`.\n- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, meter: Optional[MachineMeter] = None, pulls: Optional[PullRequestSource] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `meter` defaults to `MachineMeter()`. `pulls` stays `None`, so no pull-request section, unless one is given. `sleep` defaults to `asyncio.sleep` and `clock` to the UTC clock.\n\n`record_stop(self, ticket_id: str, reason: Optional[str]) -> None`:\n- Calls `JournalRecorder(<git common folder>, ticket_id, clock=clock).record_event(JournalEventKind.STOP, by=\"person\", reason=reason)`.\n- Adds `STOPPED_EVENT`, with the reason or `NO_REASON`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.\n- Raises `SETicketProgressNoJournal` when the ticket has no journal.\n- Never logs the reason.\n\n`sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]`:\n- One source per ticket ID of `refs`, each checked by `ticket_id()`. With no refs, one per journal folder of `<git common folder>/hscaffold/`, listed through `ProgressEntryReader.folders` and sorted.\n- A ticket with no journal, or whose journal vanishes, is left out with a warning.\n- Each source has the ticket's title (the text after `<ID>: ` on the first line of `TICKET.md`, the ID when absent), the plan tasks and waves of `TicketPlanFile`, and `harness().orchestrator`.\n\n`async status(self, refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode`:\n- `stopped` without `run`, or `run` without `stopped`: prints `USAGE_TEXT` and returns `ExitCode.USAGE`.\n- `stopped`: calls `record_stop(run, reason)` and reports that run. A `SETicketProgressError` prints its message and returns `ExitCode.FAILURE`.\n- No source: prints `NO_RUN_TEXT` and returns SUCCESS.\n- Not `watch`: one `ProgressReporter(source, meter, ProgressReportPrinter(console), config).report_now()` per source, then SUCCESS.\n- `watch`: `ProgressWatchFactory(reporters, sources, console, pulls, DoneTickets(root).merged, config, sleep).create()`, then `await watch.execute()`, and returns `watch.exit_code`.\n\nPackage `hscaffold.module.ticket.progress.exception` (file `ticket_progress_errors.py`, sorted `__all__`):\n- `SETicketProgressError(SETicketError)`, \"Base class for every error raised while reporting the progress of a ticket.\" `SETicketError` is the base the module's ticket errors use, as `SETicketTimingError` does.\n- `SETicketProgressNoJournal(SETicketProgressError)`, \"Raised when a stop is recorded for a ticket that has no journal.\"\n- Each takes `(message: str, action: str)`.\n\nTypes:\n- `JournalProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.\n- `ProgressWatchFactory` (`create() -> ProgressWatch`, `exit_code`) is in `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`.\n- `ProgressReporter` is in `hscaffold.engine.orchestrator.run.progress.progress`.\n- `ProgressReportPrinter` is in `hscaffold.core.terminal.progress.report`.\n- `MachineMeter` is in `hscaffold.engine.orchestrator.limit.machine.meter`.\n- `PullRequestSource` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.\n- `JournalRecorder.record_event(kind, by, reason, pid) -> RunJournal` is in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `JournalEventKind` is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `DoneTickets(root).merged() -> Set[str]` (async) is in `hscaffold.module.ticket.start.rule.done.done`.\n- `TicketPlanFile(folder).tasks()` and `.waves()` are in `hscaffold.module.ticket.plan.document.document`.\n- `TicketProgressFile` is in `hscaffold.module.ticket.progress.progress`.",
    "done_when": "`uv run pytest tests/module/ticket/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/progress` and `uv run mypy src/hscaffold/module/ticket/progress` all pass.",
    "interface": "Module `hscaffold.module.ticket.progress.status.status`:\n- `class TicketStatus(TicketFlow)`. `TicketFlow` is in `hscaffold.module.ticket.flow` and has `root`, `console`, `folder(ticket_id)`, `harness() -> HarnessConfig` and `ticket_id(text) -> str`.\n- `STOPPED_EVENT: ClassVar[str] = \"Run stopped by hand: {reason}\"`.\n- `NO_REASON: ClassVar[str] = \"no reason given\"`.\n- `NO_RUN_TEXT: ClassVar[str] = \"No run has a journal.\"`.\n- `USAGE_TEXT: ClassVar[str] = \"Give --run with --stopped, and --run only with --stopped.\"`.\n- Constructor `__init__(self, root: Path, console: Optional[TerminalConsole] = None, meter: Optional[MachineMeter] = None, pulls: Optional[PullRequestSource] = None, sleep: Optional[Callable[[float], Awaitable[None]]] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None`. `meter` defaults to `MachineMeter()`. `pulls` stays `None`, so no pull-request section, unless one is given. `sleep` defaults to `asyncio.sleep` and `clock` to the UTC clock.\n\n`record_stop(self, ticket_id: str, reason: Optional[str]) -> None`:\n- Calls `JournalRecorder(<git common folder>, ticket_id, clock=clock).record_event(JournalEventKind.STOP, by=\"person\", reason=reason)`.\n- Adds `STOPPED_EVENT`, with the reason or `NO_REASON`, to the ticket's `PROGRESS.md` through `TicketProgressFile.add_event`.\n- Raises `SETicketProgressNoJournal` when the ticket has no journal.\n- Never logs the reason.\n\n`sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]`:\n- One source per ticket ID of `refs`, each checked by `ticket_id()`. With no refs, one per journal folder of `<git common folder>/hscaffold/`, listed through `ProgressEntryReader.folders` and sorted.\n- A ticket with no journal, or whose journal vanishes, is left out with a warning.\n- Each source has the ticket's title (the text after `<ID>: ` on the first line of `TICKET.md`, the ID when absent), the plan tasks and waves of `TicketPlanFile`, and `harness().orchestrator`.\n\n`async status(self, refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode`:\n- `stopped` without `run`, or `run` without `stopped`: prints `USAGE_TEXT` and returns `ExitCode.USAGE`.\n- `stopped`: calls `record_stop(run, reason)` and reports that run. A `SETicketProgressError` prints its message and returns `ExitCode.FAILURE`.\n- No source: prints `NO_RUN_TEXT` and returns SUCCESS.\n- Not `watch`: one `ProgressReporter(source, meter, ProgressReportPrinter(console), config).report_now()` per source, then SUCCESS.\n- `watch`: `ProgressWatchFactory(reporters, sources, console, pulls, DoneTickets(root).merged, config, sleep).create()`, then `await watch.execute()`, and returns `watch.exit_code`.\n\nPackage `hscaffold.module.ticket.progress.exception` (file `ticket_progress_errors.py`, sorted `__all__`):\n- `SETicketProgressError(SETicketError)`, \"Base class for every error raised while reporting the progress of a ticket.\" `SETicketError` is the base the module's ticket errors use, as `SETicketTimingError` does.\n- `SETicketProgressNoJournal(SETicketProgressError)`, \"Raised when a stop is recorded for a ticket that has no journal.\"\n- Each takes `(message: str, action: str)`.\n\nTypes:\n- `JournalProgressSource` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`.\n- `ProgressWatchFactory` (`create() -> ProgressWatch`, `exit_code`) is in `hscaffold.engine.orchestrator.run.progress.watch.factory.factory`.\n- `ProgressReporter` is in `hscaffold.engine.orchestrator.run.progress.progress`.\n- `ProgressReportPrinter` is in `hscaffold.core.terminal.progress.report`.\n- `MachineMeter` is in `hscaffold.engine.orchestrator.limit.machine.meter`.\n- `PullRequestSource` is in `hscaffold.engine.orchestrator.run.progress.pull.source.source`.\n- `JournalRecorder.record_event(kind, by, reason, pid) -> RunJournal` is in `hscaffold.engine.orchestrator.run.journal.journal`.\n- `JournalEventKind` is in `hscaffold.model.engine.orchestrator.run.journal.event.enums`.\n- `DoneTickets(root).merged() -> Set[str]` (async) is in `hscaffold.module.ticket.start.rule.done.done`.\n- `TicketPlanFile(folder).tasks()` and `.waves()` are in `hscaffold.module.ticket.plan.document.document`.\n- `TicketProgressFile` is in `hscaffold.module.ticket.progress.progress`.",
    "wave": 6
  },
  {
    "id": "K28",
    "title": "Update the README of engine/orchestrator",
    "agent": "doc-writer",
    "depends_on": [
      "K17",
      "K22",
      "K36",
      "K37"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md"
    ],
    "brief": "Update `src/hscaffold/engine/orchestrator/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`) with what T9.54 adds:\n- `JournalRecorder.record_event` and the events of the journal;\n- `ProgressEntryReader`, which leaves out an entry that disappears;\n- `SessionProbe`;\n- `RunTimeline`, which tells live, stalled, stopped, ended, failed and merged apart;\n- `JournalProgressSource`;\n- `PullRequestCounter` and `PullRequestSource`;\n- `ProgressWatch` and its factory;\n- `MachineMeter`, which also reads the free and total inodes and bytes of the volume of the run's temporary folder through an injectable `volume_reader` (`os.statvfs`, `None` where the system cannot tell, as on Windows), and `LimitGate`, which holds a new agent's start, and logs why, while that volume's free inodes or free bytes are below 10 percent, and never stops a running agent (K36 and K37, REQ-T06-08, the person's request of 2026-12-30).\n\nWrite the prose on how the watch follows a run until it really ends, and extend the Mermaid diagram with the watch's loop. Keep the shape of the root README and draw no code graph: no task touches `.graphify/`.\n\nSpecs: [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md). Write British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K26",
    "title": "Add the ticket review and ticket status sub-commands",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K23",
      "K24"
    ],
    "files": [
      "src/hscaffold/command/ticket/ticket.py"
    ],
    "brief": "Add two sub-commands to `TicketCommand`: `review <ID> --start|--end`, which calls `TicketReviewTimer`, and `status [REFS] [--watch] [--stopped --run <ID> --reason <text>]`, which calls `TicketStatus`. The command class holds no logic and only calls the modules (layout rule, AGENT.md \"Reversed\").\n\nSpecs: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [repository layout](docs/specs/03-technical/repository-layout.md).\n\nRules:\n- No `if`, `or`, loop, `try`, `with` or comprehension in the command: `TicketStatus.status` takes the optional `refs` as it comes.\n- Update the class docstring's Attributes with the new ClassVars.\n\nThe tests of K13 are in `tests/command/ticket/ticket/` and `tests/e2e/parity/progress/test_report.py`. Every test of `tests/command/ticket` must still pass.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand)`. It holds no logic: no branch, loop, `try`, `with` or comprehension.\n\nNew ClassVars:\n- `REVIEW_HELP: ClassVar[str] = \"Time the person's code review of a ticket, with --start then --end.\"`\n- `STATUS_HELP: ClassVar[str] = \"Print the progress report of the runs once, or watch them until they end.\"`\n- `START_HELP: ClassVar[str] = \"Start the review timer.\"`\n- `END_HELP: ClassVar[str] = \"Stop the review timer and write the review time in PROGRESS.md.\"`\n- `WATCH_HELP: ClassVar[str] = \"Print the report every interval until every run has ended, been stopped or been merged.\"`\n- `STOPPED_HELP: ClassVar[str] = \"Record that the run given by --run was stopped by hand.\"`\n- `RUN_OPTION_HELP: ClassVar[str] = \"Id of the ticket whose run was stopped by hand.\"`\n- `REASON_HELP: ClassVar[str] = \"Why the run was stopped by hand.\"`\n\n`register(self, app: typer.Typer) -> None` also adds `group.command(name=\"review\", help=REVIEW_HELP)(self.review_ticket)` and `group.command(name=\"status\", help=STATUS_HELP)(self.status_tickets)`.\n\n`review_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)], start: Annotated[bool, typer.Option(\"--start\", help=TicketCommand.START_HELP)] = False, end: Annotated[bool, typer.Option(\"--end\", help=TicketCommand.END_HELP)] = False) -> None`. Its body is `code = asyncio.run(TicketReviewTimer(self._roots().project).time(ticket_id, start, end))`, then `self._leave(ctx, code)`.\n\n`status_tickets(self, ctx: typer.Context, refs: Annotated[Optional[List[str]], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)] = None, watch: Annotated[bool, typer.Option(\"--watch\", help=TicketCommand.WATCH_HELP)] = False, stopped: Annotated[bool, typer.Option(\"--stopped\", help=TicketCommand.STOPPED_HELP)] = False, run: Annotated[Optional[str], typer.Option(\"--run\", help=TicketCommand.RUN_OPTION_HELP)] = None, reason: Annotated[Optional[str], typer.Option(\"--reason\", help=TicketCommand.REASON_HELP)] = None) -> None`. Its body is `code = asyncio.run(TicketStatus(self._roots().project).status(refs, watch, stopped, run, reason))`, then `self._leave(ctx, code)`.\n\nCalled modules:\n- `TicketReviewTimer(root).time(ticket_id: str, start: bool, end: bool) -> ExitCode` (async) is in `hscaffold.module.ticket.timing.review.review`. It returns SUCCESS, USAGE when not exactly one flag is given, and FAILURE on a timing error.\n- `TicketStatus(root).status(refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode` (async) is in `hscaffold.module.ticket.progress.status.status`. With no journal it prints `No run has a journal.` and returns SUCCESS. `--stopped` without `--run` returns USAGE.\n- `JournalProgressSource(ProgressSource)` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`. It is imported through `TicketStatus`, so `ProgressSource.__subclasses__()` holds it once the application is built.",
    "done_when": "`uv run pytest tests/command/ticket tests/e2e/parity/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command/ticket` and `uv run mypy src/hscaffold/command/ticket` all pass.",
    "interface": "Changed `hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand)`. It holds no logic: no branch, loop, `try`, `with` or comprehension.\n\nNew ClassVars:\n- `REVIEW_HELP: ClassVar[str] = \"Time the person's code review of a ticket, with --start then --end.\"`\n- `STATUS_HELP: ClassVar[str] = \"Print the progress report of the runs once, or watch them until they end.\"`\n- `START_HELP: ClassVar[str] = \"Start the review timer.\"`\n- `END_HELP: ClassVar[str] = \"Stop the review timer and write the review time in PROGRESS.md.\"`\n- `WATCH_HELP: ClassVar[str] = \"Print the report every interval until every run has ended, been stopped or been merged.\"`\n- `STOPPED_HELP: ClassVar[str] = \"Record that the run given by --run was stopped by hand.\"`\n- `RUN_OPTION_HELP: ClassVar[str] = \"Id of the ticket whose run was stopped by hand.\"`\n- `REASON_HELP: ClassVar[str] = \"Why the run was stopped by hand.\"`\n\n`register(self, app: typer.Typer) -> None` also adds `group.command(name=\"review\", help=REVIEW_HELP)(self.review_ticket)` and `group.command(name=\"status\", help=STATUS_HELP)(self.status_tickets)`.\n\n`review_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)], start: Annotated[bool, typer.Option(\"--start\", help=TicketCommand.START_HELP)] = False, end: Annotated[bool, typer.Option(\"--end\", help=TicketCommand.END_HELP)] = False) -> None`. Its body is `code = asyncio.run(TicketReviewTimer(self._roots().project).time(ticket_id, start, end))`, then `self._leave(ctx, code)`.\n\n`status_tickets(self, ctx: typer.Context, refs: Annotated[Optional[List[str]], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)] = None, watch: Annotated[bool, typer.Option(\"--watch\", help=TicketCommand.WATCH_HELP)] = False, stopped: Annotated[bool, typer.Option(\"--stopped\", help=TicketCommand.STOPPED_HELP)] = False, run: Annotated[Optional[str], typer.Option(\"--run\", help=TicketCommand.RUN_OPTION_HELP)] = None, reason: Annotated[Optional[str], typer.Option(\"--reason\", help=TicketCommand.REASON_HELP)] = None) -> None`. Its body is `code = asyncio.run(TicketStatus(self._roots().project).status(refs, watch, stopped, run, reason))`, then `self._leave(ctx, code)`.\n\nCalled modules:\n- `TicketReviewTimer(root).time(ticket_id: str, start: bool, end: bool) -> ExitCode` (async) is in `hscaffold.module.ticket.timing.review.review`. It returns SUCCESS, USAGE when not exactly one flag is given, and FAILURE on a timing error.\n- `TicketStatus(root).status(refs: Optional[List[str]] = None, watch: bool = False, stopped: bool = False, run: Optional[str] = None, reason: Optional[str] = None) -> ExitCode` (async) is in `hscaffold.module.ticket.progress.status.status`. With no journal it prints `No run has a journal.` and returns SUCCESS. `--stopped` without `--run` returns USAGE.\n- `JournalProgressSource(ProgressSource)` is in `hscaffold.engine.orchestrator.run.progress.source.journal.journal`. It is imported through `TicketStatus`, so `ProgressSource.__subclasses__()` holds it once the application is built.",
    "wave": 7
  },
  {
    "id": "K39",
    "title": "Point the meters of a ticket run and of ticket status at the volume of the worktrees",
    "agent": "implementer",
    "depends_on": [
      "K24",
      "K25",
      "K35",
      "K36"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/run.py",
      "src/hscaffold/module/ticket/progress/status/status.py"
    ],
    "brief": "Make the meters `TicketRun` and `TicketStatus` build by default read the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits, so that the gate's hold and the report's figures are those of the run's temporary folder (criteria 14 to 16).\n\nWhy: on 2026-12-30, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes. One pytest run's base temporary folder held 407,750 files while other runs went on, no command of the session could start and a worker agent failed. The engine already points TEMP, TMP and TMPDIR of a run's commands at a folder beside its worktree (`ScratchFolder`, [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)), but cannot see the room left on that folder's volume. The person asked for it in T9.54 (criteria 14 to 16 of `docs/tickets/T9.54/TICKET.md`).\n\nSpecs: [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [REQ-T06-31](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [architecture](docs/technical/architecture.md).\n\nRules:\n- Change only the defaults the interface names. K25 changed `run.py` and K24 wrote `status.py` before this task: keep what they did.\n- The gates of the group run (`src/hscaffold/module/ticket/group/run/run.py`), of the start rule and of the board are left as they are: their files belong to other tickets.\n- Every existing test of `tests/module/ticket/run` and `tests/module/ticket/progress` must still pass.\n\nThe tests of K35 are in `tests/module/ticket/run/run/volume/test_volume.py` and `tests/module/ticket/progress/status/test_volume.py`.\n\nInterface (the tests and the code meet on it): Changed `hscaffold.module.ticket.run.run.TicketRun`. Its constructor and its public signatures are unchanged.\n- When no `limit` is given, `self.limit = LimitGate(MachineMeter(temp_folder=WorktreeFolder(root, ticket_id).path))`: the gate reads the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits (`<worktree>.tmp/`). A given `limit` is kept as it is.\n\nChanged `hscaffold.module.ticket.progress.status.status.TicketStatus`. Its constructor and its public signatures are unchanged.\n- The meter is stored as the attribute `meter`. When no `meter` is given, `self.meter = MachineMeter(temp_folder=WorktreeFolder(root, \"\").path)`, so the report printed once by `hscaffold ticket status` reads the same volume as the run. A given `meter` is kept as it is.\n\nTypes:\n- `WorktreeFolder(checkout: Path, ticket: str)` is in `hscaffold.engine.orchestrator.worktree.worktree`. Its property `path` is `.<checkout name>-hscaffold` in the resolved checkout's parent folder, whatever the ticket, and the constructor touches no disk.\n- `MachineMeter(..., temp_folder: Optional[Path] = None, ...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`, with the attribute `temp_folder (Path)`.\n- `LimitGate(meter, config=None)` is in `hscaffold.engine.orchestrator.limit.gate`, with the attribute `meter`.\n- `TicketRun(root, ticket_id, ...)` keeps its gate as the attribute `limit`.",
    "done_when": "`uv run pytest tests/module/ticket/run tests/module/ticket/progress -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/run src/hscaffold/module/ticket/progress` and `uv run mypy src/hscaffold/module/ticket/run src/hscaffold/module/ticket/progress` all pass.",
    "interface": "Changed `hscaffold.module.ticket.run.run.TicketRun`. Its constructor and its public signatures are unchanged.\n- When no `limit` is given, `self.limit = LimitGate(MachineMeter(temp_folder=WorktreeFolder(root, ticket_id).path))`: the gate reads the volume of the folder that holds the ticket's worktrees, in which every run's scratch folder sits (`<worktree>.tmp/`). A given `limit` is kept as it is.\n\nChanged `hscaffold.module.ticket.progress.status.status.TicketStatus`. Its constructor and its public signatures are unchanged.\n- The meter is stored as the attribute `meter`. When no `meter` is given, `self.meter = MachineMeter(temp_folder=WorktreeFolder(root, \"\").path)`, so the report printed once by `hscaffold ticket status` reads the same volume as the run. A given `meter` is kept as it is.\n\nTypes:\n- `WorktreeFolder(checkout: Path, ticket: str)` is in `hscaffold.engine.orchestrator.worktree.worktree`. Its property `path` is `.<checkout name>-hscaffold` in the resolved checkout's parent folder, whatever the ticket, and the constructor touches no disk.\n- `MachineMeter(..., temp_folder: Optional[Path] = None, ...)` is in `hscaffold.engine.orchestrator.limit.machine.meter`, with the attribute `temp_folder (Path)`.\n- `LimitGate(meter, config=None)` is in `hscaffold.engine.orchestrator.limit.gate`, with the attribute `meter`.\n- `TicketRun(root, ticket_id, ...)` keeps its gate as the attribute `limit`.",
    "wave": 7
  },
  {
    "id": "K27",
    "title": "Turn the four parity rows to carried",
    "agent": "doc-writer",
    "depends_on": [
      "K26"
    ],
    "files": [
      "docs/technical/parity.md"
    ],
    "brief": "In the parity checklist, turn the rows `TKT-9`, `progress-review`, `progress-stop` and `.claude/scripts/reports/progress.py` from `failing` to `carried`. Fill their remaining columns the way the rows already carried are filled: read the page's header and a carried row first. Remove the four matching bullets from the list of what the engine lacks.\n\nThe engine pieces that carry them:\n- `JournalProgressSource` in `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`.\n- `ProgressWatch` in `src/hscaffold/engine/orchestrator/run/progress/watch/watch.py`.\n- `hscaffold ticket review <ID> --start|--end`, through `TicketReviewTimer` in `src/hscaffold/module/ticket/timing/review/review.py`.\n- `hscaffold ticket status --stopped --run <ID> --reason <text>`, through `TicketStatus` in `src/hscaffold/module/ticket/progress/status/status.py`.\n\nLeave the `TKT-10` row of the overall time of a ticket, and the `tickets.py` row of the done, next and watch commands, as they are: the ticket's assumptions leave them out.\n\nSpecs: [REQ-T06-19](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [parity checklist](docs/technical/parity.md#the-checklist). Write plain British English with no em dash.",
    "done_when": "`docs/technical/parity.md` shows the four rows as `carried` and no longer lists them as missing. `uv run pytest tests/e2e/parity -n 2` passes.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K29",
    "title": "Update the README of module/ticket",
    "agent": "doc-writer",
    "depends_on": [
      "K23",
      "K24",
      "K25",
      "K39"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/module/ticket/README.md` (TKT-29, the `readme` skill) with what T9.54 adds:\n- in the Status note and in How it works: `TicketStatus` (`ticket status` once, `--watch`, the hand stop with `--stopped --run --reason`), `TicketReviewTimer` (`ticket review <ID> --start|--end`, the review time in `PROGRESS.md`), `TicketProgressFile.moments`, and the LAUNCH and END events `TicketRun` writes in the journal;\n- in Usage: the commands;\n- in Configuration: the key `orchestrator.stall-after-s`;\n- in How it works: the meters `TicketRun` and `TicketStatus` build by default read the volume of the folder that holds the ticket's worktrees (`WorktreeFolder.path`), so that the gate holds new agents, and the report warns, while that volume's free inodes or free space are below 10 percent (K39, REQ-T06-08, the person's request of 2026-12-30).\n\nKeep the existing shape and draw no code graph: no task touches `.graphify/`.\n\nSpecs: [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-13](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-08](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md). Write British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K31",
    "title": "Update the README of command/",
    "agent": "doc-writer",
    "depends_on": [
      "K26"
    ],
    "files": [
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update `src/hscaffold/command/README.md` (TKT-29, the `readme` skill) with the two new sub-commands of `hscaffold ticket`:\n- `review <ID> --start|--end` (UC-F5-07);\n- `status [REFS] [--watch] [--stopped --run <ID> --reason <text>]` (UC-F5-10, REQ-T06-29, REQ-T06-13).\n\nSay what each calls (`TicketReviewTimer`, `TicketStatus`) and its exit codes: 0, 1 for a failure or a failed run in `--watch`, 2 for a usage error. Draw no code graph: no task touches `.graphify/`.\n\nSpecs: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [REQ-T06-29](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md). Write British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K41",
    "title": "Document ticket review and ticket status in the user manual",
    "agent": "doc-writer",
    "depends_on": [
      "K26",
      "K27",
      "K29",
      "K31"
    ],
    "files": [
      "docs/manual/f05-tickets.md"
    ],
    "brief": "Document the two commands this ticket adds in the user manual, so that the manual tests pass (verification round 2 of 2026-12-30 failed on them).\n\nWhy: `tests/layout/documentation/manual/help/test_coverage.py` wants every command of `hscaffold --help` and each of its options on a page of `docs/manual/`, and `hscaffold ticket review` (`--start`, `--end`) and `hscaffold ticket status` (`--run`, `--stopped`, `--reason`, `--watch`) are on none. `tests/layout/documentation/manual/run/test_run.py` runs every `$ ` command of a page and compares what it prints with the page, and the `$ hscaffold ticket --help` block of `docs/manual/f05-tickets.md` (near line 223) no longer matches, since its command list now holds `review` and `status`.\n\n- In `docs/manual/f05-tickets.md`, replace the output under `$ hscaffold ticket --help` with exactly what `uv run hscaffold ticket --help` prints now in your worktree, in the page's existing block format.\n- Add, in the same page and in its existing style, a short section for `hscaffold ticket review` (time the person's code review: `--start` when they begin reading, `--end` when they are done) and one for `hscaffold ticket status` (the status of a ticket's runs; `--run`, `--stopped` with `--reason`, `--watch`), each naming every option and each with its `$ hscaffold ticket <command> --help` block holding exactly what that command prints. Take every fact from the commands' help and from `src/hscaffold/command/ticket/ticket.py` and `src/hscaffold/module/ticket/progress/`, never from memory.\n- Change nothing else in the page, and never change a test. British English, no em dash, one sentence per idea.\n\nInterface: none: documentation only.",
    "done_when": "`uv run pytest tests/layout/documentation/manual -n 2` passes.",
    "interface": "Documentation only: no code interface.",
    "wave": 9
  }
]
```

</details>
