# <a id="tkt-35"></a>TKT-35: One API throttle for every session

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-35).

**Rule:**

- **Every agent that a Claude Code session of this repository starts goes through one throttle**, shared by every
  session, workflow, worktree and repository of the machine ([D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)):
  the `SubagentStart` hook `python3 .claude/hooks/throttle.py start` returns only once the agent may start, and Claude
  Code starts the agent only then. It covers the agents of `/ticket-plan`, `/ticket-run`, `/issue-run` and any other
  workflow (`agent()`), and the Agent tool's, with no step in the workflows.
- **An agent starts only when three things allow it:**
  - fewer than `max_running` agents run at once, across every session: each running agent holds a slot file
    `running/slot-<n>.lock` in the machine folder, locked with `flock` by a small holder process
    (`throttle.py hold`) that the hook starts in a session of its own;
  - fewer than `max_starts_per_minute` agents started in the last minute (`start_window_s`);
  - no hold after a rate-limit answer is running.
  Otherwise the hook waits, trying again every `poll_s`, and writes who waits, since when and why in
  `waiting-<pid>.json` beside the slots.
- **The machine folder** is `$XDG_STATE_HOME/hscaffold/throttle/` (else `~/.local/state/hscaffold/throttle/`), named by
  `ThrottleStateFile.machine_folder()`: it holds the slot files, the state and the waiting files of every repository.
  `HS_THROTTLE_DIR` names another folder.
- **Each repository's settings are published** in `settings/`, from the `throttle` object of its `.claude/harness.json`.
  Where repositories differ, the stricter value applies (`SharedSettingsFile.strictest()`): the smallest non-zero cap,
  the longest window and back-off. `wait_limit_s`, `max_hold_s` and `poll_s` stay each repository's own.
- **A rate-limit answer holds every session's next agents.** Claude Code's `StopFailure` hook,
  `throttle.py signal`, gets the error that ended an agent's turn once Claude Code's own retries are spent. On
  `rate_limit` (an HTTP 429, or the tool's message for a usage limit) or `overloaded` (529), no session starts an agent
  until the delay the message gives (`retry after 20 s`), else a back-off that starts at `backoff_first_s` and doubles
  up to `backoff_max_s` for each answer met within `backoff_max_s` after the previous hold ended. Answers met during a
  hold do not lengthen it. The command can also set a hold itself (`signal --error manual --delay-s <s>`).
  A 429 met in one repository holds the new agents of every other repository too, since the hold is in the machine
  folder.
- **A running agent is never stopped**: the throttle only holds agents before they start.
- **Every wait is kept** (TKT-30): an agent that was held back appends its agent, its ticket when its folder is a
  ticket's worker worktree, its repository and the seconds to `waits.jsonl` of the machine folder, which
  `efficiency.py collect` adds up. An agent that starts at once adds nothing.
- **A slot is released** when its agent stops (the `SubagentStop` hook `throttle.py stop`), when its turn ends on an API
  error (`StopFailure`, after which no `SubagentStop` comes), when the session that started it ends, after `max_hold_s`,
  or when its holder dies: the kernel releases a `flock` when its process ends, `SIGKILL` included, so no lock outlives
  its holder (TKT-27).
- **A run stopped by hand gives its agents' slots back when the stop is recorded**: its agents are killed with no
  `SubagentStop`, so `progress.py stop --run <run id>` releases the slot of every agent that the run's journal shows
  started and not finished, and of no other run's agent; run again, it releases nothing (TKT-23).
- **The throttle never blocks the work by its own failure**: every hook exits 0; an agent held past `wait_limit_s`
  (below the hook's timeout of 1,800 s) starts anyway with a warning, as does one whose holder cannot start.
  `HS_THROTTLE=0` turns it off.
- **Its settings are written once**, in the `throttle` object of `.claude/harness.json`. Without that object no agent
  takes a slot or a start, and the hold after a rate-limit answer still applies (REQ-T06-09, criterion 6). The
  repositories' settings are merged as above, so the stricter one holds all of them.
- **The report shows it** (TKT-9): the `👥 Live runs` section of `progress.py watch` and `tickets.py watch` opens with
  `🚦 API throttle`, the agents running, the starts of the minute and any hold with who met it, then one `⏳` line per
  agent that waits, since when and why. The command's `status` prints the same lines.

**What it cannot see:** Claude Code tells the hooks neither the tokens an agent asks for nor the provider's own budget,
nor the `retry-after` header of a 429 (it retries on it itself, then reports only `rate_limit`). So the caps count
agents, not tokens, and the hold uses the back-off unless the message states a delay. A 429 that Claude Code's retries
absorb gives no signal. An agent that the `SubagentStop` hook of TKT-13 sends back to work runs on without a slot.

**Why:** several ticket runs start agents at once ([D33](../../specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)),
each in its own session, on the same account of the same provider: each keeps under its own limits (eight agents at
once in `ticket-run.js`), but none knows what the others ask of the provider, so together they pass its rate limit and
get HTTP 429 answers, and an agent that meets one fails or stalls (L-77). The owner asked on 2026-12-08 for "a cross sessions
credit check to avoid overloading LLM provider APIs (and therefore HTTP 429 errors)", and D41 gives the bootstrap
harness this throttle now, before the orchestrator's credit check of
[REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md).
The hooks were chosen over a workflow step: the Workflow API reaches no file without an agent, so a step before each
`agent()` would cost a runner agent per agent (LV-P0-04), and would miss the agents of other workflows and of the
Agent tool, while Claude Code awaits the `SubagentStart` hook before an agent's first request, for workflow agents too.

**Check:** the tests of `tests/harness/throttle/` pass, each hook run as a process of its own with its payload on
stdin, with `tests/harness/throttle/test_throttle_state_file.py` (the machine folder and `HS_THROTTLE_DIR`),
`tests/harness/throttle/shared_settings/test_shared_settings_file.py` (the stricter setting of two repositories) and
`tests/harness/throttle/repositories/test_two_repositories.py` (a 429 in one repository holds the other's agents): two sessions share the cap on agents running and the cap on starts per minute, a recorded rate-limit answer holds
every session's next start for its delay and backs off without one, a killed holder and an ended session release their
slot, another error releases the slot and holds nothing, a running agent is never stopped, an agent held past the wait
limit starts anyway, and the report names a waiting agent and why. `tests/harness/wiring/test_harness_settings.py`
fails when `.claude/settings.json` does not run the three hooks for every agent, and
`tests/harness/progress/report/test_progress_report.py` when the report does not show an agent waiting for the
throttle, and `tests/harness/progress/test_progress_stop.py` when recording a hand stop leaves the slots of the run's
unfinished agents held, or releases another run's, and `tests/harness/throttle/waits/test_throttle_waits.py` when the
wait of an agent held back is not kept.
