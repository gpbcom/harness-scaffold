# <a id="tkt-3"></a>TKT-3: The plan and its approval

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-3).

**Rule:** `PLAN.md` starts with `**Plan:** 🟡 Awaiting approval`. Its ` ```json ` block, folded at the end of the
page, is the only source of the task graph and the one the workflow reads. `python3 .claude/scripts/tickets/plan.py render
--ticket <ID>` writes from it, for the person, the waves table, a Mermaid dependency graph and one section per task
with every field; that view is never edited by hand, and `plan.py check` prints nothing when it is up to date. Each task has: `id` (`K01`, `K02`... in plan order, `K` and two or more digits so that a plan can grow past `K99` to
`K100` and on, sorted by their number wherever tasks are ordered, the only ids the planner's schema accepts), `title`, `agent` (an agent of
`.claude/agents/`), `depends_on`, `files` (the files it alone may change, each a normalised path from the
repository root), `brief`, `done_when`, and `interface`. The waves are computed
from `depends_on`. **The person approves by changing the line to `**Plan:** 🟢 Approved`**; `/ticket-run` refuses any
other status. **The engine writes the page, never an agent:** `python3 .claude/scripts/tickets/plan.py write --ticket <ID>`
writes `PLAN.md` from the planner's structured answer, whose schema refuses an empty field, so a task cannot reach the
page without its `id`, `title`, `agent`, `depends_on`, `files`, `brief`, `done_when` and `interface`. **The approval is
never silent and never an agent's:** only the person writes `**Plan:** 🟢 Approved`, and the `ApprovalGuard` of the
hooks (`.claude/hooks/guard_ownership.py` and `.claude/hooks/guard_git.py`) refuses that line when an agent writes it.

- **The planner starts from facts, not from a search.** Before the planner runs, `/ticket-plan` writes
  `docs/tickets/<ID>/tests-evidences/planner-facts.md` with
  `python3 .claude/scripts/tickets/planning/planner_facts.py --ticket <ID>`, read from git and the files, never by a
  model: the open tickets and the files each holds (and the tickets committed on `feature/tickets`, not merged), the
  shared files (lock files, root manifests, the pages of `docs/technical/`, the READMEs of container folders) with
  their holder, the folders of the ticket's areas at or near the folder limit of `AGENT.md`, and the public interface
  (modules, classes, fields, signatures) of each prerequisite of the ticket graph. The planner uses them as they are.
- **Callers follow a change, and the plan says who** (L-210): a task lists under `changes` each public name of a
  file it owns that its callers must follow (renamed, moved, removed, another signature or made a coroutine), as
  `package.module.Name` or `package.module.Class.method`. The planner facts list, for each public name of the ticket's
  areas, the files of `src/` and `tests/` that import it, read with `ast` only. `check_plan.py` refuses a plan in which
  such an importer inside the ticket's areas has no owner task, naming the file and the name, and a `changes` entry
  the tree does not hold; an importer outside the areas is a warning (`check_plan.py <ID> --warnings`, returned by
  `/ticket-plan`). A plan that lists no change is not judged.
- **A brief never waits for a merged ticket** (L-210): `check_plan.py` refuses a brief of a task not yet integrated
  that says a file is held by a ticket, or waits for one to merge, once that ticket is done (`done_tickets()`, TKT-23);
  a sentence that names the start rule, or says the ticket starts once the other is done, is no wait. `/ticket-run`
  runs the same check before each wave after its first (`check_plan.py <ID> --waits --task <id>`) and stops there.
- **The tests and the code meet on a pinned interface.** Each `test-writer` task, and each `implementer` or
  `frontend-implementer` task that creates a Python or TypeScript module, holds in `interface` the module paths,
  classes, signatures and exceptions the tests are written against, the same text for both, and `/ticket-plan` copies
  it into their briefs, which the workers read. **Each task writes its interface in full**: a worker reads only its
  own brief, so `check_plan.py` refuses an interface that points to another task's text (`Same text as K03`). A plan
  written before `interface` existed (no task carries it) keeps
  the check it was approved under, so that a ticket already running continues (TKT-11).
- **A folder a task writes in is named as the convention tests want.** `check_plan.py` refuses a `files` entry that
  puts a Python file in a folder below `src/hscaffold/` or `tests/` whose name holds several words or is not singular,
  naming the task, the entry, the folder and why, and asking for one singular word or nested folders (`git/host`). The
  judgement is the `folder-names` rule's own, `FolderWord` of `tests/convention/scanner/name/word.py`, which
  `FolderNameScanner` uses too, loaded from the harness's checkout: the folders it leaves out (`tests/harness/`,
  `tests/ci/`, `tests/convention/fixtures/`, `templates` data folders, caches) and its uncountable names (`status`,
  `progress`...) are the same, and the rule is never copied.
- **The approved plan still holds when the run starts:** at the gate of `/ticket-run`, once the prerequisites are
  merged (never at approval, when their paths do not exist yet), `check_plan_paths.py` refuses before any wave a path
  a brief, interface or done-when reads as existing that is not in the tree and that no task creates, a path it
  attributes to another ticket (`T1.06's <path>`) that is not there, and a `--folder`, `README.md` or `.graphify/` of
  a folder that is not there and that no task builds, for the person to fix and approve the plan before the re-run
  (TKT-11). A test task of the product (every file it owns in a `tests/` folder) feeds its fixtures made-up paths: a
  path its brief or interface cites in a folder that is not there and in which no task builds is their data, not a
  citation. One whose brief or interface says it writes its files in `tmp_path` reads every path it cites there as
  their data, whatever its folder, but a Markdown link's target (`[UC-F4-10](docs/specs/...)`), which cites a page.
  A task of the product that quotes a path in its brief or interface as one of several strings of a bracketed
  collection in its code (`("docs/specs", "docs/specifications", "specs")`) names a candidate the product looks for in
  a project it reads, not a path of this repository: it is not read. A path quoted alone (`open("docs/x.md")`), cited
  outside quotes, quoted in a done-when or by a task of the harness still is. A task of the product whose brief or
  interface writes a path right after an `@` (`See @docs/rules.md.`, `@./docs/style.md`) names the target of an
  include line of an instruction file, the data of a parser it specifies: neither that path nor the same path written
  bare in the same text is read. A path never written after an `@`, any path of a done-when and every path of a task
  of the harness still are. A task of the product whose brief or interface assigns a folder to a constant of its code,
  as one quoted name (`class BmadReader: FOLDER = "docs"; marker: docs/prd.md is a file`), describes the layout of a
  project its code reads: a path under that folder cited after the assignment in the same paragraph is that project's
  file, not read, unless the folder is `conf`, `src`, `tests` or `e2e`, where the product's own code lives, or the
  path is attributed to another ticket. A test task of the product whose brief or interface writes a path as a whole
  item of an inline list of at least three backticked values, one of them a bare name
  (`` these are not: `graphify.py`, `src/graphify/x.py`, `docs/.graphify-notes.md` ``), lists the inputs its test feeds
  the code: that path is not read. A page cited in another paragraph or before the assignment, a list of paths only,
  any path of a done-when and every path of a task of the harness or that owns code still are.
  A missing page of a folder that is there (cited by a test task that writes nothing in `tmp_path`, or as a link), an
  attributed path, a `--folder` and every path of a done-when are still refused, as is every path of a task that owns
  code.

