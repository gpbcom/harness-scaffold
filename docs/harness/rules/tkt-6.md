# <a id="tkt-6"></a>TKT-6: Done

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-6).

**Rule:** a ticket is done when:

1. the **verifier** reports every applicable check passing, as decided and run by `.claude/scripts/tickets/checks.py`
   (deterministic, not a model's judgement): the tools of `AGENT.md` on the changed project code (ruff, mypy and
   pytest through uv; lint, type checks and Vitest through pnpm; `terraform validate`; `helm lint`); a check whose
   target does not exist yet is not applicable, never failed.
   **The checks run in a clean temporary worktree of the shared branch's commit that holds only the ticket's own
   changes**, never in the shared checkout: `uv` and `pnpm -r` read the whole workspace, and the other running
   tickets' work is half built by design (tests first, TKT-4), so it would fail this ticket. **The ticket is checked
   as CI will check it, onto the current `origin/develop`**: `checks.py` fetches it, and when it holds commits the
   shared branch lacks (`follow-develop` cannot move the branch while it holds ticket commits whose pull request is
   open, TKT-16), the clean tree is the shared branch's commit with the ticket's own changes merged onto it
   (`git merge-tree`, check `onto develop`), so that a rule merged on `develop` while the ticket runs fails the
   ticket's own checks before its push. A change that does not merge onto `origin/develop` fails `onto develop` on
   each file that conflicts, and no code check runs on the old base instead. **Its failure hands the file's owner the
   merge**: `checks.py` writes the file's 3-way merge, with its conflict markers, to
   `tests-evidences/onto-develop/<path, its slashes turned into dashes>.merge`, and the failure's detail, kept whole,
   names that file, quotes each conflicting hunk (the ticket's side and develop's, cut to a sane length) and says that
   the file merges once each of them equals develop's text or the base text (TKT-19). Without a remote, an `origin/develop` or
   a merge base, the checks run on the shared branch's commit and `onto develop` is not applicable, with its reason
   (TKT-24). **The ticket's own changes list the old path of every moved file** (`git diff --no-renames`, as the checks, the lock
   rebuild and the spec pull-request check read them): the clean tree never keeps a moved file at its old place (T1.37
   moved `backend/services/<svc>/` to `backend/<svc>/`, the clean tree kept both, and 17 checks failed for nothing). **A deleted or moved file leaves no empty folder in the clean tree** (git keeps none): an
   empty `backend/services` still matched the workspace glob `backend/*` and uv refused the workspace.
   **The clean worktree is made with the Git LFS filter off**: its images are LFS pointers, because no
   check reads an image and downloading
   the mock-ups of `docs/specs/` took minutes at every check round. mypy runs with every source folder on `MYPYPATH`, as CI
   gives each project its own, so that no file is found under two module names; mypy and pytest run with every
   workspace member installed (`uv run --all-packages`), as CI installs them (`uv sync --locked --all-packages`), since the
   workspace root is no package; and package tests, like the repository's, need no docstrings (ruff `D` off in
   `**/tests/**`), as `AGENT.md` says. **mypy reads its settings from `pyproject.toml`, with the error codes
   `truthy-bool` and `unused-awaitable` on**, so that a coroutine used as a condition without its `await`, always true,
   and a dropped awaitable fail the type check (L-162).
   **A ticket that changes the harness or CI Python** (`.claude/`, `.github/scripts/`: TKT-33) gets what CI's
   `repository` job runs for it: `ruff check` and `ruff format --check` on the changed files and `pytest tests -n 2`;
   CI runs no mypy there, so neither does `checks.py` (the check says so), and no package's own tests run for it.
   **A ticket that changes `packaging/` gets CI's engine job, as one that changes `src/` does**: `ruff check` and
   `ruff format --check` on its changed files, `mypy src tests`, which follows the imports of `tests/packaging/` into
   it, and the engine's `pytest tests`; CI's `ruff check .` and `ruff format --check .` read every file, and a
   `packaging/` file the checks left out would fail CI after the push (L-188).
   **A changed Markdown page gets `ruff format --check` too, wherever it is**, and `integrate` formats it: ruff
   formats the Python blocks of Markdown pages, and CI's `ruff format --check .` failed T9.31's pull request on an
   interface page whose checks had passed (L-200).
   **A ticket that changes a file the documentation site is built from gets CI's `docs-site.yml`**: a change under
   `docs/`, `assets/` or `packaging/site/`, or to `mkdocs.yml` or the workflow (its `pull_request` paths) runs
   `uv run --locked mkdocs build --strict`, then `uv run --no-project python packaging/site/link.py` on the site it
   built (checks `site build` and `site links`), in a `site` folder of the checks' temporary folder, removed when they
   end (TKT-27); a failure goes to the changed files its output names, else to the first changed file the workflow
   watches, and a tool `uv` cannot spawn, such as a missing `mkdocs`, is flagged `environment`. T9.73 put links to
   `docs/specs/` pages, which the site does not publish, in `docs/technical/parity.md`: its checks and its review
   passed, and its pull request failed CI's "Documentation site" on two broken links (L-225).
   **For a change to shared back-end paths, the local checks select the same front-end packages CI would**: a change
   outside `frontend/` and the pnpm workspace files runs lint, type check and tests on each front-end project that
   CI's `detect_changes.py` selects for it (`CiSelection`), so `backend/models/` and `backend/shared/` check every
   front end, and a back-end catalogue that `frontend/packages/i18n` mirrors checks that package (T1.39's new error
   code passed `checks.py` and failed CI in `frontend/packages/i18n`);
