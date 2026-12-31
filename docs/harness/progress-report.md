# The progress report

How the ticket harness prints the report the person reads every two minutes while tickets run: one template, one
class, two watches. The rule is [TKT-9](rules/tkt-9.md); the groups of tickets are [TKT-20](rules/tkt-20.md).

## Why

From 2026-11-27 to 2026-12-01 the owner asked for the 2-minute update again and again: exhaustive, colourised, with
icons, well organised, the milestone and what remains, every agent, the machine, the time each ticket has run, the
free disk, progress bars, and never a summary. The harness's two watches printed less than that (a phase line, one
line per agent, a group table without the runs), so the main session wrote its own shell script in its scratchpad
each time, lost with the scratchpad, and the format drifted from one session to the next. Now the harness prints the
whole report, and the session only relays it.

## One template, two watches

| Watch | Used by | Milestone | Ends when |
| --- | --- | --- | --- |
| `python3 .claude/scripts/tickets/tickets.py watch <refs> --every 120` | `/issue-plan`, `/issue-run` | The references given (`P1`, `E1.2`, `T1.40`, `#12`) | The group is merged, or nothing moves and nothing may start (✋ waits for the person) |
| `python3 .claude/scripts/reports/progress.py watch --every 120 --run <run id>` | `/ticket-plan`, `/ticket-run` | The phase of the run's ticket (`T1.40` → `P1`) | The run ends, or stalls: its journal unchanged for 20 minutes while no agent of the run works |

Both call `ProgressReport.render`
([`progress_report.py`](../../.claude/scripts/bootstrap_harness/reports/progress/report/progress_report.py)), which returns
the report and what the watch needs to decide whether to go on (`ProgressSnapshot`). The text of the old reports
(`WorkflowReport` and `GroupReport.report`) is gone: `RunReader`
([`run_reader.py`](../../.claude/scripts/bootstrap_harness/reports/progress/live/run_reader.py)) reads a run as data, and
`GroupReport` keeps only the icons and labels of the states, the lines of `resolve` and the pull request of a finished
ticket.

```mermaid
flowchart TD
    TW["tickets.py watch refs"] --> PR["ProgressReport.render(main, refs, target)"]
    PW["progress.py watch --run id"] -->|"milestone_of(run): T1.40 → P1"| PR
    PR --> G["ReportGuard: each source in a daemon thread,<br/>a failure or a timeout → one ⚠️ line"]
    G --> M["MilestoneSection<br/>TicketGroups.members, resolve, rows"]
    G --> R["RunsSection<br/>journals of CLAUDE_CONFIG_DIR, RunReader,<br/>PLAN.md and .git/erp/ID/state.json"]
    G --> A["ThrottleReport<br/>machine folder of the throttle: state.json,<br/>running/slot-n.lock, waiting-pid.json"]
    G --> W["WorktreesSection<br/>git worktree list, git status, gh pr list, gh pr checks"]
    G --> H["MachineSection<br/>/proc/stat, /proc/meminfo, /proc/*/cmdline,<br/>docker ps, disk usage of / and /tmp,<br/>statvfs of /tmp"]
    G --> T["RunningForSection<br/>TimingsReport: ### N. ticket-run lines"]
    M --> S1["1 🧭 Milestone"] & S2["2 ✋ Waiting tickets"]
    A & R --> S3["3 👥 Live runs"]
    W --> S4["4 🌿 Worktrees, branches, pull requests"]
    H --> S5["5 🖥️ Machine"]
    T --> S6["6 ⏱️ Running for"]
    S1 & S2 & S3 & S4 & S5 & S6 --> OUT["one Markdown block, printed at once:<br/>one Monitor event, relayed whole"]
```

## The template

The header, then the six sections, always in this order and always present. Every line of a section is a list item
or a table row, so that Markdown never runs two lines into one.

