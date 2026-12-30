# <a id="tkt-27"></a>TKT-27: The harness cleans up after itself

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-27).

**Rule:**

- Every temporary file, folder and worktree that a harness command or an agent makes is removed by the same run when
  it ends, whether it passes, fails or stops. Nothing is left for the person to clean.
- A run can be killed before its cleanup (a command timeout). What it leaves is removed by the next run of the same
  command, before that run makes its own: `checks.py` names each clean tree after its process
  (`erp-checks-<pid>-…`), removes every tree whose process is gone (or, named before this rule, untouched for an
  hour), and prunes git's list of worktrees. A tree still in use by a running process is kept.
- A clean tree that cannot be made or filled leaves no folder and no worktree behind.
- Test reports written at the repository root (`reports/`, pytest's `--junitxml`) are ignored by git (`/reports/`,
  anchored so that `.claude/scripts/reports/` stays tracked), so that no run's leftovers can be committed.
- The clean trees, pytest's temporary files beside them and the sweep of stale trees live on disk, in
  `<parent>/.<repository>-erp-checks/` beside the main checkout, never in `/tmp` (a memory file system with a quota for
  each user) and never under `.git`, where git would take a test's folders for part of the repository.
- Test tools keep their temporary files with the run that makes them: in a clean tree, pytest writes them beside the
  tree (`--basetemp`), and they are removed with it, never left in `/tmp/pytest-of-<user>`.
- **What a pytest run outside the checks leaves in `/tmp/pytest-of-<user>` is swept** (L-204): a worker's own
  `uv run pytest` in its worktree, and the SubagentStop hook's, write there, and pytest never removes the folder of a
  killed run (its `.lock` stays, for three days). `StalePytestRuns` removes every `pytest-<n>` and `garbage-*` folder
  there whose `.lock` names a process that is gone and that has been left unwritten for 2 minutes, or that has no
  process id and has been left unwritten for 15 minutes. **A folder whose lock names a running process is never
  removed.** The sweep runs with the sweep of stale trees at the start of each `checks.py` run, and at each stop of a
  sub-agent (`check_touched.py`); it never fails a run, a folder it cannot read or remove being a warning. The tests
  point pytest's temporary root (`PYTEST_DEBUG_TEMPROOT`) at each test's own folder, so that neither a pytest a test
  starts nor the sweep touches the machine's.
- **Every command a worker runs in its worktree keeps its temporary files beside the main checkout** (L-205): the
  PreToolUse hook on Bash (`guard_git.py`, `TempRedirect`) starts each command run in `<main>/.claude/worktrees/<name>`
  with `export TMPDIR=<folder> TMP=<folder> TEMP=<folder>`, the folder being `worker-<name>-tmp` in
  `<parent>/.<repository>-erp-checks/`, so that pytest's `pytest-of-<user>` and every other tool's scratch files leave
  `/tmp`. It decides no permission, a refusal of another guard wins, and the main session's commands outside a worker
  worktree are left as they are. **The folder goes with its worktree**: `ticket_tree.py integrate` removes both, and
  the sweep of stale trees at the start of each `checks.py` run and each stop of a worker (`check_touched.py`) removes
  the folder of every worker worktree that is gone, however it went, never one whose worktree is still there.
- An agent that makes a scratch worktree, branch or file for its own work removes it when that work is done; the
  workers' worktrees go with their integration (TKT-25).
- **No process outlives the run that started it.** Every command `checks.py` and the SubagentStop hook run starts a
  process group of its own (`start_new_session`, `GroupRuns`), and the whole group gets `SIGTERM`, then `SIGKILL`
  after 5 s, when the command runs past its timeout, when it ends with children still running, or when the harness
  command gets `SIGTERM` or `SIGHUP` (turned into `SystemExit`) or `SIGINT`, so that its `finally` blocks also release its
  slot and remove its clean tree). A harness process killed outright (`SIGKILL`) leaves nothing either: one watchdog per
  harness process, in its own session, holds the list of the running groups on a pipe and kills them when the pipe
  closes. No agent relaunches a killed or timed-out check in the background (TKT-6).

**Why:** `/tmp` is a memory file system with a quota for each user. On 2026-11-28 the leftovers of the harness (the
clean tree of a killed check run, 929 MB, and pytest's old folders, 954 MB) filled it, and two tickets stopped on
checks that could not write their files. On 2026-12-01 a check that ran out of time was killed alone, as
`subprocess.run` does: its pytest-xdist workers, node and docker children kept running, a verifier relaunched
`nohup checks.py` on top of them, and the load reached 100 to 150 on 22 cores with memory and swap full. On
2026-12-30 `/tmp` ran out of inodes, 108 of 1,048,576 left: 798,000 were in `/tmp/pytest-of-<user>`, 648,000 of them in
the folder of one whole-suite pytest a worker had started in its worktree and a timeout had killed, its xdist workers'
35,245 `log-state` folders included. The same day, between 05:08 and 05:13, `/tmp` went from 8,165 free inodes to none
again: one **live** pytest a worker had started in its worktree held 407,750 files in `/tmp/pytest-of-<user>`, which the
sweep of killed runs rightly left alone. Claude Code keeps its own temporary files in `/tmp`, so no command of the main
session could start, and a fixer of T9.39 failed (L-205).

**Check:** the tests of `tests/harness/checks/test_checks_cleanup.py` pass (a killed run's tree is removed, a running
one is kept, a tree that cannot be made leaves nothing, pytest's folder goes with the tree), and those of
`tests/harness/checks/load/test_group_runs.py` (a timed-out command's grandchild is dead afterwards, a command that
ends leaves no child, a harness process stopped by `SIGTERM` or killed by `SIGKILL` takes its command's whole group
with it), and those of `tests/harness/checks/gaps/test_pytest_temp_sweep.py` (a killed run's folder in
`/tmp/pytest-of-<user>` is removed, a live run's and one still written are kept, only pytest's numbered folders are
touched, the sweep never fails, and both `checks.py`'s sweep and the SubagentStop hook run it), and those of
`tests/harness/worker_temp/test_temp_redirect.py` (a command run in a worker worktree, or in a folder inside it,
exports its folder beside the main checkout and its tools write their temporary files there, the rest of the call is
kept and no permission is decided, the main session's commands are left as they are, a refusal wins, a command is
never given its folder twice) and `tests/harness/worker_temp/test_worker_temps.py` (the folder is beside the main
checkout, outside it and `.git`; the sweep removes a gone worktree's folder, keeps a live one's, touches nothing else
and never fails; `checks.py`'s sweep, the SubagentStop hook and the integration of a worker remove it);
`grep -n 'tkt-27' .claude/rules/tickets.md docs/harness/rules/tkt-27.md` finds the index entry and the heading.
