## 🔍 Review of T0.11 (round 2: checking the fixes)

**Verdict:** approve. The one blocking finding from round 1 is fixed. The fix diff adds no new blocking defect.

### What changed since round 1

- The Security section of the root README now says that secrets **will be** read from the system keyring or from environment variables, *coming in P4*. Before, it said this happens today. It now matches `src/hscaffold/credentials/`, which is empty until T4.10.
- The test evidence was run again on the ticket's own files:
  - `tests-evidences/pytest-harness.txt`: 2507 passed. The failure of `test_the_readme_explains_how_to_run_tickets_and_groups` recorded in round 1 is gone, because the heading `### 🎫 Working on tickets` contains the text the test looks for.
  - `tests-evidences/pytest.txt`: 1385 passed, 10 skipped.
  - `tests-evidences/ruff-check.txt`: passes.

### Acceptance criteria

- **Criterion 2** (what does not exist yet is marked with the phase it comes in): met. Evidence: `README.md` lines 225-226. The other criteria were checked in round 1 and the fix diff does not touch them.

### What to look at first

- `README.md`, Security section: the sentence is now in the future tense and ends with "(coming in P4)".

### Assumptions accepted

None were reported in this round.

### Follow-ups

None new.
