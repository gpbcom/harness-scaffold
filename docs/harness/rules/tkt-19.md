# <a id="tkt-19"></a>TKT-19: Blocking files go back to their owner

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-19).

**Rule:**

- A worker never changes a file outside its task, and never works around a wrong one (no shim, no skipped test). When
  a file of another task stops it (most often a test of wave 1 with a wrong import, a wrong helper or a wrong call),
  it hands off what it did, reports `blocked`, and lists each such file in `blocked_by` with exactly what to change.
- Before retrying the blocked task, the workflow sends each of those files to the task that owns it, as in a fix round
  (the test-writer for a test), integrates the fix, and only then retries the blocked task, which starts from the
  corrected file.
- **The same holds in the verify and review fix rounds.** A fixer that reports `blocked` has its `blocked_by` files
  that another task of the plan owns sent, in the same round, to their owners as fix items; the fix is integrated and
  the blocked fixer is retried once with its original items, before the next verifier or reviewer runs. It is one extra
  pass, never a recursion, and a file no task owns is not sent: the L-44 stop below applies, at the end of that
  round, with no further verifier or reviewer round, since none can reach that file.
- **Fixers blocked by each other's files are merged into one fixer** (L-175). When blocked fixers of a round lie on a
  cycle, each blocked by a file another one of the cycle owns (the 🪢 deadlock of the progress report, one reading for
  both: `deadlocked()` of `agent_state.py` and of `ticket-run.js`, held to the same cases in
  `tests/harness/progress/live/deadlock-cases.json`), their files are not sent to each other: one fixer owns the
  union of their files (`mergeTasks`, `FIX-K08+K11`), with their items and every `blocked_by` entry of the cycle, and
  is their retry, in place of a retry each. Their other blocking files still go to their owners first. Owners of the
  same round blocked by each other, or by the files of a fixer waiting for its retry, are merged too, once; each merged
  fixer runs and is integrated before the other retries, and is never routed again. **A `blocked_by` request is not
  the plan**: a fixer sent one is told that the `interface` its approved brief pins wins over a request that
  contradicts it, since changing it is a plan change the person approves (TKT-3).
- **A fix may add new files under its task's own folders.** A fixer may create a path, or move its own files, under
  the folder of one of its task's files or a new sub-folder of it, when that path is new in the ticket (absent from
  the tree the worker started from) and no other task of the plan and no other open ticket holds it. `ticket_tree.py
  integrate` applies it, appends it to the task's `files` in the json block of `PLAN.md` (the view rendered again,
  the `**Plan:**` line untouched: the approval of TKT-3 stays valid), writes `| <time> | Fixer added <path> to
  <task> | <agent> | ➕ added |` in 📝 Events, and prints it under `added`; the run takes it as that task's file from
  then on. Integrated again, it adds nothing twice (TKT-23). Anything else outside the task's files stays the
  fixer's `blocked_by`: `integrate` never applies a file of another task, nor a new path outside the task's folders
  (an existing sub-folder it does not own, another folder, the repository root), and lists it under `refused` with
  its reason.
- **The package marker of a new folder a task has a file in is the task's** (L-171). A new `__init__.py` whose folder
  is absent from the tree the worker started from is added to the task with a file in that folder, or, when no other
  task of the plan has one there, in a folder below it that the same new chain creates, as a fixer's new file is. A
  marker of a new folder another task has a file in is refused with that task as its owner, and any other new path,
  or a marker of a folder that exists, is judged as above. T7.05's K84 was given two files in new folders by `adopt`,
  its hand-off was then refused for their two `__init__.py`, and it ran a third time once they were adopted too.
- **An existing file of another task is sent to it, and the rest is applied** (L-69). `integrate` leaves the file out,
  lists it under `sent` with its owner and the patch to read, and integrates the rest of the hand-off; the workflow
  writes an event and sends the file to its owner in a fix round, without retrying the task. In T0.09 K16's fix came
  with 42 snapshots of K17, and refusing the whole hand-off lost the fix twice.
