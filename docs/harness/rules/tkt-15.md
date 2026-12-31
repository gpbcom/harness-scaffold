# <a id="tkt-15"></a>TKT-15: GitFlow on GitHub

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-15).

**Rule:**

- The repository is the one of `.claude/harness.json` (`gpbcom/harness-scaffold`) on GitHub. `master` holds the releases, `develop` the next one (the default
  branch). Work happens on GitFlow branches only: `feature/<name>` (the roadmap tickets share `feature/tickets`,
  TKT-16; harness work is `feature/harness-<name>`), `bugfix/<name>`, `release/<version>`, `hotfix/<name>`.
- `develop` and `master` change **only through pull requests**, merged with a merge commit (squash and rebase merges
  are turned off). The pull request of `feature/tickets` goes to `develop`: one commit and one `Closes #<issue>` per
  finished ticket (and a `<ID>: <subject>` fix-up commit when its checks went red, `ticket_tree.py fixup`, L-70), titled with the ticket's `TICKET.md` title when it holds one ticket
  (`T0.10: Observability base`), `Tickets T0.10, T0.12` when it holds several. A release goes `release/<version>` →
  `master`, tagged `v<version>`, then back to `develop` by its own pull request, all by itself (TKT-26); a hotfix the
  same way.
- `ticket_tree.py finish` labels the ticket's pull request `automerge`: the workflow `.github/workflows/automerge.yml`
  merges it once every check of its head commit has passed (CI, `gitflow`, `Package binaries`), each check judged by
  its latest run only (check runs by app and name, commit statuses by context, the highest id deciding), so a failure that a later
  run of the same check passed no longer holds the merge and a latest run still queued keeps it waiting. Then
  `.github/scripts/releases/close_done.py` **closes the issues the pull request closes** (those GitHub links to it and those
  its body names, `Closes #<issue>`), then every epic and phase whose sub-issues are all closed, then every milestone
  left with no open issue: GitHub closes the issues a pull request names only when a person merges it, never when
  the workflow's `GITHUB_TOKEN` does, and never closes a parent issue or a milestone at all. The workflow then
  deletes the head branch unless it moved since (TKT-25). A failing check leaves it open for the person.
- `automerge.yml` runs again each time **any workflow that checks a pull request** finishes (`workflow_run` on CI,
  `gitflow` and `Package binaries`, every workflow with a `pull_request` trigger), whichever ends last or is run again,
  so a pull request whose checks are all green never stays open for want of a run (L-136). A run that ends failed or
  cancelled merges nothing. Once every check passed, a GitHub API call that fails for a moment (reading the title,
  merging) is made again, three times at most, a short wait apart, and a merge whose answer was lost but which GitHub
  made is not made again (L-137); no check is ever judged again.
- `.github/workflows/gitflow.yml` checks every pull request: the branch is a GitFlow branch, it targets the right base,
  and a ticket's title starts with its ID.
- The git hooks of `.githooks/` (`python3 .claude/scripts/tickets/tickets.py setup`, run once per clone with the
  `tickets-setup` skill, TKT-34) refuse a commit on `develop` or `master`, a commit by a worker, a branch outside
  GitFlow, a ticket commit without its ID, and a push to `develop` or `master`. `HS_GITFLOW_BYPASS=1` is the person's
  own bypass, for one command typed in their terminal: the first push of `develop` and `master` to GitHub, or a release
  tag pushed by hand; an agent never sets it. The PreToolUse hook `.claude/hooks/guard_git.py` refuses `--no-verify`
  everywhere and asks before any push to `develop` or `master`.
- Commits carry the identity configured for this repository (`git config user.email`), never another one.

**Why:** pull requests give every merge its CI run, its review trail and its issue; GitFlow keeps releases apart from
the work in progress. A private repository of a free account has no branch protection, so the hooks and the
`automerge` and `gitflow` workflows hold the rules instead.

**Check:** the tests of `tests/harness/gitflow/`, `tests/ci/workflows/test_gitflow_workflows.py` (among them
`test_automerge_runs_again_when_any_workflow_that_checks_a_pull_request_finishes`: every workflow with a
`pull_request` trigger is listed in the `workflow_run` of `automerge.yml`), `tests/ci/release/test_automerge.py`
(among them `test_a_merge_that_fails_for_a_moment_is_made_again`), `tests/ci/close_done/` (the issues,
epics, phases and milestones a merge finished are closed) and `tests/ci/workflows/test_ci_workflow.py` (among them
`test_the_test_job_leaves_room_above_its_slowest_runs`: the `checks` job of `ci.yml` has 45 minutes at least, so a
passing run is never cut and never holds the merge, L-169, L-205) and `tests/ci/workflows/test_ci_shards.py` (the
`checks` job runs the engine's tests in shards side by side, so a merge waits for the slowest shard only; it fails
when a test of `tests/`, `harness/` and `ci/` apart, is in no shard or in two, or two shards share a check name, which
`automerge.yml` would judge as one) pass;
`git log --merges develop` shows a merge of a pull request per ticket.
