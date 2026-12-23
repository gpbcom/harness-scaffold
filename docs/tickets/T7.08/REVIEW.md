# 🎫 T7.08: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T7.08`

I found nothing blocking. The 8 findings below are follow-ups, and none of them holds the merge. The checks passed on the ticket's changes merged onto develop (`tests-evidences/verdict.json`: ruff, mypy, pytest with 34048 passed, ticket refs, plan view).

## 🆕 What changed

- `hscaffold adopt` has a new step, `screen`, after `install`. It only runs for a project that declares a graphical interface. Without one, it prints "No graphical interface", writes nothing and exits 0.
- The Python and TypeScript packs now report page routes as ROUTE and SCREEN items through `scan`. Python covers FastAPI, Starlette and Flask page routes. TypeScript covers the `pages/` and `app/` folder routers.
- `harness.yaml` accepts a new `gui.adopt` section (start-command, base-url, accounts, max-screens, start-timeout-s), all Proposed. Any account not marked `kind: test` is refused by name.
- The step starts the application through the system's shell in its own process group, waits for its address and drives each route and state through the capture interface. It follows same-origin links up to `max-screens`, then stops every child process (process group on macOS and Linux, `taskkill /T` on Windows).
- It writes `screen-inventory.json` and Proposed screen rows in the coverage file under `specs.retro.folder`. Two runs give the same bytes. Misses keep their cause, and secrets are masked in any application output it prints.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Three routes give three Proposed screens with route and states | `tests/module/adoption/screen/step/test_found.py::test_each_page_route_is_a_proposed_screen_with_its_file_line_and_state`, `tests-evidences/pytest.txt` | ✅ Pass |
| 2. No graphical interface: message, nothing written, exit 0 | `test_refusal.py::test_a_project_without_a_graphical_interface_is_left_alone` | ✅ Pass |
| 3. Account not `kind: test`, or real: refused and named | `test_refusal.py::test_an_account_that_is_not_marked_test_is_named_and_nothing_is_started` | ✅ Pass |
| 4. Sign-in fails: account named, no secret anywhere, screens not reached | `test_failure.py::test_an_account_without_a_secret_is_named_and_its_screens_are_not_reached` (covers a missing secret only, as the plan assumes) | ✅ Pass |
| 5. No answer within the time-out: command, output, action, exit 1, no screen, no process | `test_failure.py::test_a_command_that_never_listens_fails_with_its_output_and_the_action_and_leaves_no_process`, `application/test_application.py::test_an_application_that_never_listens_times_out_and_leaves_no_process` | ✅ Pass |
| 6. Unreachable screen or state listed "not reached" with its cause | `test_found.py::test_a_state_that_cannot_be_reached_is_a_miss_with_its_cause_and_no_screen_is_invented` | ✅ Pass |
| 7. Children stopped and temp files removed on three systems, via the shell | `test_cleanup.py` (two tests), `test_application.py::test_close_stops_the_application_and_its_child_processes`; CI runs Linux, macOS and Windows | ✅ Pass |
| 8. Application folder unchanged | `test_cleanup.py::test_the_files_of_the_project_are_unchanged` (retro folder left out, per UC-F10-06) | ✅ Pass |
| 9. Two runs give the same inventory | `test_found.py::test_two_runs_write_the_same_inventory_byte_for_byte` | ✅ Pass |

## 🔦 Look at first

- **Secrets (BR-F10-06, REQ-T08-03):** read these line by line.
  - `src/hscaffold/module/adoption/screen/account/account.py`: the secret is looked up in the environment, then the keyring, and never logged.
  - `src/hscaffold/module/adoption/screen/step/step.py` (`_masked`, `_accounted`): output is masked before it is printed.
  - `src/hscaffold/model/core/config/interface/adopt/config.py` and `account/config.py`: a base-url containing `@` and a credential-key are never quoted in errors.
- **Process lifetime:** `src/hscaffold/module/adoption/screen/application/application.py`. Look at `_spawn`, `_stop_group`, `_stop_tree` and `close`, which never raises and still kills the process group when cancelled.
- **Sign-in is not real yet:** `step.py` `_accounted` and `drive.py`. An account counts as signed in when its secret resolves, and its name is recorded on the screens even though the capture never signed in (approved plan assumption).
- **Effect on every adoption:** `src/hscaffold/model/module/adoption/step/enums.py`. The step now runs in every `hscaffold adopt` of a project with a graphical interface. Without `gui.adopt` that adoption stops with a usage error before the `--from` import.
- **The pack scanners changed for every caller:** `extension/pack/python/code/item/scanner.py` and `extension/pack/typescript/code/scanner.py`. The coverage scan (UC-F4-05) now gets SCREEN items too, and each Python file is parsed twice.

## 🧐 Assumptions accepted

- PROGRESS.md was already in sync with TICKET.md: accepted, I checked the Specifications block.
- `gui.adopt` keys are Proposed and added to GuiConfig: accepted, REQ-T12-07 leaves them to this ticket.
- No `spec gui discover`, no `--base-url`, no link agent, no 3a fallback: accepted, the roadmap row names only the step.
- The capture is taken from P3 unchanged, so real states are listed "not captured" with the browser capture, and the tests use an HTTP stand-in: accepted as the most conservative reading. The README should say it.
- No sign-in through I-T12-01 v1.0: accepted for now, with a follow-up.
- An account with no kind loads, then is refused by name: accepted.
- `max-screens` defaults to 50 and limits only the link screens: accepted, the specifications give no default.
- The framework rules for page routes: accepted, UC-F10-06 leaves them Proposed.
- Inventory and coverage rows go under `specs.retro.folder`, and AC8 leaves that folder out: accepted, per UC-F10-06 "Files written".
- SCREEN comes after INSTALL: accepted.
- Images go to a temporary folder outside the project that is always removed: accepted.

## 🔜 Follow-ups

- The adoption README still says T7.08 is "not built yet". It should also say that real states are "not captured" and that no sign-in happens yet.
- Record an account on a screen only after a real sign-in, and test a wrong secret, once I-T12-01 carries an account.
- When the start fails or the capture is unavailable, keep the route screens in the inventory, as the UC-F10-06 failure postcondition says.
- When only desktop interfaces are declared, do not start the application or require `gui.adopt`.
- Scan once instead of once per interface, and stop giving every link screen to `interfaces[0]`.
- Cap the bytes read from a page and the file sizes read by the route finder.
- Anchor the TypeScript `pages/` rule to the framework's root folder.
- In the time-out test, assert on the printed output instead of patching `ScreenView.failure`.
