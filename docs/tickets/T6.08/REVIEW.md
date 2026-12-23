# 🎫 T6.08: Review note

**Verdict:** ✅ Approved (round 2, confirm fixes) · **Branch:** `feature/tickets`

## 🆕 What changed

- The test for a `team.me` file that cannot be written is now skipped on Windows as well as for root. On Windows, `chmod(0o500)` does not stop writes to a folder, so the test could not pass there.
- The lifecycle README's D44 row now describes what the module does: it tells who the user is from the verified account or the id they state, never from `git config`. It no longer claims to claim tickets, which is T6.09's work.
- The checks were run again on the ticket's changes merged onto `origin/develop` ffb499d7c. They pass: 28645 passed, 30 skipped. The earlier `git-host.md` signature failure (`ci_actor`) is gone.

## ☑️ Acceptance criteria

Round 1 checked every criterion. This round changes only criterion 7, the tests on Windows, macOS and Linux. Its fix is the Windows skip in `tests/module/lifecycle/doctor/team/user/test_record.py::TestTeamUserRecord::test_a_file_that_cannot_be_written_gives_false_and_a_warning_and_no_error`. The proof is in `tests-evidences/verdict.json` (`passed: true`) and `tests-evidences/pytest.txt`. Result: ✅ Pass.

## 🔦 Look at first

- The skip condition, which follows the existing `NOT_ROOT` pattern: `tests/module/lifecycle/doctor/team/user/test_record.py` lines 45 to 48.
- The D44 row, which should match what the code does: `src/hscaffold/module/lifecycle/README.md` line 74.

## 🧐 Assumptions accepted

- No new assumptions this round.

## 🔜 Follow-ups

- No CI leg on Windows now tests the case where the file cannot be written. A failure that works on every platform, such as a parent path that is a file, would cover it.