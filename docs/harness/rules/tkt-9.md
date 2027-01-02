# <a id="tkt-9"></a>TKT-9: Progress every 2 minutes

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-9).

**Rule:** while a workflow or any background work runs, the main session arms the Monitor tool (`timeout_ms`
1800000, **re-armed at each 30-minute expiry** until the watch ends) with the harness's own watch, never a script of
its own:

| Started by | Watch |
| --- | --- |
| `/ticket-plan`, `/ticket-run` | `python3 .claude/scripts/reports/progress.py watch --every 120 --run <run id>` |
| `/issue-plan`, `/issue-run` | `python3 .claude/scripts/tickets/tickets.py watch <refs> --every 120` |

Both print **one report, in one fixed format**, built by one class, `ProgressReport`
([`progress_report.py`](../../../.claude/scripts/bootstrap_harness/reports/progress/report/progress_report.py)): a header
`# 📋 <milestone> report · 🕒 HH:MM`, then six sections, always in this order. The template, an example and the
sources of each line are in [the progress report](../progress-report.md).

| Section | Holds |
| --- | --- |
| 🧭 Milestone | 🏁 bar of the tickets done, the counts by state, each ticket not approved nor done on its line, `▶️ CAN START <ID>`, 📊 the weekly usage when `HS_USAGE_CACHE` names its file |
| ✋ Waiting tickets | Every approved ticket, with ⛓️ what it waits for and ✋ what holds it |
| 👥 Live runs | 🚦 the API throttle and ⏳ each agent that waits for it, since when and why (TKT-35); per live run: run id, elapsed, tokens; 📶 steps bar, 🧩 tasks bar; a table of every agent (✅ 🔄 ⛔ ❌, 🟢 🔵 🟣 model, time, tokens, result and blocked reasons); 💰 tokens by model |
| 🌿 Worktrees, background branches and pull requests | The worktrees in use and left over, each background branch with its files, commits and last edit, the main checkout's uncommitted files, every open pull request with its labels and CI counts, and 🙋 `⚠️ conflicts with develop` when GitHub says it conflicts with its base (L-110) |
| 🖥️ Machine | CPU and load, RAM, swap, Claude processes, containers, 💾 disk of `/` and `/tmp`, 🗂️ free inodes of `/tmp`, ⚠️ below a fifth (L-206) |
| ⏱️ Running for | Per running ticket: first `ticket-run`, runs, time worked (`progress.py timings`) |

The session **relays each report whole, as printed**: its Markdown, its icons, every line, never summarised, never
rewritten, and a last one when the watch ends, fails or stalls (⚠️ no change for 20 minutes).
**The watch never stops while an agent of the run is working**: a journal unchanged for 20 minutes is a stall only
when no agent of the run is 🔄 working, so an agent inside one long tool call keeps the reports coming, each followed
by one ⏳ line that says the journal is quiet and which agents still work. A source that fails prints
one ⚠️ line in its own section, and the report still prints. **A ticket is shown only with its own pull request**: the
open one of its `feature/<ID>` branch, or the open one of `feature/tickets` whose title starts with `<ID>:`, never
another ticket's (L-147). A worktree removed while the report reads it is no failure: it is skipped, and the other
worktrees and the pull requests still print (L-138), and so is one whose folder is there without its `.git` entry, as
while git creates or removes it (L-224). `progress.py once` and `tickets.py watch <refs> --once` give the
report on demand.

**One definition of a live run.** The 🧭 Milestone writes an open ticket `⏹️ stopped` only when the 👥 Live runs
section lists no live run of it: both decide by `LiveWorkflows.stalled`, and a step still inside a running tool call is
live until that call's deadline, however long the call. **The report reads its 👥 Live runs before its milestone**, so that a
ticket whose run it lists live is counted as starting by its `▶️ CAN START` lines and its ✋ Waiting tickets (L-115).
**A run stopped by hand reads as stopped everywhere** (L-191): once `progress.py stop --run <id> --reason <text>`
recorded it, its heading shows ⏹️ and `ended: stopped by hand: <reason>`, the step it cut ⏹️ and not done, each agent
that had not returned ⏹️, never ⏳ or 🔄, and the milestone's 📊 line counts its open ticket `⏹️ stopped`, never
`🔄 running`. **The stop counts only until the run resumes** (L-194): a run resumed with the same run id, whose
journal shows a `started` or `launched` event after the stop, reads as live again, its new agents 🔄, never ⏹️, and a
stop recorded after the resume is written again with its own reason.

