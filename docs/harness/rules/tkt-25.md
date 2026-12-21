# <a id="tkt-25"></a>TKT-25: A branch lives as long as its work

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-25).

**Rule:**

- Every branch, local and on GitHub, has one verdict against `origin/develop`, printed by `python3
  .claude/scripts/tickets/tickets.py branches`, which the person runs with the `tickets-branches` skill (TKT-34):

  | Verdict | Means | What happens |
  | --- | --- | --- |
  | 🔒 protected | `develop`, `master` | Never rebased, reset, force-pushed or deleted. `master` moves only through a release or a hotfix pull request (TKT-15) |
  | 🔄 open | The branch checked out in the main checkout, an open ticket's branch, `feature/tickets`, and a worker's `worktree-*` branch while its worktree is in use | Left alone |
  | 🧹 merged | An ancestor of `develop` | Deleted |
  | 🧹 integrated | Every change already in `develop` under other commits (`git cherry`), as after a history rewrite | Deleted |
  | 🧹 superseded | A worker's or a ticket's branch whose own commits all belong to done tickets (TKT-23): attempts `develop` replaced; a leftover `<repo>-tickets/<ID>` folder of a done ticket | Deleted, **never rebased** |
  | 🌱 live | Commits of its own | **The only branches rebased onto `develop`** |

- **"Rebase the branches" means the 🌱 live ones.** A 🧹 branch is never rebased: its rebase would bring back code
  that `develop` replaced, or replay commits already there.
- `tickets.py prune` (the `tickets-prune` skill, TKT-34) deletes every 🧹 branch, locally and on GitHub, with its
  worktree, once the tickets are merged. **Nothing is deleted without a backup:** it first writes one bundle in
  `.git/erp/backups/` holding every branch it deletes and, under `refs/erp-backup/`, the uncommitted work of every
  worktree and folder it removes. It prints the command that restores them. `prune --dry-run` says what it would delete
  and changes nothing. The backup reads each worktree with the Git LFS filter off: it keeps the pointers a worker holds,
  and never runs `git-lfs` on every file of the checkout, which made the prune of P0's 60 workers outlast its timeout.
- A worker's worktree and branch never outlive the ticket: `ticket_tree.py integrate` removes them once integrated,
  and `prune` removes what a stopped run left. **A worker's branch is in use only while its worktree is**: locked by
  Claude Code, named after a workflow run that still runs (`worktree-wf_<run>-<n>`, read from the run's journal,
  `LiveWorkflows`), or named by a pending hand-off of an open ticket; a worker branch named after no run keeps the
  older rule, open while a ticket is open. Every other worker branch is judged like any branch, so the worktrees of
  finished runs no longer pile up while tickets are open (about 110 on 2026-12-03).
