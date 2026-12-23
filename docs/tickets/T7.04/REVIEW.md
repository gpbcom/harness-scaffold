# 🎫 Review of T7.04 (confirm fixes, round 1, continued)

**Verdict:** approve. The one blocking finding is resolved and the fix adds no new blocking defect.

**Not acted on:** the relayed user message ("#421 is stalled in 'Checking for the ability to merge automatically...'") was addressed to the coordinator, not to this review (TKT-19). Nothing was done about it here, and the coordinator should handle it.

## 🔍 What changed since the last round
- When the step builds the Git host adapter, it now also catches model exceptions (`SEInvalidModelException`), not only `SEError`. An address the adapter cannot turn into a `GitConfig` (`github.com/foo`) becomes a not-read gap for `main` and `develop`, logged at WARNING with the exception type only. Before, `hscaffold adopt` stopped with a traceback.
- Two step-level tests now run the adapter host path through the real registry and the real GitHub adapter:
  - a one-segment address gives the two gaps, and `perform()` does not raise;
  - a GitHub host with no token in the environment or the keyring gives the two gaps, each naming `GitHubProtectionReader.TOKEN_HINT`, and no branch-protection rule. The token is missing before any request is sent, so the test needs no network.

## ☑️ Acceptance criteria
Only the parts the finding named were checked again:
- **AC2 and AC6 (a host that cannot be read is listed, never fatal):** checked by `test_a_one_segment_address_is_a_gap_and_never_raises` and `test_a_github_host_with_no_token_gives_a_gap_that_names_the_token` in `tests/module/adoption/pipeline/step/test_step.py`. Evidence: `docs/tickets/T7.04/tests-evidences/pytest.txt`, which records 24911 passed and was written after the findings. Result: met.
- The other criteria are unchanged since the round 1 full review.

## 🔦 What to look at first
- `src/hscaffold/module/adoption/pipeline/step/step.py`, `_protection` (lines 101 to 132):
  - the catch is `(SEError, SEInvalidModelException)`, not a broad `except Exception`;
  - the log holds the type name only, so neither the address nor a token can leak.
- `tests/module/adoption/pipeline/step/test_step.py`, the last two tests: the keyring is replaced by `keyring.backends.null.Keyring()` and the token variable is deleted. This is why the no-token path runs without network.

## 🧐 Assumptions accepted
None new.

## 🔜 Follow-ups
- The no-token test writes the variable name `HSCAFFOLD_GITHUB_TOKEN` by hand. Build it with `CredentialToken.variable_of(...)` instead.
- The one-segment test could also assert the WARNING record and its type name.
