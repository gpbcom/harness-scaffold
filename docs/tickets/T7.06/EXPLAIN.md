# 🎫 T7.06: Review and confirmation of the proposed rules

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- After the scan, `adopt` merges rules that say the same thing into one rule with all its sources, and flags rules that disagree on one setting as a conflict.
- In a terminal, the maintainer confirms, edits or rejects each proposed rule. Every choice is saved at once, so an interrupted review resumes.
- Without a terminal, nothing is asked. Saved decisions are read, undecided rules stay proposed and out, and a line says how many wait.
- A summary the maintainer refuses keeps the review file and ends the run with the cancelled exit code.

## 🏗️ How it works

1. **Merge step:** [`MergeStep.perform`](../../../src/hscaffold/module/adoption/merge/step/step.py#L51) calls the merge on the scanned rules. [`RuleMerge.merge`](../../../src/hscaffold/module/adoption/review/merge/merge.py#L167) normalises each statement, finds conflicts (same tool and setting, different statement), groups equal statements and builds one rule per group with every source and enforcer.
2. **Review step:** [`ReviewStep.perform`](../../../src/hscaffold/module/adoption/review/step/step.py#L53) hands the rules to `RuleReview`, keeps only the accepted ones in the state and sets the exit code (`CANCELLED` or `SUCCESS`).
3. **Dispatch:** [`RuleReview.review`](../../../src/hscaffold/module/adoption/review/review.py#L142) shows the empty line when there is no rule, reads the saved decisions through `ReviewFile`, then goes to the unattended or the interactive branch by asking the console probe.
4. **Reading the file:** [`ReviewFile.read`](../../../src/hscaffold/module/adoption/review/file/file.py#L249) composes the YAML nodes to know each line, builds each [`ReviewDecision`](../../../src/hscaffold/module/adoption/review/file/file.py#L195), and maps a model error to the key at fault through [`FIELD_BY_ERROR`](../../../src/hscaffold/module/adoption/review/file/file.py#L53), so the error names the field and the line. It never writes while reading.
5. **Applying decisions:** [`ReviewLedger.apply`](../../../src/hscaffold/module/adoption/review/ledger/ledger.py#L125) turns a decision into a rule status, but only when the saved statement still matches the extracted one. [`accepted`](../../../src/hscaffold/module/adoption/review/ledger/ledger.py#L202) keeps confirmed or edited rules not held by an unresolved conflict, and [`waiting`](../../../src/hscaffold/module/adoption/review/ledger/ledger.py#L218) counts the rest.
6. **Unattended branch:** [`_unattended`](../../../src/hscaffold/module/adoption/review/review.py#L74) asks nothing, writes nothing, warns about unresolved conflicts and prints how many rules wait.
7. **Interactive branch:** [`_interactive`](../../../src/hscaffold/module/adoption/review/review.py#L111) shows the rules with [`ReviewView.show`](../../../src/hscaffold/module/adoption/review/view/view.py#L283) (groups by source, `(Proposed)`, `[unenforced]`, enforcers in words), then runs [`ReviewInteraction.ask`](../../../src/hscaffold/module/adoption/review/interaction/interaction.py#L172).
8. **Asking:** `ask` walks the undecided rules, then loops on unresolved conflicts until one rule of each pair is rejected. [`_ask_rule`](../../../src/hscaffold/module/adoption/review/interaction/interaction.py#L129) handles the keys c, e, r, a, d, n, s, q. An edit goes through [`StatementPrompt._parse`](../../../src/hscaffold/module/adoption/review/interaction/statement.py#L57), which refuses an empty or too long text, or one holding a secret, and says what is allowed. Each decision is saved at once by `_save`.
9. **Saving:** [`ReviewFile.write`](../../../src/hscaffold/module/adoption/review/file/file.py#L274) dumps the decisions sorted by id to a temporary file in the same folder, then `os.replace` swaps it in, so a failed write leaves the old file.
10. **Summary and exit:** [`_cancelled`](../../../src/hscaffold/module/adoption/review/review.py#L96) is taken when the person refuses the summary: the file is kept, the outcome is marked cancelled and the step sets exit code 130.
11. **Models:** [`ReviewDecision`](../../../src/hscaffold/model/module/adoption/review/decision/decision.py#L22) refers to a rule by id and its extracted statement, and [`validate_decision`](../../../src/hscaffold/model/module/adoption/review/decision/decision.py#L173) requires an edited statement exactly when the status is edited. [`ReviewOutcome`](../../../src/hscaffold/model/module/adoption/review/outcome/outcome.py#L20) checks in [`validate_outcome`](../../../src/hscaffold/model/module/adoption/review/outcome/outcome.py#L133) that every accepted rule is among the rules.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/model/module/adoption/.graphify/graph.svg`](../../../src/hscaffold/model/module/adoption/.graphify/graph.svg) | Modified | 🔄 generated | +7202 | −5298 |
| [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md) | Modified | [14-15](../../../src/hscaffold/model/module/adoption/README.md#L14), [22-25](../../../src/hscaffold/model/module/adoption/README.md#L22), [49-51](../../../src/hscaffold/model/module/adoption/README.md#L49), [62-65](../../../src/hscaffold/model/module/adoption/README.md#L62), [71](../../../src/hscaffold/model/module/adoption/README.md#L71), [84-85](../../../src/hscaffold/model/module/adoption/README.md#L84), [89-95](../../../src/hscaffold/model/module/adoption/README.md#L89), [131-161](../../../src/hscaffold/model/module/adoption/README.md#L131), [219-220](../../../src/hscaffold/model/module/adoption/README.md#L219), [242-251](../../../src/hscaffold/model/module/adoption/README.md#L242), [255](../../../src/hscaffold/model/module/adoption/README.md#L255), [258](../../../src/hscaffold/model/module/adoption/README.md#L258), [261](../../../src/hscaffold/model/module/adoption/README.md#L261), [266](../../../src/hscaffold/model/module/adoption/README.md#L266), [274-275](../../../src/hscaffold/model/module/adoption/README.md#L274), [286-294](../../../src/hscaffold/model/module/adoption/README.md#L286), [328](../../../src/hscaffold/model/module/adoption/README.md#L328), [332-333](../../../src/hscaffold/model/module/adoption/README.md#L332) | +84 | −17 |
| [`src/hscaffold/model/module/adoption/review/__init__.py`](../../../src/hscaffold/model/module/adoption/review/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/review/decision/__init__.py`](../../../src/hscaffold/model/module/adoption/review/decision/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/review/decision/decision.py`](../../../src/hscaffold/model/module/adoption/review/decision/decision.py) | Added | [1-193](../../../src/hscaffold/model/module/adoption/review/decision/decision.py#L1) | +193 | −0 |
| [`src/hscaffold/model/module/adoption/review/decision/enums.py`](../../../src/hscaffold/model/module/adoption/review/decision/enums.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/review/decision/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/review/decision/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/review/decision/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/review/decision/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/review/decision/exception/review_decision_exceptions.py`](../../../src/hscaffold/model/module/adoption/review/decision/exception/review_decision_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/adoption/review/decision/exception/review_decision_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/adoption/review/enums.py`](../../../src/hscaffold/model/module/adoption/review/enums.py) | Added | [1-46](../../../src/hscaffold/model/module/adoption/review/enums.py#L1) | +46 | −0 |
| [`src/hscaffold/model/module/adoption/review/outcome/__init__.py`](../../../src/hscaffold/model/module/adoption/review/outcome/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/review/outcome/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/review/outcome/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/adoption/review/outcome/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/adoption/review/outcome/exception/review_outcome_exceptions.py`](../../../src/hscaffold/model/module/adoption/review/outcome/exception/review_outcome_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/adoption/review/outcome/exception/review_outcome_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/adoption/review/outcome/outcome.py`](../../../src/hscaffold/model/module/adoption/review/outcome/outcome.py) | Added | [1-154](../../../src/hscaffold/model/module/adoption/review/outcome/outcome.py#L1) | +154 | −0 |
| [`src/hscaffold/module/adoption/.graphify/graph.svg`](../../../src/hscaffold/module/adoption/.graphify/graph.svg) | Modified | 🔄 generated | +11356 | −5520 |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | Modified | [7](../../../src/hscaffold/module/adoption/README.md#L7), [14-17](../../../src/hscaffold/module/adoption/README.md#L14), [21-26](../../../src/hscaffold/module/adoption/README.md#L21), [48-51](../../../src/hscaffold/module/adoption/README.md#L48), [61](../../../src/hscaffold/module/adoption/README.md#L61), [66](../../../src/hscaffold/module/adoption/README.md#L66), [83-84](../../../src/hscaffold/module/adoption/README.md#L83), [101-102](../../../src/hscaffold/module/adoption/README.md#L101), [110](../../../src/hscaffold/module/adoption/README.md#L110), [112-114](../../../src/hscaffold/module/adoption/README.md#L112), [117](../../../src/hscaffold/module/adoption/README.md#L117), [124-125](../../../src/hscaffold/module/adoption/README.md#L124), [136-142](../../../src/hscaffold/module/adoption/README.md#L136), [154-155](../../../src/hscaffold/module/adoption/README.md#L154), [162-192](../../../src/hscaffold/module/adoption/README.md#L162), [221-225](../../../src/hscaffold/module/adoption/README.md#L221), [227-228](../../../src/hscaffold/module/adoption/README.md#L227), [244](../../../src/hscaffold/module/adoption/README.md#L244), [250-252](../../../src/hscaffold/module/adoption/README.md#L250), [264-274](../../../src/hscaffold/module/adoption/README.md#L264) … and 3 more | +97 | −44 |
| [`src/hscaffold/module/adoption/merge/__init__.py`](../../../src/hscaffold/module/adoption/merge/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/merge/step/__init__.py`](../../../src/hscaffold/module/adoption/merge/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/merge/step/step.py`](../../../src/hscaffold/module/adoption/merge/step/step.py) | Added | [1-55](../../../src/hscaffold/module/adoption/merge/step/step.py#L1) | +55 | −0 |
| [`src/hscaffold/module/adoption/review/__init__.py`](../../../src/hscaffold/module/adoption/review/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/review/exception/__init__.py`](../../../src/hscaffold/module/adoption/review/exception/__init__.py) | Added | [1-8](../../../src/hscaffold/module/adoption/review/exception/__init__.py#L1) | +8 | −0 |
| [`src/hscaffold/module/adoption/review/exception/review_errors.py`](../../../src/hscaffold/module/adoption/review/exception/review_errors.py) | Added | [1-28](../../../src/hscaffold/module/adoption/review/exception/review_errors.py#L1) | +28 | −0 |
| [`src/hscaffold/module/adoption/review/file/__init__.py`](../../../src/hscaffold/module/adoption/review/file/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/review/file/file.py`](../../../src/hscaffold/module/adoption/review/file/file.py) | Added | [1-301](../../../src/hscaffold/module/adoption/review/file/file.py#L1) | +301 | −0 |
| [`src/hscaffold/module/adoption/review/interaction/__init__.py`](../../../src/hscaffold/module/adoption/review/interaction/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/review/interaction/interaction.py`](../../../src/hscaffold/module/adoption/review/interaction/interaction.py) | Added | [1-203](../../../src/hscaffold/module/adoption/review/interaction/interaction.py#L1) | +203 | −0 |
| [`src/hscaffold/module/adoption/review/interaction/statement.py`](../../../src/hscaffold/module/adoption/review/interaction/statement.py) | Added | [1-79](../../../src/hscaffold/module/adoption/review/interaction/statement.py#L1) | +79 | −0 |
| [`src/hscaffold/module/adoption/review/ledger/__init__.py`](../../../src/hscaffold/module/adoption/review/ledger/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/review/ledger/ledger.py`](../../../src/hscaffold/module/adoption/review/ledger/ledger.py) | Added | [1-231](../../../src/hscaffold/module/adoption/review/ledger/ledger.py#L1) | +231 | −0 |
| [`src/hscaffold/module/adoption/review/merge/__init__.py`](../../../src/hscaffold/module/adoption/review/merge/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/review/merge/merge.py`](../../../src/hscaffold/module/adoption/review/merge/merge.py) | Added | [1-188](../../../src/hscaffold/module/adoption/review/merge/merge.py#L1) | +188 | −0 |
| [`src/hscaffold/module/adoption/review/review.py`](../../../src/hscaffold/module/adoption/review/review.py) | Added | [1-161](../../../src/hscaffold/module/adoption/review/review.py#L1) | +161 | −0 |
| [`src/hscaffold/module/adoption/review/step/__init__.py`](../../../src/hscaffold/module/adoption/review/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/review/step/step.py`](../../../src/hscaffold/module/adoption/review/step/step.py) | Added | [1-62](../../../src/hscaffold/module/adoption/review/step/step.py#L1) | +62 | −0 |
| [`src/hscaffold/module/adoption/review/view/__init__.py`](../../../src/hscaffold/module/adoption/review/view/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/review/view/view.py`](../../../src/hscaffold/module/adoption/review/view/view.py) | Added | [1-338](../../../src/hscaffold/module/adoption/review/view/view.py#L1) | +338 | −0 |
| [`tests/model/module/adoption/review/decision/test_decision.py`](../../../tests/model/module/adoption/review/decision/test_decision.py) | Added | [1-205](../../../tests/model/module/adoption/review/decision/test_decision.py#L1) | +205 | −0 |
| [`tests/model/module/adoption/review/decision/test_enums.py`](../../../tests/model/module/adoption/review/decision/test_enums.py) | Added | [1-31](../../../tests/model/module/adoption/review/decision/test_enums.py#L1) | +31 | −0 |
| [`tests/model/module/adoption/review/outcome/test_outcome.py`](../../../tests/model/module/adoption/review/outcome/test_outcome.py) | Added | [1-147](../../../tests/model/module/adoption/review/outcome/test_outcome.py#L1) | +147 | −0 |
| [`tests/model/module/adoption/review/test_enums.py`](../../../tests/model/module/adoption/review/test_enums.py) | Added | [1-32](../../../tests/model/module/adoption/review/test_enums.py#L1) | +32 | −0 |
| [`tests/module/adoption/merge/step/test_step.py`](../../../tests/module/adoption/merge/step/test_step.py) | Added | [1-49](../../../tests/module/adoption/merge/step/test_step.py#L1) | +49 | −0 |
| [`tests/module/adoption/review/exception/test_review_errors.py`](../../../tests/module/adoption/review/exception/test_review_errors.py) | Added | [1-42](../../../tests/module/adoption/review/exception/test_review_errors.py#L1) | +42 | −0 |
| [`tests/module/adoption/review/file/test_file.py`](../../../tests/module/adoption/review/file/test_file.py) | Added | [1-168](../../../tests/module/adoption/review/file/test_file.py#L1) | +168 | −0 |
| [`tests/module/adoption/review/interaction/test_interaction.py`](../../../tests/module/adoption/review/interaction/test_interaction.py) | Added | [1-197](../../../tests/module/adoption/review/interaction/test_interaction.py#L1) | +197 | −0 |
| [`tests/module/adoption/review/interaction/test_statement.py`](../../../tests/module/adoption/review/interaction/test_statement.py) | Added | [1-51](../../../tests/module/adoption/review/interaction/test_statement.py#L1) | +51 | −0 |
| [`tests/module/adoption/review/ledger/test_ledger.py`](../../../tests/module/adoption/review/ledger/test_ledger.py) | Added | [1-247](../../../tests/module/adoption/review/ledger/test_ledger.py#L1) | +247 | −0 |
| [`tests/module/adoption/review/merge/test_merge.py`](../../../tests/module/adoption/review/merge/test_merge.py) | Added | [1-201](../../../tests/module/adoption/review/merge/test_merge.py#L1) | +201 | −0 |
| [`tests/module/adoption/review/review/helpers.py`](../../../tests/module/adoption/review/review/helpers.py) | Added | [1-77](../../../tests/module/adoption/review/review/helpers.py#L1) | +77 | −0 |
| [`tests/module/adoption/review/review/test_interactive.py`](../../../tests/module/adoption/review/review/test_interactive.py) | Added | [1-105](../../../tests/module/adoption/review/review/test_interactive.py#L1) | +105 | −0 |
| [`tests/module/adoption/review/review/test_resume.py`](../../../tests/module/adoption/review/review/test_resume.py) | Added | [1-49](../../../tests/module/adoption/review/review/test_resume.py#L1) | +49 | −0 |
| [`tests/module/adoption/review/review/test_unattended.py`](../../../tests/module/adoption/review/review/test_unattended.py) | Added | [1-80](../../../tests/module/adoption/review/review/test_unattended.py#L1) | +80 | −0 |
| [`tests/module/adoption/review/step/test_step.py`](../../../tests/module/adoption/review/step/test_step.py) | Added | [1-140](../../../tests/module/adoption/review/step/test_step.py#L1) | +140 | −0 |
| [`tests/module/adoption/review/view/test_view.py`](../../../tests/module/adoption/review/view/test_view.py) | Added | [1-334](../../../tests/module/adoption/review/view/test_view.py#L1) | +334 | −0 |
| **52 files** | | | **+23046** | **−10879** |
<!-- /changes -->

- [`src/hscaffold/model/module/adoption/review/`](../../../src/hscaffold/model/module/adoption/review/enums.py): the `ReviewDecision` and `ReviewOutcome` models, their enums (`DecisionStatus`, `ReviewAction`, `ReviewGroup`) and their `SE` exceptions. Each bad value raises its own exception.
- [`src/hscaffold/module/adoption/merge/step/step.py`](../../../src/hscaffold/module/adoption/merge/step/step.py): the MERGE step of the adopt flow.
- [`src/hscaffold/module/adoption/review/merge/merge.py`](../../../src/hscaffold/module/adoption/review/merge/merge.py): the rule merge and the conflict flags (BR-F2-05).
- [`src/hscaffold/module/adoption/review/ledger/ledger.py`](../../../src/hscaffold/module/adoption/review/ledger/ledger.py): applies decisions, finds unresolved conflicts, lists accepted rules and counts waiting ones.
- [`src/hscaffold/module/adoption/review/file/file.py`](../../../src/hscaffold/module/adoption/review/file/file.py): reads and atomically writes `review.yaml`, with the line of each error.
- [`src/hscaffold/module/adoption/review/view/view.py`](../../../src/hscaffold/module/adoption/review/view/view.py): the screen of S-F2-02 as words and markers, the help line and the summary.
- [`src/hscaffold/module/adoption/review/interaction/`](../../../src/hscaffold/module/adoption/review/interaction/interaction.py): the key loop and the statement prompt.
- [`src/hscaffold/module/adoption/review/review.py`](../../../src/hscaffold/module/adoption/review/review.py), [`step/step.py`](../../../src/hscaffold/module/adoption/review/step/step.py) and [`exception/review_errors.py`](../../../src/hscaffold/module/adoption/review/exception/review_errors.py): the entry point, the REVIEW step and the file errors.
- [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) and [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md): the READMEs and diagrams describe the two new steps and models (TKT-29), with their regenerated graphs.
- [`tests/module/adoption/review/`](../../../tests/module/adoption/review/review/helpers.py), [`tests/module/adoption/merge/`](../../../tests/module/adoption/merge/step/test_step.py) and [`tests/model/module/adoption/review/`](../../../tests/model/module/adoption/review/outcome/test_outcome.py): real files and a real console, no mocks.

## 🧪 How to test it

```bash
uv run pytest tests/module/adoption/review tests/module/adoption/merge tests/model/module/adoption/review -n 2
uv run pytest tests/convention -n 2
```

The first runs the ten acceptance criteria. The second checks the repository's conventions.

## 🧾 Evidence

- [Pytest](tests-evidences/pytest.txt): the full suite passes (24541 tests).
- [Ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Mypy](tests-evidences/mypy.txt): clean.
- [Verdict](tests-evidences/verdict.json): every gate passed.
- [Onto develop](tests-evidences/onto-develop.txt): the work merges onto `origin/develop`.

## 🧐 Assumptions accepted

- K01, K07: the input key is `waiting-items` (kebab-case, D38) and the field is `waiting_items`.
- K08, K15: an ImportError in tests written first, before their wave lands, is expected (L-37).
- K09: a rules or accepted item must be a dict or an `ExtractedRule`, and the member wording of the docstrings is the agent's own.
- K11: an empty review.yaml is refused. A model error is located at the line of its key, falling back to the entry's line, and its cause is prefixed with the line (UC-F2-06 error flow 2, AC 9).
- K12: a conflict pair counts as resolved once one rule is REJECTED and the other is decided. A pair naming an absent rule, or the rule itself, is not a pair. `decided_by` is left unchanged.
- K13: a conflict naming an unknown rule is skipped with a WARNING. The details lines use the agent's own wording, and any other status counts as waiting.
- K13, K14: `conflict_line` accepts ids, which gives "unknown" citations in the conflict round.
- K05, K13: the confirmed and edited marker is `(x)` because `[x]` is Theme's FAILED marker.
- K14: in a conflict round, `s` acts like `n`, and a rule is asked about only while its pair is still unresolved.
- K16: the step's `__init__.py` is copied from MergeStep's package.
- K17: the README describes the code as it stands now. The review shows nothing until T7.02 to T7.05 land, and BR-F2-03 is partly built.
- TICKET.md: nothing is installed in non-interactive mode, a cancelled run exits with 130, only the confirm-by-group bulk action is built, and there is no merge or split by hand.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/adoption/review/interaction/interaction.py`](../../../src/hscaffold/module/adoption/review/interaction/interaction.py), [`src/hscaffold/module/adoption/review/view/view.py`](../../../src/hscaffold/module/adoption/review/view/view.py), [`tests/module/adoption/review/interaction/test_interaction.py`](../../../tests/module/adoption/review/interaction/test_interaction.py) | The conflict-round warning is built from bare ids, so it shows "(unknown)". Map the ids to the rules as `RuleReview._unattended` does, pass the rules, narrow `conflict_line` to `ExtractedRule`, drop UNKNOWN and make the test expect the citations. |
| [`src/hscaffold/module/adoption/review/view/view.py`](../../../src/hscaffold/module/adoption/review/view/view.py), [`tests/module/adoption/review/view/test_view.py`](../../../tests/module/adoption/review/view/test_view.py), [`docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md`](../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md) | S-F2-02 shows a confirmed rule as `[x]` but the code shows `(x)`. Record `(x)` in the page, or add a check-box marker that `core/terminal` owns. |
| [`src/hscaffold/module/adoption/flow/flow.py`](../../../src/hscaffold/module/adoption/flow/flow.py), [`src/hscaffold/core/exception/enums.py`](../../../src/hscaffold/core/exception/enums.py) | Ctrl+C prints "Nothing was written" and `ExitCode.CANCELLED` says the same, but review.yaml may hold saved decisions. Reword both. |
| [`src/hscaffold/module/adoption/review/view/view.py`](../../../src/hscaffold/module/adoption/review/view/view.py), [`src/hscaffold/module/adoption/review/review.py`](../../../src/hscaffold/module/adoption/review/review.py) | Until T7.07, the empty-review line and the summary question promise an installation that does not exist. Reword them or note it in the README. |
| [`src/hscaffold/module/adoption/review/merge/merge.py`](../../../src/hscaffold/module/adoption/review/merge/merge.py), [`tests/module/adoption/review/merge/test_merge.py`](../../../tests/module/adoption/review/merge/test_merge.py) | The same setting worded differently is flagged as a false conflict. Look again after T7.02 to T7.04. A value field on the rule, or merging on the enforcer's identity, would avoid it. |
| [`src/hscaffold/module/adoption/review/ledger/ledger.py`](../../../src/hscaffold/module/adoption/review/ledger/ledger.py) | `ReviewLedger.apply` branches on `DecisionStatus` with an if chain. Use `match`/`case`. |
| [`src/hscaffold/module/adoption/review/interaction/statement.py`](../../../src/hscaffold/module/adoption/review/interaction/statement.py) | The three refusal lines hard-code 200. Build them from `ReviewDecision.EDITED_STATEMENT_LENGTH_MAX`. |
| [`src/hscaffold/module/adoption/review/view/view.py`](../../../src/hscaffold/module/adoption/review/view/view.py) | Below 80 columns, only the help line wraps. Split a rule row into a statement line and a citation line as S-F2-02 asks, or leave it to the screen ticket. |
