# <a id="tkt-13"></a>TKT-13: Hooks format and check before hand-back

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-13).

**Rule:**

- The PostToolUse hook `.claude/hooks/format_edited.py` formats only the edited file, with the formatter of its language
  listed in `.claude/hooks/formatters.json`.
- The SubagentStop hook `.claude/hooks/check_touched.py` runs, in a worker's worktree only, the checks of the layers the
  task touched (`.claude/hooks/layer-checks.json`). Failures go back to the agent at most twice; after that the verifier
  decides. An agent that stops in the main checkout, in any of its sub-folders too, is no worker: nothing runs.
- **The hook is a light, early check; the verifier's `checks.py` is the full gate (TKT-6).** It reuses `checks.py`'s
  functions, and runs:
  - in the **worker's own worktree**, never in a clean tree: the worktree keeps its `.venv` and `node_modules` from one
    stop to the next, and a failure names the worker's folder. A file the worktree built but git ignores (T0.15's
    `dist/tokens.css`) can pass here: the verifier's clean tree still catches it;
  - **nothing at all for a change made only of documentation**: Markdown (`.md`, `.claude/**/*.md` included), `docs/`,
    a `README`, the `.graphify/` graphs (`CheckPlanner.only_documentation`);
  - `ruff check` and `ruff format --check` on the changed Python files (`backend/`, `plugins/`, `sdk/`, `tests/`,
    `.claude/`, `.github/`); `mypy` on each changed package, with the source folder as its own module root
    (`MYPYPATH`), as CI does;
  - **the tests of the change's own parts, never the whole `tests/`**: each changed package's own `tests/`, the folder
    of each changed repository test, and `tests/convention` when package or harness code changed; never every
    package's tests for a shared change, never the repository suite for a file under `.claude/`, `tests/` or
    `.github/` (`CheckSelectors._python_tests`). A failure only in the tests of the ticket's other tasks (written first,
    in the tree the worker started from) is theirs, not the worker's: a pytest failure, and a `mypy` error too
    (`"classify": "mypy"`, `FailureClassifier._classify_mypy`), as long as every file of its `error:` lines is such a
    test; any error in another file still sends the worker back (T6.08's K12 was refused twice for another task's
    test). **A failed `tests/convention` is judged on the files its breaches name, never on its own path**
    (`FailureClassifier._classify_pytest`, L-152): when every one belongs to another task of the ticket (in the tree
    the worker started from, not in `HEAD`) or to another open ticket (its files of TKT-16), the worker goes through
    with a note naming each file and its holder; a file of the worker, a folder holding one, a file nobody holds, or a
    failure that names no file still sends it back (T5.31's K09 and K10 were refused for a file of T8.05, integrated
    uncommitted in the shared checkout);
  - the front ends CI selects (every front end a shared package reaches), and `pnpm install --frozen-lockfile` before
    them **only where `node_modules` is missing** (`"unless": "node_modules"`), so that a `pnpm-lock.yaml` out of date
    fails here once, never a fresh install at every stop;
  - **the plan check only on the plans of tickets not done**: a done ticket's `PLAN.md` (`done_tickets()`, TKT-23) is
    history and never runs again, so a worker that restyles every `docs/tickets/*/` page is not judged on the json of
    plans written before a later rule (`"unless_done"`, `DoneHistory`, L-156); when done cannot be read, the plan
    is checked, with a note;
  - and two checks of the shared checkout (TKT-16): a file of the task that **another open ticket owns** (`integrate`
    would refuse it), and a folder that goes **over the limit of AGENT.md once the open tickets are merged**
    (`structure with open tickets`).
- **Its commands queue with the verifiers'**: once a command is planned, the hook holds one of the machine's heavy-work
  slots (`HS_HEAVY_SLOTS`, 2 by default, TKT-16) for the whole run. A hook that gets none within 1,200 s
  (`TouchedChecksRunner.WAIT_LIMIT_S`) runs no command, notes why, and leaves the checks to the verifier, before Claude
  Code's own timeout of the hook (1,800 s) would end it. Each command runs in a process group of its own, killed whole
  on its timeout or when the hook is stopped (TKT-27).
