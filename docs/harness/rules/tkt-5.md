# <a id="tkt-5"></a>TKT-5: Worktrees, hand-offs and one commit per ticket

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-5).

**Rule:**

- Every running ticket works in the **main checkout**, its *home*, on the branch `feature/tickets` that they all share
  (TKT-15, TKT-16). `python3 .claude/scripts/tickets/ticket_tree.py prepare` puts the main checkout on it (from
  `origin/develop` when no other ticket runs) and records the ticket's own files in `.git/erp/<ID>/state.json`,
  starting with `docs/tickets/<ID>/`, where its documents stay.
- **No intermediate commit.** Until the ticket is done, its work (code, tests, documents) stays **uncommitted** in the
  main checkout, beside the other running tickets' work. No agent runs `git commit`, `git merge`, `git rebase`, `git
  stash`, `git reset` or `git push`: the PreToolUse hook `.claude/hooks/guard_git.py` refuses them on `feature/tickets`
  and in a worker's worktree. It judges the branch of the folder the git write runs in (its `git -C`, else the last
  `cd` before it), not only the session's: a `feature/harness-*` worktree commits while tickets run, and a `cd` into
  the tickets' checkout is refused; a read-only command named like a write (`git merge-base`) passes. A `cd` in a
  subshell `( ... )` holds for the rest of that subshell only, nested ones included: `(cd <worktree> && git commit)` is
  judged in the worktree, `(cd <worktree>) && git commit` in the session's folder, and a command whose parentheses it
  cannot be sure of (one quoted or escaped alone, unbalanced, a `case` pattern) follows no subshell `cd`. It reads the
  command as the shell does: split on new lines, `&&`, `||`, `;`, `|` and `&`, with heredoc bodies, comment lines and
  `\` continuations removed, and with the variables the command itself assigns (`NAME=value`, `export NAME=value`)
  expanded in a `git -C` or a `cd`; a variable it cannot expand keeps the session's folder. Every step goes
  through
  `ticket_tree.py`, which compares git *trees* (never commits) on a temporary index.
- Every worker runs in its own git worktree and changes only its task's files:
  - its first step, `ticket_tree.py start`, moves the worktree to the home's commit if `develop` moved since, copies
    the ticket's uncommitted work (earlier waves, `TICKET.md`, `PLAN.md`) into it and records the tree it starts from;
    before anything else, it turns the Git LFS filter off in the worker's own config (`extensions.worktreeConfig`)
    when its LFS files are pointers, so that no git command of the worker runs `git-lfs` or downloads an image,
    and the main checkout keeps its filter;
  - its last step, `ticket_tree.py handoff --task <task id>`, saves its own changes since that tree as a patch in the
    shared git directory (`.git/erp/<ID>/pending/`);
  - **it writes only in its own worktree** (L-192): a throwaway file goes in the worktree's `.scratch/` folder, which
    git ignores, so the hand-off leaves it out. A test-writer, implementer, frontend-implementer or doc-writer, its
    fixers included, never writes, moves or removes anything in a Claude Code session's folder
    (`/tmp/claude-<uid>/...`, the coordinator's scratchpad and task outputs) outside its worktree: the PreToolUse
    hooks refuse its `Write`, `Edit`, `MultiEdit` and `NotebookEdit` there (`guard_ownership.py`) and its Bash
    redirections and writing commands (`guard_git.py`), through `ScratchGuard`, which tells a worker by the payload's
    `agent_type`. The main session keeps its scratchpad.
  - **no Bash command waits on the tool's standard input** (L-220): the Bash tool's stdin is a socket that never
    closes, so `guard_git.py` refuses, for every caller, a simple command whose program is `cat` with no file operand
    (or `-`), no `<`, `<<` or `<<<` input and no pipe feeding it, such as `cat > x 2>/dev/null;` (`StdinGuard`). A file
    is written with a heredoc, `cat > x <<'EOF'`, or the Write tool; a heredoc body and a quoted text are no commands.
- After each wave, the **integrator** runs `ticket_tree.py integrate` with the wave's task ids in task order: it applies
  each patch to the main checkout, adds the files it changes to the ticket's own files, stops at the first conflict for
  the integrator to resolve, removes the integrated worktrees and records the task ids (TKT-11). `ticket_tree.py diff`,
  `changes` and `docs`, and the verifier's `checks.py`, look at the ticket's own files only.
- **A fix of the coordinator is tracked.** When the coordinator (the person's session, never a worker) changes in the
  home a file no task of the plan owns, to unblock the ticket (a backlog line in `pyproject.toml`), it runs
  `ticket_tree.py track --ticket <ID> --path <file> [--path ...]` at once: each file joins the ticket's own files in
  `state.json`, so that `diff`, `changes`, the verifier's clean tree and `finish` include it. `track` refuses a
  worker worktree, a ticket not prepared, a path that names no file of the repository and a file another open ticket
  holds (its folder, the files its tasks changed or those of its plan, as the start rule's file lock, TKT-16), and
  then adds nothing; run again, it adds nothing twice (TKT-23). Nobody edits `state.json` by hand.
- **An adopted file is the ticket's own.** `ticket_tree.py adopt`, which gives a blocked task a file no task of the
  plan owns, records each file it gives that is in the home or in `HEAD` as the ticket's own, through `track`, a
  deleted one included, so that the verifier's clean tree and `finish` delete it too (L-108); a file not written yet
  is recorded by `integrate` once a hand-off brings it.
- When the ticket is done (TKT-6), the documents are written first, and the run stops for the person's code review
  (TKT-18). Once the person approves the push, the next run checks the code again, then the integrator runs
  `ticket_tree.py finish`:
  **one commit** on `feature/tickets`, titled with the title of `TICKET.md`, holding **only the ticket's own files**
  (the other running tickets stay uncommitted), pushed, and the pull request of `feature/tickets` opened or updated
  (TKT-15). **The commit is signed off and co-authored**: its message ends with `Signed-off-by:` and the identity
  git commits with in the home (`user.name` and `user.email`, the DCO of
  [D376](../../specs/06-decisions/vision/d376-contributions-dco-then-foundation.md)), then the `Co-Authored-By:` line
  as its last line, written once in `CommitTrailers.CO_AUTHOR`
  (`.claude/scripts/bootstrap_harness/tickets/tree/finish/commit_trailers.py`), and so does the local merge; without an
  identity, `finish` refuses and commits nothing. One finish at a time: a lock in `.git/erp/` serialises them. The
  commit and the push are the last writes of the run, so `PROGRESS.md` does not record them: git and the pull
  request do. Without a remote, `finish` merges the branch into `develop` locally with `--no-ff`.
- **A finish never publishes a commit that does not land on the current `origin/develop`** (L-121). Just before the
  push, `finish` fetches `develop` again and, when it moved while the locks were rebuilt, it
  replays the branch's own commits on it as `refresh` does (`develop_moved` in its output), at most three times. A
  generated file that conflicts (a lock file, a file of a `.graphify/` folder, the importers map, the one list of
  `BranchRebuild._is_generated`) takes `develop`'s version; a lock file and the importers map are then written again
  from the merged code, and a graph is not drawn, since graphs are drawn only when a phase ends (TKT-29); a conflict on any other file stops the finish with the
  files named and what to run, and nothing is published. A branch whose published commits the replay rewrote is pushed
  with a lease on the head the remote had before the finish fetched (`TicketPublisher.republish`), never with a bare
  `--force-with-lease` after a fetch: a commit pushed since is never overwritten. So **`ticket_tree.py finish --ticket
  <ID>` run again repairs a published `feature/tickets` whose pull request conflicts with `develop`**: it rebuilds the
  branch there and pushes it to its open pull request; `tickets.py sync` names that
  command when it finds such a branch (TKT-25).
- **A finish commits only the files its state records, and pushes nothing outside them** (L-123). The ticket's own
  files are read from `.git/erp/<ID>/state.json` only: a ticket with no state (its first finish removed it) commits
  nothing, and `finish` run again only publishes the commit its branch holds; a state that records no own files (one
  written before TKT-16, the whole checkout) is refused on `feature/tickets`. Before any push, `finish` lists the
  commits that `origin/develop` and the published head lack, whose subject is the ticket's or names no ticket, and
  refuses, pushing nothing, when one changes a file outside the ticket's own files, its folder `docs/tickets/<ID>/`,
  the lock files and importers map it writes again, and the files of its commits already published
  (`PushScope`, `.claude/scripts/bootstrap_harness/tickets/tree/scope/push_scope.py`). A ticket in its own home on
  `feature/<ID>` owns its whole worktree.
- **A ticket's own files are repository paths, never paths inside a worker worktree** (L-172). `track`, and `adopt`
  through it, store a path a worker wrote as `.claude/worktrees/<name>/<file>` or as an absolute path as the
  repository names it (`RepositoryPath`), and every reader of `state.json`, `finish` first, reads each recorded path
  the same way and lists it once: a state written before still finishes, and a path that names no file of the
  repository once read (one still under `.claude/worktrees/`) is left out with a `WARNING`, never handed to `git add`.
- **Lock files are rebuilt for the commit.** When the ticket changed a `pyproject.toml` or a `package.json` (or the
  lock itself), `finish` commits `uv.lock` and `pnpm-lock.yaml` rebuilt with `uv lock` and `pnpm install
  --lockfile-only` in a clean tree of `HEAD` holding only the ticket's own files, never the shared checkout's lock,
  which holds every running ticket's changes; the working copy is left as it is for them. A lock that cannot be
  rebuilt stops the commit with the tool's output; a missing `uv` or `pnpm` leaves the lock as it is, with a note
  (TKT-24).
- A ticket that stops keeps its work uncommitted in its home, and `/ticket-run` continues it (TKT-11).
- **Only `finish`, `fixup` and `refresh --push` push**, and only `feature/tickets` or a ticket's own `feature/<ID>`.
  Nothing is ever pushed to `develop` or `master` by hand (TKT-15).
- A finished ticket whose open pull request GitHub cannot bring up to date (a conflict, even in a generated file) is
  rebuilt and published again by `ticket_tree.py refresh --ticket <ID> --push`, in the main checkout on
  `feature/tickets` or in the ticket's own home on `feature/<ID>` (L-105): it replays the branch's own commits on
  `origin/develop`, as `refresh` does, then pushes it with `--force-with-lease` on the head the remote had at the last
  fetch, never anything else, and prints what it pushed (`push`: `old`, `new`, `pull_request`). Before changing
  anything it refuses another branch, a branch never pushed and one with no open pull request; it refuses to push a
  branch that lacks the ticket's commit or a commit of its published head, and a remote branch that moved since the
  fetch. Run again, it pushes nothing (TKT-23). Fetch first.
- A finished ticket whose pull request goes red is fixed by `ticket_tree.py fixup --ticket <ID> --subject <what it
  fixes> --path <file>...`, in the main checkout on `feature/tickets`, or in the ticket's own home on `feature/<ID>` (L-70): it commits only the paths given, as a
  second commit of the ticket (`<ID>: <subject>`), and pushes it to the same pull request, under the finish lock. It
  refuses a ticket with no commit that `develop` lacks, a branch with no open pull request, a file another open ticket
  holds, and paths with no change. `/ticket-run` on such a ticket stops with that command as its next step.

**Why:** the history of `develop` gets one readable commit per ticket and its merge, instead of one commit per task
and one merge per wave, and a ticket that stops halfway leaves nothing half-finished in the history. Parallel agents
never edit the same checkout; parallel tickets share one, but each commits only its own files. In T1.17 the
coordinator added a backlog line to `pyproject.toml`, which no task owned: the verifier's clean tree left it out, the
checks failed twice more, and the one commit would have lacked it until `state.json` was edited by hand. In T5.28
two Markdown templates were moved from `src/hscaffold/module/ticket/run/prompt/template/` to
`src/hscaffold/conf/templates/ticket/run/` and `prompt.py` changed, all adopted into K31: `adopt` wrote them in the
plan only, so the next verify still failed on data-placement, its clean tree holding the old files, until `track` was
run with the same paths. On 2026-12-18 T5.22's finish checked `develop` at 19:51,
then drew its graphs for 21 minutes while #388 and #389 merged: its commit sat on the old `develop`, its pull request
#390 conflicted on three graphs, CI never started and the tickets behind it waited, since GitHub cannot merge or update
a conflicting branch (L-121). At 21:41 the same day, `finish` was run again to repair #390: T5.22's state was gone,
the empty state read as the whole checkout, and a second commit `Tasks: none recorded.` pushed 74 files that were not
T5.22's, the person's `.claude/github.json` and `.gitignore`, ten other tickets' documents and another ticket's
unmerged code, to the public repository (L-123). On 2026-12-24 a test-writer of T5.19 wrote
`scratchpad/probe/test_probe.py` into the coordinator's scratchpad, the folder Claude Code gives every subagent of the
session, and wiped the coordinator's log of the live runs there (L-192). On 2027-01-01 a commit in a `feature/harness-*`
worktree written `(cd <worktree> && git commit)` was refused as a hand commit on `feature/tickets`, while
`git -C <worktree> commit` passed: the guard did not follow a `cd` inside a subshell (L-217). The same day two implementers of T9.50 each began a command
with a bare `cat > .scratch_k10.py 2>/dev/null;` or `cat > /dev/null &&` before their heredoc: that `cat` read the Bash
tool's standard input, which never closes, and each worker lost 10 minutes to the tool's timeout (L-220).

**Check:** `tests/harness/gitflow/test_guard_follows_cd.py` fails when a write after a `cd` in its own subshell
(nested or not) is not judged on that subshell's folder, or a `cd` in a subshell reaches a write after it closes;
`tests/harness/scratch_guard/test_scratch_guard.py` fails when a worker's write or Bash command into a
session's folder is let through, the main session's is refused, or a worker agent's instructions or `.gitignore` lose its
`.scratch/` folder (L-192); `tests/harness/stdin_guard/test_stdin_guard.py` fails when a `cat` that reads the Bash
tool's standard input runs, the two commands of T9.50 included, or when a `cat` given a file, a `<` or heredoc input or a
pipe, or a `cat` only quoted or in a heredoc body, is refused (L-220); `git log develop` shows one commit per ticket and its merge; `python3 .claude/scripts/tickets/ticket_tree.py status
--ticket <ID>` lists the tasks integrated so far; the tests of `tests/harness/ticket_tree/` pass, among them
`finish_locks/` (the committed `uv.lock` and `pnpm-lock.yaml` hold the ticket's package and not the other ticket's,
and a missing tool leaves the lock with a note), `finish_trailers/` (the commit and the local merge end with the
sign-off, then the co-author line, and `finish` without a git identity commits nothing), and
`track/test_ticket_tree_track.py` (a tracked fix reaches the diff, the verifier's clean tree and the commit, tracking
again adds nothing, and a file another open ticket holds, a worker worktree or a path outside the repository is
refused with nothing added),
`fixer_files/test_ticket_tree_adopt.py` (a changed file and a deleted file that `adopt` gives a task are in the
ticket's recorded paths and in the verifier's clean tree), and
`refresh/test_ticket_tree_refresh_push.py` (a rebuilt branch, GitHub's merge of develop included, is pushed to its open
pull request with a lease on its published head; a remote branch that moved is never overwritten, a branch never
pushed, with no open pull request or another branch is refused with nothing changed, and run again it pushes nothing),
`finish_onto_develop/test_finish_onto_develop.py` (a `develop` that moves during the finish gets the commit on top of
it; a graph both sides changed takes `develop`'s version and none is drawn; a source file both changed stops the finish with
nothing published) and `finish_onto_develop/test_finish_republish.py` (a published branch that conflicts with
`develop` is rebuilt and pushed with a lease by the next finish; a commit pushed since the last fetch is never
overwritten), `track/test_ticket_tree_worktree_paths.py` (a state that names `mkdocs.yml` also by its worker
worktree path finishes and commits it once, one that names it only so commits the repository file, and a tracked worker
worktree path is recorded as its repository path), and `finish_onto_develop/test_finish_own_files.py` (a finish in a checkout that holds another ticket's
and the person's uncommitted files pushes exactly one commit of the ticket's own files and leaves the others
uncommitted and unchanged, also when run again to repair its published branch; a commit of the ticket that holds
another file is never pushed). Before a ticket's pull request merges, `git log --name-only origin/develop..HEAD`
shows one commit of the ticket, naming only its own files, its folder and the locks written again, never a `.graphify/` file (TKT-29).
