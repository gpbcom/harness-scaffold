# <a id="tkt-16"></a>TKT-16: Several tickets at once

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-16).

**Rule:**

- Every running ticket lives in the **main checkout**, on the shared branch `feature/tickets` (TKT-5), with its
  documents in `docs/tickets/<ID>/`. `/ticket-plan` and `/ticket-run` of several tickets run at the same time; each
  touches only its own files, recorded in `.git/erp/<ID>/state.json`, and commits only those when it finishes.
- **A ticket that shares only mergeable files with a ticket not merged yet works in its own worktree**,
  `<repository>-tickets/<ID>/` beside the main checkout, on `feature/<ID>`, with its own commit and its own pull
  request, and does not wait. The mergeable files (`MergeableFiles`) are `pyproject.toml`, `mkdocs.yml` and every
  `README.md`, where each ticket adds its own lines, `src/hscaffold/conf/app.yaml`, where each ticket adds its own
  sections, kept whole, the merge still reading as YAML with each top-level key once,
  `docs/technical/parity.md`, where each ticket changes its own rows of the parity table and removes its own items of
  the list of what the engine lacks, and the files written again from others: `uv.lock` and the graphs (`.graphify/`). `ticket_tree.py prepare` decides (`OwnHome`), one ticket at a time: it creates the worktree from
  `origin/develop`, moves `docs/tickets/<ID>/` there and leaves a link to it in the main checkout until `finish`, so
  the person still opens and approves `PLAN.md` there. `prepare`, the checks and `finish` merge such a file with
  `develop`: lines both sides only added are all kept, those of `develop` first, a generated file takes `develop`'s
  version and is written again, and a line both changed is left to a person. `docs/technical/parity.md` merges row by
  row instead, a table row keyed by its first two cells and a list item by its code name: a row only one side changed
  takes that side's version, one both changed the same way is kept once, rows both added are all kept, and a row or
  any other line both changed differently is left to a person. When another merge leaves the pull request
  in conflict, `finish` run again rebuilds its commit on `develop` and pushes it.
- **A worker starts from its own ticket's work, never from another ticket's unfinished work** (L-222). `ticket_tree.py start` copies into a worker worktree the ticket's own files and the person's, and leaves every file
  another open ticket of the same home owns, and this ticket does not, as the home's commit has it (`left_out`), so
  the worker's tests meet what CI will meet for its own ticket.
- **A ticket in its own home never waits for the other homes.** `ticket_tree.py finish`, `refresh` and `fixup` hold
  the lock of the home they run in (`HomeLock`): `<git common dir>/erp/finish.lock` in the main checkout, which every
  ticket there shares with `feature/tickets`, so the runs there go one at a time, as `prepare` and the sync expect;
  `finish-<worktree>.lock` in a ticket's own home, `<worktree>` being the name git gives the worktree, so two runs in
  one home still go one at a time and a run never waits for another home nor for the main checkout. A run in an own
  home moves, commits and pushes only its worktree and `feature/<ID>`; what it shares with the others is git's (the
  objects, and the refs git locks one by one, `origin/develop` fetched and `feature/<ID>` pushed with its lease). The
  one step of an own home that changes a shared branch, the local merge into `develop` when there is no remote, holds
  `finish.lock` around itself alone.
- **No graph is drawn during a ticket** (TKT-29, L-144). A `finish`, a `refresh` or a `fixup` draws no README graph,
  under `finish.lock` or outside it, and leaves every `.graphify/` file out of its commit: a graph is drawn only when
  its phase ends, so the lock is held for the ticket's own files alone.