- **After a merge, the branches follow `develop` by themselves** (the person's request of 2026-12-03):
  - on GitHub, `rebase-branches.yml` runs when `automerge.yml` ends and on a person's push to `develop`, and has
    GitHub rebase onto `develop` every open pull request to it that is behind (`updatePullRequestBranch`, `REBASE`),
    pushed with `RELEASE_TOKEN` so that CI checks it and automerge can merge it; a draft, a fork, `feature/tickets`
    and a branch that conflicts are left, the conflict reported;
  - locally, the `SessionStart` hook `.claude/hooks/session/sync_branches.py` starts `tickets.py sync` in the
    background (log in `.git/erp/sync.log`), in the main checkout only: under a lock, it fetches, deletes the 🧹
    branches and their worktrees after the backup bundle, and rebases each 🌱 live branch onto `origin/develop`, in
    its clean worktree or in a temporary one beside the main checkout, always removed. A branch with uncommitted work,
    the main checkout's branch and a branch that conflicts are left, each with a line; it never pushes, never rebases
    `feature/tickets` and never touches `develop` or `master`. `HS_BRANCH_SYNC=0` turns it off. A merge happens on
    GitHub, and a local repository only learns of it when it fetches: every session start fetches.
  - **the main checkout follows `develop` when its branch has no commit of its own** (`CheckoutFollower`): the same
    `sync` fast-forwards `feature/tickets` in the main checkout to `origin/develop` (`git merge --ff-only`, ⏩) when,
    and only when, its head is an ancestor of `origin/develop` and no file changed between the two is changed, staged,
    deleted or untracked (ignored ones included) in the checkout. Every uncommitted and untracked file stays exactly
    as it is, and every ticket that lives in the main checkout records its new start. A file of a `.graphify/` folder
    both changed is no overlap: its working copy is put aside and written back, since no ticket commits a graph and
    the graphs are drawn again when the phase ends (TKT-16, TKT-29). Otherwise the branch is left, with a ⏸️ line naming the commits of its own or the
    overlapping files, and while a `prepare` or a `finish` runs it waits for the next sync. **A `feature/tickets`
    whose commits conflict with `develop`** (`git merge-tree`, as GitHub would merge its pull request) gets a ⚠️ line
    instead, naming the conflicting files and the command that repairs it,
    `python3 .claude/scripts/tickets/ticket_tree.py finish --ticket <ID>` for its last ticket (TKT-5, L-121): the sync
    itself never rebuilds or pushes `feature/tickets`. It makes no commit,
    rewrites nothing and does nothing twice; `sync --dry-run` says what it would do.
- **An open pull request GitHub cannot rebase is rebuilt and pushed by the harness** (L-105): when a ticket's branch
  conflicts with `develop`, even in a generated file only, `ticket_tree.py refresh --ticket <ID> --push` replays its
  commits on `origin/develop`, regenerating the generated files, and force-pushes it with a lease on the head the remote
  had at the last fetch, never `develop` or `master` (TKT-5). It fetches `develop` once it holds the finish lock and
  again after its rebuild, and rebuilds once more when `develop` moved meanwhile, as `finish` does
  (`BranchRebuild.land`, L-128). A hand force-push stays refused by the guard. `finish` lands the ticket's commit on the
  `origin/develop` it fetches just before its push, and, run again on a published `feature/tickets` that conflicts,
  does the same replay and pushes it with a lease on the head the remote had before it fetched (L-121): the replay of a
  branch already pushed is what this rule allows for it, never a merge commit.
- **A file the replay conflicts on is merged by hand, never with a merge commit** (L-114): `refresh` refuses with
  nothing changed and names the file, its two sides (`git show origin/develop:<file>`, `git show <commit>:<file>`) and
  what to run. The person writes the file in the ticket's home as it must read on top of `origin/develop`, with no
  conflict marker, then runs `ticket_tree.py refresh --ticket <ID> --merged <file> [--push]` (one `--merged` per file):
  that working copy is the file of the replayed commit. A conflicting file not named, or one still holding a conflict
  marker, refuses as before, with nothing changed. **A `--merged` copy that drops a line `develop` added since the
  branch's base is refused too, with nothing changed** (`AddedLines`, L-145): its message names the file and the first
  lost lines, and the person merges them in, never works around it (TKT-19).

**Why:** after a few weeks of parallel tickets, a repository holds many local branches, merged branches on GitHub and
worker worktrees, most of them with no work of their own. Worker branches hold first attempts that later fix rounds
replaced, and worktrees hold uncommitted copies: rebasing them puts old code back on top of `develop`, and deleting
them by hand loses it with no way back. `master`, far behind, would be rewritten outside GitFlow. The ticket
workflows run every gate step from the main checkout, so a harness fix merged on `develop` does nothing until the
main checkout's branch holds it: on 2026-12-18 `check_plan_paths.py T5.22` still printed the two refusals #385 had
removed, `feature/tickets` being 17 commits behind `develop` with no commit of its own, and nothing in the harness
moved it (L-117).

**Check:** `tests/harness/tickets/sync/` (a finished run's worker is pruned, a live run's, a locked or a handed-off
one is kept; sync rebases, leaves and aborts as above, twice changes nothing;
`tests/harness/tickets/sync/test_main_checkout_follows.py`: a main checkout behind `develop` is fast-forwarded with
its uncommitted and untracked files kept, one with a local change to a file `develop` changed or a commit of its own
is left and reported, a branch whose commit conflicts with `develop` names the `finish` that repairs it, a graph both
changed keeps its working copy), `tests/harness/sync_branches/` (the
session hook returns at once and stays off where it must), `tests/harness/wiring/test_harness_settings.py` (the hook
is wired) and `tests/ci/workflows/branches/` (the GitHub rebase) pass; the tests of `tests/harness/tickets/test_branches.py` (verdicts, backup before deletion, dry run, workers
kept while a ticket is open, GitHub branches, leftover folders) and of `tests/harness/gitflow/test_gitflow.py` (the
PreToolUse hook `.claude/hooks/guard_git.py` refuses a rebase, a reset or a forced push of `develop` or `master`; the
pre-push hook refuses deleting them) pass; `tests/harness/ticket_tree/refresh/test_ticket_tree_refresh_push.py` (a rebuilt branch of an open pull request
is pushed with a lease on its published head, and a remote branch that moved is never overwritten),
`tests/harness/ticket_tree/branch_rebuild/test_branch_rebuild.py` (a rebuild lands on the `develop` pushed after the
last fetch, and a refresh whose `develop` moved during its rebuild lands on the new head) and
`tests/harness/ticket_tree/refresh/test_ticket_tree_refresh_merged.py` (a replay that conflicts on a file not generated
refuses and says how to merge it; with `--merged` the hand-merged file lands in the rebuilt commit, with no merge
commit, and is pushed; a conflicting file not named or holding a conflict marker is refused with nothing changed) pass; `grep -n
'tkt-25' .claude/rules/tickets.md docs/harness/rules/tkt-25.md`
finds the index entry and the heading.