| Section | Line | Source |
| --- | --- | --- |
| Header | `# 📋 <milestone> report · 🕒 HH:MM` | The references, or the phase of the run's ticket |
| 🧭 Milestone | 🏁 bar of the tickets done of the group, done/total, left | `TicketGroups.members` (every ticket, done ones included) and `resolve` (the ones left) |
| | 🗺️ the tickets of the roadmap's phase that the board does not hold under it (added to the ticket graph after `board.py bootstrap`), so not counted | `TicketGroups.off_board` and the ticket graph |
| | 📊 counts: 🔄 running · 🔍 awaits your code review · 👀 in review (PR in CI) · ✅ approved · 📝 plan awaits approval · 🛠️ plan being written · ⬜ no plan | `TicketGroups.rows`, the one answer of `resolve`, `next` and `watch` |
| | One line per ticket not approved nor done: its title, 🧩 plan tasks integrated and 📄 files for a running one, its pull request and checks for one in review, ⛓️ what it waits for, 🗂️ its areas | The rows, `PLAN.md`, the ticket's state, `gh` |
| | `▶️ CAN START <ID>`, one per ticket that may start (`/issue-run` starts a run on each), or `▶️ nothing may start now` | The rows |
| | 📊 weekly usage, only when `HS_USAGE_CACHE` is set | The file it names |
| | 🏁 every ticket merged, or ✋ waiting for the person | The rows |
| ✋ Waiting tickets | Every approved ticket: ⛓️ the prerequisites it waits for, ▶️ may start, then one nested ✋ line per ticket that holds it, with its area and file locks, at most 3 files or areas each then `… and N more` | The rows |
| 👥 Live runs | 🚦 API throttle (TKT-35): 🤖 agents running of `max_running` · ▶️ started in the last minute of `max_starts_per_minute` · ⏸️ the hold after a rate-limit answer, until when and who met it, or ✅ none | `ThrottleReport`: the machine folder `$XDG_STATE_HOME/hscaffold/throttle/` (`state.json`, the slot files of `running/`) and the `throttle` object of `.claude/harness.json` |
| | ⏳ one line per agent that waits for the throttle: its type and id, since when, and why (`10 of 10 agents running`, `10 of 10 agents started in the last 60 s`, `rate-limit hold until 15:42:10 ...`) | The `waiting-<pid>.json` files of the waiting `SubagentStart` hooks |
| | `### ⏳ <ticket> · <workflow> · run <id> · ⏱️ <min> · 🪙 <tokens>` | The run's journal and transcripts |
| | 📶 Steps bar: each phase of the workflow, ✅ counts 1, 🔄 a half | The phases of the workflow's script and the agents' phases |
| | 🧩 Tasks bar: the tasks of `PLAN.md` that `ticket_tree.py status` lists as integrated | `PLAN.md`'s json block and `.git/erp/<ID>/state.json` |
| | A table of every agent: state, label, model, time, tokens, result | The journal, each agent's transcript and meta file |
| | 💰 tokens by model | The transcripts |
| 🌿 Worktrees, background branches and pull requests | 🌳 worktrees besides the main checkout, 🔒 in use (locked), 💤 left over | `git worktree list --porcelain` |
| | Each background worktree (not a workflow worker's under `<main>/.claude/worktrees/`, not a clean tree of `checks.py` in `.<repository>-erp-checks/`): branch, ✏️ uncommitted, 🧾 commits ahead of `develop`, 🕘 last edit, then its files (🆕 new, ✏️ changed, 🗑️ deleted, ⚔️ conflict) and its commits | `git status`, `git rev-list`, `git log` |
| | ✏️ uncommitted files in the main checkout | `git status` |
| | Every open pull request: 🔀 (🙋 needs the person, 📦 dependencies), labels, CI counts by state, and `⚠️ conflicts with <base>` with 🙋 when `mergeable` is CONFLICTING or `mergeStateStatus` DIRTY (UNKNOWN shows nothing) | `gh pr list --json` (`mergeable`, `mergeStateStatus` in the same call), `gh pr checks` (no `--json`: its tab output) |
| 🖥️ Machine | 🧮 CPU % over half a second and its cores, 📈 load 1 / 5 / 15 | `/proc/stat`, `os.getloadavg` |
| | 🧠 RAM used of total, available; 💾 swap | `/proc/meminfo` |
| | 🤖 Claude processes · 🐳 containers | `/proc/*/cmdline`, `docker ps -q` |
| | 💾 disk of `/` and `/tmp`: free of total, % used | `shutil.disk_usage` |
| | 🗂️ inodes of `/tmp`: free of total, % used, and its free space; ⚠️ in place of 🗂️, with `below 20% free`, when fewer than a fifth of its inodes are free (`INODES_FREE_MIN_PERCENT`, L-206) | `os.statvfs` |
| ⏱️ Running for | Per running ticket: its first `ticket-run` and how long ago, its runs, the time agents worked over them | `TimingsReport`, the `### N. ticket-run · start to end · ⏱️ span` lines of `progress.py timings --ticket <ID>` |

Bars have ten cells: 🟦 in progress, 🟩 complete (only at 100 %), ▫️ left, then the percentage. Agents: ✅ returned,
🔄 working, ⛔ blocked by another task's file (TKT-19, its `blocked_by` reasons first in its result), ❌ lost when its
run ended without it. Models: 🟢 haiku, 🔵 sonnet, 🟣 opus, 🟠 fable, ⚪ other.

## The rules of the bars and the runs

- **Waves done once the plan is integrated.** A re-run (TKT-11) skips the tasks already integrated: its journal
  starts no agent in Waves, and the step would read ⬜. When every task of `PLAN.md` is integrated, Waves counts ✅.
- **Fix tasks are not plan tasks.** `ticket_tree.py status` lists the fix tasks (`FIX-<file>`) as integrated too; the
  tasks bar counts only the tasks of `PLAN.md`, so it never passes its total.
- **A run is live** while it has no end event, a file of it changed in the last 20 minutes (after which
  `LiveWorkflows` counts it killed) and an agent still works or its journal changed in the last 90 seconds. A run
  waiting on a tool call within that call's timeout stays live until the call's deadline (see
  [the states](#the-agent-and-run-states)). A run stopped on purpose (an end event that says it failed, was stopped,
  killed, aborted or cancelled) is not listed; one that ended normally is listed five more minutes, to show its last
  state. The run `progress.py watch --run` follows is always listed first.
- **A quiet journal is no stall while an agent works.** `progress.py watch --run` stops with `⚠️ No progress for 20
  min: the workflow may be stalled or waiting for an approval.` only when the run's journal has not changed for 20
  minutes (`ProgressCommand.STALL_S`) and no agent of the run is 🔄 working (`ProgressSnapshot.working`). An agent
  inside one long tool call (a verifier's full test suite) writes nothing to the journal until the call ends, so the
  watch goes on, every `--every` seconds, and prints one line after the report:
  `⏳ No change to the journal for <n> min, but the run is still working (<agents>): the watch goes on.` An agent stays
  working only until its call's deadline, or 20 minutes without a row, so a stuck run still stops the watch.
- **A cache is no edit.** The last edit of a worktree is the newest of the files git lists as changed, without
  walking the tree; `__pycache__`, `.ruff_cache`, `.pytest_cache`, `.mypy_cache`, `.venv` and `node_modules` are
  counted nowhere.

## The agent and run states

Each agent of a live run is given one state, decided by `AgentState`
([`agent_state.py`](../../.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py)) from its own evidence
only: the rows of its transcript, its pending tool call, its turns, the `PLAN.md` files of the tasks, and the journal
of its run. The first row that holds wins, and each state is written in the table of the run's agents (REQ-T06-13,
[UC-F5-10](../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).

| State | Icon | Evidence |
| --- | --- | --- |
| Failed | ❌ | A journal event keyed to the agent, a `result` event whose result has `"status": "failed"` (its `note` is shown), or its run ended without it. A failed agent never fails its run. |
| Stopped by hand | ⏹️ | The run's journal holds a `stopped-by-hand` event, written by `/progress-stop`, and no `started` or `launched` event after it. Only an agent not done in that run. |
| Capped | 🧢 | Its turns reach the `maxTurns` of `.claude/agents/<type>.md`, done or not. |
| Blocked | ⛔ | It finished blocked by another task's file (TKT-19, its `blocked_by` reasons first in its result). |
| Deadlocked | 🪢 | Its blocking files belong to tasks that block each other, read from the `PLAN.md` files. |
| Done | ✅ | It returned its result. |
| Working | 🔄 | It has rows and no state above. Its time runs from its first row. A pending tool call keeps it working until the call's timeout. |
| Silent | 🔇 | No row for 20 minutes and no call within its timeout. |

A run is **live** while it has no end event and either an agent works within its timeout or its journal changed
recently, as in [the rules of the runs](#the-rules-of-the-bars-and-the-runs). The states of a live run are:

- **Live, waiting on a tool call:** an agent with a pending call is working until the call's deadline, so a long
  `Bash` or test does not make the run look stalled.
- **Timeouts:** a call that gives no timeout is waited on for **600 s** (Bash's longest default). A call's own timeout
  is honoured, but never more than **two hours** (`CALL_TIMEOUT_MAX_S`), the Bash tool's longest timeout
  (`BASH_MAX_TIMEOUT_MS`), which the verifier's one call of `checks.py` uses.
- **Silence threshold:** an agent with no row for **20 minutes** (`SILENT_AFTER_S`, the same 20 minutes after which a
  run counts as killed) and no call within its timeout is 🔇 silent. A row younger than that keeps it 🔄.

These values are assumptions of the ticket T3.16: the specifications name the Proposed `orchestrator.silent-after-s`
and no timeout value, so the harness takes the longest quiet it already allows a run (`LiveWorkflows.RUN_STALLED_S`)
and Bash's longest default. Changing them changes the report only.

### Run headings and the count line

- A run heading shows ⏹️ when the person stopped the run by hand, ❌ when it failed, 🏁 when it ended, and ⏳ while it
  runs.
- **A run stopped by hand shows the person's reason**, `ended: stopped by hand: <reason>` (cut at 160 characters),
  the step it cut ⏹️ and not done, and each agent that had not returned ⏹️: never ⏳, 🔄 or a pending call (L-191).
- **A run resumed after its hand stop is live again** (L-194): a Workflow resumed with `resumeFromRunId` keeps the run
  id and its journal, and appends its new `started` events after the `stopped-by-hand` line. The stop counts only
  until then: the heading shows ⏳ again, with no reason, and the agents it starts read 🔄, never ⏹️. An agent started
  again under the same key is one row. A stop recorded after the resume gives its own reason.
- The count line of the Live runs section adds `❌ n failed`, `⏹️ n stopped`, `🧢 n capped`, `🔇 n silent` and
  `🪢 n deadlocked` **only when the count is above 0**. The done, working and blocked counts always show.

### Hand stop

A person stops a run with the `/progress-stop` skill
([`progress-stop`](../../.claude/skills/progress-stop/SKILL.md)), which runs
`python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]`. The skill records a
`stopped-by-hand` line in the run's journal, with its time and reason, and a second call prints `already recorded` and
adds nothing (TKT-23). Once the run is resumed (a `started` or `launched` line after the stop), a new stop is
recorded as a new line. Use the skill, never the command, as TKT-34 requires
([rule](rules/tkt-34.md)).

### The milestone

- An **open ticket with no live run** is written ⏹️ `stopped: open, but no run of it is live` in the Milestone (REQ-T06-13).
  An open ticket with a live run is shown as running, as before.
- The 📊 line counts such a ticket `⏹️ stopped n`, after `🔄 running`, and only when there is one: never as running
  (L-191).
- A **pull request** appears on a ticket's line only with its number, as `#<n>`. A branch without a pull request shows no
  pull request text, never `#null` (REQ-T06-10 and the pull request rule of [TKT-28](rules/tkt-28.md)).

### Unchanged runs (D47)

A run with none of these states, with no hand stop, and with tickets that have a live run or a pull request number,
prints **exactly the report of before**. Nothing is added to its lines or its count line, so an old run stays as the
person knew it ([D47](../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

### Legend

The legend of the report adds to the icons of the template: ⏹️ stopped by hand · 🧢 capped at its turn limit ·
🔇 silent · 🪢 deadlocked. The example below is the fixture of the tests of the report, which holds none of the new
states, so it prints as before (D47).

The requirements are [REQ-T06-13](../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md),
[REQ-T06-06](../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) (the
2-minute report) and [REQ-T06-18](../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
(the tokens and turns the states read).

## When a source fails

`ReportGuard` ([`report_guard.py`](../../.claude/scripts/bootstrap_harness/reports/progress/report/report_guard.py)) runs
each source in a daemon thread, for at most its time limit (150 s for the milestone's facts, 90 s for a section). A
source that raises or does not answer prints one line, `⚠️ <source>: could not be read (...)` or `⚠️ <source>: no
answer in N s, skipped this time.`, in its own section, and the other sections still print. Inside a section, a
command that is missing, fails or times out (`ReportCommands`, 30 s) costs only its own line: `gh` offline gives
`⚠️ pull requests: ...` and the worktrees still show, `/proc` missing gives `⚠️ CPU: ...` and the disks still show,
and `/tmp` that `os.statvfs` cannot read gives `⚠️ inodes /tmp: cannot be read.` A
failed milestone never ends `tickets.py watch`: it tries again at the next report.

## The weekly usage

The harness reads no credential. A session that wants the usage of the Claude account in the report writes it to a
file and names the file in `HS_USAGE_CACHE`. Its first line reads `HH:MM week <pct> resets <iso> | ...` (what comes
after `|` is ignored), and the report shows `📊 weekly usage: 72% (read at 10:58, resets 2026-12-04T09:00)`. Without
the variable the line is left out; with a file that cannot be read or holds no such line, it is a ⚠️ line.

## Relaying it

The report is printed as one block, so one Monitor event holds it whole. The session relays it as printed, every
line, never summarised, and re-arms the Monitor at each 30-minute expiry (`timeout_ms` 1800000) until the watch ends.
A Monitor event cuts a long output, so no line is longer than 400 characters (`ProgressReport.LINE_MAX`, cut with `…`),
and a start-rule reason is shortened in the report only: `tickets.py check` still lists every file.

## An example

`tickets.py watch P9 --once` on the test fixture of `tests/harness/progress/report/` (a ticket re-run at its Verify
step with two of its three plan tasks integrated and one fix task, a blocked worker, one approved ticket held by the
area lock, a pull request, the usage file set, and the API throttle full with one agent waiting):

```markdown
# 📋 P9 report · 🕒 15:30

## 🧭 Milestone

- 🏁 Milestone 🟦🟦🟦▫️▫️▫️▫️▫️▫️▫️ 25% · 1/4 tickets done · ⏳ 3 left
- 🗺️ T9.04 is in the roadmap but not under P9 on the board, so not counted: python3 .claude/scripts/github/board.py bootstrap adds it.
- 📊 🔄 running 1 · 🔍 awaits your code review 0 · 👀 in review 0 · ✅ approved 1 · 📝 plan awaits approval 0 · 🛠️ plan being written 0 · ⬜ no plan 1
- 🔄 T9.01  Marketing service, social accounts and brand kit · running · 🧩 2/3 tasks · 📄 1 files · 🗂️ backend/services/sales
- ⬜ T9.03  Post composer and approval · no plan · ⛓️ waits for T9.01 · 🗂️ infra/terraform
- ▶️ nothing may start now
- 📊 weekly usage: 72% (read at 10:58, resets 2026-12-04T09:00)

## ✋ Waiting tickets

- ✅ T9.02  Contacts and the consent register · approved · 🗂️ backend/services/sales, frontend/backoffice
  - ✋ T9.01 is open: wait for it · area lock on backend/services/sales

## 👥 Live runs

- 🚦 API throttle (TKT-35): 🤖 10/10 agents running · ▶️ 3/10 started in the last 60 s · ✅ no rate-limit hold
- ⏳ implementer a4f0c2e91b7d35a60 waits for the API throttle since 15:29:12 (0m48s): 10 of 10 agents running

### ⏳ T9.01 · ticket-run · run wf_ticket_run_probe · ⏱️ 0 min · 🪙 84k

- 📶 Steps 🟦🟦🟦🟦🟦▫️▫️▫️▫️▫️ 50% · 2/5 done, now Verify (✅ Gate ▸ ✅ Waves ▸ 🔄 Verify ▸ ⬜ Review ▸ ⬜ Finish)
- 🧩 Tasks 🟦🟦🟦🟦🟦🟦🟦▫️▫️▫️ 67% · 2/3 plan tasks integrated
- 👥 Agents: ✅ 2 done · 🔄 1 working · ⛔ 1 blocked

| | Agent | Model | ⏱️ | 🪙 | 📝 Result |
| --- | --- | --- | --- | --- | --- |
| ✅ | T9.01 K01 implementer | 🟢 haiku | 4m05s | 42k | status: done, files_changed: 1, checks: 1 |
| ⛔ | T9.01 K03 implementer | ⚪ model? | ? | 0k | ⛔ blocked by tests/test_a.py: imports erp.a, which K01 named erp.b · status: blocked, blocked_by: 1 |
| ✅ | T9.01 gate runner | 🟢 haiku | 4m05s | 42k | status: done |
| 🔄 | T9.01 verifier | ⚪ model? | ? | 0k |  |

- 💰 Tokens by model: 🟢 haiku 84k · ⚪ model? 0k

## 🌿 Worktrees, background branches and pull requests

- 🌳 worktrees besides the main checkout: 0 · 🔒 in use 0 · 💤 left over 0
- ✏️ uncommitted files in the main checkout (develop): 4
- 🔀 #7 Harness: probe · 🏷️ automerge · CI: pass 2 · pending 1

## 🖥️ Machine

- 🧮 CPU 9.7% used of 22 cores · 📈 load 4.38 / 5.39 / 5.14
- 🧠 RAM 19.3 GiB used of 30.0 GiB · 10.7 GiB available
- 💾 swap 8.0 GiB used of 8.0 GiB
- 🤖 claude processes: 4 · 🐳 containers: 2
- 💾 disk /: 648.3 GiB free of 936.8 GiB (25% used)
- 💾 disk /tmp: 13.4 GiB free of 15.0 GiB (10% used)
- 🗂️ inodes /tmp: 797,035 free of 1,048,576 (23% used) · 13.4 GiB free

## ⏱️ Running for

- ⏱️ T9.01: first run 2026-11-28 10:00 (77h30m56s ago) · 🔁 1 run(s) · 🤖 worked 4m05s in total
```

## The code

| File | Holds |
| --- | --- |
| [`report/progress_report.py`](../../.claude/scripts/bootstrap_harness/reports/progress/report/progress_report.py) | `ProgressReport`: the template, the order of the sections, the snapshot |
| [`report/progress_bars.py`](../../.claude/scripts/bootstrap_harness/reports/progress/report/progress_bars.py) | `ProgressBars`: the bars, the steps (the Waves rule), the plan's tasks |
| [`report/report_guard.py`](../../.claude/scripts/bootstrap_harness/reports/progress/report/report_guard.py) | `ReportGuard`: a source's failure or silence as one ⚠️ line |
| [`report/report_commands.py`](../../.claude/scripts/bootstrap_harness/reports/progress/report/report_commands.py) | `ReportCommands`: `git`, `gh` and `docker`, each bounded in time |
| [`report/sections/`](../../.claude/scripts/bootstrap_harness/reports/progress/report/sections/) | One class per source: `MilestoneSection` (sections 1 and 2), `RunsSection`, `WorktreesSection`, `MachineSection`, `RunningForSection` |
| [`throttle/throttle_report.py`](../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py) | `ThrottleReport`: the 🚦 and ⏳ lines of the API throttle at the top of section 3 (TKT-35) |
| [`live/run_reader.py`](../../.claude/scripts/bootstrap_harness/reports/progress/live/run_reader.py) | `RunReader`: a run's phases, agents and tokens, as data |
| [`models/report/`](../../.claude/scripts/bootstrap_harness/reports/progress/models/report/) | `GroupFacts`, `LiveRun`, `RunAgent`, `ProgressSnapshot` |
| [`tests/harness/progress/report/`](../../tests/harness/progress/report/) | The tests of the format, on a fixture repository, journals and a `gh` of the test on `PATH` |