2. the **reviewer** approves the diff against `TICKET.md`, the specifications (citing the decisions `Dnnn` it applies)
   and the rules (`AGENT.md`, TKT), and returns a short review note, written to `REVIEW.md`;
3. `EXPLAIN.md`, `IMPLEMENTATION.md` (TKT-14), `REVIEW.md` and `PROGRESS.md` are written, with the evidence in
   `tests-evidences/`;
4. a ticket that changes a front end has Playwright tests for every screen it lists (TKT-21);
5. the person has reviewed the code and approved the push (TKT-18);
6. the work and these documents are committed once and merged into `develop` (TKT-5).

A failed check or a requested change goes back to the agent that owns the files, at most twice; then the ticket
stops and the person is told. A check that fails because of the environment (a missing tool or third-party module, flagged
`environment` by `checks.py`) goes to no agent: the run stops at once and the person fixes the environment. A
missing module of the project itself (`tests.…`, a service or a package of the repository) is a wrong import in the
ticket's code, and goes to its owner like any failure. Each failure names the file the tool reports it in (not the first
file the tool was given), so that it goes to the owner of that file. A failed test under `<package>/tests/image/` also
goes to the owner of `<package>/Dockerfile`, since an image test fails as often from the image as from the test, and a
file named without an extension (a `Dockerfile`, a `Makefile`) gets an owner like any other file
(`namesAFile` of `.claude/workflows/ticket-run.js`).

**Every offender reaches its owner in the same round** (L-45). pytest prints every failed assertion in full
(`-o verbosity_assertions=2`, in `checks.py` and the hand-back hook), so a convention test's list of offenders is never
cut. A line of pytest's failure explanation (`E ...`) is a failure however many changed files it names, and gives
each of them its own failure, its detail opening on that file's own offence. The verifier returns one failure per
offending file, each with its exact path. `ticket-run.js` also reads the detail of each verify failure: every
repository path in it that a task of the plan owns exactly becomes a failure of its own, sent to that task in the same
fix round; a path is read without its quotes, `:line:column` or `::test`, and a Python file named without `.py` is
still found. Beside a failure's owners, a file no task of the plan owns (the convention test itself) gets no fixer; a
failure with no owner at all is judged by a task of the plan, or named in the run's result (TKT-19). A reviewer's change
text is never read for paths, as it names other files in passing.