- **A hand-off with a new path it may not add is never half-applied.** When a path of a hand-off new in the ticket
  (either side of a rename, an addition) is out of its task's scope, `integrate` applies nothing of it and lists its
  task under `blocked_handoffs`, each such path and each file it would have sent in `blocked_by`, and the workflow
  takes the task as blocked by them: a path another task owns goes to its owner before one retry, a path no task owns
  stops the run for a plan change (L-44). The applied part could import the new path (T1.12).
- Only files of tasks of earlier waves are sent: a file a later wave writes is missing, not wrong. The others are
  logged and left to the retry.
- **A file of a finished task of the same wave is integrated before the retry** (L-134). A worker's worktree starts
  from the ticket's home, which holds a file of its own wave only once its owner is integrated: when a blocked task
  names such a file and its owner is done, the workflow integrates that owner's hand-off first, then retries the task,
  which starts from the file. A retry blocked by another such file gets its owner integrated and one more retry,
  within the bound below; a file already integrated that blocks again ends the wave as before.
- **The retry budget follows the blocking files and their problems, not the task** (L-107, L-118). A retried task
  blocked again, only by files of earlier tasks whose owners were not asked in this wave, or were asked only for other
  problems than the one now reported (compared without case, spacing or a final full stop), gets their owners' fix,
  each new or changed blocker sent before the retry, and one more retry. A blocker that comes back with a problem its
  owner was already sent in this wave (a loop included), a file no task owns, or a task that is not blocked still ends
  the wave as before, and a wave retries at most three times (`MAX_WAVE_RETRIES`), so that it always ends; the stop
  says how many retries it made.
