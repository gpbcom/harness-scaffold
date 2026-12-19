# <a id="tkt-24"></a>TKT-24: Harness scripts run anywhere

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-24).

**Rule:** a harness script never needs, unless it is its purpose:

- a local `develop` branch (CI checks out a pull request alone): it finds `develop`, then `origin/develop`, then
  `HEAD` (`roadmap_gantt.develop_ref()`); **a merge base or a diff against `develop` is taken from `origin/develop`
  when it exists, never from a stale local `develop`**, which the harness never updates (`checks.py` fetches it first,
  then `CheckRepository.changed_files` falls back to the local branch, then to `HEAD`); a fetch of `develop` that
  fails logs a warning and the `origin/develop` already fetched is used (`SharedBranch.shared_start`, L-127);
- the full history (CI's checkout is shallow): a date or a commit it cannot find falls back to `HEAD`;
- GitHub (CI has no login, a dry run touches nothing): reading GitHub is optional and a missing answer means "nothing
  known", never a stop;
- Claude Code's configuration folder at `~/.claude`: a script that reads the transcripts (`progress.py`) reads them
  under `CLAUDE_CONFIG_DIR` when it is set, as it is when the project runs on another Claude account, and under
  `~/.claude` only without it.

**Why:** a pull request can fail in CI again and again on these assumptions, which every local run meets. When the
project runs on its own Claude account (`CLAUDE_CONFIG_DIR`), the progress reports and the timings would read the
other account's folder and find no run.

**Check:** `tests/harness/checks/origin/test_checks_origin_develop.py` (a file added to `origin/develop` after the
local `develop` and deleted by the ticket is listed), the tests of `tests/harness/board/test_board.py` (a dry run with a `gh` that always fails, `develop_ref`
without `develop`) and of `tests/harness/progress/test_progress.py` (the transcripts of `CLAUDE_CONFIG_DIR`) pass, and CI
runs every harness test in its own shallow checkout; `tests/harness/ticket_tree/branch_rebuild/test_branch_rebuild.py`
(a rebuild whose fetch fails warns and replays onto the `origin/develop` it has) passes.