- Changes made only of tests (Markdown aside) do not run the tests, because the tests come first (TKT-4): the hook
  **loads** them instead (`pytest --collect-only`, the type check, `playwright test --list`). An import of code not
  written yet (a first-party module or name, or a project module of TypeScript) is expected; any other error sends the
  test-writer back.
- A missing tool is not a failure: the hook reports it and lets the task finish, as the environment check of TKT-6 does.
- **Formatting is made before review and before every commit, never found by a round** (the person's request of
  2026-12-03, to merge faster). `DerivedFiles.refresh` formats the ticket's changed Python files with the locked ruff
  (`PythonFormatter`), at `ticket_tree.py integrate` in the shared checkout, in `checks.py`'s clean tree, and at
  `finish`, which commits the formatted files with the mode they had (an executable stays one). A commit made with
  `git commit`, which `finish` never makes, gets the same from the git pre-commit hook: `.githooks/pre-commit` runs
  `gitflow.py pre-commit`, then `.claude/scripts/github/tidy_staged.py`, which formats the staged Python files, then
  stages them again; a file with changes that are not staged is refused with the command to run, and a missing ruff is
  a note. **No hook draws a README graph**: the graphs are drawn when the phase ends (TKT-29).

**Why:** style never reaches the person's review, the bottleneck of the roadmap, and a task comes back green. In P0,
39 of 97 verify rounds failed and 17 runs stopped on checks the worker never ran: another ticket's repository test
the change selected (T0.02, T0.10), a folder over five files once two tickets added to it (T0.08, T0.19, T0.24), a
`pnpm-lock.yaml` out of date (T0.07), a build output missing in a clean checkout (T0.15), and a `mypy` that found a
file under two module names (T0.05), which the hook's own `mypy` did too (LV-P0-01 of [the P0
report](../../tickets/HARNESS-EFFICIENCY-P0.md)). **On 2026-12-01 the hook itself overloaded the machine:** with one or two
tickets verifying, the load reached 100 to 150 on 22 cores and the 30 GiB of memory and the swap filled up. Each of up
to 8 workers' hooks made a clean tree of about 94,000 files with a new `.venv` at every stop, and ran the whole
repository suite (2,413 tests, about 8 minutes) for any change CI's `repository` flag selects, a doc-writer's `.md`
under `.claude/` included, while each verifier's `checks.py` made its own clean tree and ran it again. The hook now
checks the worker's own parts in its worktree, queued, and the verifier keeps the full gate
([the design of the checks' load](../check-load.md)).

**Check:** `tests/harness/tidy_staged/` (the pre-commit step formats and stages, refuses a partly staged file, lets a
missing tool through, and draws no graph), `tests/harness/layout/test_derived_files.py`,
`tests/harness/layout/test_finish_derived.py` and `tests/harness/ticket_tree/finish_modes/` (the refresh formats and
draws no graph, `finish` commits the files with their mode) pass; the tests of `tests/harness/check_touched/` pass: the main
checkout and its sub-folders left alone (`test_check_touched.py`), the selection (`test_check_touched_selection.py`,
`test_check_touched_layout.py`), the loads of tests written first and the open tickets (`runs/`);
`runs/test_check_touched_scope.py` fails when a documentation-only change (a `.claude/**/*.md` page among them) runs or
lists a check, when a package or harness change lists the whole `tests` suite or another package's tests, or when
`pnpm install` is listed where `node_modules` exists; `runs/test_check_touched_mypy.py` when `mypy` errors only in another task's test send the worker back, or when an error
in its own file lets it through; `others/test_check_touched_conventions.py` when a `tests/convention` failure only in
files of another task or another open ticket sends the worker back, or when one naming its own file, a folder holding
it, a file nobody holds or no file lets it through; `others/test_check_touched_done_plans.py` when a touched
`PLAN.md` of a done ticket (merged, or its issue closed) is plan-checked, or when the same plan of a ticket not done,
or one whose done state cannot be read, lets the worker through; `runs/test_check_touched_worktree.py` when the
checks run anywhere but the worker's worktree, when a clean tree is made, or when they run without holding a heavy-work slot;
`grep -n 'tkt-13' .claude/rules/tickets.md docs/harness/rules/tkt-13.md` finds the index entry and the heading.
