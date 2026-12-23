# 🎫 T4.01: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T4.01`

Round 2 (confirm fixes). I checked only the two README findings from round 1, against the diff since tree `692c2429`.

## 🆕 What changed

- The `keyring` CI job is now described as it runs: on each system, its own save, read and delete round trip through the store, against that system's keyring. Nothing crosses from one system to another.
- The credentials README now says what exists today: the `hscaffold credentials` commands call the store. The adapters that will read through it come with T4.03, T4.09 and later, and none uses it yet.
- `tests-evidences/` was regenerated. `verdict.json` now passes: ruff check, ruff format, mypy, pytest (9414 passed, 15 skipped) and the harness pytest. The ruff error in `tests/credentials/harness_files/test_tokens.py` and the mypy error in `tests/models/credentials/test_enums.py` from the earlier evidence run no longer appear.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. `credentials set` asks with no echo, stores the token in the keyring, and it reads back on Windows, macOS and Linux in CI | tests/commands/credentials/test_credentials.py, tests/credentials/real_keyrings/test_real_keyring.py, tests/credentials/real_keyrings/test_keyring_job.py; tests-evidences/pytest.txt | ✅ Pass (unchanged since round 1) |
| 2. The environment variable wins and the keyring is not called | tests/credentials/test_store.py; tests-evidences/pytest.txt | ✅ Pass |
| 3. `credentials show` prints the token masked, with its source | tests/commands/credentials/test_credentials.py | ✅ Pass |
| 4. `credentials remove` run twice removes once and then does nothing | tests/commands/credentials/test_credentials.py, tests/credentials/test_store.py | ✅ Pass |
| 5. A missing credential or no Secret Service gives an error that names the credential, the command and the variable, with no file written | tests/credentials/test_store.py (refusing_keyring) | ✅ Pass |
| 6. No token in stdout, stderr, the log or the written files at DEBUG, failures included | tests/credentials/leaks/test_token_leaks.py | ✅ Pass |
| 7. `harness.yaml` refuses a token field, naming the field and never the value | tests/credentials/harness_files/test_tokens.py | ✅ Pass |

## 🔦 Look at first

- The wording of the keyring bullet, against what the job runs: /home/guillaume/Documents/Projects/Others/harness-scaffold/.github/workflows/README.md (around line 71) and /home/guillaume/Documents/Projects/Others/harness-scaffold/tests/credentials/real_keyrings/test_real_keyring.py.
- The status note and Overview: /home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/credentials/README.md (lines 18-41).

## 🧐 Assumptions accepted

- None reported in this round. The Proposed service name, variable pattern and empty-variable warning keep the verdicts given in round 1.

## 🔜 Follow-ups

- Rewrap the two edited paragraphs of `src/hscaffold/credentials/README.md`: they leave the fragments "The" and "Its" on short lines (K15).

The relayed user message ("Go on") was addressed to the coordinator. I took no action on it.