The repository's own tests judge the layout from its files, never from a list written by hand: what a change to a
folder's `README.md` selects in CI follows the marker files present in that folder (`pyproject.toml`,
`package.json`, `Dockerfile`, `Chart.yaml`), so a ticket that fills a folder of the layout does not break a test of
another ticket.

Each image folder the ticket changes is built from the clean tree and scanned with the `trivy image` command of
`.github/workflows/images.yml` (checks `docker build <folder>` and `trivy <folder>`); the image is always removed
(TKT-27), a failure goes to the folder's `Dockerfile`, and a missing `docker` or `trivy` makes the scan not
applicable. **CI's builds upgrade the OS packages outside the layer cache**: each `Dockerfile` that runs
`apk upgrade` or `apt-get upgrade` declares `ARG OS_PACKAGES_REFRESH` in that stage and uses it in that `RUN`, and
`.github/workflows/images.yml` gives it the run's ID and attempt in both of its builds, so that layer never comes
back `CACHED` from the actions cache and the security fixes published since reach the image, while the build
stages above it stay cached (#1012 failed Trivy on a CVE Alpine had already fixed, from a cached `apk upgrade`).
**Playwright runs only when a front-end image is built** (the person's request of 2026-12-03, to merge faster: CI's
end-to-end job took 15 to 27 minutes on every pull request that built any image). CI's selection
(`detect_changes.py`, its `e2e` line) asks for it when a front end, a shared front-end package or a service's
committed OpenAPI document changed, the API every screen calls, or a shared path that selects everything
(`compose.e2e.yaml`, `.github/scripts/playwright.sh`); `ci.yml` passes it to `images.yml`, whose `e2e` job runs only
then, and always on a push to `develop` or `master` made by a person, the runs that publish images. A back-end change
that leaves the API as it was builds and scans its image without Playwright, and a redrawn code graph
(`.graphify/`) selects nothing at all (L-58): graphs are drawn only when a phase ends (TKT-29). **The committed OpenAPI document is
deterministic**, since its change decides that run: `python.yml` runs `export_openapi.py --check` on each service
that commits one, under two hash seeds, and fails unless the document is, byte for byte, what the export writes.
**A ticket for which CI runs Playwright also runs CI's end-to-end job before the push**, as CI's selection decides it
(`E2eChecks` asks `CiSelection`; without it, a change to an image folder, `compose.e2e.yaml` or a front end does)
(LV-P0-11: #888, #894 and #900 failed a check only after it): `compose up` starts the stack of
`compose.e2e.yaml` from the clean tree, its images built from it and named after the checks' process, on free ports
under its own project name, then each front end with an `e2e/` folder runs `playwright test` against it with
`HS_E2E_BASE_URL` set to its own port (checks `compose up`, `playwright install <app>`, `playwright <app>`); the
stack, its volumes and the images it built are always removed (TKT-27). A stack that does not start fails on
`compose.e2e.yaml`, a failing screen on the spec it names; without `docker` or `compose.e2e.yaml` the check is not
applicable, and without `pnpm` its Playwright part is.
**A load-driven timeout is never a code failure, and no fixer is ever asked to edit a test for one** (T1.40). The
whole step runs under the machine-wide lock of TKT-16. Playwright runs on 4 workers (`PlaywrightRuns.WORKERS`, against
its default of half the processors), then its failed tests once more, alone and one at a time, after 15 s
(`--last-failed --workers=1`). A test that passes then is flaky: the evidence lists it, and it is no failure. Only a
test that fails twice reaches the verdict, read from the retry's output, and both runs are in the evidence. When every
failure of the retry is a test timeout and the load of the machine is above 1 for each processor, the failure is
flagged `environment` and goes to the person, like a missing tool; on a quieter machine a timeout is the code's.

**The whole suite runs at the first verify of every build run; the rounds after it run only what their changes reach**
(L-214). The first Verify round of `/ticket-run` runs `checks.py --ticket <ID>`, the whole suite; Verify rounds 2 and 3
and the verify after a review fix run `checks.py --ticket <ID> --select`. A full run whose code checks all ran (none
timed out, failed on the environment or stopped on `onto develop` or `heavy slot`) records, in
`.git/erp/<ID>/full-run.json`, the tree it judged (the key's tree), its `origin/develop`, the code of the checks, the
tools on the `PATH` and the files its failed code checks name: the test files of pytest's `FAILED` and `ERROR` lines,
the project files ruff and mypy print. A selected round lists the files that differ between that tree and its own
(`git diff-tree`), adds every file a failure named since the full run, and runs, as CI's jobs would for those files:
`ruff format --check` and `ruff check` on them; mypy on the changed engine files and the files that import them; and
pytest on the test folder that mirrors each changed source folder (`tests/<path>` for `src/hscaffold/<path>/`), each
changed test file, the tests of every module that imports a changed one (found statically with `ast`, through the
package `__init__.py` files and test helpers that pass the import on), `tests/convention` and `tests/layout` always,
and, for a harness file, the tests of `tests/harness` and `tests/ci` that import it or name it or a command file that
imports it (the whole harness job when none does). **The whole suite runs instead** when `pyproject.toml`, `uv.lock`,
a `conftest.py`, a file of `src/hscaffold/core/` or `src/hscaffold/conf/`, or the checks' own code
(`.claude/scripts/bootstrap_harness/checks/`, `checks.py`) changed, when a file does not parse, when no full run is
recorded, when `origin/develop`, the checks or the tools changed since it, or when the changed files cannot be listed.
The verdict, its file `verdict.json` and each of its pages name the selection that ran (`selection`: `full`, or
`selected` with its test paths, the files, mypy's files and the changed modules imported by more than one package,
`wide`), and so does the verifier's report. **A selected verdict is never recorded in `verified.json` and never reused
as a full one.** **Before `**Push:** 🟡 Awaiting code review` is written**, the last full run and the selected rounds
after it stand for the ticket only when none of those rounds touched a module imported by more than one package and
each one's selection is known; otherwise one more full run is made, and it must pass. CI runs the whole suite again
on every pull request before the merge.

**A verdict that passed is reused while the code is unchanged** (LV-P0-13): `checks.py` records it in
`.git/erp/<ID>/verified.json` with the key of what it judged (the git tree of `HEAD` with the ticket's own changes
outside `docs/tickets/<ID>/`, written on a temporary index as `ticket_tree.py` writes its trees; the files changed,
their base, the commit of `origin/develop` they are checked onto, `checks.py` itself, the tools on the `PATH` and the
other open tickets' files): a verdict made onto an older `develop` is never reused once `develop` moves. A later
run with the same key prints that verdict with `reused` and runs only the checks of the ticket's documents (`ticket refs`, `plan
view`), which change between runs; one byte changed in the code, a failed verdict or `--no-reuse` runs every check.
**The push run reuses it more widely** (`checks.py --push`, TKT-18): when the ticket's own files and the code of the
checks are those of that verdict, a `develop` or another ticket that moved since does not run the suite again. It checks
the merge onto `origin/develop`, the ticket's documents and `tests/convention`, and its verdict says `"mode": "push"`
(`reused` when nothing moved, `full` when every check ran). **CI is the safety net**: it runs the whole suite on the
merge with `develop` before `automerge.yml` merges the pull request (TKT-15).

**The view of `PLAN.md` is judged and drawn by the same renderer**: `plan view` runs in the clean tree of the code
checks, the reused verdict's too, never with the main checkout's renderer, which another running ticket may have
changed, uncommitted. A failed `plan view` names `checks.py --ticket <ID> --render-plan`, and the scribe sent to fix it
runs that, never `plan.py render` in the main checkout: it draws the view with `plan.py render` in that same tree,
writes back only the ticket's `PLAN.md`, refused when its json block would change, and removes the tree (TKT-27).

**A guard test that stops a wave is judged on the same tree** (TKT-19, L-221): `checks.py --ticket <ID> --guard
<path>...` runs it again in the clean tree of the code checks, never in the main checkout, where another ticket's
uncommitted tests first may fail it, and prints one JSON line the workflow reads.

**The verifier runs `checks.py` once, in the foreground, and never again in that round**: one Bash call with a
timeout of 7200000 ms (the limit `BASH_MAX_TIMEOUT_MS` sets in `.claude/settings.json`), never `nohup`, `&`, `run_in_background` or a wait loop (`pgrep -f` on a pattern matches its own
loop). A call that times out is one failure flagged `environment` (`check: checks.py`), which stops the run for the
person. `checks.py` stays the full gate, whatever the worker's light hook ran (TKT-13): its code checks wait for and
hold one of the machine's heavy-work slots (TKT-16), and every command they run is in a process group of its own,
killed whole on its timeout or when `checks.py` is stopped (TKT-27).
**A run of `checks.py` ends inside that Bash call, and a long command may still use most of it** (L-201): the run has
one deadline, `CheckCommands.DEADLINE_S` (6600 s from its start, its wait for a heavy-work slot included), and each
command is capped at `CheckCommands.TIMEOUT_S` (6600 s, at least three times the longest `pytest` run recorded in a
ticket's evidence) or at the time left before the deadline, whichever is shorter. A command cut by the deadline is
reported timed out (exit code 124, its whole process group killed), a command the deadline leaves no time for is not
started and is reported the same way, and a wait for a slot that lasts until the deadline ends the run with one
failure, `heavy slot`, flagged `environment`. The removal of the clean tree runs past the deadline, each of its git
commands capped at `CLEANUP_TIMEOUT_S` (120 s): the deadline leaves the Bash call room for it.

**Why:** "done" must mean merged code that works and that someone else can understand. On 2026-12-01 the verifier's
instruction to run `checks.py` again in the background when its call timed out made two runs overlap: a verifier
relaunched `nohup checks.py` seconds after its run was killed, whose pytest-xdist workers still ran, and the load
reached 100 to 150 on 22 cores with memory and swap full. On 2026-11-29 two runs of
T1.40 stopped with failing checks: a convention test listed its offenders, pytest under `-q` printed only the first
and the last, the verifier reported one failure under the wrong file, and the workflow read paths from `file` only.
Each 7½-minute round fixed one file, and five offenders of two tasks were never fixed before the run ran out of
rounds. On 2026-11-28 rule TKT-33's
harness scanners (#935) merged on `develop` while T1.15 and T1.17 ran on a shared branch that could not follow it:
both passed `checks.py` on the old base, then T1.15's pull request failed `tests/convention/harness` in CI and was
repaired by hand in a bridge pull request, and T1.17 took three verifier rounds and two coordinator fixes. On
2026-12-01 two end-to-end steps of T1.40 overlapped: the load reached about 90 on 22 cores with under 3 GiB of memory
free, 33 of 282 Playwright tests failed on timeouts only (they passed in 2 to 6 s in the other theme), and the fixers
sent to those test files started weakening the tests before the coordinator stopped the run.
On 2026-12-22 T8.05, T9.05 and T5.09 stopped after their last verify round: the scribe redrew their plan views
with `plan.py render` in the main checkout, whose renderer carried T5.31's uncommitted change, and each next round
failed again on "the readable view is out of date".
On 2026-12-29 the engine suite took up to 1256 s (T9.67, T9.35, T9.18), past a third of the 3600 s cap of one
command, which was also the only bound on a run, held to half of the verifier's Bash call: the cap could neither keep
its load margin nor rise.
On 2026-12-30 T9.39's push run stopped at Verify: its suite took 1611 s with six tickets running, past a third of the
4800 s cap, and the guard of the cap failed on its evidence (L-207); the cap rose to 5400 s.
On 2026-12-30 T9.40 stopped at Verify the same way: its suite took 1823 s with four tickets running, past a third of
the 5400 s cap (L-208); the cap rose to 6000 s.
On 2027-01-02 T9.81 stopped at Verify the same way: T9.76's merged evidence holds a suite of 2111 s with four tickets
running, past a third of the 6000 s cap (L-226); the cap is now 6600 s, equal to the deadline.
That cap is at its ceiling, 6600 s, the whole deadline inside the verifier's one 7200 s Bash call, and every verify
round still ran the whole suite, 19 to 31 minutes, about four and a half times per ticket, while a fix round changes a
few files: L-163 had said that the next growth needed the suite split, not a larger cap, and the lever stayed open in
`docs/tickets/HARNESS-EFFICIENCY-P3.md` to `-P9.md` (LV-P3-01 to LV-P9-01). The rounds after the first now run only
what their changes reach (L-214).

**Check:** `tests/ci/workflows/test_ci_shards.py` (CI's test job, split in shards, still runs every test of the
engine once),
`tests/ci/detect_changes/e2e/` (a front end, a shared front-end package, an OpenAPI document or a shared
path runs Playwright, a back-end change that keeps the API does not), `tests/harness/checks/e2e_selection/` (the
checks run the stack exactly when CI does), `tests/ci/workflows/test_ci_workflow.py` and
`tests/ci/workflows/checks/test_images_workflow.py` (the `e2e` switch, always on where images are published) and
`tests/ci/export_openapi/test_export_openapi_check.py` with `tests/ci/workflows/checks/test_python_workflow.py` (the
document is checked byte for byte under two hash seeds, and a document built from a set fails) pass;
`/ticket-run` ends with the verifier's and the reviewer's verdicts in `PROGRESS.md`; the tests of
`tests/harness/checks/` pass, one of them proving that another ticket's uncommitted change never reaches the clean
tree, `tests/harness/checks/runs/test_checks_front_end.py` that a change to
`backend/models/conf/catalogs/error_codes.yaml` checks `frontend/packages/i18n`, those of
`tests/harness/checks/pre_push/` that the stack and Playwright run before the push and are removed
(`test_checks_e2e.py`), those of `tests/harness/checks/e2e_load/` that the failed Playwright tests run once more,
alone, that a test passing then is no failure, that only a test failing twice reaches the verdict and that timeouts
the retry did not clear on an overloaded machine are flagged `environment` (`test_checks_e2e_retry.py`) and that
the step holds the lock of TKT-16 (`test_checks_e2e_lock.py`); those of `tests/harness/checks/load/` that the code
checks queue for a heavy-work slot (`test_heavy_slots.py`), that a timed-out command leaves no process behind
(`test_group_runs.py`), that the cap of one command holds three times the longest recorded suite run and fits in the
run's deadline, and the deadline with its cleanup in the verifier's Bash call (`test_timeout_room.py`), and that a run
never outlives its deadline: a second command gets only the time left, a command past it is not started, the cleanup
still runs and the wait for a slot ends at it with a verdict flagged `environment` (`test_run_deadline.py`, L-201); `tests/harness/checks/runs/test_checks_python.py` fails when a changed Markdown page gets no `ruff format --check` and `tests/harness/layout/test_derived_files.py` when its Python blocks are left unformatted; `tests/harness/checks/runs/test_mypy_error_codes.py` fails when the repository's mypy
settings pass an unawaited coroutine used as a condition or a dropped awaitable; `tests/harness/wiring/test_agent_definitions.py` that the verifier and its prompt in
`ticket-run.js` run `checks.py` once, in the foreground, and never relaunch it; that a verdict is reused only on unchanged code
(`test_checks_reuse.py`), that a push run keeps it
when only `develop` or the other tickets moved and runs everything when the ticket's files or the checks changed
(`test_checks_push_run.py`), and that the
ticket is checked onto `origin/develop` (`test_checks_onto_develop.py`: a rule merged on `develop` after the shared
branch left it fails the ticket, a change that does not merge fails on the conflicting file, a verdict is not reused
once `develop` moves, and without a remote the verdict says the checks ran on the shared branch);
`tests/harness/checks/pre_push/test_checks_onto_develop_merge.py` fails when a paragraph the ticket and `develop` both
changed does not write its `.merge` evidence, when the detail does not name it or quote both sides of the hunk, cut to
a sane length and kept whole past 1500 characters, when the change does not merge once the hunk keeps develop's
wording, or when a file that merges cleanly fails, and `tests/harness/workflows/offenders/test_onto_develop_fixes.py`
when that detail does not reach the file's owner whole, with how the file merges, or when a path its quoted lines name
starts another fixer;
`tests/harness/checks/view/test_checks_render_plan.py` fails when `--render-plan` draws the view with the main
checkout's renderer rather than the check's tree's, changes another file, writes back a changed json block or leaves a
tree, when a failed `plan view` does not name `--render-plan`, or when the view it draws fails the next round or a
reused verdict, and `tests/harness/workflows/plan_fixes/test_plan_view_fixes.py` when the scribe sent to fix a failed
`plan view` is not told to run it (L-153);
`tests/harness/checks/failures/test_checks_offender_lists.py` fails when the checks' pytest cuts a list of offenders
or a failure of five offenders does not go to each of them, and
`tests/harness/workflows/offenders/test_offender_routing.py` when an offender named in a verify failure's detail, or a
path without `.py` or with its line, does not reach the task that owns it in the first fix round, or when a file no
task owns gets a fixer; `tests/ci/images/test_os_packages_refresh.py` fails when a `Dockerfile` upgrades its
OS packages without the refresh argument, or when `images.yml` does not give it a new value on every run. `tests/harness/checks/failures/test_checks_failing_tests.py` fails when a pytest failure whose output names no
changed file goes to the folder of the tests rather than to each test file pytest names as failing, once each.
`tests/harness/checks/selection/test_suite_selector.py` fails when a selection misses the mirrored tests, the tests of
an importer or the convention tests, runs an unrelated test, leaves an importer out of mypy, does not mark a module
imported by two packages `wide`, or when a fallback root, a file that does not parse or no list of files does not run
the whole suite, or when a file CI's harness job watches (the scope step of `ci.yml`: `AGENT.md`, `CLAUDE.md`,
`README.md`, `.gitignore`, `.githooks/`, `.vscode/`, `docs/harness/`, `tests/convention/`, every enforcer of
`enforcement.json`) does not select the harness tests that name it, or the whole harness job when none does, or
`HARNESS_WATCHED` is not that step's list, and `tests/harness/checks/runs/test_checks_harness_python.py` when such a
file, Python or not, does not run the harness job (L-216); `tests/harness/checks/selection/test_checks_select.py` when `checks.py --select` runs more than the
tests its changes reach, forgets a test that failed in the full run, does not fall back without a full run or on a
changed `pyproject.toml`, or when a selected verdict is not named in `verdict.json` and its pages or is reused as a
full one; `tests/harness/workflows/selection/test_selected_rounds.py` when the first Verify round is not full, a later
round or the verify after a review fix is not selected, or a selected round on a wide module, or of unknown
selection, does not get one more full run before the code review, whose failure holds the push;
`tests/harness/checks/guards/test_checks_guards.py` when `checks.py --guard` judges a guard test anywhere but the
ticket's own clean tree, which another ticket's uncommitted files never reach (L-221);
`tests/harness/checks/site/test_checks_site.py` when a change to a file `docs-site.yml` watches does not build the
site and check its links with the workflow's own commands in a folder removed afterwards, a change elsewhere does,
a broken link does not fail on the changed page, a missing `mkdocs` is not flagged `environment`, or `SiteChecks`'s
paths and commands are not the workflow's (L-225).
