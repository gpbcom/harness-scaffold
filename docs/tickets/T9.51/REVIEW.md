## Review: T9.51, round 2 (confirm fixes)

**Verdict:** 🟢 Approve. All three blocking README findings from round 1 are fixed. The fix diff adds no blocking defect.

**Out of scope:** the user request the workflow relayed (remove the 3:30 switch-off schedule and pause at 35% of the weekly token quota) was addressed to the coordinator. It is not part of this review, and I changed nothing for it.

### What changed
- Only documentation changed: the three READMEs, plus new check evidence. The code and tests are the same as in round 1.
- `tests/e2e/replay/README.md` now says what the code does:
  - the suite compares the changed engine with a fresh run of the current one;
  - `test_paid.py` writes `baseline.json` afterwards, and nothing reads it for the comparison;
  - rework rounds and findings come from `ReviewRecordFile`, and the verdict from the verdict file;
  - `ReplayPage.render` takes no trial result;
  - the decision line is `Replay decision: <change>: <decision>`.
- In its Mermaid diagram, the edges `baseline.json -> comparison` and `trial -> page` are replaced by `trial -> comparison` and `test_paid.py -> baseline.json`.
- `docs/head-to-head/README.md` describes the baseline as the record of the release's spreads. It is no longer described as something later changes are compared with.
- `src/hscaffold/conf/README.md` says `baseline-tier` is the tier of the `TierTrial` strong-tier baseline run. The plain session is fixed to `--model opus` in its own file.

### Acceptance criteria
Unchanged since round 1. The checks now pass: `docs/tickets/T9.51/tests-evidences/verdict.json` records `passed: true`, with mypy and pytest at exit 0. The 3 mypy errors in `test_run.py` and the claim-check failure on `tests/e2e/replay/README.md:85` are both gone.

### What to look at first
- `tests/e2e/replay/README.md`, the paragraphs after the diagram. I checked them against `run/run.py:127-135`, `result/decision.py:189` and `test_paid.py`.
- `docs/head-to-head/README.md`, the section "The replay suite's baseline".
- No identity, permission or company-data path is touched.

### Assumptions accepted
None new.

### Follow-ups
- The `ReplayCatalog.baseline_tier` docstring still says "plain session baseline". It should match the corrected conf README.
- The head-to-head README's "for each ... that changed" suggests one paid run covers several changes. A paid run takes one change.