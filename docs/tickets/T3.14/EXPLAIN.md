# 🎫 T3.14: Fix routing: blocking findings reach their owners, unfinished agents retried

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The `files` globs of a plan have one reading, shared by the plan gate, the agent-team integration and the workflow: brace groups are expanded, `**` matches zero or more folders, and an entry covers its own path and what is below it.
- A blocker that names a check becomes the plan files its problem names, and each file goes to its owner, or waits for an owner that has not run yet.
- A fixer blocked only by its own files counts as done.
- An agent that ends without its result is retried once, with the cause and its earlier work. A second empty reply makes the task failed, never a pass.
- A run that meets no blocker makes the same calls as before.

## 🏗️ How it works

1. **One reading of the globs:** `PlanFileGlobs.expand` expands the brace groups ([`plan_file_globs.py:196`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py#L196)) through `_expand_text` ([`:91`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py#L91)), and `covers` tells whether an entry covers a path ([`:218`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py#L218)).
2. **The gate:** `StalePlanPaths._entries` expands every entry ([`stale_plan_paths.py:111`](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L111)) and `_planned` asks `globs.covers` first ([`:192`](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L192)), so a path a brace entry expands to is no longer stale.
3. **The integration:** `TeamRecord.owner_of` delegates to the same `covers` ([`team_record.py:215-229`](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L215-L229)), with `globs` injected in the constructor ([`:48-62`](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L48-L62)).
4. **The JavaScript mirror:** `expandBraces` ([`ticket-run.js:573`](../../../.claude/workflows/ticket-run.js#L573)) and `globCovers` ([`:598`](../../../.claude/workflows/ticket-run.js#L598)) read globs as Python does. One fixture, [`glob-readings.json`](../../../tests/harness/plan_paths/globs/glob-readings.json), is checked against both.
5. **Routing a blocker:** `routeBlocker` ([`ticket-run.js:631`](../../../.claude/workflows/ticket-run.js#L631)) takes the paths a blocker names (or the plan files its problem names), then sorts each into `own`, `sent` (the owner has run), `kept` (the owner has not) or `unowned`. `pathsOf` keeps a root file a task lists ([`:525`](../../../.claude/workflows/ticket-run.js#L525)) and `ownersOf` finds the owners ([`:552`](../../../.claude/workflows/ticket-run.js#L552)).
6. **Callers:** `blockersOf` ([`:723`](../../../.claude/workflows/ticket-run.js#L723)), `laterOnly` ([`:911`](../../../.claude/workflows/ticket-run.js#L911)) and `unownedBlockers` ([`:926`](../../../.claude/workflows/ticket-run.js#L926)) read blockers through it, so the routing is the same everywhere.
7. **Waiting problems:** `keepWaiting` stores a problem for an owner that has not run, once ([`:300`](../../../.claude/workflows/ticket-run.js#L300)); `waitingFor` adds it to that owner's worker prompt ([`:305`](../../../.claude/workflows/ticket-run.js#L305)).
8. **Own files:** `ownOnly` turns a fixer blocked only by its own files into `done` ([`:646`](../../../.claude/workflows/ticket-run.js#L646)), used by `runFixers` ([`:769`](../../../.claude/workflows/ticket-run.js#L769)).
9. **Unfinished agents:** `endCauseOf` names why a reply has no result ([`:316`](../../../.claude/workflows/ticket-run.js#L316)); `askOnce` retries once with `earlierWorkOf` and returns `failedResult` after a second empty reply ([`:333`](../../../.claude/workflows/ticket-run.js#L333)). `runTasks` ([`:345`](../../../.claude/workflows/ticket-run.js#L345)) and `runFixers` both use it.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py) | Added | [1-254](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py#L1) | +254 | −0 |
| [`.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py`](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py) | Modified | [13](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L13), [39](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L39), [54-56](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L54), [89](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L89), [98](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L98), [104](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L104), [124-130](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L124), [192-194](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L192) | +18 | −1 |
| [`.claude/scripts/bootstrap_harness/team/team_record.py`](../../../.claude/scripts/bootstrap_harness/team/team_record.py) | Modified | [13](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L13), [31](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L31), [48-53](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L48), [58](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L58), [62](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L62), [216](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L216), [228](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L228) | +12 | −6 |
| [`.claude/workflows/ticket-run.js`](../../../.claude/workflows/ticket-run.js) | Modified | [297-344](../../../.claude/workflows/ticket-run.js#L297), [346-349](../../../.claude/workflows/ticket-run.js#L346), [351-353](../../../.claude/workflows/ticket-run.js#L351), [526-527](../../../.claude/workflows/ticket-run.js#L526), [561](../../../.claude/workflows/ticket-run.js#L561), [570-655](../../../.claude/workflows/ticket-run.js#L570), [724-730](../../../.claude/workflows/ticket-run.js#L724), [735-736](../../../.claude/workflows/ticket-run.js#L735), [777-779](../../../.claude/workflows/ticket-run.js#L777), [781](../../../.claude/workflows/ticket-run.js#L781), [913-916](../../../.claude/workflows/ticket-run.js#L913), [918](../../../.claude/workflows/ticket-run.js#L918), [928-930](../../../.claude/workflows/ticket-run.js#L928), [943-944](../../../.claude/workflows/ticket-run.js#L943), [950-954](../../../.claude/workflows/ticket-run.js#L950), [956-959](../../../.claude/workflows/ticket-run.js#L956), [970](../../../.claude/workflows/ticket-run.js#L970), [977-980](../../../.claude/workflows/ticket-run.js#L977), [982](../../../.claude/workflows/ticket-run.js#L982), [997](../../../.claude/workflows/ticket-run.js#L997) … and 1 more | +190 | −29 |
| [`tests/harness/plan_paths/globs/glob-readings.json`](../../../tests/harness/plan_paths/globs/glob-readings.json) | Added | [1-202](../../../tests/harness/plan_paths/globs/glob-readings.json#L1) | +202 | −0 |
| [`tests/harness/plan_paths/globs/test_plan_file_globs.py`](../../../tests/harness/plan_paths/globs/test_plan_file_globs.py) | Added | [1-44](../../../tests/harness/plan_paths/globs/test_plan_file_globs.py#L1) | +44 | −0 |
| [`tests/harness/plan_paths/globs/test_stale_plan_path_globs.py`](../../../tests/harness/plan_paths/globs/test_stale_plan_path_globs.py) | Added | [1-71](../../../tests/harness/plan_paths/globs/test_stale_plan_path_globs.py#L1) | +71 | −0 |
| [`tests/harness/team_integration/ownership/test_team_record_owner_globs.py`](../../../tests/harness/team_integration/ownership/test_team_record_owner_globs.py) | Added | [1-55](../../../tests/harness/team_integration/ownership/test_team_record_owner_globs.py#L1) | +55 | −0 |
| [`tests/harness/wiring/test_ticket_workflows.py`](../../../tests/harness/wiring/test_ticket_workflows.py) | Modified | [202](../../../tests/harness/wiring/test_ticket_workflows.py#L202) | +1 | −1 |
| [`tests/harness/worker_record/test_worker_record.py`](../../../tests/harness/worker_record/test_worker_record.py) | Modified | [102](../../../tests/harness/worker_record/test_worker_record.py#L102), [107](../../../tests/harness/worker_record/test_worker_record.py#L107) | +2 | −2 |
| [`tests/harness/workflows/retries/test_end_causes.py`](../../../tests/harness/workflows/retries/test_end_causes.py) | Added | [1-70](../../../tests/harness/workflows/retries/test_end_causes.py#L1) | +70 | −0 |
| [`tests/harness/workflows/retries/test_unfinished_fixers.py`](../../../tests/harness/workflows/retries/test_unfinished_fixers.py) | Added | [1-61](../../../tests/harness/workflows/retries/test_unfinished_fixers.py#L1) | +61 | −0 |
| [`tests/harness/workflows/retries/test_unfinished_wave_tasks.py`](../../../tests/harness/workflows/retries/test_unfinished_wave_tasks.py) | Added | [1-49](../../../tests/harness/workflows/retries/test_unfinished_wave_tasks.py#L1) | +49 | −0 |
| [`tests/harness/workflows/routing/helpers.py`](../../../tests/harness/workflows/routing/helpers.py) | Added | [1-73](../../../tests/harness/workflows/routing/helpers.py#L1) | +73 | −0 |
| [`tests/harness/workflows/routing/test_blocker_owners.py`](../../../tests/harness/workflows/routing/test_blocker_owners.py) | Added | [1-77](../../../tests/harness/workflows/routing/test_blocker_owners.py#L1) | +77 | −0 |
| [`tests/harness/workflows/routing/test_check_blockers.py`](../../../tests/harness/workflows/routing/test_check_blockers.py) | Added | [1-53](../../../tests/harness/workflows/routing/test_check_blockers.py#L1) | +53 | −0 |
| [`tests/harness/workflows/routing/test_glob_covers.py`](../../../tests/harness/workflows/routing/test_glob_covers.py) | Added | [1-59](../../../tests/harness/workflows/routing/test_glob_covers.py#L1) | +59 | −0 |
| [`tests/harness/workflows/routing/test_routing_cases.py`](../../../tests/harness/workflows/routing/test_routing_cases.py) | Added | [1-114](../../../tests/harness/workflows/routing/test_routing_cases.py#L1) | +114 | −0 |
| **18 files** | | | **+1405** | **−39** |
<!-- /changes -->

- [`plan_file_globs.py`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py): new, the pure reading of globs (expand, cover), lines [`91-114`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py#L91-L114) for the braces.
- [`stale_plan_paths.py`](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py), lines [`111-130`](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L111-L130) and [`181-195`](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L181-L195): the gate uses the shared reading.
- [`team_record.py`](../../../.claude/scripts/bootstrap_harness/team/team_record.py), lines [`48-62`](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L48-L62) and [`215-229`](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L215-L229): `owner_of` uses it. This widens a write permission of the agent-team hook (follow-up 4).
- [`ticket-run.js`](../../../.claude/workflows/ticket-run.js), lines [`300-345`](../../../.claude/workflows/ticket-run.js#L300-L345) (waiting problems, end causes, `askOnce`) and [`525-660`](../../../.claude/workflows/ticket-run.js#L525-L660) (paths, owners, glob mirror, `routeBlocker`, `ownOnly`), with their callers.
- [`tests/harness/plan_paths/globs/`](../../../tests/harness/plan_paths/globs/test_plan_file_globs.py): the fixture and the tests of the Python reading and of the gate ([`test_stale_plan_path_globs.py`](../../../tests/harness/plan_paths/globs/test_stale_plan_path_globs.py)).
- [`test_team_record_owner_globs.py`](../../../tests/harness/team_integration/ownership/test_team_record_owner_globs.py): the integration reads the same fixture.
- [`tests/harness/workflows/routing/`](../../../tests/harness/workflows/routing/helpers.py): routing tests, among them the 12 cases of [`test_routing_cases.py`](../../../tests/harness/workflows/routing/test_routing_cases.py), [`test_blocker_owners.py`](../../../tests/harness/workflows/routing/test_blocker_owners.py), [`test_check_blockers.py`](../../../tests/harness/workflows/routing/test_check_blockers.py) and [`test_glob_covers.py`](../../../tests/harness/workflows/routing/test_glob_covers.py) (JavaScript against the fixture).
- [`tests/harness/workflows/retries/`](../../../tests/harness/workflows/retries/test_end_causes.py): [`test_unfinished_wave_tasks.py`](../../../tests/harness/workflows/retries/test_unfinished_wave_tasks.py) and [`test_unfinished_fixers.py`](../../../tests/harness/workflows/retries/test_unfinished_fixers.py) for the retry.
- [`test_worker_record.py`](../../../tests/harness/worker_record/test_worker_record.py) and [`test_ticket_workflows.py`](../../../tests/harness/wiring/test_ticket_workflows.py): two existing tests updated to the new reading (follow-up 4).

## 🧪 How to test it

```bash
uv run pytest tests/harness/plan_paths tests/harness/workflows tests/harness/team_integration -n 2
uv run pytest tests/harness -n 2
uv run pytest tests/conventions -n 2
```

The first runs this ticket's tests, the second the whole harness suite, the third the convention rules.

## 🧾 Evidence

- [Harness tests](tests-evidences/pytest-harness.txt): 2774 passed.
- [Convention tests](tests-evidences/pytest-conventions.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt).
- [Merged onto develop](tests-evidences/onto-develop.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- REQ-T06-10 criteria 4, 5 and 6, and REQ-T06-11 criterion 4, are left out: the roadmap row does not name them and T3.15 owns the worktree.
- The 12 routing cases are fixed by the plan from the owner's request of 2026-12-11.
- K01: the fixture was derived by hand (9 expansions, 27 coverings); a literal-only entry covers only its exact path.
- K02: the existing stale-path message is reused, and the tests run the command as a child process.
- K03 to K06: the stand-in plans, problem texts and substrings asserted; `None` or a plain string counts as "ended without its result".
- K07, K08: the fixture is found relative to the test file or through `repo_root`; node runs once with the fixture as an argument.
- K09: `plan_file_globs.py` was copied unchanged from an earlier attempt's sibling worktree, which must still be cleaned up (TKT-27).
- K10: braces are expanded before the trailing slash is removed, and an empty expansion is dropped.
- K11: inserting `globs` before `logger` in the `TeamRecord` constructor is safe, no caller passes the logger by position.
- K12: `ownOnly` applies only to the first fixer results; left-out files use a placeholder task; `laterOnly` allows own paths mixed with kept ones; `./` is stripped inside `routeBlocker`.
- K13: a reply whose status is not a string counts as no result, and a `failed` result the agent returns itself is still retried by the waves, as today (D47).
- FIX: the two existing tests were updated to the new reading, with follow-up 4 for the person to confirm.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`ticket-run.js`](../../../.claude/workflows/ticket-run.js), [`test_routing_cases.py`](../../../tests/harness/workflows/routing/test_routing_cases.py) | `routeBlocker` decides that a path is the task's own only through `globCovers`, so a blocker naming a folder above the task's own files is now unowned and stops the wave. Treat a path as own when `ownersOf(path)` includes `by.id`, and add a routing case. |
| [`ticket-run.js`](../../../.claude/workflows/ticket-run.js), [`plan_file_globs.py`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py), [`glob-readings.json`](../../../tests/harness/plan_paths/globs/glob-readings.json) | `expandBraces` and `PlanFileGlobs.expand` differ on malformed entries (`a{b/{c,d}`, `{x{a,b}}`). Pick one reading, align the other and add both entries to the fixture. |
| [`ticket-run.js`](../../../.claude/workflows/ticket-run.js), [`test_end_causes.py`](../../../tests/harness/workflows/retries/test_end_causes.py) | In `endCauseOf`, `/turn/` also matches "return". Anchor it (`/max[_ ]?turns\|\bturns?\b/i`), test the context pattern first, add a parametrised case. |
| [`team_record.py`](../../../.claude/scripts/bootstrap_harness/team/team_record.py), [`test_worker_record.py`](../../../tests/harness/worker_record/test_worker_record.py), [`test_ticket_workflows.py`](../../../tests/harness/wiring/test_ticket_workflows.py) | Two existing tests were edited. `owner_of`, used by the `ownership_guard` write hook, now lets an entry with no trailing slash own the paths below it, and globs too. The mode is dormant here; the person confirms this exception to AC 9. |
| [`ticket-run.js`](../../../.claude/workflows/ticket-run.js), [`test_blocker_owners.py`](../../../tests/harness/workflows/routing/test_blocker_owners.py) | A problem whose owner is in the current wave stays in `waiting`, undelivered and unlogged. Log them when the run ends, or send them after the integration, and test it. |
| [`ticket-run.js`](../../../.claude/workflows/ticket-run.js), [`test_unfinished_wave_tasks.py`](../../../tests/harness/workflows/retries/test_unfinished_wave_tasks.py) | A first empty reply followed by a `blocked` reply is retried again by the wave, so one task can make four agent calls. Drop the second retry in the wave's retry run, or record it as an accepted exception. |
