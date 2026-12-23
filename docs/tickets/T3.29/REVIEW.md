## 🔍 Review of T3.29: round 2 (confirm fixes)

**Verdict:** Approved. Both blocking findings from round 1 are fixed. The fix changes only two READMEs and adds the check evidence, so no new blocking defect.

### What changed since round 1
- The lifecycle README now describes the upgrade merge as the code runs it:
  - only three-way overrides are merged;
  - the base is saved once and never rewritten;
  - every offered merge is asked about;
  - a merge whose resolution is already on disk is taken without a question.
- The Mermaid flow's merge branch is redrawn to match `Upgrade._offered`.
- The managed README now names `UpgradeMerge.save_missing_bases` as the only writer of a base. It says the upgrade (`UpgradeMerge`) merges three ways and the generation does not yet.

### Acceptance criteria
The behaviour and tests have not changed since round 1, and the checks ran again on the ticket's changes merged onto `origin/develop`:
- `docs/tickets/T3.29/tests-evidences/verdict.json` passed;
- `pytest.txt`: 11857 passed, 16 skipped;
- `mypy.txt`, `ruff-check.txt` and `ruff-format.txt` are clean;
- `ticket-refs.txt` and `plan-view.txt` print nothing.

### What to look at first
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/module/lifecycle/README.md`, step 4 and the paragraph after the flow. Read them against `Upgrade._offered`, `_resolved`, `_team_side` and `_upgrade_scope` in `upgrade/upgrade.py`; they match.
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/managed/README.md`, base step 1 and the IMPORTANT note. Read them against `module/lifecycle/upgrade/merge/merge.py`; they match.

### Assumptions accepted
None new in this round.

### Follow-ups
- In the managed README, name the render steps (`OverrideFolder` through `setup/generation/step/render/render.py` and `ScopeRender`) instead of "`Generation` and init".
- In the lifecycle README, say that `Upgrade._offered` is what skips a drifted file, not `UpgradeMerge`, and make the Mermaid branch labels clearer.