- **A blocking file is judged by its repository path** (L-170): a worker may name it by its path in its own worktree,
  `<home>/.claude/worktrees/<name>/mkdocs.yml`. The workflow and `ticket_tree.py adopt` read an absolute path in a
  worker worktree, whatever checkout holds it (the main checkout's, for a ticket whose home is a ticket worktree), as
  what follows its last `.claude/worktrees/<name>/`, then an absolute path under the home as the path relative to it
  (`mkdocs.yml`), before they look for its owner or write it into `PLAN.md`; `adopt` refuses a path that still points
  outside the repository. T9.15's K20 was
  given `.claude/worktrees/wf_6c3cddeb-d77-54/mkdocs.yml`, which is no file of the repository, while `mkdocs.yml`
  was owned by nobody.
- **A blocking file that no task of the plan owns is given to the task it blocks** (LV-P0-02): `ticket_tree.py adopt`
  appends it to that task's `files` in `PLAN.md` with a ➕ event, and the task, or the fixer of a verify or review
  round, is retried once. A README is given alone, as no ticket draws its graph (TKT-29, L-92, L-144), and the plan is checked right after, as `check_plan.py` does: **a problem it did not have before stops the
  run there** (L-119), before the task's retry and before any other verifier or reviewer round, with the problem in 📝
  Events, `stopped` naming the file, its task and the problem, and `next` the change that makes `check_plan.py` print
  nothing (a pinned interface, a doc-writer for the folder's README), which the person approves (TKT-11). P0 stopped five times for a plan change on such a file, T0.06 and T0.07 on the README of a
  parent folder. A derived file (the importers map, a README graph) blocks nothing, since `integrate` writes the
  map again and no ticket draws a graph, and the task is retried too.
- **A blocking file that `adopt` refuses stops the run at once** (L-44): a file another open ticket holds, or one
  given once that blocks the same task again. The blocked task is not retried again, the wave integrates what
  finished, and the run stops with `stopped` naming each such file, the task it blocks and the worker's problem, and
  `next` naming the plan change: a task that owns the file, or a brief that no longer needs it, approved by the person
  and recorded in 📝 Events with `progress.py event` before `/ticket-run <ID>` again (TKT-11).
- **A file given to one task of a round is its owner's for every other task it blocks in that round** (T9.71): when
  `adopt` gives it to one task and refuses it to another of the same round as the first one's, the blocked task is
  neither given it nor stopped for a plan change: the file's problem goes to its new owner with a 📨 event, as any
  blocking file's, and the blocked task is retried. In T9.71's Verify K66 was given `test_worker.py` and K56, blocked
  by the same file, stopped the run for a plan change the plan no longer needed.
- **A file inside the ticket's areas is given once more before the run stops** (L-213): a retry that is blocked again
  only by the file `adopt` gave it, inside the areas, gets a ➕ event, is told that the file is its own, and runs once
  more, within the wave's bound. A file of another task is still sent to its owner (TKT-4). A file outside the areas
  that blocks again stops the run as before (TKT-11).
- **A file inside the areas brings its README** (L-213): see TKT-11.
- **A guard test is never given to a fixer, nor changed by one** (L-113). A file of `tests/convention/`, or a test of
  `tests/` that walks the whole source tree (a path from `__file__` to `src/hscaffold` itself and a walk of a folder,
  recognised by `GuardTests`, never listed by hand), that no task of the plan owns is refused by `adopt` with `guard`
  true, and `integrate` applies nothing of a hand-off that changes it. The run stops at once: `stopped` names the guard
  test, the ticket's own files it fails on and the task that reported it, and `next` the only two fixes, a design
  change of the ticket's own code or a plan change the person approves (TKT-11). A guard test is never fixed by
  exempting a file from it, by changing it, or by hiding the names it looks for (building them at run time, renaming
  to dodge the scanner): every worker's brief and the coding agents' definitions say so, and a worker that cannot
  change its design reports the test in `blocked_by`.
- **A guard test that passes again after the round's fixes no longer stops the run** (L-133). Before a wave stops on
  a guard test, the workflow runs it again once the round's fixes are integrated. One that passes now holds nothing:
  its blocker is dropped with a 🔄 event saying so, and the task it blocked is retried once, as any task whose blocker
  was cleared. One that still fails stops the run as above. The test is still never changed, exempted or given to a
  fixer.
- **A guard test is judged on the ticket's own tree, never on the shared checkout** (TKT-6, L-221). The run again is
  `checks.py --ticket <ID> --guard <path> [--guard <path> ...]`, every guard of the wave in one fixed runner step
  (TKT-7), in the clean tree the checks build: `HEAD` with only the ticket's own changes, onto `origin/develop` when it
  moved, beside the main checkout and removed afterwards (TKT-27). A test file that tree holds runs alone, a path under
  `tests/convention/` that is no test file, or a test file of it the tree lacks, runs `tests/convention` once, and any
  other path the tree lacks is another ticket's file and passes. The retried task is told that the file fails only on
  another open ticket's uncommitted work in the shared checkout, and must not be reported again or changed. On
  2027-01-01 T9.68's K10 named T9.71's new `test_model_dict.py`, written first for a scanner not written yet, and
  `test_broken_fixtures.py`, failing on T9.71's new fixture folder: both were re-run in the shared checkout and T9.68
  stopped in wave 3 for a plan change it never needed.
- **A file another open ticket holds never stops the run as a plan change** (TKT-16, L-221): `adopt` asks whether
  another open ticket holds a path before it judges it a guard test, and refuses it with `held` true and the holder as
  its owner, never as this ticket's guard. The workflow drops such a blocker as a disproved claim: not given, and the
  task retried once with the same note.
- **A blocking file is checked before it is given on a worker's word** (L-135). Before `adopt` gives a task a file
  no task owns, the workflow runs, in the ticket's home and in one fixed runner step (TKT-7), `ticket_tree.py
  unchanged --ticket <ID> --path <file>`, which tells whether the file is in `HEAD`, has no change in the home, is the
  same on `origin/develop` when that is known, is none of the ticket's own files and is in no pending hand-off, then
  the check the worker's problem names (`uv run pytest <test path> -q -n 2`, each path under `tests/` it names, or the
  blocker itself when it is a test). A file unchanged whose check passes is not given and stops nothing: a 🔎 event
  says so, and the task is retried once, told that the file is unchanged from the ticket's base, that the check it
  named passes, and that the failure is in its own files; a finished task that reported it sends nothing. A changed
  file, a check that fails, a problem that names no check, or a path of a hand-off `integrate` refused (its judgement,
  not a worker's word) is given as above; so is the file a task names again after that retry, since its own work may
  need it changed. **A claim runs only a test file (its `::` node dropped), a folder below a top-level suite
  (`tests/<suite>/<folder>`) or the convention suite, never `tests/` or another whole suite, and is asked once**
  (L-185): a runner that gives no exit code leaves the claim not disproved, the file goes to `adopt`, and the same
  command is not run again. In T5.26 a problem naming `tests/` ran the whole suite, whose output the runner could not
  relay, three times. **A check that passes in the home runs again with the blocked task's change** (L-195), in the
  worktree its result names (`test -d <worktree>`, then `uv run --directory <worktree> pytest <test path> -q -n 2`, in
  the same runner step): one that fails there confirms the claim, with a 🔎 event, and the file goes to `adopt`, which
  gives it to the task or refuses it and stops the run for the plan change naming it, never a retry with the same
  brief; one that passes there too, or a task whose worktree is gone or unnamed (it holds no change), disproves it as
  above. In T5.27 K16 added a page to the mkdocs navigation and named `test_site.py`, whose fixed page list lacked it:
  the test passed without the change, so the claim was taken for disproved and the run stopped after a useless retry.
- **`adopt` never gives a file `develop` already changed, nor a file that is no test to a test-writer** (TKT-16,
  TKT-4): the first is refused with `behind` true and stops the run for `ticket_tree.py refresh` (L-186), the second
  with `tests_only` true and stops it for the plan change that gives it to a coding task (L-187).
- **A path that names no file or folder of the repository is never a guard test** (L-124): neither in the ticket's
  home nor in `HEAD`, it guards nothing, under `tests/convention/` too. When the blocked task's problem names a failing
  test that another task of the plan owns, the workflow runs `adopt --present-only`, which lists such a path under
  `absent` and gives it to no task, and the failing test goes to its owner as any other blocking file, before the
  task's retry. A real file of `tests/convention/`, a deleted one included, and a real guard test stay refused.
- **A blocking file that no task owns** (a configuration file, a backlog line of `pyproject.toml`) is fixed by the
  coordinator in the home once the person has approved that plan change, never by a worker, and tracked at once with `ticket_tree.py track --ticket <ID> --path
  <file>` (TKT-5), so that the verifier's clean tree and the ticket's one commit hold the fix.
- **A failing file that no task of the plan owns is judged by a task, never only logged.** A verify failure without an
  owner that names its file (in `file`, or in its tool's own line, `FAILED <file>::<test>` or `<file>:<line>`, never a
  captured log line) goes, in the same fix round as the others, to the implementer of the last wave. It fixes the
  ticket's code when that is wrong; when the file is out of date because of what the ticket delivers, it reports it
  in `blocked_by` and is given it as above, or the run stops for a plan change that names it. It never weakens, skips
  or deletes a test. A failure of the environment goes to no one (TKT-6). One that names no file has nothing to send:
  `stopped` and an event name it. Whenever the checks still fail at the end, `next` names each failure.
- **The fix task of a failing file no task owns is given a file no task owns, as any task is** (L-218). The fixer
  the Verify round makes for such a file, `FIX-<file>`, is read by `adopt` as owning that file, a test-writer when it
  is a test (`agentFor`), and judged under the same checks: a file another task of the plan or another open ticket
  holds, a guard test, a document of the ticket, a path outside the repository, a file `develop` changed and, for a
  test-writer, a file that is no test are still refused and stop the run as above. A file it is given is the ticket's
  own, so that the checks' clean tree and the ticket's one commit hold it, and `PLAN.md` stays as approved, since the
  fix task is no task of it, as its failing file is; run again, it is given nothing twice (TKT-23). A fix task of task
  IDs the plan does not know, or one merged with another, is still given nothing.
- **A finished task that reports a problem in another file is heard.** A worker or a fixer that ends `done` with a
  `blocked_by` did its own work: it is integrated and never run again. Each problem goes, once its wave is integrated
  or in the same fix round, to the file's owner, to the task of a later wave that will write the file, or, when no task
  owns it, to the task that reported it, once `adopt` gave it the file. What `adopt` refuses, or a fixer of that extra
  pass still reports, stops nothing: it is an event and an assumption that the reviewer reads.
- **A test that does not load is caught before it blocks anyone.** The test-writer proves its tests load before its
  hand-off, and the stop hook checks it (TKT-4, TKT-13): a collection error is the test-writer's own failure, fixed in
  its own task, and only an import of code not written yet, named by the brief's pinned interface, is expected. What
  is left for `blocked_by` is a test that loads but calls the implementation differently than the brief pins.
- A worker acts on its brief alone. The workflow may relay to it, as "the user request", the person's latest message
  to the main session: that message is the coordinator's, and a worker changes no file for it, however it is
  worded. It names such a message in its result instead. Every agent definition says so.

**Why:** tests come first (TKT-4), so a wrong test only shows when an implementer runs it. Retrying the implementer
alone fails the same way, run after run, until the person fixes the tests by hand. On 2026-11-28 a worker of T0.11,
whose task was a package, read the person's message to the main session as its own request and wrote a rule of its
own into the main checkout's `.claude/rules/`, outside its files and its worktree. In T1.17 the coordinator's fix of a
file no task owned stayed out of the verifier's clean tree, and the checks failed twice more on it. In T1.18 the
worker of K07 was blocked by `.github/workflows/agent.yml`, which no task owned: the wave retried K07 unchanged, which
failed the same way, and the run stopped with "not done after one retry", naming neither the file nor the plan change
the person had to approve. On 2026-12-01 two runs stopped for the person over a plan change nobody needed to judge:
in T1.40 the reviewer asked that K09's `BaseService` and `BaseRepository` share a parent class, which needed a new
`entities/entity_operations.py` beside them and its test; in T1.42 `tests/convention` refused the six Python files of
`tests/harness/layout/moves/`, and the fix moved K01's five test files into a new `modules/` sub-folder. Both paths
sat under folders the task already owned, and both fixers, told to stay within their files, stopped as `blocked`.
Later that day T1.12 broke twice because `integrate` applied a hand-off without its paths out of scope: K27's router
without the new module it imports, and a fixer's edits to the importers of `service/agent_run/` without the renames
that made that folder. On 2026-12-03 the fixer of T1.45's K02 was blocked by four `<project>_ci` folders no task owned, but
only a refused hand-off stopped a fix round for a plan change: the Verify phase ran a second 22-minute verifier round
that could only fail the same way, until the person stopped the run. On 2026-12-17 a wizard test took GitLab as its tool
without an adapter, and T4.11 built that adapter: the failure, filed under `tests`, was only logged, the second check
round spent 11 minutes on it, and the run stopped with "no failure has an owner". The same day T5.28's K26 ended `done`
and named a line of `tests/contract/language/pack/contract.py` in `blocked_by`: nobody was told, and K25 of the next wave
was blocked by it. Of 1,830 results in the journals 23 were like K26's, 3 of them from a second attempt, which a
reading as `blocked` could have turned into a stop. On 2026-12-21 T6.06's K04 was blocked by `sample_release.py`, which K02
wrote in the same wave and had finished: the wave retried K04 before integrating K02, the retry's worktree still lacked
the file, and the run stopped with "K04 not done after one retry". On 2026-12-18 T6.05's K21 was blocked by a test of an earlier task,
fixed by its owner; its retry was then blocked by `survey.py`, a real bug of another earlier task, and the run stopped
with "K21 not done after one retry": the one retry of the task was spent on the first file, and the owner of
`survey.py` never heard of its bug. The same day T3.24's review fixer K05 was given `packaging/freeze/freeze_setup.py`
and a test that no task owned: `adopt` reported that the plan now failed `check_plan.py` (K05 pinned no interface for
the module, no doc-writer owned `packaging/README.md`), the run only noted it, retried K05 and ended awaiting the
person's code review with a plan the push run's gate refuses. The same day T9.14's K17 was blocked by `tests/telemetry/test_default.py`, fixed
by its owner; the retry was blocked again by that file, now with another problem (it failed under pytest-xdist), and by
a new `tests/telemetry/conftest.py`: the file already asked ended the wave with "K17 not done after one retry", and
neither problem reached its owner. The same day T3.24's checks failed on `tests/extension/pack/test_language_name.py`,
which scans all of `src/hscaffold/` for a language name, on the ticket's new `enums.py`: the fixer K06, blocked by the
test, was given it by `adopt` and exempted its own file from it, and K07 built the grammar module names at run time so
that the scanner no longer saw them. Both hid the design problem the test had found. The same day T3.28's K14 was
blocked by K07's `test_unchanged.py` and named as its blocker
`tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt`, a path the Python pack's skeleton writes into
a user's project: `adopt` refused it as a guard test, and the run stopped while K07 never heard of its failing test.
On 2026-12-21 T7.04's K08 and K09 reported the same convention failure: K09 named K03's folder, whose owner renamed the
classes in the same round, and K08 named `tests/convention/test_repository_conventions.py`, refused as a guard test.
The run stopped for a plan change although the convention tests passed by then, and running it again simply went on.
The same day T6.06's K07 named `src/hscaffold/model/module/qa/release/verdict/verdict.py`, "an enum outside `enums.py`,
without `@unique`, so tests/convention enum-placement and enum-unique fail": the file was unchanged from
`origin/develop`, `ReleaseVerdict` there is a Pydantic model, and the convention tests passed in the ticket's home. `adopt`
gave the file to K07, the plan then failed `check_plan.py` (no task owned the README of the folder now touched), and the
run stopped for a plan change the ticket never needed. On 2026-12-24, in T7.05's Verify, K102 asked in its
`blocked_by` that a raise "must pass (cause, action, changed)", while the approved interface of K08, K11 and K02 pinned
`SEInferenceFolderChangedError(changed, cause, action)`. K02 and K08 followed the request, K11 kept the plan's order,
and the fixers of K08 (the exception) and K11 (its one raise) were each blocked by the other's file. A blocked
hand-off is never integrated, so neither half reached the other: the progress report showed 🪢, but the workflow sent
each its own retry, and the cycle stayed. On 2027-01-01, in T9.47's Verify, the fix task of the failing
`tests/layout/documentation/manual/help/test_coverage.py`, which no task owned, was blocked by
`docs/manual/f03-harness-lifecycle.md`, owned by no task either: `adopt` refused it, as every path of a task it could
not find in the plan, before any of its checks, and the run ended without a review.

**Check:** `grep -n 'tkt-19' .claude/rules/tickets.md docs/harness/rules/tkt-19.md` finds the index entry and the
heading; the wave of the workflow logs the blockers it sends before its retry, and so does `fixRound`;
`tests/harness/wiring/test_agent_definitions.py` fails on an agent definition that does not say a relayed user request
is not its task, or on a test-writer that does not prove its tests load;
`tests/harness/check_touched/runs/test_check_touched_tests_first.py` fails when a test of its own fault passes the stop
hook; `tests/harness/ticket_tree/track/test_ticket_tree_track.py` fails when a coordinator's fix tracked with `track`
misses the verifier's clean tree or the commit, or when `track` takes a file another open ticket holds;
`tests/harness/workflows/blockers/test_unowned_blockers.py` fails when a task blocked by a file no task owns is
retried, or when the stop does not name the file, the task, the problem and the plan change to approve;
`tests/harness/workflows/retries/test_blocker_retries.py` fails when a retried task blocked by a new file of an earlier
task, or by a file already asked in the wave with a new problem, does not get that file's owner, sent that problem, and
one more retry, or when a blocker that comes back with the same problem (whatever its case or spacing), a loop, a file
no task owns or a fourth retry does not end the wave;
`tests/harness/workflows/retries/test_same_wave_owners.py` fails when a task blocked by a file of a finished task of its
own wave is retried before that owner is integrated, when that owner is integrated twice, when a retry blocked by
another such file does not get its owner integrated and one more retry, or when a file already integrated that blocks
again does not end the wave (L-134);
`tests/harness/workflows/blockers/test_fix_round_blockers.py` fails when the owner of a file that blocks a fixer of a
verify round is not given a fix agent in that round before the fixer's retry and the next verifier, when a file no
task owns gets one, or when a fixer blocked by a file no task owns does not stop the run for a plan change before the
next verifier round; `tests/harness/ticket_tree/fixer_files/test_ticket_tree_fixer_files.py` fails when a fixer's new
file under its task's folder, or its files moved to a new sub-folder, is not integrated, appended to its task in
`PLAN.md` (still passing `check_plan.py` and `plan.py check`, still approved) and written in 📝 Events once, or when
a new path outside the task's folders, a file of another task or a path another open ticket holds is applied, or
when the `__init__.py` of a new folder a task was given a file in, or of a new folder above it, is refused, or the
marker of a new folder another task has a file in is given to the task that handed it off (L-171);
`tests/harness/workflows/blockers/test_fixer_new_files.py` fails when a fixer is not told it may add files under its
task's folders and nothing else, or when a path `integrate` added does not go to its task in the next fix round;
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_whole_handoffs.py` fails when any part of a hand-off with a
new path out of its task's scope (a new file, a rename target) is applied, when an existing file of another task is
applied or its hand-off's rest is not, or when an in-scope hand-off or a fixer's new file under its own folder is not,
and `tests/harness/workflows/blockers/test_refused_handoffs.py` fails when the task of a hand-off refused as a whole is
not sent to the owner of its path before one retry, not stopped for a plan change when no task owns it, or when a file
left out of an applied hand-off does not go to its owner without a retry;
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py` fails when `adopt` does not give a file no task
owns to the task in `PLAN.md` with its event, gives it twice, or gives a file another task owns or another open ticket
holds; `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt_readmes.py` fails when a README is not given alone,
a graph asked for is not left as derived, or a new problem of the plan is not reported; and `tests/harness/workflows/blockers/test_adopted_blockers.py` fails when a task or a fixer blocked by a file
`adopt` gave it is not retried once, when a refused file or a file that blocks again does not stop the run, when a
derived file stops it, or when a file whose adoption left `PLAN.md` failing `check_plan.py` does not stop the run before
the retry and the next reviewer round, naming the change to approve (L-119);
`tests/harness/workflows/reports/test_judged_failures.py` fails when a failing file no task owns reaches no task, is not
given to the task that judges it or does not stop the run by name when `adopt` refuses it, when a failure of the
environment or a log line starts a fixer, or when the result does not name a failure no task could take; and
`tests/harness/workflows/reports/test_finished_task_reports.py` fails when a problem a `done` task or fixer reports does
not reach its owner, its later wave, its reporter or the reviewer, or when that task is run again.
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py` also fails when `adopt` gives a task
`tests/extension/pack/test_language_name.py` or a file of `tests/convention/` that no task owns, or no longer gives it
an ordinary test file; `tests/harness/ticket_tree/fixer_files/test_ticket_tree_whole_handoffs.py` when a hand-off
that changes such a guard test is applied; `tests/harness/workflows/blockers/test_adopted_blockers.py` when a guard
test `adopt` refused lets a task or a fixer be retried, or another verifier round run, or when the stop does not name
the test, the ticket's file and the two fixes; `tests/harness/workflows/blockers/test_fixer_new_files.py` when a
fixer's prompt does not say a guard test is never exempted, changed or dodged; and
`tests/harness/wiring/test_agent_definitions.py` when a coding agent's definition does not say so.
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py` also fails when the fix task of a failing file no
task owns is not given a file no task owns as the ticket's own, with `PLAN.md` unchanged, is given it twice, or is
given a file another task or another open ticket holds, a guard test, a document of the ticket, a path outside the
repository, a file `develop` changed, or, for a test's fix task, a file that is no test (L-218); it
also fails when `adopt` takes a path that names no
file or folder of the repository for a guard test, gives one with `--present-only` or leaves it out of `absent`, or no
longer refuses a convention test deleted in the home; and `tests/harness/workflows/blockers/test_adopted_blockers.py`
when a task, a fixer or a finished task blocked by such a path does not have the failing test its problem names sent to
the task that owns it before its retry, or when the run stops on it as a guard test (L-124);
`tests/harness/workflows/blockers/test_adopted_blockers.py` also fails when a guard test is not run again before the
wave stops on it, when one that passes after the round's fixes still stops the run or its blocked task is not retried
once, or when one that still fails no longer stops it (L-133).
A guard test is re-checked in the ticket's clean tree, never in the shared checkout (L-221):
`tests/harness/checks/guards/test_checks_guards.py` fails when `checks.py --guard` fails a convention test that fails
only on another open ticket's uncommitted file in the main checkout, passes one that breaks on the ticket's own file,
runs the convention suite more than once, runs a test of another ticket absent from the ticket's tree or leaves its tree
behind; `tests/harness/ticket_tree/held/test_ticket_tree_adopt_held.py` when `adopt` refuses a test another open
ticket's plan holds as a guard rather than `held` with its holder; and
`tests/harness/workflows/adoption/test_guards_on_own_tree.py` when `passingGuards` runs anything but one
`checks.py --ticket <ID> --guard` step, when a guard passing on the ticket's own tree or a file another open ticket holds
stops the run or leaves its task unretried or untold, or when a guard failing there no longer stops it.
`tests/harness/workflows/claims/test_claim_targets.py` fails when a blocker claim runs `tests/` or a top-level suite,
no longer runs a test file or a folder below a suite, or asks a claim whose runner gave no exit code again (L-185);
`tests/harness/workflows/adoption/test_refused_adoptions.py` fails when a file `adopt` refused with `behind` or
`tests_only` does not stop the run, naming the file, and the refresh or the plan change (L-186, L-187);
`tests/harness/workflows/adoption/test_same_round_adoptions.py` fails when a fixer blocked by a file `adopt` gave another
fixer of the same round stops the run instead of having the file's problem sent to its new owner and being retried, or
when a file refused as a task's that was not given it in that round no longer stops the run.
`tests/harness/workflows/claims/test_unchanged_blockers.py` fails when a file no task owns, unchanged from the ticket's
base and whose named check passes in the home, is given to the task that blamed it or stops the run, when that task is
not retried once with the fact that the failure is in its own files, when a finished task's such report sends anything,
or when a changed file, a failing check, a problem naming no check or a file named again after the retry is no longer
given as before; and `tests/harness/ticket_tree/unchanged/test_ticket_tree_unchanged.py` when `ticket_tree.py
unchanged` takes for unchanged a file changed in the home, not in `HEAD`, integrated for the ticket or in a pending
hand-off (L-135).
`tests/harness/workflows/claims/test_checked_with_the_change.py` fails when a claim whose check passes in the home is
not run again in the blocked task's worktree, when one that fails there is taken for disproved instead of going to
`adopt` (given, or a stop for the plan change naming it, without a retry), when one that passes there too, or a task
with no worktree, no longer disproves the claim, or when a check with the change whose runner gives no exit code is
asked again (L-195).
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py` also fails when `adopt` gives a file named by its
absolute path in a worker worktree, under the home or another checkout, or by a path under `.claude/worktrees/<name>/`,
under any path but its repository
path, or gives a path outside the repository; and `tests/harness/workflows/routing/test_routing_cases.py` when
`routeBlocker` judges such a blocker under any path but its repository path (L-170).
`tests/harness/workflows/deadlock/test_deadlocked_fixers.py` fails when fixers of a round blocked by each other's files
are sent each other's files or retried one by one instead of merged into one fixer owning both, briefed with every
`blocked_by` entry of the cycle and integrated under its `FIX-` ID, when a blocking file outside the cycle no longer
reaches its owner first, when owners blocked by each other are not merged once before the blocked fixer's retry, when
`deadlocked()` of the workflow reads `deadlock-cases.json` otherwise than `agent_state.py`
(`tests/harness/progress/live/test_agent_state.py`), or when a fixer sent another task's request is not told that the
pinned interface wins (L-175).
`tests/harness/workflows/area/test_area_files.py` fails when a task blocked again by a file inside the areas that
`adopt` gave it is not retried once more, is retried a third time, or when a file outside the areas is given twice; and
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt_readmes.py` when a file inside the areas leaves its
README without an owner.
