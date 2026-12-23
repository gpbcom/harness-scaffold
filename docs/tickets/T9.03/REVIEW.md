# 🎫 T9.03: Review note (round 2, confirming fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/T9.03`

## 🔍 What changed since round 1

- The tamper test now accepts both forms of Homebrew's checksum message, "SHA256 mismatch" and "SHA-256 mismatch". When an archive is changed, the install is still refused (non-zero exit code) and nothing is left installed.
- The `checks.py` evidence was refreshed: ruff check, ruff format, mypy, pytest (28236 passed, 34 skipped), ticket refs, plan check, the structure check with open tickets, and the merge onto `origin/develop` fb68275f23dc all pass.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| AC5 (REQ-T10-03 criterion 5): a changed archive is refused | `tests/packaging/homebrew/brew/test_tap.py::TestHomebrewTap::test_a_changed_archive_is_refused`, `tests-evidences/verdict.json` | ✅ Pass (now passes on both message forms) |
| Other criteria | Accepted in round 1; this diff does not touch them | ✅ Unchanged |

## 🔦 Look at first

- The tamper assertion at `tests/packaging/homebrew/brew/test_tap.py` line 67. The brew tests are skipped on this machine (part of the 34 skipped), so they actually run only in the `package-homebrew` CI job. Check that job once the pull request is open.

## 🧐 Assumptions accepted

- None new in this round.

## 🔜 Follow-ups

- None.

## 🔍 Note on the relayed request

- The relayed user message ("All the plan are approved.") was addressed to the coordinator, not to this review. Nothing was done for it (TKT-19).
