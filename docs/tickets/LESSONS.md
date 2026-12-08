# 🧠 Harness lessons

Every problem the ticket harness has caused or let through, while planning or running the tickets of the
roadmap. The rules are in [`.claude/rules/tickets.md`](../../.claude/rules/tickets.md); this page keeps what
happened, so that each problem is closed once and never met twice
([TKT-22](../../.claude/rules/tickets.md#tkt-22)).

## How this page works

- **`lessons.py` writes this page, and nothing else does**: `python3 .claude/scripts/reports/lessons.py add`
  records a lesson the day it is met, `update` changes it, and `check` (run by CI) refuses a page in another
  shape, or a lesson the harness cites that is not here.
- One lesson per problem, with an ID (`L-<nn>`) that never changes and is never reused. The lessons the
  harness cites from the project it was copied from keep the IDs they had there, so the IDs have gaps.
- Each lesson has the same parts: **Status**, **Seen**, **What happened**, **Cause**, **Fix**, then
  **Test** and **Rule** once it is fixed.
- A lesson is closed (🟢) only with the three things the harness asks of every gap: the fix, a test that
  fails without it, and the rule that lists that test among its enforcers in
  [`.claude/rules/enforcement.json`](../../.claude/rules/enforcement.json) (TKT-22).

| Status | Means |
| --- | --- |
| 🔴 Open | Not fixed. The next run can meet it again |
| 🟡 Worked around | Handled by hand or by a habit of the session, with no test or rule behind it |
| 🟢 Closed | Fixed, tested and ruled |
| ⚪ By design | Expected behaviour, recorded so nobody "fixes" it |

## <a id="summary"></a>📑 Summary

| ID | Date | Problem | Status |
| --- | --- | --- | --- |
| [L-22](#l-22) | 2026-11-20 | A ticket's checks fail on the half-built work of the other tickets in the shared checkout | 🟢 Closed |
| [L-28](#l-28) | 2026-11-20 | A wrong import of the project's own code was taken for a missing tool, so no fixer was sent | 🟢 Closed |
| [L-30](#l-30) | 2026-11-20 | `gh pr edit` fails on the deprecated Projects (classic), so `finish` could not update the pull request | 🟢 Closed |
| [L-31](#l-31) | 2026-11-20 | The start rule is read by a model, which reported the ticket's test errors as a refusal | 🟢 Closed |
| [L-32](#l-32) | 2026-11-20 | A failing check was sent to the owner of the first file it was given, not of the file it failed on | 🟢 Closed |
| [L-34](#l-34) | 2026-11-23 | A fix round of one ticket changed another running ticket's files, and took them as its own | 🟢 Closed |
| [L-35](#l-35) | 2026-11-23 | The runner `cd`-ed into the JSON that `ticket_tree.py home` prints | 🟢 Closed |
| [L-36](#l-36) | 2026-11-23 | `finish` pushed the commit, then failed on `gh pr edit` and left the ticket open | 🟢 Closed |
| [L-37](#l-37) | 2026-11-23 | A task blocked only by files a later wave writes stopped the ticket | 🟢 Closed |
| [L-38](#l-38) | 2026-11-23 | Continuing a ticket hit the area lock of a ticket admitted with it | 🟢 Closed |
| [L-40](#l-40) | 2026-11-26 | The runner read a warning as a refusal: it guessed the exit code | 🟢 Closed |
| [L-41](#l-41) | 2026-11-26 | A review finding in the ticket's own TICKET.md went to code tasks, which could not change it | 🟢 Closed |
| [L-42](#l-42) | 2026-11-26 | Finishing one ticket made the next one's changes table stale, and its finish refused | 🟢 Closed |
| [L-43](#l-43) | 2026-11-26 | The ticket checks run pytest on one worker, CI on two: a test only CI refuses passed every check | 🟢 Closed |
| [L-44](#l-44) | 2026-11-29 | A task blocked by a file no task of the plan owns was retried unchanged, then the run stopped vaguely | 🟢 Closed |
| [L-45](#l-45) | 2026-12-01 | A convention test's offenders reached the fixers one file per verification round | 🟢 Closed |
| [L-46](#l-46) | 2026-11-28 | A worker acted on the user message relayed to every agent of its run | 🟢 Closed |
| [L-47](#l-47) | 2026-11-28 | The /tmp quota filled up and broke the ticket checks | 🟢 Closed |
| [L-48](#l-48) | 2026-11-28 | An agent told to remove its scratch files emptied the session's whole scratchpad | 🟡 Worked around |
| [L-49](#l-49) | 2026-11-29 | A specification merged to develop stayed invisible to the ticket tools on feature/tickets | 🟡 Worked around |
| [L-50](#l-50) | 2026-12-01 | An old Claude process kept driving the ticket runs after a VS Code reload | 🟡 Worked around |
| [L-51](#l-51) | 2026-12-02 | A named workflow ran the copy loaded at session start, not the merged one | 🟡 Worked around |
| [L-52](#l-52) | 2026-12-03 | The worker worktrees of the ticket workflows piled up while any ticket was open | 🟢 Closed |
| [L-53](#l-53) | 2026-12-03 | finish committed a rewritten executable file with mode 100644 | 🟢 Closed |
| [L-54](#l-54) | 2026-12-03 | A merge by automerge starts no CI on develop, so no Playwright or image publish follows it | 🔴 Open |
| [L-55](#l-55) | 2026-12-03 | A GitHub runner drew the backend graph otherwise than a laptop, so the graph check failed | 🟢 Closed |
| [L-56](#l-56) | 2026-12-03 | The harness cited lessons that no page of this repository held | 🟢 Closed |
| [L-57](#l-57) | 2026-12-03 | A ticket's finish drew graphs with an older drawer than develop's, so CI's full graph check failed | 🟡 Worked around |
| [L-58](#l-58) | 2026-12-03 | A redrawn code graph ran Playwright | ⚪ By design |
| [L-59](#l-59) | 2026-12-04 | The start rule ignored a prerequisite closed on GitHub | 🟢 Closed |
| [L-60](#l-60) | 2026-12-04 | Two convention rules refused every command class that logs | 🟢 Closed |
| [L-61](#l-61) | 2026-12-04 | Agents wrote dashed banners and passed loggers down | 🟢 Closed |
| [L-62](#l-62) | 2026-12-04 | Two test_enums.py files could not both be collected | 🟢 Closed |
| [L-63](#l-63) | 2026-12-04 | A model validator without @classmethod failed ruff | 🟢 Closed |
| [L-64](#l-64) | 2026-12-04 | A Validators banner spread into every model of T0.06 | 🟢 Closed |
| [L-65](#l-65) | 2026-12-04 | roadmap_gantt.py pilots lists pilots that are already merged | 🟢 Closed |
| [L-66](#l-66) | 2026-12-04 | A workflow run whose session process died stays live | 🟢 Closed |
| [L-67](#l-67) | 2026-12-04 | Local checks ran pytest outside GitHub Actions' environment | 🟢 Closed |
| [L-68](#l-68) | 2026-12-04 | The verifier blamed one failing test on every file a dumped text named | 🟢 Closed |
| [L-69](#l-69) | 2026-12-04 | A refused hand-off dropped the in-scope fix it carried | 🟢 Closed |
| [L-70](#l-70) | 2026-12-04 | No harness command fixed a finished ticket whose pull request went red | 🟢 Closed |
| [L-71](#l-71) | 2026-12-04 | A file no task owned stopped the run for a plan change | 🟢 Closed |
| [L-72](#l-72) | 2026-12-04 | A plan check_plan.py refuses is left as it is, and shown as planned | 🟢 Closed |
| [L-73](#l-73) | 2026-12-06 | Files of one entity spread over sibling folders passed every check | 🟢 Closed |
| [L-74](#l-74) | 2026-12-06 | The run gate read the harness files an adapter generates as stale paths of this repository | 🟢 Closed |
| [L-75](#l-75) | 2026-12-06 | The start rule cut every tests area to its first folder, so two adapters could never run at once | 🟢 Closed |
| [L-76](#l-76) | 2026-12-08 | The harness told the person to type its commands in a terminal instead of calling them from the chat | 🟢 Closed |
| [L-77](#l-77) | 2026-12-08 | Several sessions started agents with no shared limit, so together they could pass the provider's rate limit | 🟢 Closed |

## <a id="lessons"></a>📋 Lessons

### <a id="l-22"></a>L-22: A ticket's checks fail on the half-built work of the other tickets in the shared checkout

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: `/issue-run P0`, verification of T0.10 at 14:40, with T0.12,
  T0.13 and T0.14 running beside it.
- **What happened:** T0.10's 18 tasks were integrated, then its checks failed 7 times, and 5 fix rounds could not help.
  None of the failures was in T0.10's files: `services/simulator` (T0.13) and `services/fleet` (T0.12) held only their
  tests, written first, and no `pyproject.toml` yet. The uv workspace glob `services/*` then broke every `uv run`: ruff,
  ruff format, mypy and pytest; `pnpm -r` linted, type-checked and tested `packages/ts/ui`, whose tests (T0.14, wave 1)
  wait for code not written yet. The fixers were sent files of other tickets, rightly refused to touch them
  ([TKT-19](../../.claude/rules/tickets.md#tkt-19)), and the run stopped.
- **Cause:** every running ticket shares the main checkout ([TKT-16](../../.claude/rules/tickets.md#tkt-16)). The
  verifier's `checks.py` picks the checks from the ticket's own files, but the tools themselves (`uv`, `pnpm -r`) read
  the whole workspace, other tickets' uncommitted work included. Tests come first
  ([TKT-4](../../.claude/rules/tickets.md#tkt-4)), so another ticket is red by design for most of its run.
- **Fix:** [`checks.py`](../../.claude/scripts/tickets/checks.py) runs every check in a clean temporary worktree of the
  shared branch's commit, into which it copies only the ticket's own changes (and deletes the files the ticket deleted),
  then removes it; Cargo shares the main checkout's build folder. Run on T0.10's real work beside the three other
  tickets, the same 51 files passed all 15 checks that had failed 7 times in the shared checkout. The test
  `test_the_checks_run_on_a_clean_tree_of_the_ticket_s_own_work_only` of
  [`tests/harness/checks/test_checks.py`](../../tests/harness/checks/test_checks.py) fails without it.
- **Test:** `tests/harness/checks/test_checks.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6), [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-28"></a>L-28: A wrong import of the project's own code was taken for a missing tool, so no fixer was sent

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: `/issue-run P0`, checks of T0.12 at 15:23, once [L-22](#l-22)
  and [L-27](#l-27) were out of the way.
- **What happened:** pytest could not collect 7 test files: the `swarm-rest` tests import `tests.api.…`, which does not
  resolve from the repository root, and `tests/postgres/test_postgres_fixture.py` imports `POSTGRES_APP_ROLE` from a
  `conftest` that resolves to the one of `swarm-nats`. Those are mistakes in the ticket's code. The run stopped as an
  environment problem, which goes to no agent ([TKT-6](../../.claude/rules/tickets.md#tkt-6)), so nobody was asked to
  fix them, and every re-run would have stopped the same way.
- **Cause:** `checks.py` flagged any output holding `ModuleNotFoundError` or `No module named` as the environment's
  fault, whatever the module.
- **Fix:** [`checks.py`](../../.claude/scripts/tickets/checks.py) flags a missing module as the environment's only when
  it is not the project's own code (`tests`, `conftest`, a folder of the repository, a package of `services/*/src` or
  `packages/python/*/src`). The parametrised test
  `test_a_missing_module_of_the_project_is_the_code_s_fault_not_the_environment_s` of
  [`tests/harness/checks/test_checks.py`](../../tests/harness/checks/test_checks.py) fails without it.
- **Test:** `tests/harness/checks/test_checks.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-30"></a>L-30: `gh pr edit` fails on the deprecated Projects (classic), so `finish` could not update the pull request

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: `/issue-run P0`, the finish of T0.14 at 15:39, on pull request
  #388 that T0.10 had opened.
- **What happened:** the commit of T0.14 was made and pushed, but `ticket_tree.py finish` stopped: `gh pr edit` failed
  with the GraphQL error "Projects (classic) is being deprecated" on `repository.pullRequest.projectCards`. The pull
  request kept T0.10's title and had no `Closes` line for T0.14, so merging it would not have closed issue #89.
- **Cause:** the installed `gh` reads the classic project cards of a pull request before editing it, and GitHub now
  refuses that query. Creating a pull request does not hit it, so the first ticket of a branch passes and the second
  fails.
- **Fix:** worked around by hand: the title and body were written with `gh api -X PATCH repos/gpbcom/swarm/pulls/388 -f
  title=... -f body=...`, exactly as `finish` builds them. To do: `pull_request()` in
  [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) updates the pull request with the REST API and adds
  the label with `gh api .../issues/<n>/labels`, with a test using a stand-in `gh`. Closed: 2026-11-26, refactor phase
  1. Enforced by [`test_ticket_tree.py`](../../tests/harness/ticket_tree/test_ticket_tree.py): `finish` updates an open
  pull request through the REST API.
- **Test:** `tests/harness/ticket_tree/test_ticket_tree.py`
- **Rule:** [TKT-15](../../.claude/rules/tickets.md#tkt-15), [TKT-24](../../.claude/rules/tickets.md#tkt-24)

### <a id="l-31"></a>L-31: The start rule is read by a model, which reported the ticket's test errors as a refusal

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: `/issue-run P0`, relaunch of T0.13 at 15:41.
- **What happened:** the run stopped at its gate with "The start rule refuses this ticket for now (TKT-16)". The problem
  it listed was a pytest collection error of T0.13's own tests, which the start rule never looks at. `python3
  .claude/scripts/tickets/tickets.py check --ticket T0.13` printed nothing and exited 0: the rule passed. The run was
  launched again at once. Seen again: relaunch of T0.13 at 17:20, after `develop` was merged into `feature/tickets`. The
  agent even wrote that `tickets.py check` exited 0 and printed nothing, and still returned the ticket's own pytest
  failures as a refusal. T0.13 was started with `--force`, on the person's decision.
- **Cause:** the gate of [`ticket-run.js`](../../.claude/workflows/ticket-run.js) asks an agent of type `verifier` to
  "run exactly" `tickets.py check`. The verifier's own instructions are to run `checks.py`: it ran the ticket's checks
  and returned their failures in the start rule's schema. A deterministic decision went through a model, and through an
  agent made for another job.
- **Fix:** every step of [`ticket-run.js`](../../.claude/workflows/ticket-run.js) and
  [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js) that runs one deterministic command (the plan check, the
  start rule, the done check, the `TICKET.md` and `PLAN.md` checks, the documents check) goes to a new `runner` agent
  ([`runner.md`](../../.claude/agents/runner.md), haiku, Bash only), which runs exactly that command and reports its
  exit code and output. The workflow's `runExactly` decides from the exit code; the `verifier` only runs `checks.py`.
  The tests `test_a_command_run_exactly_goes_to_the_runner_and_the_exit_code_decides` and
  `test_the_start_rule_is_run_by_the_runner_never_the_verifier` of
  [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py) fail without it.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16), [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-32"></a>L-32: A failing check was sent to the owner of the first file it was given, not of the file it failed on

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: `/issue-run P0`, the last check rounds of T0.12, at 15:37.
- **What happened:** ruff found three `PLW1510` errors (`subprocess.run` without `check=`), in
  `services/missions/tests/api/cli/test_missions_console_scripts.py`, its migrate-command test and
  `packages/python/swarm-storage/tests/storage/postgres/migrations/test_alembic_migrator.py`. The failure named
  `packages/python/swarm-rest/src/swarm_rest/__init__.py`, the first file ruff was given, so it went to K18, which owns
  it, found nothing wrong there and changed nothing. The rounds ran out and the run stopped.
- **Cause:** `Checks.check` in [`checks.py`](../../.claude/scripts/tickets/checks.py) recorded the `file` it was called
  with (`files[0]`), whatever the tool's output said.
- **Fix:** `failing_files()` reads the ticket's files the output names (ignoring lines that list many of them, such as
  an echoed command), and the check records one failure per file named, each with its lines, so each goes to its owner.
  The test `test_a_failure_goes_to_the_file_the_tool_names_not_to_the_first_file_it_was_given` of
  [`tests/harness/checks/test_checks.py`](../../tests/harness/checks/test_checks.py) fails without it. Run on T0.12's
  real ruff output, it names the three files.
- **Test:** `tests/harness/checks/test_checks.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-34"></a>L-34: A fix round of one ticket changed another running ticket's files, and took them as its own

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: T0.12, run `wf_86814e91-ecb`, 2026-11-23 at 13:23, with T0.13
  running beside it.
- **What happened:** the import-groups rule (#395) failed T0.12's checks on the root `tests/` folder. The fix brief said
  "Files you may change: tests", so the fix agent also regrouped the imports of five test files of T0.13
  (`tests/simulator/test_command_isolation.py`, `tests/deploy/images/test_simulator_image.py`, ...). The integrator
  added them to T0.12's own files. T0.12's clean check tree then held a simulator test without the simulator service or
  its helpers: pytest could not collect it, the failure was flagged `environment`, and the run stopped. Seen again: the
  same day, T0.13's failures (import groups in `services/simulator`) were reported against the folder `tests` pytest was
  given, so the fix went to a task allowed to change `tests/` only: it reported `blocked` twice and the run stopped.
  T0.12's review fixes were blocked three rounds running because the tests the reviewer asked for were outside each fix
  task's files, and a blocked fix is never integrated. Worked around: the main session regrouped the simulator imports
  on the person's decision, T0.12 got a new task K33 owning every file of the fix, and the import-only changes to
  T0.10's and T0.14's committed files went into a commit of their own. To do as well: a failure names the files it
  failed on (from the test ids or messages), never only the folder given to the tool, and a review finding whose fix
  needs files of several tasks becomes one fix task owning all of them.
- **Cause:** the fix brief names a folder (`tests`), not files, and `ticket_tree.py integrate` adds every file of a
  hand-off to the ticket's own files without checking that another open ticket already owns it. The collection error of
  a project module was also taken for a missing tool (TKT-6 says it is not).
- **Fix:** worked around by removing the five files from `.git/swarm/T0.12/state.json` (they stay T0.13's) and running
  T0.12 again. To do: `integrate` refuses a file another open ticket owns, the fix brief lists files and never another
  ticket's, and `checks.py` does not flag a collection error of a repository module as `environment`, each with its test
  under `tests/harness/`. Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_tree.py`](../../tests/harness/ticket_tree/test_ticket_tree.py) (`integrate` refuses another open
  ticket's file), [`test_checks_environment.py`](../../tests/harness/checks/failures/test_checks_environment.py),
  [`test_checks_failing_files.py`](../../tests/harness/checks/failures/test_checks_failing_files.py) and
  [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py) (no fix task from a folder, one fix
  task for several owners).
- **Test:** `tests/harness/ticket_tree/test_ticket_tree.py`, `tests/harness/checks/failures/test_checks_environment.py`,
  `tests/harness/checks/failures/test_checks_failing_files.py`, `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16), [TKT-6](../../.claude/rules/tickets.md#tkt-6),
  [TKT-5](../../.claude/rules/tickets.md#tkt-5), [TKT-12](../../.claude/rules/tickets.md#tkt-12),
  [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-35"></a>L-35: The runner `cd`-ed into the JSON that `ticket_tree.py home` prints

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: T0.12, run `wf_bf707eb0-e5b`, 2026-11-23 at 14:31.
- **What happened:** the plan check stopped the run with `cd: {"home": "/home/.../swarm"}: No such file or directory`.
  `check_plan.py T0.12` itself prints nothing and exits 0.
- **Cause:** `runExactly` in [`ticket-run.js`](../../.claude/workflows/ticket-run.js) puts the `WHERE` prefix ("run
  `ticket_tree.py home`, then work from there") in front of the one command the haiku runner must run. The runner ran
  two commands, and `home` prints JSON, not a bare path, so it `cd`-ed into the JSON text.
- **Fix:** running it again failed the same way (`wf_3c322a8f-137`): the `runner` agent, new with #394, does it every
  time. Worked around in this session's copy of the script only: the plan check runs with no prefix, as the start rule
  already does (`wf_e1adbb8b-cbf`). To do: `ticket-run.js` gives the runner `cd <path> && <command>` as its one command
  and never the `WHERE` prefix, with a test in `tests/harness/wiring/`. Closed: 2026-11-26, refactor phase 1. Enforced
  by [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py): the runner gets one command,
  with its folder as a `cd`.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-36"></a>L-36: `finish` pushed the commit, then failed on `gh pr edit` and left the ticket open

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: T0.12, run `wf_87d5bcc7-3a2`, 2026-11-23 at 15:19; most likely
  T0.14 on 2026-11-20 too, whose `.git/swarm/T0.14/` was still there three days after its commit.
- **What happened:** the commit `T0.12: Service skeletons with row-level security` was pushed, then `gh pr edit` failed
  with "GraphQL: Projects (classic) is being deprecated (repository.pullRequest.projectCards)". Pull request #388 kept
  the title "Tickets T0.10, T0.14" and no `Closes` line for T0.12, and `finish` stopped before removing the ticket's
  state, so `tickets.py list` still shows the ticket as open.
- **Cause:** `pull_request()` in [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) updates the pull
  request with `gh pr edit`, whose GraphQL query reads the deprecated classic project cards and fails on this
  repository. The ticket's state is removed only after that step.
- **Fix:** worked around by setting the title and the body with `gh api -X PATCH repos/gpbcom/swarm/pulls/388` once
  T0.13 was pushed too. To do: `pull_request()` updates through the REST API (`gh api -X PATCH`, labels through `gh api
  .../issues/<n>/labels`), and `finish` removes the ticket's state once the commit is pushed, whatever the pull request
  step does, with tests under `tests/harness/ticket_tree/` using a stand-in `gh` that fails `pr edit`. Closed:
  2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_tree.py`](../../tests/harness/ticket_tree/test_ticket_tree.py): the REST API update, and the state
  removed once pushed even when the pull request step fails.
- **Test:** `tests/harness/ticket_tree/test_ticket_tree.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5), [TKT-15](../../.claude/rules/tickets.md#tkt-15)

### <a id="l-37"></a>L-37: A task blocked only by files a later wave writes stopped the ticket

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: T0.15, run `wf_160ff812-f00`, 2026-11-23 at 18:46.
- **What happened:** K09 (wave 2) finished its work and handed it off, but reported `blocked` twice: first by the schema
  bundle `swarm_models.schema.json`, which K14 regenerates in wave 3; then also by the `swarm-i18n` package, which K13
  scaffolds in wave 3. The workflow sends only earlier-wave files to their owners (TKT-19). It retried K09 once, and
  stopped the ticket with "K09 not done after one retry".
- **Cause:** a worker treats any failing check as a blocker, even when the failure comes from a file the plan has a
  later task write. The workflow then counts a task reported `blocked` as not done, whatever blocks it.
- **Fix:** worked around by running `ticket_tree.py integrate --ticket T0.15 --task K09` and running T0.15 again. In the
  session copy of `ticket-run.js`, `laterOnly` now counts a task as done when every file in its `blocked_by` is owned by
  tasks of later waves, and the retry brief says such a failure does not block. To do: the same in
  [`ticket-run.js`](../../.claude/workflows/ticket-run.js) and in the workers' instructions, with a test in
  `tests/harness/wiring/`. Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py): a task blocked only by later-wave
  files counts as done.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-38"></a>L-38: Continuing a ticket hit the area lock of a ticket admitted with it

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: T0.18, run `wf_1c999bba-f76`, 2026-11-23 at 19:01.
- **What happened:** T0.11 and T0.18 were started together at 18:40, when `tickets.py next P0` let both start. When
  T0.18 ran again to continue from wave 4 (TKT-11), `tickets.py check` refused it: T0.11, open and stopped at its
  checks, changes `services/gateway`. The person had to allow `--force` for T0.18, and for T0.11's next run.
- **Cause:** The start rule's area lock only looks at which tickets are open now. It does not see that the ticket being
  run is already open itself, admitted at the same time as the other one. `next` let both start because neither was open
  yet, while their plans both change `services/gateway` ([L-13](#l-13)).
- **Fix:** worked around with `--force`, on the person's decision, logged in each `PROGRESS.md`. To do: `tickets.py
  check` applies the area lock only to a ticket that is not open yet; an open ticket continuing its run passes it;
  `next` never starts together two tickets whose areas or plan files overlap. Each with its test in
  `tests/harness/tickets/`. Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_tickets_area_lock.py`](../../tests/harness/tickets/test_tickets_area_lock.py): an open ticket passes the area
  lock, and `next` never starts two overlapping tickets.
- **Test:** `tests/harness/tickets/test_tickets_area_lock.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16), [TKT-11](../../.claude/rules/tickets.md#tkt-11)

### <a id="l-40"></a>L-40: The runner read a warning as a refusal: it guessed the exit code

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: T0.18, run `wf_272b02d1-0b0`, 2026-11-26.
- **What happened:** the gate ran `tickets.py check --ticket T0.18 --force`. With `--force`, the script prints the
  area-lock problem as a warning and exits 0. The `runner` agent reported exit code 1, and the run stopped as if the
  start rule had refused the ticket.
- **Cause:** the Bash tool shows no exit code when a command succeeds. The haiku runner inferred one from the text,
  which reads like a refusal. [L-31](#l-31) moved the decision to the exit code, but the exit code itself still came
  from a model's reading.
- **Fix:** Worked around in the session copy of `ticket-run.js`: `runExactly` appends `; echo "SWARM_EXIT_CODE=$?"` to
  the command, and the number it prints decides, whatever the runner says. To do: the same in
  [`ticket-run.js`](../../.claude/workflows/ticket-run.js) and `ticket-plan.js`, with a test in `tests/harness/wiring/`.
  Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py): the exit code the command prints
  decides.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6), [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-41"></a>L-41: A review finding in the ticket's own TICKET.md went to code tasks, which could not change it

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: T0.15, run `wf_700b1ad6-598`, 2026-11-26 at 16:45.
- **What happened:** the reviewer's only blocking finding was the `➖ No screen` reason in
  `docs/tickets/T0.15/TICKET.md`, which had become false once K18 and K20 changed the shells and the frames. `ownersOf`
  sent it to K18 and K20, the tasks the finding names, and both reported `blocked`: neither owns `TICKET.md`.
- **Cause:** no task of a plan owns the ticket's own `TICKET.md` and `PLAN.md`, which the ticket-writer and the scribe
  write. A finding on them has no owner the fix round can reach.
- **Fix:** Worked around: the main session corrected both lines in the reviewer's words before the confirm round. To do:
  `fixRound` sends a finding on `docs/tickets/<ID>/TICKET.md` to the `ticket-writer`, and one on `PLAN.md` to the
  `scribe`, never to the code tasks it names, with a test in `tests/harness/wiring/`. Closed: 2026-11-26, refactor phase
  1. Enforced by [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py): findings on
  `TICKET.md` and `PLAN.md` go to the ticket-writer and the scribe.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-12](../../.claude/rules/tickets.md#tkt-12), [TKT-2](../../.claude/rules/tickets.md#tkt-2)

### <a id="l-42"></a>L-42: Finishing one ticket made the next one's changes table stale, and its finish refused

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: T0.11, T0.15 and T0.18, pushed together in #396, 2026-11-26.
- **What happened:** after `finish --ticket T0.11` committed the shared files (`uv.lock` among them), `finish --ticket
  T0.15` refused: its `EXPLAIN.md` changes table was out of date. The same happened to T0.18 after T0.15's commit.
- **Cause:** the changes table is the ticket's diff against `HEAD`, so a commit of another ticket that takes a shared
  file changes it. `finish` checks the table but does not rewrite it.
- **Fix:** Worked around: `ticket_tree.py changes --ticket <ID> --write` before each `finish`. To do: `finish` rewrites
  the table when the only change comes from shared files another ticket committed, with a test in
  `tests/harness/ticket_tree/`. Better still: no two open tickets share a file ([L-13](#l-13), [L-29](#l-29),
  [L-38](#l-38)). Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_tree_finish_documents.py`](../../tests/harness/ticket_tree/test_ticket_tree_finish_documents.py):
  `finish` rewrites a stale changes table.
- **Test:** `tests/harness/ticket_tree/test_ticket_tree_finish_documents.py`
- **Rule:** [TKT-14](../../.claude/rules/tickets.md#tkt-14), [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-43"></a>L-43: The ticket checks run pytest on one worker, CI on two: a test only CI refuses passed every check

- **Status:** 🟢 Closed
- **Seen:** In the harness SimpleERP's was copied from: #396 (T0.11, T0.15, T0.18), 2026-11-26, job `python / services
  (gateway)`.
- **What happened:** `test_caller.py` of T0.11 parametrised tests with `uuid4()` values computed at collection time.
  With `pytest -n 2`, as CI runs it, the two xdist workers collected different test ids and pytest refused the run.
  Every check of the ticket had passed, because `checks.py` runs `uv run pytest -q`, on one worker.
- **Cause:** `checks.py` does not run pytest the way CI does.
- **Fix:** Fixed in the test (`0f67ac9`, the person's go-ahead): fixed UUIDs. To do: `checks.py` runs pytest with `-n 2`
  as AGENT.md and CI do, with a test in `tests/harness/checks/`. Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_checks_python.py`](../../tests/harness/checks/runs/test_checks_python.py): pytest runs with `-n 2`.
- **Test:** `tests/harness/checks/runs/test_checks_python.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-44"></a>L-44: A task blocked by a file no task of the plan owns was retried unchanged, then the run stopped vaguely

- **Status:** 🟢 Closed
- **Seen:** T1.18: worker K07 blocked by `.github/workflows/agent.yml`.
- **What happened:** The task was retried unchanged and the run stopped with a vague "not done after one retry", naming
  neither the file nor the change it needed.
- **Cause:** A blocking file that no task of the plan owns, in no wave, has no owner to fix it, so the retry could not
  change anything.
- **Fix:** Such a task is no longer retried: the wave integrates what finished, then the run stops naming each file, the
  task it blocks, the worker's problem and the plan change the person must approve before the re-run (TKT-11).
  Earlier-wave blockers keep the fix round and the retry. Commit 63a2a1ec4.
- **Test:** `tests/harness/workflows/blockers/test_unowned_blockers.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-45"></a>L-45: A convention test's offenders reached the fixers one file per verification round

- **Status:** 🟢 Closed
- **Seen:** T1.40, its verification rounds.
- **What happened:** A convention test that lists several offending files sent the fixers one file per round, so the
  rounds ran out before the list did.
- **Cause:** pytest under `-q` cut the middle of the list, `FailingFiles` read a line naming several changed files as a
  list rather than a failure, and `ticket-run.js` routed a failure by its file field only.
- **Fix:** `checks.py` and the hand-back hook run pytest with `-o verbosity_assertions=2`. `FailingFiles` gives each
  named file its own failure, opening on its offence. `ticket-run.js` splits a failure into one item per path a task
  owns, and the verifier returns one failure per offending file. Commit c3d2711ad.
- **Test:** `tests/harness/checks/failures/test_checks_offender_lists.py`,
  `tests/harness/workflows/offenders/test_offender_routing.py`, `tests/harness/wiring/test_agent_definitions.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-46"></a>L-46: A worker acted on the user message relayed to every agent of its run

- **Status:** 🟢 Closed
- **Seen:** T0.11, worker K09 (the metering package), launched in the turn of an unrelated instruction of the person.
- **What happened:** The person's "Clean up your self next time. Add that in the harness rules." reached every agent of
  the run as its request. K09 wrote its own TKT-27 into the main checkout's `.claude/rules/` with a test, outside its
  files and its worktree. It clashed with the real TKT-27 and blocked `follow-develop` until removed.
- **Cause:** The Workflow tool gives each agent the user message of the turn that launched the run, framed as the
  request that wins over its task, and nothing told the workers it was the coordinator's.
- **Fix:** Every agent definition says that a relayed user request is addressed to the coordinator: the agent acts only
  on its brief and reports what the message seems to ask.
- **Test:** `tests/harness/wiring/test_agent_definitions.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-47"></a>L-47: The /tmp quota filled up and broke the ticket checks

- **Status:** 🟢 Closed
- **Seen:** T0.13's checks: git "unable to write file" and unrelated automerge test failures.
- **What happened:** `checks.py` built each clean tree under `/tmp/erp-checks-*`. `/tmp` is a 16 GB tmpfs with a
  per-user quota, which filled up while `df` still showed free space.
- **Cause:** The clean trees and Claude Code's own caches shared the one quota of `/tmp`, and leftovers of killed runs
  were never removed.
- **Fix:** The clean trees live beside the main checkout, never in `/tmp` or `.git`, and the next run of `checks.py`
  removes what a killed one left.
- **Test:** `tests/harness/checks/gaps/test_checks_folder.py`
- **Rule:** [TKT-27](../../.claude/rules/tickets.md#tkt-27)

### <a id="l-48"></a>L-48: An agent told to remove its scratch files emptied the session's whole scratchpad

- **Status:** 🟡 Worked around
- **Seen:** A helper agent of the coordinator, briefed "Remove any scratch file you make (TKT-27)".
- **What happened:** The agent deleted the coordinator's 2-minute report scripts while the monitor still ran them.
- **Cause:** The scratchpad is shared by the session and every agent it starts, and "your scratch files" was read
  loosely.
- **Fix:** Each agent brief names a scratch sub-folder of its own, the only one it may delete. This is a habit of the
  session: no test or rule holds it.

### <a id="l-49"></a>L-49: A specification merged to develop stayed invisible to the ticket tools on feature/tickets

- **Status:** 🟡 Worked around
- **Seen:** D577 merged to develop (PR #989) while T1.44's ticket was being written.
- **What happened:** `check_ticket.py T1.44` failed on "unknown D577": the ticket-writer works in the main checkout on
  `feature/tickets`, which did not hold D577 yet.
- **Cause:** `feature/tickets` only catches up with `develop` when a run's `ticket_tree.py finish` refreshes it, and the
  guard forbids merging it by hand while runs are live.
- **Fix:** Before writing or planning a ticket that cites a new specification, wait until `origin/develop` is an
  ancestor of the main checkout's HEAD. A habit of the session.

### <a id="l-50"></a>L-50: An old Claude process kept driving the ticket runs after a VS Code reload

- **Status:** 🟡 Worked around
- **Seen:** A VS Code window restart while ticket runs were live.
- **What happened:** The previous process of the same conversation kept running with no window: its workflows, verifiers
  and report loops went on, relaunched `checks.py` when the resumed session stopped it, and the load reached 100 to 150.
- **Cause:** Two copies of one session drove the same tickets in the same checkout, and nothing tells a resumed session
  that its old process lives.
- **Fix:** After a resume or a reload, list the agents first and ask a busy twin session to stop its workflows and
  monitors. A habit of the session.

### <a id="l-51"></a>L-51: A named workflow ran the copy loaded at session start, not the merged one

- **Status:** 🟡 Worked around
- **Seen:** T1.44's run after PR #1023 changed `ticket-run.js` and `plan.py outline` together.
- **What happened:** The run failed with `t.files.join is not a function`: the workflow still expected the old outline
  while `plan.py`, read from disk, printed the new one.
- **Cause:** A named workflow is resolved from what the session loaded at its start, while the scripts it calls are read
  from disk at run time, so a merged harness change splits them.
- **Fix:** Until the session restarts, launch runs by `scriptPath` after a change to `.claude/workflows/` lands. A habit
  of the session.

### <a id="l-52"></a>L-52: The worker worktrees of the ticket workflows piled up while any ticket was open

- **Status:** 🟢 Closed
- **Seen:** The main checkout's `.claude/worktrees/`: about 110 `wf_*` worktrees.
- **What happened:** Every worker worktree and its `worktree-wf_*` branch was kept, long after its run had stopped.
- **Cause:** The branch judge kept every worker branch while any ticket was open, instead of judging it by its own run.
- **Fix:** A worker branch is judged by its own run: once that run has stopped, it is pruned with a backup by
  `tickets.py sync`, which each session start runs in the background.
- **Test:** `tests/harness/tickets/sync/test_worker_branches.py`
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25)

### <a id="l-53"></a>L-53: finish committed a rewritten executable file with mode 100644

- **Status:** 🟢 Closed
- **Seen:** The pre-commit tidy work, when `DerivedFiles` rewrote files at finish.
- **What happened:** A file `finish` rewrote, such as a formatted executable script, lost its executable bit in the
  ticket's commit.
- **Cause:** `ticket_tree.py finish` writes its commit with `git commit-tree` and added each rewritten blob with a fixed
  mode.
- **Fix:** `finish` keeps the mode the index gives each file, and uses 100644 only for a new one.
- **Test:** `tests/harness/ticket_tree/finish_modes/test_finish_modes.py`
- **Rule:** [TKT-13](../../.claude/rules/tickets.md#tkt-13)

### <a id="l-54"></a>L-54: A merge by automerge starts no CI on develop, so no Playwright or image publish follows it

- **Status:** 🔴 Open
- **Seen:** The design of PR #1033: no CI run on `develop` after a bot merge since 2026-12-02.
- **What happened:** `automerge.yml` merges with `GITHUB_TOKEN`. The push to `develop` it makes starts no workflow: no
  post-merge Playwright run and no image published from `develop`.
- **Cause:** GitHub starts no workflow for an event made with `GITHUB_TOKEN`, to avoid loops. Only `workflow_run`
  triggers and pushes made with another token start one.
- **Fix:** None yet.

### <a id="l-55"></a>L-55: A GitHub runner drew the backend graph otherwise than a laptop, so the graph check failed

- **Status:** 🟢 Closed
- **Seen:** The `graphs` job of PR #1033, on the first redraw on a runner.
- **What happened:** `readmes.py verify` found `backend/.graphify/graph.svg` not the graph graphify draws, while the
  laptop drew it byte for byte. Its report matched.
- **Cause:** From 500 nodes, `spring_layout` minimises with SciPy's L-BFGS-B. NumPy and OpenBLAS pick their kernels from
  the CPU and OpenBLAS splits its sums over the machine's cores, and the layout turned the last bit of their rounding
  into another picture.
- **Fix:** The drawer pins NumPy and holds it to its baseline kernels, and OpenBLAS to its Nehalem kernel on one thread.
  The `graphs` job uploads a graph it draws otherwise.
- **Test:** `tests/harness/docs/drawer/test_graph_drawer_environment.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-56"></a>L-56: The harness cited lessons that no page of this repository held

- **Status:** 🟢 Closed
- **Seen:** The runner agent and `ticket-run.js`, `ticket-plan.js`, `enforcement.json`, three rule pages and several
  harness classes, while bringing a lessons page to SimpleERP.
- **What happened:** The harness explained sixteen of its checks by a lesson ID (`L-22` to `L-45`) of a
  `docs/tickets/LESSONS.md` that did not exist here. Fourteen were the lessons of the harness this one was copied from.
  Two, L-44 and L-45, were coined in SimpleERP commits and recorded nowhere, with IDs that name other lessons there.
- **Cause:** The lessons page was written by hand in the harness this one was copied from and not brought along, and
  nothing checked that a cited lesson exists.
- **Fix:** `lessons.py` writes `docs/tickets/LESSONS.md` and `lessons.py check` fails on a lesson the harness cites that
  the page does not hold. The lessons the harness cites were brought here with their IDs, and L-44 and L-45 rebuilt from
  their commits.
- **Test:** `tests/harness/lessons/test_lessons_checker.py`
- **Rule:** [TKT-22](../../.claude/rules/tickets.md#tkt-22)

### <a id="l-57"></a>L-57: A ticket's finish drew graphs with an older drawer than develop's, so CI's full graph check failed

- **Status:** 🟡 Worked around
- **Seen:** The push run of PR #1037, whose new branch has no base, so the `graphs` job redrew every graph.
- **What happened:** `frontend` and `frontend/devops` were not the graphs the pinned drawer draws: T1.33's finish
  (#1036) had redrawn them on `feature/tickets` a few hours before #1033 brought the NumPy and OpenBLAS pins to
  `develop`. The pull request run, which only redraws what a change reaches, passed.
- **Cause:** `feature/tickets` ran an older harness than `develop` (as in L-49), and a change to the drawer changes the
  bytes of every large graph drawn before it, while their stamp stays fresh.
- **Fix:** The two graphs were redrawn with the pinned drawer in #1037. A change to the drawer should redraw every graph
  in the same change; nothing enforces that yet.

### <a id="l-58"></a>L-58: A redrawn code graph ran Playwright

- **Status:** ⚪ By design
- **Seen:** #1037, 2026-12-03: its commit redrawing frontend/.graphify and frontend/devops/.graphify started two images
  / e2e jobs of over 30 minutes each.
- **What happened:** CI's change detection read a .graphify/ file under frontend/devops as a change to that front end:
  it selected its TypeScript checks, built and scanned the console's image and ran Playwright, for a picture no image
  holds and no test reads.
- **Cause:** ChangeSelector selected a folder for any path under it, and knew nothing of the code graphs, which the
  graphs job of ci.yml redraws and compares on every run anyway.
- **Fix:** In SimpleERP, ChangeSelector leaves every path under a .graphify/ folder to the graphs job: a graph-only
  change selects nothing, and a graph changed beside code selects what the code does. Harness-Scaffold has no change
  detector and no code graphs: its CI runs every job on every change, so the lesson has nothing to act on here, and its
  test stayed in SimpleERP.
- **Test:** `tests/ci/detect_changes/e2e/test_e2e_changes.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-59"></a>L-59: The start rule ignored a prerequisite closed on GitHub

- **Status:** 🟢 Closed
- **Seen:** T0.05
- **What happened:** tickets.py check held T0.05 back because T0.01 to T0.04 were not done, although their issues were
  closed and the board showed them Done.
- **Cause:** StartRule.problems counted a prerequisite done only when merged through the harness (its EXPLAIN.md on
  develop) or committed on feature/tickets, while done_tickets(), the one definition of done (TKT-23), also counts a
  ticket whose issue is closed. T0.01 to T0.04 were delivered before the harness existed.
- **Fix:** StartRule.problems counts every ticket of done_tickets() as a met prerequisite.
- **Test:** `tests/harness/tickets/test_tickets.py`
- **Rule:** [TKT-23](../../.claude/rules/tickets.md#tkt-23)

### <a id="l-60"></a>L-60: Two convention rules refused every command class that logs

- **Status:** 🟢 Closed
- **Seen:** T0.05
- **What happened:** K06 of T0.05 could not write PackageVersion in src/hscaffold/commands/: logger-argument wants the
  exact line self.logger = logger if logger else getLogger(__name__), and command-logic refused that conditional
  expression in a command class.
- **Cause:** command-logic counted every IfExp as logic, the logger default AGENT.md prescribes included, so no class of
  commands/ that logs could pass both rules.
- **Fix:** command-logic accepts the one assignment logger-argument requires, in __init__ only; the clean fixture's
  command class now logs.
- **Test:** `tests/conventions/test_broken_fixtures.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-61"></a>L-61: Agents wrote dashed banners and passed loggers down

- **Status:** 🟢 Closed
- **Seen:** T0.08
- **What happened:** The owner's review of T0.08 found method banners written as dashed lines in seven classes of T0.05
  and T0.08, and four places that created a class with the caller's logger, where SimpleERP boxes its banners and lets
  each class make its own logger.
- **Cause:** No convention test checked the shape of a banner or the arguments of a constructor call: the scanners only
  found a banner by its name, and logger-argument checked how a class takes its logger, not how code creates it.
- **Fix:** Two convention rules, banner-shape and logger-not-passed, with their broken fixtures; AGENT.md states both
  (D36).
- **Test:** `tests/conventions/test_broken_fixtures.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-62"></a>L-62: Two test_enums.py files could not both be collected

- **Status:** 🟢 Closed
- **Seen:** T0.06 and T0.07 verify, 2026-12-04
- **What happened:** pytest refused tests/registry/test_enums.py: import file mismatch with
  tests/exceptions/test_enums.py, and T0.06's tests/config/test_enums.py would clash too
- **Cause:** HS's pytest addopts lacked SimpleERP's --import-mode=importlib, while AGENT.md asks for a test_enums.py
  beside every enums.py and tests have no __init__.py
- **Fix:** addopts gains --import-mode=importlib, as in SimpleERP's packages
- **Test:** `tests/layout/test_pytest_settings.py`
- **Rule:** [TKT-22](../../.claude/rules/tickets.md#tkt-22)

### <a id="l-63"></a>L-63: A model validator without @classmethod failed ruff

- **Status:** 🟢 Closed
- **Seen:** T0.06 re-plan, 2026-12-04
- **What happened:** D37 bans @classmethod, but ruff's classmethod-decorators listed only field_validator, so a
  @model_validator taking cls got N805; the planner put the ruff change in a ticket task that held the models back
- **Cause:** D37's conventions PR did not extend ruff's pep8-naming classmethod-decorators to pydantic.model_validator
- **Fix:** classmethod-decorators lists pydantic.field_validator and pydantic.model_validator
- **Test:** `tests/layout/test_ruff_settings.py`
- **Rule:** [TKT-22](../../.claude/rules/tickets.md#tkt-22)

### <a id="l-64"></a>L-64: A Validators banner spread into every model of T0.06

- **Status:** 🟢 Closed
- **Seen:** T0.06 run, 2026-12-04
- **What happened:** The clean convention fixture's model carried a boxed Validators banner; the planner copied it into
  every brief, and the workers wrote a third banner into seven models, which the owner refused
- **Cause:** AGENT.md names only the two method banners, but no convention test refused a boxed banner of another name,
  so the clean fixture itself broke the rule unnoticed
- **Fix:** Convention rule banner-names refuses any boxed banner but Internal Helpers Methods and Publicly Exposed
  Methods; the clean fixture loses its Validators banner
- **Test:** `tests/conventions/test_broken_fixtures.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-65"></a>L-65: roadmap_gantt.py pilots lists pilots that are already merged

- **Status:** 🟢 Closed
- **Seen:** /issue-run T0.09 T0.10 T0.11
- **What happened:** pilots --phase P0 listed T0.02, T0.03 and T0.04 as pilots still to rehearse, though all three are
  merged on origin/develop and tickets.py resolve T0.02 T0.03 T0.04 says they are done.
- **Cause:** PilotFinder took done from GitHistory.merged(), which counts only tickets with an EXPLAIN.md on develop,
  not done_tickets() of tickets.py (TKT-23): the bootstrap tickets T0.02 to T0.04 have none, their issues are closed.
  And GitHistory.develop_ref() preferred a local develop, 33 commits behind origin/develop, so even tickets with an
  EXPLAIN.md were missed (TKT-24).
- **Fix:** PilotFinder uses done_tickets() as the one definition of done, and GitHistory.develop_ref() prefers
  origin/develop to a local develop, as TicketLedger.develop_ref() does; the schedule keeps its EXPLAIN.md measurement.
- **Test:** `tests/harness/roadmap_gantt/test_roadmap_gantt_pilots.py`
- **Rule:** [TKT-23](../../.claude/rules/tickets.md#tkt-23)

### <a id="l-66"></a>L-66: A workflow run whose session process died stays live

- **Status:** 🟢 Closed
- **Seen:** T0.11 re-run, 2026-12-04
- **What happened:** After a session restart killed T0.11's run wf_add4c26e-367, progress.py still showed its agents
  working, and the next headless /ticket-run took the dead run for another session's live run and stopped itself; the
  start rule held its area for 20 minutes.
- **Cause:** RunReader and LiveWorkflows judge a run by its journal alone: an end event, or every agent returned and 90
  s quiet, or 20 min without a change. A killed session writes no end event, so its run looked live.
- **Fix:** SessionProcesses reads <claude config>/sessions/<pid>.json and tells whether the session that owns a run's
  folder still runs (the pid alive and, on Linux, its procStart unchanged). RunReader ends such a run as stopped, its
  working agents ❌, and LiveWorkflows treats it as dead at once; without a sessions folder both keep the journal rules.
- **Test:** `tests/harness/progress/live/test_session_processes.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-67"></a>L-67: Local checks ran pytest outside GitHub Actions' environment

- **Status:** 🟢 Closed
- **Seen:** T0.09 PR #178, 2026-12-04
- **What happened:** checks.py passed T0.09, then its pull request went red in CI: under GITHUB_ACTIONS, Typer forced
  Rich's terminal styles into the piped help, and no harness command could fix the finished ticket.
- **Cause:** PythonChecks ran pytest with the local environment only, so a test whose result depends on CI or
  GITHUB_ACTIONS passed locally and failed on GitHub's runners.
- **Fix:** PythonChecks.CI_ENVIRONMENT (CI=true, GITHUB_ACTIONS=true) is added to the environment of every pytest check:
  the engine tests, the harness tests and the convention tests, as on GitHub's runners; ruff and mypy keep the local
  environment.
- **Test:** `tests/harness/checks/runs/test_checks_python.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-68"></a>L-68: The verifier blamed one failing test on every file a dumped text named

- **Status:** 🟢 Closed
- **Seen:** T0.11, 2026-12-04
- **What happened:** A failing test quoted the whole README in its assertion, with escaped newlines, so the verifier
  read every path the README mentions as a failing file and sent three implementers to mkdocs.yml, pyproject.toml and
  uv.lock, all blocked.
- **Cause:** failing_files read the paths of the whole E line, quoted text included, so a test that compares a
  document's text blamed every file the document names.
- **Fix:** FailingFiles drops quoted text and escaped newlines from a failure's lines before it reads their paths: the
  test's own source line and its traceback still name the failing files.
- **Test:** `tests/harness/checks/failures/test_checks_dumped_text.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-69"></a>L-69: A refused hand-off dropped the in-scope fix it carried

- **Status:** 🟢 Closed
- **Seen:** T0.09 K16, 2026-12-04
- **What happened:** A fix brief told K16 to regenerate the snapshots, which wrote K17's 42 files: integrate refused the
  whole hand-off, dropped K16's own tracker fix, and still counted K16 as done; the fix was applied by hand from its
  refused patch.
- **Cause:** TaskScope refused a hand-off as a whole for any file outside the task's scope, even an existing file
  another task of the same ticket owns, which its owner can simply be sent.
- **Fix:** An existing file another task owns is left out of the hand-off and sent to its owner (the sent key of
  integrate, a fix round for that owner in ticket-run.js); the rest is applied. A new path out of scope, or a file
  another open ticket holds, still refuses the whole hand-off.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_whole_handoffs.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-70"></a>L-70: No harness command fixed a finished ticket whose pull request went red

- **Status:** 🟢 Closed
- **Seen:** T0.09, 2026-12-04
- **What happened:** T0.09's pull request failed in CI after finish: /ticket-run refused the ticket (already finished),
  finish had removed its state, and the guard refused a commit by hand in the main checkout, so the fix went through a
  branch made by hand (#179).
- **Cause:** The harness had one commit per ticket and no path for a second one: once finish had run, nothing could
  commit or push a fix of that ticket.
- **Fix:** ticket_tree.py fixup --ticket <ID> --subject <what> --path <file> commits only those files as a second commit
  of the ticket on feature/tickets, under the finish lock, and pushes it to the same open pull request; it refuses a
  ticket with no commit waiting, no open pull request, another open ticket's file or no change. /ticket-run on a
  finished ticket stops with that command as its next step.
- **Test:** `tests/harness/ticket_tree/fixups/test_ticket_tree_fixup.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-71"></a>L-71: A file no task owned stopped the run for a plan change

- **Status:** 🟢 Closed
- **Seen:** T0.05, T0.06, T0.07, T0.11, 2026-12-04
- **What happened:** Five runs of P0 stopped for a plan change on a file no task of the approved plan owned: the README
  of a parent folder (T0.07: src/hscaffold/README.md and its graphs), a graph left out of a plan (T0.05's
  src/hscaffold/terminal), a test file mypy flagged (T0.06). Each stop waited for the person and a re-run.
- **Cause:** check_plan.py never checked that the README folders above a plan's files had an owner, though the planner
  was told to give them one, and the workflow stopped on any blocking file no task owned, even one no other ticket held.
- **Fix:** check_plan.py refuses a plan whose project README folder has no single task owning its README.md and
  .graphify/, or whose root manifest and lock file belong to different tasks (PlanSharedFiles). At run time,
  ticket_tree.py adopt gives a blocking file no task owns to the blocked task in PLAN.md, with an event, and
  ticket-run.js retries it once; a file another task owns or another open ticket holds, or one that blocks again, still
  stops the run.
- **Test:** `tests/harness/workflows/blockers/test_adopted_blockers.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-72"></a>L-72: A plan check_plan.py refuses is left as it is, and shown as planned

- **Status:** 🟢 Closed
- **Seen:** T0.06, T0.07, T1.08 (2026-12-04, /issue-plan P1)
- **What happened:** ticket-plan.js logged the failed check and an event row, but sent nothing back to the planner,
  moved the card to Planned before the check, and ended as completed; the report showed the bundled step's exit 0.
  T1.08's plan reached the person with 8 missing interfaces.
- **Cause:** TICKET.md had a fix round by its writer; PLAN.md had none, and the board move ran in the same batch before
  check_plan.py, with no guard.
- **Fix:** A plan check_plan.py refuses goes back to the planner once with the problems and its graph, is written and
  checked again; the board move is guarded by the plan check; a plan that still fails returns stopped with what to do.
- **Test:** `tests/harness/workflows/plan_fixes/test_plan_fix_round.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-73"></a>L-73: Files of one entity spread over sibling folders passed every check

- **Status:** 🟢 Closed
- **Seen:** T1.02, T1.04, 2026-12-06
- **What happened:** T1.04's plan put DriftCheck in managed/drift/ and DriftReportPrinter in managed/drift_reports/, and
  its models in models/managed/drift_findings/ and drift_reports/; T1.02 had put ManifestEntry in manifest_entries/
  beside manifests/. The verifier and the reviewer passed them, and the person found the split at code review.
- **Cause:** The entity-folders rule only checks that a file's name starts with its folder's singular name, which
  drift_reports/drift_report_printer.py does; no rule looked at sibling folders holding parts of one entity or one
  operation.
- **Fix:** A sibling-folders convention rule refuses two sibling folders whose names share their first word, but those
  listed with a reason in UNRELATED_SIBLINGS of tests/conventions/helpers.py; AGENT.md says every file about one entity
  or one operation sits in one parent folder, its parts in sub-folders. T1.04 was regrouped into drift/ (findings/,
  reports/) before its push, and manifests/ now holds entries/.
- **Test:** `tests/conventions/test_repository_conventions.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-74"></a>L-74: The run gate read the harness files an adapter generates as stale paths of this repository

- **Status:** 🟢 Closed
- **Seen:** T1.06, 2026-12-06
- **What happened:** T1.06's approved plan stopped at the run gate: seven tasks cite .claude/rules/index.md, the
  FileSpec path the Claude Code adapter writes into a project it scaffolds, and check_plan_paths.py reported it as a
  path that does not exist and that no task creates. Its neighbours .claude/settings.json and CLAUDE.md passed only
  because this repository has them.
- **Cause:** The stale-paths check reads every path whose first folder is at the root as a path of this repository. A
  harness task already reads the product's paths as the data of its fixtures, but a product task had no mirror rule, and
  Harness-Scaffold's product writes .claude/ and .github/ into the projects it scaffolds.
- **Fix:** When no file of a task is in the harness, a path it cites under .claude/ or .github/ in its brief or its
  interface is the product's data and is not read; its done_when still is, since its commands run in this repository.
- **Test:** `tests/harness/plan_paths/test_stale_plan_paths.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-75"></a>L-75: The start rule cut every tests area to its first folder, so two adapters could never run at once

- **Status:** 🟢 Closed
- **Seen:** T1.08, T1.09, T1.12
- **What happened:** The owner asked for T1.08, T1.09 and T1.12 to run in parallel. Their plans were made to share no
  file and the roadmap narrowed their areas to tests/adapters/ai/<tool>/ (#203), yet the start rule still read each as
  tests/adapters and held two of them back.
- **Cause:** The area pattern took one folder below tests/ while it took one adapter below src/hscaffold/adapters/, and
  two tickets overlapped only when they named the same folder, so a folder and a folder below it never overlapped.
- **Fix:** Below tests/, one adapter's folder (tests/adapters/<kind>/<name>) and one pack or module folder are areas of
  their own, as under src/hscaffold/; and a folder now overlaps every folder below it, the narrower one being named in
  the lock.
- **Test:** `tests/harness/tickets/start_rule/test_start_rule_shared_areas.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-76"></a>L-76: The harness told the person to type its commands in a terminal instead of calling them from the chat

- **Status:** 🟢 Closed
- **Seen:** IDEAS.md, D40, 2026-12-08
- **What happened:** CLAUDE.md, the README, the rules index and five skills told the person to type twelve harness
  commands in a terminal: tickets.py approve, list, prune, branches, sync, setup and check, publish.py, board.py
  bootstrap and refresh, ticket_tree.py diff and progress.py review. The owner asked that no Python command be run from
  the terminal and that every one be a skill called from the chat.
- **Cause:** Skills existed only for the workflows (/ticket-plan, /ticket-run, /issue-plan, /issue-run, /board,
  /release); the commands the person runs by hand were written for a terminal, and no rule or test said that a
  person-facing text names a skill rather than a script.
- **Fix:** One skill per person command in .claude/skills/<command>-<action>/, which runs it from the repository root,
  relays its output in full and says what failed, listed in .claude/rules/command-skills.json; CLAUDE.md, the README,
  the index, the skills and the rule pages name the skill; tickets-approve says the hook asks the person in the chat.
- **Test:** `tests/harness/command_skills/test_command_skills.py`
- **Rule:** [TKT-34](../../.claude/rules/tickets.md#tkt-34)

### <a id="l-77"></a>L-77: Several sessions started agents with no shared limit, so together they could pass the provider's rate limit

- **Status:** 🟢 Closed
- **Seen:** D41, 2026-12-08
- **What happened:** Several ticket runs start agents at once, each in its own Claude Code session on the same account.
  Each run kept under its own limit of eight agents, but nothing counted the agents of the other sessions, and nothing
  held new agents after one met an HTTP 429, so the runs together could overload the provider and lose agents to
  rate-limit answers. The owner asked for a cross-session credit check (D41).
- **Cause:** The harness had no state shared across sessions about the provider: the workflows' MAX_PARALLEL is per run,
  Claude Code retries a 429 alone in the session that met it, and no hook watched the agents start or fail.
- **Fix:** One throttle in the git common directory: the SubagentStart hook throttle.py start waits for a running slot
  (a flock held by a holder process), a start of the minute and no hold; SubagentStop and StopFailure release the slot,
  and a rate_limit or overloaded StopFailure holds every session's next agents for the given delay or a doubling
  back-off. Caps in .claude/harness.json; the report shows each waiting agent and why.
- **Test:** `tests/harness/throttle/test_api_throttle.py`
- **Rule:** [TKT-35](../../.claude/rules/tickets.md#tkt-35)