**Every sub-agent, not only the ticket workflows.** Background work the harness does not watch (sub-agents of the
Agent tool, a long shell job) is added to the relay one line each: 🔄 working, ✅ finished, ❌ failed, ⚠️ silent; its
task and the files it owns; what it is doing now (the last file it changed and how long ago, or its log's last line);
its results so far. It is read from the files it owns and its own report file, never from its transcript. A worker
on a background branch already shows in 🌿 with its files and last edit.

**Why:** a ticket run takes from minutes to hours in the background, and the person must see it moving without asking.
The owner asked for this report again and again, each time because the update fell short of it: on 2026-11-27 ("2
minutes updates, colourized, exhaustive, with icons", the CPU and RAM, what each agent does, the tickets left in the
milestone and how long it has run); on 2026-11-28 during `/issue-plan P1` and twice during `/issue-run P1` ("The updates
you give me every 2 minutes MUST be exhaustive, colourized, with icons", "It must always give a status of where we are
and what remains in the milestone", and a relay summarised in two lines was a failure); on 2026-11-29 (the time each
running ticket has run, the free disk); and on 2026-12-01 (progress bars of each ticket's steps, then "Always give me 2
minutes updates (colourized, well-organized, exhaustive & with icons)"). Each time the session improvised the report in
a shell script of its scratchpad, lost with it. The harness now prints the report itself, in one format, so the person
never has to ask for it again. On 2026-12-18 the milestone of `tickets.py watch` wrote T5.28 `⏹️ stopped: open, but no
run of it is live` while the same report's Live runs section listed its run `wf_672dd131-0f4`, its verifier `⏳ Bash call
running for 20m27s` in `checks.py --ticket T5.28`: the milestone counted a run killed after 20 minutes without a file
change, the Live runs section waited for the call's deadline. The session trusted the milestone and started a second
run, and two runs of T5.28 verified at once until one was stopped by hand. On 2026-12-21 a finish removed its
`T3.34-rebuild-*` worktree between `git worktree list` and the `git -C` that read it, and the whole 🌿 section, its pull
requests included, became one ⚠️ line (L-138). On 2026-12-28 `progress.py watch` stopped with
`⚠️ No progress for 20 min` while T9.12's run was healthy: its verifier was inside one Bash call of 23 minutes, the full
test suite, and the report it had just printed showed `⏳ Bash call running for 21m18s, timeout 60m00s`. A long call writes nothing to the journal
until it ends, and the person got no more reports (L-197).

**Check:** `tests/harness/progress/report/` fails when the report lacks its header or one of its six sections, or prints
them out of order; when a bar has not ten cells, its colour or its percentage; when the Waves step does not count as
done once every task of the plan is integrated, or a fix task fills the tasks bar; when a blocked agent does not say
why, or a stopped run is listed as live; when a failing milestone or an offline `gh` costs more than its one ⚠️ line, or
stops the sections after it; when a cache counts as the last edit of a worktree, or a pull request that conflicts with
develop does not say so; when a worktree removed while the section reads it costs more than one `DEBUG` line, or drops
the other worktrees and the pull requests (L-138), or a worktree whose folder is there without its `.git` entry is not
skipped (L-224), or a worktree still on disk with its `.git` entry that git cannot read no longer fails the section; when the usage line shows without `HS_USAGE_CACHE`, or not with it.
`tests/harness/progress/report/sections/test_milestone_section.py` fails when a run whose agent has been inside one Bash
call for longer than 20 minutes is written `⏹️ stopped` while the Live runs section lists it, `tests/harness/progress/live/test_agent_state.py` fails when a tool call is waited on for less than the Bash tool's longest timeout (`BASH_MAX_TIMEOUT_MS`), so that a verifier past 60 minutes into its one call of `checks.py` is no longer written stopped (L-209), or when the 📊 line counts
an open ticket whose run was stopped by hand as running. `tests/harness/progress/report/sections/test_runs_section_states.py`
fails when a run recorded as stopped by hand shows ⏳, an agent 🔄 or a pending call, its step cut ✅, or no reason
(L-191), and when a run resumed after its hand stop still shows ⏹️ or lists its resumed agent twice (L-194);
`tests/harness/progress/live/test_run_reader.py` and `tests/harness/progress/records/test_run_journal.py` fail when a
resumed run still reads as stopped by hand, or its next stop is not recorded with its own reason.
`tests/harness/progress/watch/test_progress_watch.py` fails when `progress.py watch` stops while the journal of its run
is quiet but an agent of the run is inside a tool call within its timeout, or no longer stops, with exit 1 and its ⚠️
line, when the journal is quiet and no agent of the run works (L-197).
`tests/harness/progress/report/sections/test_machine_section.py` fails when the 🖥️ Machine section has no line of
`/tmp`'s free inodes and free space after its disks, or when that line is no ⚠️ once fewer than 20% of its inodes are
free, or is one above (L-206).
`tests/harness/tickets/test_groups.py` checks the milestone lines of `tickets.py watch` (`▶️ CAN START`, 🛠️ plan being
written, ✋ waiting for the person). `tests/harness/tickets/choice/test_report_live_run.py` fails when a run whose gate
agent starts while the report is written is listed live but offered by a `▶️ CAN START` line, or a ticket it overlaps is
said to wait for another. `tests/harness/tickets/group/test_group_report.py` fails when the checks of a ticket's
pull request (`#<n> ✅ ❌ ⏳ ⏭️`) count a `cancelled`, `timed_out`, `action_required`, `startup_failure` or `stale`
check anywhere but ❌, a `neutral` one anywhere but ⏭️, or an earlier run of a check run again beside its latest
(L-143), or when a ticket in its own worktree is shown with the pull request of another ticket on `feature/tickets`, or
not with its own (L-147). The conversation shows the whole report at least every 2 minutes for the whole run.