- **Start rule**, checked by `python3 .claude/scripts/tickets/tickets.py check --ticket <ID>` at the gate of `/ticket-run`:
  - every prerequisite of the ticket in `docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json` is **done**: merged on
    `origin/develop` (its `EXPLAIN.md` is there), or committed on `feature/tickets` (finished, its pull request open),
    since the shared branch already holds its code;
  - **the checkout the ticket would start in holds every prerequisite merged on `origin/develop`**
    (`MissingPrerequisites`, stale base): its own home (`<repository>-tickets/<ID>/`) when it has one, otherwise the
    main checkout on `feature/tickets`. The commit that added a prerequisite's `EXPLAIN.md` on `origin/develop` must
    be an ancestor of that checkout's `HEAD` (in a shallow clone that lacks the commit, its `EXPLAIN.md` must be in the
    tree of `HEAD`), or `check` prints, for each one, `<dep> is merged on origin/develop, but feature/tickets in
    <checkout> does not hold it yet, so <ID> would start without it: bring it up to origin/develop with python3
    .claude/scripts/tickets/ticket_tree.py refresh --ticket <ID>, and wait for it (stale base).` The rule moves no
    branch. A checkout `prepare` moves to `origin/develop` itself is not judged (the main checkout on `develop`, or on
    `feature/tickets` with no other ticket recorded there and no commit of its own, and an own home with no commit of
    its own); a prerequisite done only because its issue is closed has no `EXPLAIN.md` on `origin/develop`, so nothing
    is looked for; and commits of `feature/tickets`'s own are no problem here, since `follow-develop` refuses them;
  - no open ticket changes one of the same areas: **area lock**, which keeps two tickets of the same checkout from
    changing the same files. An area is a folder of the layout (`backend/services/<service>`, or `backend/<service>`
    holding a `Dockerfile` in the layout of D576, both found while the services move, `backend/shared/<lib>`,
    `backend/models`, `frontend/<app>`, `frontend/portals/<portal>`, `frontend/packages/<pkg>`, `plugins/<plugin>`,
    `sdk`, `infra/<x>`, `packs/<x>`, `tests/<x>`, `.claude`, `.github`, `docs`), or the bare name of a service or front
    end the graph names (`customers` for `backend/customers`); an area the layout does not know locks everything (`*`).
    An area the graph writes as a list of paths is locked as written, no wider (D48): a folder overlaps the paths below
    it, and **a file at the repository root named in an area (`README.md`, `mkdocs.yml`) locks that file only**, so
    `mkdocs.yml, docs/index.md` and `docs/manual/` share no area. **An area that names a mergeable file makes no area
    lock** (`app.yaml`, `pyproject.toml`, a README): the file lock alone judges it, so it holds a ticket only when a
    plan shares it while a prerequisite is not merged. A folder area and `*` still lock. **The area of a file of
    `erp_models` is the areas of the packages that import it**: a plan file under `backend/models/src/erp_models/` adds
    to the ticket's areas those of its importers, as `backend/models/importers.yaml` lists them (D576); a module the map
    does not list yet adds none, the ticket's own areas from the graph covering it;
  - no open ticket, nor a ticket committed on `feature/tickets` and not merged yet, changes a file of this ticket's
    plan (the `files` of the tasks in the json block of `PLAN.md`, or a file under a folder listed there), such as
    `uv.lock`, `pnpm-lock.yaml` or a page of `docs/technical/` that no area covers: **file lock**, named with each
    shared file and the other ticket. `tickets.py next` never returns a ticket held by a file lock, nor two tickets
    whose plans share a file. **A manifest holds its lock file**, named in the plan or not: a `pyproject.toml` (or a
    Python package folder of the layout) holds `uv.lock`, a `package.json` (or a front-end folder) `pnpm-lock.yaml`,
    so that a lock file has one owner and the shared checkout's lock never holds two tickets' packages. **A mergeable
    file holds nothing**, since the second ticket has its own worktree, unless one of its prerequisites is only
    committed on `feature/tickets`: a worktree of `develop` would lack it, so it waits;
  - a ticket whose acceptance needs an external item (a partner, a real company, a certification), and whose work
    only exists once that item has happened (its `field` entry in the graph), waits for it.

  - a ticket whose `ticket-run` workflow is live (read from the workflows' journals under `CLAUDE_CONFIG_DIR`)
    counts as running even before its `prepare` records it: `next` and `watch` never offer it again, and an approved
    ticket that shares one of its areas or plan files waits for it, as for an open ticket, in `check` too. **Of two
    tickets whose runs are both at their gate on one area or plan file, only the later in roadmap order (phase, then
    number) waits** (`StartRule._goes_first`), so that they never both yield (L-219).

  **`check`, `next`, `resolve` and `watch` take one decision**, `StartRule.problems` then `TicketGroups.rows`: of
  the approved tickets of a group that `check` lets start, a ticket whose run is live (open, or its `ticket-run` at
  its gate or beyond) counting as running, **the ones that may start are the largest set of them that share no area
  and no plan file** (`StartChoice`, an exact search over their conflict graph, as `StartRule.overlap` defines a
  conflict), the earliest in roadmap order of the sets of one size. A ticket left out is held back with a note naming
  the first ticket of that set it overlaps (`note: <ID> waits for <other>, which starts now and changes ...`), and
  `watch` prints `▶️ CAN START` only for the tickets `next` returns. The report reads its 👥 Live runs before its
  milestone, so that a run it lists live is counted as starting by the same report (TKT-9).

  `/ticket-run <ID> --force` starts anyway, on the person's decision, and logs the problems in `PROGRESS.md`. The verdict is the
  exit code of `tickets.py check`, reported unchanged by the `runner` agent: no agent judges the start rule.
- The checks of each ticket also count, in `structure with open tickets`, the Python files of every source and test
  folder on `HEAD` plus every open ticket's recorded files, and fail, on this ticket's files, when a folder it shares
  with another open ticket goes over the folder limit of `AGENT.md`: each ticket's clean tree holds only its own files,
  so two tickets that each stay within the limit would otherwise break it together, unseen until CI. The worker's stop
  hook runs the same count, and sends back a task that changes a file another open ticket owns, before `integrate`
  refuses it (TKT-13).
- **At most `HS_HEAVY_SLOTS` heavy runs at once on the machine, and one end-to-end step.** Every run of `checks.py`
  that runs the code checks (from its clean tree to its removal) and every SubagentStop hook run that runs a command
  (TKT-13) holds one slot of a machine-wide counting semaphore: `fcntl.flock` on
  `<git common dir>/erp/locks/heavy/slot-<n>.lock`, `HS_HEAVY_SLOTS` slots (2 by default), shared by every checkout,
  worktree and clean tree of the repository (`HeavySlots`). A run beyond them waits, tries every slot every 2 s (no
  busy loop) and logs every minute what it waits for and who holds each slot (its process, what it runs and since
  when, written in the slot file); a waiting run writes the same in `waiting-<pid>.txt` beside the slots. A reused
  verdict holds no slot. A process that holds a slot sets `HS_HEAVY_SLOT_HELD` for its children, so a harness
  command a test runs under it takes none. Inside its slot, the end-to-end step of `checks.py` (TKT-6: `compose up`,
  Playwright, `compose down` and the removal of its images) also holds `<git common dir>/erp/locks/e2e.lock`, a lock
  of one slot (`E2eLock`): two tickets' checks run theirs one after the other, and the locks are always taken in that
  order, so they never wait on each other in a circle. The kernel releases a slot when its holder dies, so neither
  deadlocks. Outside a repository the work runs without them, with a warning (TKT-24). How to see the queue:
  [the design of the checks' load](../check-load.md).
- `finish` commits the lock files rebuilt from the ticket's own files, never the shared checkout's (TKT-5).
- **The derived files belong to no ticket**: `backend/models/importers.yaml` (written by `python3
  .github/scripts/models/importers.py write`) and every README graph (`.graphify/`), drawn only when a phase ends
  (TKT-29). No plan holds them, so they lock nothing; `ticket_tree.py integrate` never applies nor records them from a
  hand-off, and writes the importers map again in the shared checkout once the hand-offs are in (`derived`);
  `checks.py` writes it again in its clean tree before the checks, and `finish` commits it written from the ticket's
  own files, as it does the lock files, and commits no graph; `follow-develop` takes `develop`'s version of one both
  changed. A README's text stays a file of the ticket that changes it.
- **A move of the shared branch never discards the person's uncommitted change** (L-179). An uncommitted file that
  no running ticket owns (neither one of its own files nor under a folder it owns) is the person's. When `develop`
  changed it too, `follow-develop` and `refresh` keep the person's copy of a lock, derived or generated file (a README
  graph the person drew again by hand), instead of `develop`'s, and list it (`person_kept_over_develop`); any other
  file of theirs is merged as a ticket's, and one that conflicts refuses the move, the message naming it as theirs.
  Once moved, every uncommitted file of no running ticket that stays is listed (`person_kept`), on stderr as well.
- **The shared branch follows `develop` while tickets run.** When `develop` already holds every commit of
  `feature/tickets` (the tickets committed on it are merged), `python3 .claude/scripts/tickets/ticket_tree.py
  follow-develop --ticket <ID>` moves the branch to `origin/develop`, so a harness fix merged on `develop` reaches the
  running tickets. Their uncommitted work stays: a file only `develop` changed is updated, a file both changed gets a
  three-way merge, and nothing changes at all when one of them conflicts. **The main checkout then matches the new
  branch for every path `develop` deleted or moved away**: both paths of a moved file count (`git diff
  --no-renames`), so the old path is removed with the stale `__pycache__` bytecode of a removed Python file and the
  folders left empty, and the output lists them (`removed`, `cleaned`). A running ticket's own uncommitted file is
  never touched: a ticket's new file in such a folder stays, a moved file a ticket changed conflicts, and a file a
  ticket moved is never brought back. **A file already merged with `develop` by hand is named `--resolved <file>`**
  (repeatable): when it conflicts, it keeps its working copy instead of stopping the move, unless it still holds a
  conflict marker, and the output lists it (`kept`). **When the only files left in conflict are READMEs, a run
  goes on by itself** (L-126): `prepare` and `follow-develop` with `--mark-readmes` (the gate of `/ticket-run`
  prepares so) move nothing, write into each such README its three-way merge with conflict markers (`ticket`, `base`,
  `develop`), list them under `readmes` and exit 3; the workflow has the `integrator` keep both sides of each, then
  runs `follow-develop --resolved <file>...`, `prepare` and the board move again, and the READMEs are
  checked later as usual (TKT-29). **`finish` does the same** (L-139): the rebuild on `origin/develop` it runs first
  when `develop` moved takes `--mark-readmes` too, so READMEs that are its only conflicts are written with their
  markers, nothing is committed nor pushed, and it exits 3 listing them; the integrator that runs it keeps both sides
  of each, then runs `finish --mark-readmes --resolved <file>...`, which keeps their working copies and finishes. A
  file named `--resolved` whose copy drops a line `develop` added is refused, with nothing changed and the first lost
  lines named, for the person to merge them in (`AddedLines`, L-146). A
  README one side deleted, or any other file in conflict, still changes nothing and stops the run. While the branch cannot move, `checks.py` still checks each ticket's own changes merged onto
  `origin/develop`, as CI will (TKT-6).
- **A file `develop` already changed is never given to a running ticket** (L-186). When a worker's blocking file is one
  that `origin/develop` changed after the base of the shared branch (a fix merged there that `feature/tickets` lacks),
  `ticket_tree.py adopt` refuses it with `behind` true, never `absent`, and the run stops with no plan change, asking
  for `python3 .claude/scripts/tickets/ticket_tree.py refresh --ticket <ID>`, which brings develop's version, then the
  run again. In T6.13 K06 was given `approval.py`, merged on `develop` by #526, and rewrote another ticket's file.
- **A done ticket is never open** (TKT-23): merged on `develop` or its issue closed, it is left out of the open
  tickets, whatever worktree on `feature/<ID>` or state in `.git/erp/<ID>/` it left behind. It shows in no list, holds
  no area and no file in `check`, `next`, `adopt`, `integrate`, the worker's hook and the checks, and nothing is asked
  of GitHub unless one of the tickets that look open is not merged and has an issue. The ledger (`open_tickets`), the
  states (`open_states`) and the checks (`open_ticket_files`) all read the one definition, `DoneDefinition` (L-106).
- `python3 .claude/scripts/tickets/tickets.py list` (the `tickets-list` skill, TKT-34) shows the open tickets and the
  files each owns; `prune` (the `tickets-prune` skill) removes the worktrees of tickets started before this rule once
  they are merged, and puts the main checkout back on `develop` once no ticket is open and `feature/tickets` is merged.
  VS Code's Source Control shows the uncommitted work of every running ticket at once, in the one checkout.
- At most 8 agents run per ticket (TKT-4); the person keeps the number of tickets open to what they can review
  ([⛓️ Parallel plan](../../specs/00-vision/roadmap/phases/parallel-plan.md)).
- **Why a ticket waits is recorded** (TKT-30): when `check` or `next` holds a ticket whose plan is approved, each
  reason is written once as a `Start held:` event of its `PROGRESS.md`, never again for the same reason (TKT-23),
  and `--force` records none of the reasons it overrides.

**Why:** most tickets do not need each other ([⛓️ Parallel plan](../../specs/00-vision/roadmap/phases/parallel-plan.md)):
running them one at a time leaves the agents idle while the person reviews. Area locks keep two tickets from changing
the same code, so their pull requests merge without conflicts. In P0, T0.09, T0.10 and T0.12 each added a library at
once: the shared `uv.lock` held all three, which none could commit, and T0.03, T0.05, T0.09, T0.10 and T0.12 stopped
on review findings about it (LV-P0-02 of [the P0 report](../../tickets/HARNESS-EFFICIENCY-P0.md)). After #942,
`follow-develop` left in the main checkout the old paths of the files moved out of `api/http/` (a rename named only
its new path), untracked leftovers that confused the hooks, the scanners and later runs. And `next` held T1.15 back
while `check` let it start, since `check` did not count a run at its gate and `watch` offered two tickets of one area
where `next` returned one: the coordinator started it on `check`'s word. The layout refactor of D576 (T1.37 to T1.44)
moves the services to `backend/<service>/` and every model into `erp_models`, while tickets keep running: the start
rule must find a service in both layouts, and once every package's models sit in one library, a change to one model
reaches the packages that import it, which the areas of the graph alone do not say. Every ticket that changes code
also makes `importers.yaml` and the graphs of the folders above it stale: held by the tickets, these few files would
put every ticket of the shared checkout behind one file lock. On 2026-12-01 two end-to-end steps of T1.40 ran at
once on one machine of 22 cores and 30 GiB: the load reached about 90 with under 3 GiB free, and 33 Playwright tests
failed on timeouts only, which the fixers then tried to get past by editing the tests. Later that day, with one or
two tickets verifying, the load reached 100 to 150 on 22 cores and the memory and the swap filled up: each
`checks.py` run and each of up to 8 workers' SubagentStop hooks made its own clean tree of about 94,000 files with a
new `.venv`, ran mypy cold and the repository suite, and a verifier relaunched `nohup checks.py` on top of a run that
was killed. The e2e lock only serialised Playwright; the whole heavy work now waits in one queue. On 2026-12-03 the fixers of T1.45 merged `develop`'s version
of four files into the ticket's, as CI asked: from the old base, the three-way merge still saw both sides change the
same lines, so `follow-develop` refused for good and the checks kept failing on those four files. On 2026-12-15 the
project-management adapters (T4.09, T4.10, T4.12 to T4.15), which need nothing of each other, waited one for the other
only because each adds one entry point to `pyproject.toml` and one line to a README. On 2026-12-18 T5.07 was merged
by #359, yet its clean worktree on `feature/T5.07` was still there: `tickets.py list` showed it open, and
`ticket_tree.py adopt` refused a file of T5.28 as "held by the open ticket T5.07". The same day, with T3.24 open,
`next` took the waiting tickets greedily in roadmap order: T3.09, whose plan shared files with seven of them, came
first and held them all back, so it offered T3.09 and T7.01 where T3.13, T3.32 and T5.22 could all have run (L-115).
And the report of 16:53 offered T3.32 and held T9.14 back for T6.08 while it listed both runs, started seconds
before, under 👥 Live runs: its milestone was read before their gate agents named them in their journals. On
2026-12-19 T3.13's merge stopped T3.35 and T3.26 at their gate, `prepare` refusing to move their own worktrees: the
only conflicts were in READMEs, on the sentence of the graph's most connected nodes and on lines both added beside one
both changed, and the person merged them by hand before running each ticket again (L-126). Every merge into `develop`
could stop every waiting ticket that touched a README. On 2026-12-21 T8.03, its push approved, stopped at Finish the
same way: `finish` refused on two READMEs of `qa/` that `develop` and the running tickets both changed, since its
rebuild never took `--mark-readmes`, and the run ended without its pull request (L-139). The same day T3.10's
`refresh --push`, run in its own home to rebuild its pull request #421 on `develop`, waited more than 40 minutes behind
the finishes of T8.03, T7.06 and T7.03, each in a home of its own, while #421 conflicted: every finish, refresh and
fix-up took one lock for the whole repository (L-141). Later that day T3.10's `refresh --push` held `finish.lock` for
more than 100 minutes, redrawing its README graphs one folder after another, about a minute each, while the finish of
T7.04 waited behind it (L-142). Drawing the graphs before the lock only moved the wait: every ticket still drew the
graphs of the folders it changed, at each finish and refresh, for graphs that the next merge made stale again (L-144).
On 2026-12-23 T3.11 was merged by #473, so `check --ticket T3.12` printed nothing and the gate of `/ticket-run` passed,
but the main checkout's `feature/tickets` sat 11 commits behind `origin/develop`, other tickets running there, so
`prepare` did not move it: the workers' worktrees were made without T3.11, and the test-writer stopped, blocked by a
file of T3.11 its base did not hold. On 2026-12-25 a refresh onto `develop` wrote `develop`'s README graph over the
one the person had drawn again by hand, uncommitted, without a word (L-179). On 2027-01-01 the runs of T9.50 and T9.71,
started in the same minute on one area, each refused itself at its gate for the other, and neither ran (L-219).

**Check:** the tests of `tests/harness/tickets/` and `tests/harness/ticket_tree/` pass, among them
`tests/harness/tickets/file_lock/test_tickets_file_lock_lock_files.py` (a manifest holds its lock file),
`tests/harness/tickets/done/test_done_ticket_holds_nothing.py` (a ticket merged or whose issue is closed is not
listed and holds no area nor file, whatever worktree or state it left, in a shallow clone too),
`tests/harness/checks/gaps/test_checks_structure_across_tickets.py` and
`tests/harness/check_touched/runs/test_check_touched_open_tickets.py` (the folder limit across tickets, in the verifier
and in the worker), `tests/harness/checks/e2e_load/test_checks_e2e_lock.py` (the whole end-to-end step holds the lock
in git's common directory, a second step waits for the first and says so, a killed holder releases it),
`tests/harness/checks/load/test_heavy_slots.py` (a run beyond the slots starts only once another ends, a slot is freed
when its holder is killed, a waiting run says what it waits for and who holds the slots, `HS_HEAVY_SLOTS` sets their
number, a run under a holder takes no second slot, the slots are in git's common directory),
`tests/harness/check_touched/runs/test_check_touched_worktree.py` (the hook's checks hold a slot),
`tests/harness/ticket_tree/person/test_ticket_tree_person_files.py` (a refresh keeps the person's redrawn graph over
`develop`'s, and one `develop` deleted, lists every uncommitted file of no running ticket, still takes `develop`'s lock
file a ticket owns, and refuses a conflicting file of the person naming it as theirs),
`tests/harness/ticket_tree/test_ticket_tree_follow_develop.py` (nothing `develop` deleted or
moved stays behind, a ticket's own files untouched, a file named resolved keeps its working copy unless it holds a
conflict marker), `tests/harness/ticket_tree/readme/test_follow_develop_readmes.py` (READMEs that are the only
conflicts are written with their markers and nothing moves, then follow once named resolved, in the main checkout and
in an own worktree through `prepare`; any other conflict, or no `--mark-readmes`, changes nothing),
`tests/harness/workflows/readme/test_readme_conflicts_with_develop.py` (the gate prepares with `--mark-readmes`, the
integrator merges the READMEs and the run goes on, any other conflict still stops it),
`tests/harness/ticket_tree/readme/test_finish_readmes.py` (`finish --mark-readmes` whose only conflicts are READMEs
writes them with their markers and commits nothing, then finishes on `develop` once they are named resolved; any other
conflict, or no `--mark-readmes`, changes nothing), `tests/harness/workflows/readme/test_finish_readme_conflicts.py`
(the integrator finishes with `--mark-readmes`, keeps both sides on exit 3 with the gate's one brief and finishes
again with them resolved; any other refusal is blocked and nothing is published),
`tests/harness/tickets/start_rule/test_tickets_next_agrees_with_check.py` (`next`, `watch` and `check` agree on every
ticket of a fixture graph and of the real ticket graph; of two runs at their gate on one area, only the later waits),
`tests/harness/tickets/start_rule/test_start_rule_stale_base.py` (a ticket whose checkout lacks a prerequisite merged on
`origin/develop` is refused with the prerequisite, the checkout and `ticket_tree.py refresh --ticket <ID>`; it starts
once the checkout follows `develop`, when `prepare` fast-forwards the shared branch itself, when the prerequisite is
done only by its closed issue, and a ticket in its own home is judged on that home), `tests/harness/tickets/choice/test_tickets_next_largest_set.py`
(`next` and `watch` offer the largest set of tickets that change nothing in common, never one that overlaps a run
live at its gate, the earliest of its size), `tests/harness/tickets/choice/test_start_choice.py` (the choice is the
largest set, as a search of every subset finds it, thirty tickets well under a second),
`tests/harness/tickets/choice/test_report_live_run.py` (a run whose gate starts while the report is written is never
offered nor waited past), `tests/harness/tickets/file_lock/test_tickets_file_lock_derived.py`
(a model module locks the areas of its importers, a derived file, a graph and `uv.lock` hold no plan),
`tests/harness/tickets/start_rule/test_start_rule_precise_areas.py` (a list of paths is locked as written, a root file
locks that file only, a word or a root folder outside the layout still locks every area),
`tests/harness/tickets/start_rule/test_start_rule_shared_areas.py` (two areas overlap as written, an area that is a
mergeable file locks neither `check` nor `next`, a shared folder area still does),
`tests/harness/tickets/file_lock/test_tickets_file_lock_mergeable.py` (a ticket that shares only mergeable files starts,
any other shared file or a prerequisite not merged still holds it),
`tests/harness/ticket_tree/own_home/test_ticket_tree_own_home.py` (the second ticket's own worktree, the link to its
folder, and its commit holding the lines of both), `tests/harness/ticket_tree/refresh/test_ticket_tree_home_lock.py`
(a refresh, finish or fixup in an own home never waits for `finish.lock`, two runs in one home go one at a time, a
refresh in the main checkout still waits for `finish.lock` and never for an own home),
`tests/harness/ticket_tree/lock/test_home_lock.py` (which lock each home holds, and the shared lock around one step of
an own home, never taken twice by a run of the main checkout),
`tests/harness/ticket_tree/graph/test_no_graph_in_a_ticket.py` (a finish, on its head or behind `develop`, and a
refresh draw no graph and commit none), `tests/harness/layout/test_mergeable_files.py` (what merges, the
sections of `app.yaml` kept whole, the rows of `parity.md` merged one by one, and what is left to a person), `tests/harness/ticket_tree/derived/test_ticket_tree_derived.py` (`integrate`, `finish` and
`follow-develop` on a derived file), `tests/harness/layout/` (both layouts, the importers' areas, the container
folders) and `tests/ci/models/test_model_importers.py` (`importers.yaml` matches the imports). No ticket is
started twice: `tickets.py check` refuses a ticket with a live run, open or not, even with `--force`, the gate of a
run is let through only when that run is the ticket's only live one or every other has ended, and a run with no agent
yet counts for the ticket of its arguments (`tests/harness/tickets/live_run/test_check_live_run.py`,
`tests/harness/tickets/live_run/test_just_started_run.py`). The engine's runs of several tickets at once share one
repository and its tests run them in parallel: `tests/engine/orchestrator/worktree/test_worktree.py` (a
`git worktree add` or `list` that a concurrent Git operation breaks is tried again, up to `GIT_ATTEMPTS` times, and
the last failure quotes Git's `fatal:` line), `tests/core/git/process/test_process.py` (a Git failure quotes that line, never the
progress line before it), `tests/core/git/command/test_command.py` (every Git call runs with `LC_ALL=C` and
`LANGUAGE=C`, which neither the process's locale nor a given variable changes, so the texts the retry and that quote
match are Git's English ones on a machine whose locale translates them, and a file name with non-ASCII characters
keeps its UTF-8 bytes) and `tests/module/ticket/run/test_stand_in_worker.py` (the stand-in worker counts each key's
runs exactly when many processes run it at once).
`tests/harness/tickets/refusal/test_start_refusals.py` checks the `Start held:` events.
