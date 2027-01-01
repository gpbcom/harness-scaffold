## Review of T9.52, round 2 (confirm fixes)

**Verdict:** Approve. Both blocking findings from round 1 are fixed, and the fix adds no new blocking defect.

### What changed since round 1
- **Control check (BR-F3-11, UC-F3-10 E1, AC4):** an override of a control is now read the way generation reads it (`OverrideFolder.parse`). Only the header written in the target's own comment style counts as extend.
  - A bare `hscaffold-override: extend` first line is now read as replace, so it is refused.
  - An override that `parse` rejects is refused too, with `SEProposeControlError`. The cause is kept, and the log gives only the error type.
  - A three-way override is also refused on a control. This is the conservative choice.
- **README:** the figures section now says that rework rounds and review findings are always "not known". The path check is credited to `OverrideSource`, not `OverrideCheck`.

### Acceptance criteria touched by the fix
| Criterion | Evidence | Result |
| --- | --- | --- |
| AC4: an override that removes a control is refused | `TestOverrideCheck.test_a_control_with_a_bare_header_is_refused`, `test_a_control_extended_passes`, `test_a_control_replaced_is_refused_with_the_control_named` | Pass |
| Checks on the merged tree | `tests-evidences/verdict.json`: ruff, mypy and pytest pass (3248 passed, 1 skipped), along with ticket refs and plan view | Pass |

### What to look at first
- `src/hscaffold/module/lifecycle/override/check/check.py`, `check_controls`. The check and generation now use the same reader, so a proposal can no longer pass review and then replace a hook or settings file at the target.
- `src/hscaffold/module/lifecycle/README.md`, lines 582-584 and the Mermaid block. Each class is now described correctly, but the order of the steps is slightly off (follow-up).

### Assumptions accepted
- A three-way override is refused on a control, because a three-way merge can drop lines of the control.

### Follow-ups
- PLAN.md still describes check_controls as testing whether the text "starts with OverrideFolder.HEADER_TEXT". This plan change needs the person's approval, and the bare-header assumption should be marked as rejected in PROGRESS.md and IMPLEMENTATION.md.
- The README puts the path check in step 1, but `propose.py` runs it after the figures and the locked-key check.
- Record in IMPLEMENTATION.md the decision to refuse three-way overrides on controls.
