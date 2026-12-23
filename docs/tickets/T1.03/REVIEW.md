# 🎫 T1.03: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- An override saved with a UTF-8 byte order mark now works like one without it. An extend header on line 1 is recognised, and a replace override's content no longer contains the BOM (REQ-T07-05).
- The `managed/` README now says how an override is really read: strict UTF-8 on the raw bytes, a failure raised as `SEOverrideInvalid`, and line ends and the BOM normalised by the merge.
- The `models/managed/` class diagram no longer claims that `OverrideReport` aggregates `Override` models.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. An override replaces the generated content, or extends it when asked (now with a BOM too) | tests-evidences/pytest.txt; `test_a_bom_before_the_header_still_gives_extend`, `test_a_file_starting_with_a_bom_is_read_without_it` | ✅ Pass |
| 2. The merged file is rewritten and the override file stays byte-identical | tests-evidences/pytest.txt (unchanged since round 1) | ✅ Pass |
| 3. An override outside the folder, not UTF-8, or with an invalid structured result is skipped and named | tests-evidences/pytest.txt (unchanged since round 1) | ✅ Pass |
| 4. An orphan override is kept and listed | tests-evidences/pytest.txt (unchanged since round 1) | ✅ Pass |
| 5. A deleted override gives the plain template again | tests-evidences/pytest.txt (unchanged since round 1) | ✅ Pass |

ruff check, ruff format, mypy (401 files) and pytest (2241 passed, 10 skipped) all pass on the ticket's own files, on top of origin/develop be37b72.

## 🔦 Look at first

- The BOM removal in `OverrideMerge.parse`, line 278: `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/managed/overrides/merges/override_merge.py`. The character there is invisible in most editors. It is U+FEFF (bytes EF BB BF).
- No identity, permission or company-data path is touched. The engine has none.

## 🧐 Assumptions accepted

- K06, reading strict UTF-8 without TextFile: accepted. BOM and line-end handling now happen together in `parse()`, which meets REQ-T07-05.

## 🔜 Follow-ups

- Write the BOM as `"﻿"` instead of a literal invisible character, and document the normalisation under `Notes:` of `parse()`.
- Add a full-generation test with a BOM-prefixed JSON replace override.
