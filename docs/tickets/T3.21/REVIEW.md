# 🎫 T3.21: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- The throttle's state (`state.json`, `running/slot-<n>.lock`, `waiting-<pid>.json`) moves from each repository's `<git common dir>/erp/locks/throttle/` to one folder per user account, `$XDG_STATE_HOME/hscaffold/throttle/` (else `~/.local/state/hscaffold/throttle/`). Every repository on the machine therefore shares one count of running agents, one start window and one rate-limit hold. `HS_THROTTLE_DIR` still wins, and a root outside git still turns the throttle off.
- Each repository publishes its own `throttle` settings in `settings/<sha256(git common dir)[:16]>.json` at every agent start. Every try then decides on `SharedSettingsFile.strictest()`: the smallest non-zero cap, the longest window and back-off, and the repository's own `wait_limit_s`, `max_hold_s` and `poll_s`. Settings older than the reader's `max_hold_s` are ignored. Unreadable or invalid files are skipped with a WARNING.
- If publishing fails, a WARNING is logged and the repository's own settings are used, so the throttle never blocks work because of its own failure.
- The progress report (`ThrottleReport`) shows the merged caps and the agents of every repository. TKT-35, `progress-report.md` and `enforcement.json` describe the machine folder and the merge.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Two repositories draw on one credit state and one count of running agents and starts | `test_they_share_the_cap_on_agents_running`, `test_they_share_the_cap_on_starts_per_minute`, `test_the_state_lives_only_in_the_shared_folder` (tests-evidences/pytest-harness.txt) | ✅ Pass |
| 2. A 429 in one repository holds the other for the given delay, or the doubling back-off | `test_a_rate_limit_answer_met_in_one_holds_the_other_s_next_start_for_its_delay`, `test_an_answer_without_a_delay_holds_the_other_for_the_back_off_and_doubles_it` (the 30 s to 600 s defaults are in `.claude/harness.json`) | ✅ Pass |
| 3. No running agent is stopped | `test_a_running_agent_is_never_stopped_by_a_rate_limit_answer_met_in_the_other` | ✅ Pass |
| 4. A killed holder's slot is free for the other repository | `test_a_killed_holder_frees_its_slot_for_the_other_repository` | ✅ Pass |
| 5. A waiting agent shows in the report with why | `test_they_share_the_cap_on_agents_running` (the `⏳ ... 1 of 1 agents running` line of `status`), plus the unchanged progress-report test | ✅ Pass |
| 6. Without throttle settings, no slot or start is taken and the 429 hold still applies | `test_without_a_throttle_object_no_slot_is_taken_and_a_rate_limit_answer_still_holds` | ✅ Pass |
| 7. One repository alone throttles as before, and the existing tests pass unchanged | Existing `tests/harness/throttle/` files are untouched; tests-evidences/pytest-harness.txt shows 3347 passed; `test_with_nothing_published_but_its_own_the_strictest_is_its_own` | ✅ Pass |

## 🔦 Look at first

- **The merge rule and staleness**: `SharedSettingsFile.strictest()` and `published()` in `.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py`. Check that 0 still means "no cap" (`_smallest`) and that `wait_limit_s` stays each repository's own, which keeps every wait below its hook's 1,800 s timeout.
- **Where the effective settings are read**: `wait_to_start` and `record_signal` in `.claude/scripts/bootstrap_harness/throttle/api_throttle.py`. Settings are published once before the loop and re-merged under the lock on every try. The give-up path recounts with a fresh merge.
- **Folder resolution**: `machine_folder()`, `repository_id()` and `location()` in `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py`. `location()` no longer caches `self.folder`, so a later root outside git still gets `None`. The holder process receives the folder through `--folder`, so the cache is not needed.
- **Data isolation**: the folder is per OS user (home or XDG state), so nothing crosses accounts. Published files hold only a repository path and numeric settings, with no secret.

## 🧐 Assumptions accepted

- Shared state under the user's state folder: accepted. REQ-T06-09 proposes the user's folder, and the folder is private to that account.
- The stricter value wins where repositories differ: accepted. It is the conservative reading (TKT-8) and is the identity for a repository alone (D47).
- K01 to K07 worker assumptions: all accepted. They cover test isolation, the `<=` age boundary, the XDG rule for relative paths, int truncation and dropping the old-path sentence. The old `.git/erp/locks/throttle/` folder is left in place, and its holders end with their session.

## 🔜 Follow-ups

- If the merged `max_running` shrinks while another repository's agents hold higher-numbered slots, new agents can start past the new cap until those agents finish. Check `len(running)` against the cap before taking a slot.
- Progress-report tests other than the throttle one now read the real `~/.local/state/hscaffold/throttle/`. Point `XDG_STATE_HOME` into `tmp_path` in `a_repository`.
- A `seen_at` in the future keeps a published entry "recent" indefinitely. Clamp or skip such entries.
- The `FOLDER_ENV` docstring still says "in place of git's".
- No test covers the `_publish` OSError path.
- Wrap the long Check line of `tkt-35.md`, and annotate the parametrized `value` as `Optional[str]`.
