# 🎫 T3.12: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- New `hscaffold spec gui check` command, under the `gui` group. The command class has no logic and calls `SpecFreshness.check()`.
- The check only reads: no file written, no browser started, no network call. It reuses the mock-up and screenshot targets of `SpecMockups` and `SpecScreenshots`, so paths and fingerprints come from one place.
- Mock-ups are judged against their sources' fingerprint, and screenshots against the manifest digest and the PNG header size. Each screenshot is reported for the first rule it breaks: not-captured, missing, stale mock-up, unusable manifest or changed sources, not a PNG, wrong size.
- `--screen` and `--changed --base` narrow only the pages reported; fingerprints are still resolved against the whole tree. Orphans are listed only when the whole tree is checked.
- Each gap is a `FreshnessFinding`. Failures make the exit code 1, notes never change it, and usage or config errors give exit code 2. The text report prints nothing in plain mode when everything is clean.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. State with no mock-up: exits 1 and names the screen and the state | `test_a_state_with_no_mock_up_is_named_with_its_screen`, `test_the_text_report_names_the_screen_and_the_state_with_no_mock_up` | ✅ Pass |
| 2. No dark screenshot: exits 1 and names screen, state, device, theme | `test_a_missing_dark_screenshot_names_screen_state_device_and_theme` | ✅ Pass |
| 3. Changed entity: only the pictures of the screens that show it are stale | `test_a_changed_entity_makes_stale_the_pictures_of_its_screens_and_no_other` | ✅ Pass |
| 4. Fresh clone with reset file times gives the same result | `test_a_copy_with_other_file_times_gives_the_same_result` (clean and gap cases). Run on Linux; paths are POSIX everywhere | ✅ Pass |
| 5. Complete and fresh, plain mode: prints nothing, exit 0 | `test_a_complete_and_fresh_project_prints_nothing_and_exits_with_success` | ✅ Pass |
| 6. No graphical interface: says it is off, exit 0, no file changed | `test_a_project_with_no_declared_interface_is_off_and_left_unchanged`, `test_a_project_with_no_graphical_interface_says_the_check_is_off_and_writes_nothing` | ✅ Pass |
| 7. State marked `none: <reason>`: no mock-up asked for | `test_a_state_marked_none_asks_for_no_mock_up` | ✅ Pass |
| 8. Manifest missing or unreadable: every screenshot stale, manifest named, exit 1 | `test_an_unusable_manifest_makes_every_screenshot_stale_and_is_named`, `test_the_text_report_names_the_missing_manifest` | ✅ Pass |
| 9. Invalid `gui` key or no `harness.yaml`: says so, exit 2 | `test_a_folder_with_no_harness_yaml_exits_two_and_says_so`, `test_an_invalid_gui_key_exits_two_and_says_so`, `test_an_unusable_configuration_is_refused` | ✅ Pass |
| 10. Only an orphan or a native desktop screen: a note, exit 0 | `test_an_orphaned_picture_is_only_a_note`, `test_a_native_desktop_screen_is_only_a_note` | ✅ Pass |
| 11. `--format json`: findings have screen, state, device, theme, check, message; same exit code as text | `test_a_json_finding_has_the_field`, `test_the_json_report_exits_like_the_text_report` | ✅ Pass |
| 12. `--screen` or `--changed --base` narrow the check | `test_the_screen_option_checks_only_that_screen`, `test_the_changed_option_checks_only_the_screens_the_change_touches`, `test_a_change_that_touches_no_screen_leaves_the_gaps_of_the_others_out`, `tests/module/spec/freshness/scope/test_scope.py` | ✅ Pass |

The checks all pass on the ticket's changes merged onto develop: ruff, format, mypy, pytest, structure, ticket refs and plan (`tests-evidences/verdict.json`, `tests-evidences/pytest.txt`).

## 🔦 Look at first

- **How the narrowed check works**: `src/hscaffold/module/spec/freshness/freshness.py` (`check`, `_findings`) and `src/hscaffold/module/spec/freshness/scope/scope.py` (`pages`, `_changed_pages`). Page problems, mock-ups and screenshots are filtered by page after the whole tree has been read. Git runs only for `--changed`, through `SpecGateBase`.
- **The order of the screenshot rules**, and the manifest finding that is left out when every interface is native: `src/hscaffold/module/spec/freshness/screenshot/screenshot.py` (`_judge_one`, `judge`, `missing`).
- **Path validation in the model**: `src/hscaffold/model/module/spec/freshness/finding/finding.py` refuses absolute paths, drive letters, backslashes and `.`/`..` segments, so reports are the same on every system.
- **No identity, permission or company data is involved**: the check only reads local specification files, and no secrets are logged.

## 🧐 Assumptions accepted

- Proposed command name and options from UC-F10-05: accepted, used as written (TKT-8).
- Freshness judged by fingerprints, not file times: accepted, as UC-F10-05 and BR-F10-04 state, and tested by criterion 4.
- `--fix` not built: accepted, the roadmap asks for a check only.
- WAIT lines left to P7 (BR-F10-05): accepted, per the phase page.
- Manifest and paths taken from E-F10-04, to be checked against T3.11: settled, since the code reuses T3.11's own targets and manifest reader.
- Q13 open, so native desktop screenshots are NOTEs: accepted, the most cautious reading.

## 🔜 Follow-ups

- Print the S-F10-01 Partial header ('Checking N screens the change touches') on a terminal. Make a stale mock-up name the source that changed.
- Group the terminal report per screen with a Checks count line, as the S-F10-01 mock-up shows (a Proposed item).
- Replace the `cls._text(cls, value)  # type: ignore` calls in `FreshnessFinding` with static helpers.
- `command/README.md`: fix the tree branches and the `gui/` comment, and name the `modules.specs` exit code. `module/spec/README.md`: say that the options are checked before `harness.yaml` is read, and sort the tree.
- The command was built at `command/spec/gui/check.py`, not the `command/spec/mockup_check.py` that TICKET.md names: record why in IMPLEMENTATION.md.
