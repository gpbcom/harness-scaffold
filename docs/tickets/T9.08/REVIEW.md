# 🎫 T9.08: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.08`

Confirm-fixes round. All three blocking findings from round 1 are resolved, and the fixes add no blocking defect. The person approved the plan change (K13 to K20) before the fixes were built (TKT-11).

## 🆕 What changed

- The manual's sample project now has a valid `harness.yaml`. Offline commands therefore run for real, and the chapters show their masked output instead of `--help`: F2, F3, F4, F7, F10 and F11.
- The output mask reduces each log record of `conf/logger.yaml` to `LEVEL message`, so process ids, thread ids, times and file:line never reach a page.
- No `shell` or `powershell` block may hold an `hscaffold` line. `ManualTranscript.shell_commands()` reports such a line and `TestManualRun` fails on it. Commands the sandbox cannot run are written as inline code.
- The READMEs now say exactly what runs (only `console` blocks) and exactly which of the caller's variables the sandbox drops.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. One chapter per F1 to F11, with the commands and what they print | `tests/layout/documentation/manual/test_chapter.py`, `run/test_run.py`; real output in F2, F3, F4, F7, F10, F11 | ✅ Pass |
| 2. Install page covers the D17 channels, the check and signing | `test_install.py` | ✅ Pass |
| 3. Each command of a chapter runs on the sample and matches, masked | `TestManualRun.test_the_commands_of_a_page_print_what_the_page_shows`, `test_no_shell_block_runs_hscaffold`; `tests-evidences/pytest.txt` (44075 passed) | ✅ Pass |
| 4. Every command and option of the help appears | `help/test_coverage.py` | ✅ Pass |
| 5. Plain form shown, rich form described | `test_chapter.py` (the `> **In a terminal:**` line, no escape character) | ✅ Pass |
| 6. A credential page points to the keyring and T8, and shows no token | `test_credential.py` | ✅ Pass |
| 7. British English, no em dash, a specification link per page | `page/test_page.py`, `test_chapter.py` | ✅ Pass |
| 8. Each page is in the site navigation | `test_navigation.py` | ✅ Pass |

## 🔦 Look at first

- **The log-record mask:** `tests/layout/documentation/manual/mask/mask.py` (`LOG_RECORD`). The regex follows `src/hscaffold/conf/logger.yaml` exactly, so a change to that format will make the manual's runs fail, not pass silently.
- **The shell-block check:** `tests/layout/documentation/manual/transcript/transcript.py` (`shell_commands`). It covers only `shell` and `powershell` fences, and only a first word of exactly `hscaffold`.
- **The sample's configuration:** `tests/layout/documentation/manual/sandbox/sandbox.py` (`HARNESS`, `environment()`). Because of it, `adopt` reports the sample as already managed.
- **Security:** no token appears on any page. The sandbox's `HSCAFFOLD_GITHUB_TOKEN=not-a-token` is a stand-in, and the null keyring backend is forced. There is no company data in scope.

## 🧐 Assumptions accepted

- Inline code in the prose is accepted for commands that need an AI tool, a Git host or an account, as round 1 allowed.
- The sample's `harness.yaml` invents no value: it is the smallest file `HarnessConfigFile` loads, and a test proves it.
- The exit codes stated in prose are not compared by the test, but they match the Notes of the spec commands.

## 🔜 Follow-ups

- Tell readers that a log line is shown as its level and message.
- Write 'a plain Git host' instead of 'a plain Git remote' in f03, f04 and the sandbox docstring.
- Make `shell_commands()` stronger: also check `bash` and `sh` fences, and the `hscaffold.exe` and `& hscaffold` forms.
- f10: one prose line is longer than 120 characters, and a 'rich help' note sits under output that is no longer help.
- f07: rewrite the sentence that gives an odd reason for not showing the `rule new` help.
- f02: show a real scan of a project that is not adopted yet.
- F1, F6, F8, F9: check whether `telemetry on`, `board branches`, `board prune`, `qa doctor`, `claim release` and `claim idle` run offline, and show their real output where they do.
- docs/manual/README.md step 6: name `PYTHON_KEYRING_BACKEND` and the Git date variables.
