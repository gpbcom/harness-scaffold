# 🎫 T5.30: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T5.30`

Round 2 (confirm fixes). The one blocking finding from round 1 (TKT-29, container READMEs that described code that no longer matched) is fixed. The fix touched documentation only, and no blocking defect came with it.

The relayed message "I approve what you suggest" was addressed to the coordinator. It was not a task for the reviewer, and nothing was done for it (TKT-19).

## 🆕 What changed

- `module/README.md` now describes nine modules, six of them built. `document/` is in the module table and the Structure tree. The sideways-import table names every place that reuses `DocumentIcons` and `DocumentHeading`: the rule index page, the spec page and index writers and checks, and the ticket opening, plan, question detection and progress. That list matches the 16 files that actually import `hscaffold.module.document`.
- `module/document/README.md` now says correctly that the spec, ticket and rule documents are already wired to the icon list. Only the review notes, timings and efficiency report (T5.09, T5.12) are left to come. It also says the list lives in the engine's shipped `conf/app.yaml`, which a project does not edit.
- `model/README.md` lists `module/document/` among the module data folders, with a link to its README.
- PLAN.md gives the two container READMEs to the doc-writer task.

## ☑️ Acceptance criteria

The fix diff changes no code, so the round-1 results still hold. `tests-evidences/verdict.json` shows the checks passed, and `tests-evidences/pytest.txt` ends with 26368 passed, 30 skipped.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. No heading, state or item without its icon, and no icon in a template or in Python | tests/module/document/template/, tests/module/*/…/test_icon.py | ✅ Pass |
| 2. A bad icon list is refused, with the entry named | tests/model/module/document/catalog/test_catalog.py, tests/model/module/document/icon/test_icon.py | ✅ Pass |
| 3. An icon changed in the list changes in every document | tests/module/document/template/test_change.py | ✅ Pass |
| 4. `spec check` without icons gives the same result as before | tests/module/spec/check/test_icon.py, tests/module/spec/check/structure/page/test_words.py | ✅ Pass |
| 5. Files rendered for the AI tools hold no icon, and their byte size is unchanged | tests/module/document/template/test_plain.py, tests/module/rule/index/test_plain.py | ✅ Pass |
| 6. A state shows the same icon and word in a document and in the terminal | tests/module/document/icon/test_terminal.py | ✅ Pass |
| 7. The specifications home page holds the generated legend | tests/module/spec/folder/test_legend.py, tests/module/document/legend/test_legend.py | ✅ Pass |

## 🔦 Look at first

- The module table row for `document/` (`src/hscaffold/module/README.md`, line 49) is missing one cell, so its columns are shifted. This is a follow-up.
- No identity, permission or company-data path is touched: the fix changes documentation only.

## 🧐 Assumptions accepted

- None new in this round.

## 🔜 Follow-ups

- Add the missing "Commands that call it" cell to the `document/` row of `module/README.md`.
- `readmes.py check` reports four graphs as stale: `src/hscaffold`, `model`, `module` and `module/spec`. Under TKT-29 the refresh at `checks.py`/`finish` redraws them, so this does not hold the merge.
