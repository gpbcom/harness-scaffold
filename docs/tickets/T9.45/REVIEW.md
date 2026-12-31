## Review T9.45, round 2 (confirm fixes)

**Verdict:** approve. Both previous blocking findings are resolved, and the fix diff introduces no new blocking defect.

### What changed in this round
- `ThreeWayPackMerge.settle` now writes an extension that resolves on the newer base to the same items the merge preview showed. A change that no longer applies is left out whatever the answer, with a WARNING log. A kept `add` of a key the newer base now holds becomes a `replace`.
- `merge` no longer silently replaces a base item that may not be replaced: an `add` of a key the newer base holds is applied as a `replace` only where the policy allows `replace` and the key is not protected. Otherwise it is left to the base.
- The managed README's two bullets were reworded. They now say what the code does (`workflow explain` shows each step's origin, extension by default, `--copy` stays possible, D47).

### Acceptance criteria
Unchanged from round 1, except criterion 6 (REQ-T06-26, BR-F3-10), which now passes. Evidence:
- `tests/engine/managed/layer/merge/test_merge.py`: `test_keeping_the_extension_on_a_removed_item_drops_its_change` (change, append, replace, remove, off), `test_keeping_an_item_added_after_a_removed_one_drops_it`, `test_keeping_an_item_both_added_replaces_the_one_of_the_base`, `test_an_item_both_added_alike_is_left_to_the_base`, `test_an_item_both_added_that_may_not_be_replaced_is_left_to_the_base`, `test_keeping_an_append_drops_the_text_the_base_no_longer_holds`.
- Full flow: `tests/module/lifecycle/workflow/update/update/extension/test_overlap.py::test_keeping_the_extension_on_a_removed_step_writes_a_pack_that_still_resolves`.
- `docs/tickets/T9.45/tests-evidences/pytest.txt`: 56033 passed. `verdict.json`: passed.

### Look at first
- `src/hscaffold/engine/managed/layer/merge/merge.py:162-182` (`_lost`): the rule that decides which kept changes get dropped. Check the `add` case: it is dropped when the merged fields differ from the change, or when the offered fields already equal it.
- `merge.py:143-145`: an `add` of a key the newer base holds now respects the `replace` permission and `protected`. This is safer than the round-1 behaviour, which replaced the base item outright.
- There is no company-data or secret path in this diff.

### Assumptions accepted
- A change whose target the newer base removed is dropped whatever the answer. This is the conservative choice, and it keeps the written file equal to the preview.

### Follow-ups
- The person is still asked about overlaps whose answer has no effect, because the change no longer applies. Show them as information, or skip the question.
- The rule that turns an `add` into a `replace` is written in two places (`_applicable`, `_replacing`). Share it.