**Why:** the person's single gate is the plan: once approved, the graph runs to the end without supervision. In P0
(`docs/tickets/HARNESS-EFFICIENCY-P0.md`, LV-P0-03 and LV-P0-06) each plan cost 1.55M opus tokens, much of it finding
again what a script reads in a second, 21 plans were changed later, mostly for a file another ticket owned, and 25
rounds sent 49 test files back because the tests and the code had each guessed the interface. On 2026-12-01 T1.12 stopped
twice mid-run on paths its plan, approved before T1.06 and T1.37 merged, read as there (K25's "T1.06's
`.../api/http/app_builder.py`", K26's README of the removed `backend/services/`), and eight more approved plans were as
stale. On 2026-12-03 the planners of T1.33 and T1.46 numbered their tasks `T01`... and wrote `Same text as K03` in
24 interfaces, whose workers would never have read the pinned text: both plans were fixed by hand. On 2026-12-18 the
gate refused T5.22's approved plan for the sample paths its test task K04 feeds a path matcher
(`docs/technical/data/data-model.md`), which nobody is meant to build, and the same day T3.35's for the kinds of file
its test task K05 writes in `tmp_path` (`docs/guide.md`, `docs/specs/mockup.html`), in folders that exist. On 2026-12-19 it refused T7.01's for
`docs/specifications`, one of the candidate folders the engine looks for in a scanned project, which K10 and K27 quote
in a tuple of their interface (L-127). On 2026-12-21 it refused T7.02's for `docs/rules.md` and `docs/style.md`, the
targets K10's examples give for the include lines `See @docs/rules.md.` and `@./docs/style.md` of the parser it
specifies (L-132). On 2026-12-22 it refused T8.05's approved plan, whose K10 owned
`src/hscaffold/model/module/qa/../../../module/qa/verdict/quarantine/quarantine.py`, a spelling of the file its brief
cited that no check had refused at approval and that escapes the one owner per wave and the start rule's file locks
(L-149). The same day it refused T7.11's for `docs/prd.md`, `docs/project-brief.md` and `docs/architecture.md`, the
files of a BMAD project that K07's and K08's interface says the reader `BmadReader` (its `FOLDER = "docs"`) reads, and
T5.12's for `docs/.graphify-notes.md`, one of the inputs K08's test of a path predicate lists as no code graph (L-151).
That day too, T9.04's approved plan gave its test task K03 `tests/packaging/windows/test_workflow.py`: the
`folder-names` convention rule refuses `windows` as not singular, so the test-writer was blocked twice and the run
stopped after 18 minutes, for a name the plan check could have refused before the person approved it (L-150).
On 2026-12-23 the person approved 16 more tasks for T7.05, whose plan held K01 to K99: the check refused K100 to K115,
since every reader of a task ID took two digits only, and the waves sorted as text would have put K100 before K11
(L-168).

**Check:** `/ticket-run` reads the status first and stops when it is not approved. `python3 .claude/skills/ticket/scripts/check_plan.py <ID>`
prints nothing (graph, waves, file ownership, normalised `files` paths, folder names, tests first, and the pinned interfaces): `/ticket-plan` runs it after
writing `PLAN.md`, gives a refused plan back to the planner once with the check's problems, moves the card to 📝 Planned
only when the check passes, and stops saying so when the fixed plan still fails (L-72,
`tests/harness/workflows/plan_fixes/test_plan_fix_round.py`); `/ticket-run` runs it at the gate. The tests of `tests/harness/check_plan/paths/test_check_plan_normal_paths.py` (a `files` entry with a `.` or `..`
segment, a leading `/` or `./`, a `//` or a backslash is refused with its normal form, T8.05's K10 among them, and a
normalised file, folder or glob passes), `tests/harness/check_plan/paths/test_check_plan_folder_names.py` (a `files`
entry in a folder that is not singular or holds several words is refused with the task, the entry, the folder and why,
T9.04's `tests/packaging/windows/` among them, and `winget`, an uncountable name, the harness's tests, the broken
fixtures, the `templates` data folders and a file that is not Python pass), `tests/harness/check_plan/test_check_plan_interfaces.py`
(a test-writer or an implementer that pins no interface is refused, so is an interface that points to another
task's text, a plan from before is not), `tests/harness/check_plan/order/test_task_order.py` (K99 sorts before K100 in the waves, a cycle's tasks and the tasks
changed since their integration), `tests/harness/workflows/offenders/test_task_ids_past_k99.py` (a task past K99 reads
its approved brief and gets the failures that name it), `tests/harness/wiring/test_ticket_workflows.py` (the plan
schema accepts only ids of `K` and two or more digits and the prompt asks for interfaces written in full, normalised `files` paths and singular folder
names),
`tests/harness/planner_facts/test_planner_facts.py` (each fact is read from a fixture repository) and
`tests/harness/workflows/test_plan_facts_and_interfaces.py` (the planner is given the facts and the interface reaches
both briefs) pass. `/ticket-run` runs `python3 .claude/skills/ticket/scripts/check_plan_paths.py <ID>` at the gate and
stops before `prepare` when it prints anything: `tests/harness/plan_paths/` fails when the T1.12 K25 or K26 plan
passes, a plan whose paths are all real is refused, T5.22's K04 is refused for its sample paths, T3.35's K05 is
refused for the paths it writes in `tmp_path`, T7.01's K10 or K27 is refused for a folder quoted beside other
candidates in a tuple of its code, T7.02's K10 is refused for the targets of its `@` include examples, T7.11's K08
is refused for the files of the layout its reader's code reads, T5.12's K08 for an inline list of its test's inputs,
a layout path cited in another paragraph, in a done-when, under a package folder or by a harness task passes, a list
of paths only, in a done-when or by a task owning code passes, a path
never written after an `@` passes, a path quoted alone, in a done-when or by a harness task passes, or a test task's missing page of an existing folder passes (one that
writes nothing in `tmp_path`, or one that links the page), a task owning code or a done-when path passes, and `tests/harness/workflows/stale_paths/` when a stale path
does not stop the run before any wave with the plan change to make. `tests/harness/check_plan/importer/test_check_plan_importers.py` fails when a plan that changes a name with an unowned
importer inside its areas passes, or one outside the areas refuses it; `tests/harness/check_plan/wait/test_check_plan_waits.py`
when a brief that waits for a done ticket passes; `tests/harness/planner_facts/test_planner_facts.py` when the facts
list no importer; and `tests/harness/workflows/area/test_area_files.py` when a wave starts on such a brief.
