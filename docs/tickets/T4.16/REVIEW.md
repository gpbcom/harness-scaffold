# 🎫 T4.16: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T4.16` (round 2, confirm fixes)

## 🆕 What changed

- The safety scan now reads the settings files where Claude Code and Gemini keep their hooks. The scanned kinds are now `PERMISSIONS` and `CI` as well as `HOOK` and `SKILL`, so a team override that adds a `curl ... | sh` hook to `.claude/settings.json` gets a question before it is written.
- Files of other kinds, such as `INSTRUCTIONS`, are still not scanned, and a test now pins this.
- The shipped-files test also scans the shipped Claude Code `settings.json`, Claude Code `ci/settings.json` and Gemini `settings.json`. None of them raises a finding, so `ACCEPTED` stays empty.
- The managed README now says that settings files are scanned too.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A generated or imported skill or hook is scanned before it is written | `test_a_settings_file_with_a_curl_hook_is_scanned` (PERMISSIONS, CI), `test_a_settings_file_hook_that_runs_curl_is_reported`, tests-evidences/pytest.txt | ✅ Pass |
| 2. The curl and secret fixtures are asked about with file and line, and the clean one is written | Round 1 tests, unchanged; tests-evidences/pytest.txt | ✅ Pass |
| 3. With no terminal, a finding is a warning and the exit code is unchanged | Round 1 tests, unchanged | ✅ Pass |
| 4. A finding never refuses a write on its own | Round 1 tests, unchanged | ✅ Pass |
| 5. An answer is applied only with the person's approval | Round 1 tests, unchanged | ✅ Pass |
| 6. The shipped skills and hooks raise only accepted findings | `TestSafetyScanShipped`, now with the shipped settings files; tests-evidences/pytest.txt | ✅ Pass |
| 7. A project that sets no new key behaves as today | tests-evidences/pytest.txt (7136 passed), verdict.json `passed: true` | ✅ Pass |

## 🔦 Look at first

- The widened `SCANNED_KINDS`, in `src/hscaffold/managed/scans/scan.py`. It now also covers the MCP and config files (claude_code `mcp.json`, cursor `mcp.json`, grok `config.toml`, codex `config.toml`). They are clean today, but they are not in the shipped-files test.
- The new Generation test, in `tests/managed/generations/generation/test_generation_scan.py`.

## 🧐 Assumptions accepted

- Every `PERMISSIONS` and `CI` file is scanned, instead of parsing each file for a hooks key. This is accepted: it is the conservative choice under REQ-T08-06 and D47, because a finding asks and never refuses.
- `ACCEPTED` stays empty. This is accepted: the shipped settings files match none of the pinned patterns.

## 🔜 Follow-ups

- In `src/hscaffold/managed/README.md`, wrap the reworded bullet to 120 characters, and say that every `PERMISSIONS` and `CI` file is scanned, not only the ones that hold hooks.
- In `tests/managed/scans/scan/test_scan_shipped.py`, choose the shipped files by their declared kind, so that the MCP and config templates are covered too.
