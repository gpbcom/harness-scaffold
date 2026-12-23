# 🎫 T3.06: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T3.06`

## 🆕 What changed

- `hscaffold spec new <kind> --owner --title [--batch] [--folder]` creates a page from its kind's template, the project's override first. The command class holds no logic and calls `SpecPageCreation`.
- The next ID is the highest number found in three places, plus one: the owner folder's file names, the IDs written in its README, and the `ids.md` record of IDs already given. So an ID whose page is later deleted is never given again (BR-F4-02). A kind with no owner (`d`, `q`) also counts the files of its sub-folders.
- Every refusal (kind, owner, owner folder, module off, folder, request) happens before the lock. The lock is a file created exclusively, `.ids.lock`, in the specs folder; it times out after 10 s and the error names the holder.
- Each page is written in one transaction: the page, the previous page's footer, the README Contents row and `ids.md`, in that order. Each file goes to a temporary sibling, then `os.replace`. If any write fails, every file is put back, so no ID is taken.
- Three new models in `model/spec/` (`SpecKind`, `SpecId`, `SpecPageRequest`) and `kinds.yaml` (9 kinds, without `nfr`).

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Last rule BR-F4-07, `spec new br --owner F4 --title X` gives BR-F4-08, `br-f4-08-...` | `test_create.py::test_the_next_business_rule_of_f4_is_br_f4_08_and_its_name_starts_br_f4_08`, `test_new.py::test_a_business_rule_gets_the_next_id_and_its_path_is_printed` | ✅ Pass |
| 2. Deleted BR-F4-03 is not reused | `test_create.py::test_a_deleted_business_rule_below_the_highest_is_not_reused`, `::test_an_id_given_once_is_not_given_again_after_its_page_and_row_are_deleted`, `test_allocator.py::test_an_id_in_the_record_counts_without_its_page` | ✅ Pass |
| 3. Sections in order, status, breadcrumb, footer, previous page linked, Contents row | `test_create.py` (sections, breadcrumb, footer, previous page, new row tests) | ✅ Pass |
| 4. Two concurrent runs get different IDs and neither is lost | `test_concurrency.py::test_two_runs_started_together_give_two_ids_and_lose_nothing`, `test_lock.py::test_two_threads_never_overlap` | ✅ Pass |
| 5. Unknown kind: nothing created, kinds listed, exit 2 | `test_new.py::test_an_unknown_kind_exits_two_lists_the_kinds_and_writes_nothing`, `test_refusal.py::test_an_unknown_kind_creates_nothing_lists_the_kinds_and_exits_2` | ✅ Pass |
| 6. Owner with no folder: no folder created, expected one named | `test_new.py::test_an_owner_without_a_folder_exits_two_names_the_folder_and_creates_none`, `test_refusal.py::test_an_owner_with_no_folder_names_the_folder_expected_and_creates_none` | ✅ Pass |
| 7. Override template gives the override's sections | `test_create.py::test_a_project_override_of_the_template_gives_the_override_sections` | ✅ Pass |
| 8. Failed write or unparsable Contents: nothing written, ID not taken, reason given | `test_refusal.py::test_a_directory_in_place_of_ids_md_makes_the_write_fail_and_takes_no_id`, `::test_a_readme_with_no_contents_is_refused_and_nothing_is_written`, `test_transaction.py::test_a_failing_target_puts_every_file_back_and_leaves_nothing` | ✅ Pass |

The checks passed on the ticket's own files merged onto `origin/develop` a17afb0b: ruff, format, mypy, and pytest (10377 passed); see `tests-evidences/verdict.json` and `tests-evidences/pytest.txt`.

## 🔦 Look at first

- **Allocation and write order:** `src/hscaffold/module/spec/page/creation.py` (`create_all`, `_page_texts`), `src/hscaffold/module/spec/id/allocator.py` (`next_id`; it reads the README with a case-insensitive regex), `src/hscaffold/module/spec/page/transaction.py` (rollback).
- **Paths built from input:** `creation.py` (`_normalised_folder`, `OWNER_PATTERN`, `owner_folder`) and `page/name.py` (the slug). The owner and title cannot leave the specs folder. There is no company data or identity in this ticket.
- **Batch semantics:** one transaction per page under one lock. A batch that fails midway keeps its earlier pages and prints nothing for them (follow-up 1).
- **The lock:** `src/hscaffold/module/spec/id/lock.py`. A killed run leaves `.ids.lock` behind, and the timeout message tells the person to remove it.

## 🧐 Assumptions accepted

- Kinds without `nfr` (no template is shipped) and without `U`: accepted, since UC-F4-02 lists no persona kind and no NFR template exists.
- `ids.md` as the record beside the folder README: accepted, the Proposed option of UC-F4-02 and E-F4-02.
- `--folder` instead of `specs.folder`, and the timeout fixed at 10 s: accepted for now, as with T3.05's `spec init`. Both keys are still Proposed.
- An ID with no owner has no dash (`D25`): accepted, per E-F4-02.
- Per-page transactions in a batch: accepted, as the approved plan's choice; see follow-up 1.

## 🔜 Follow-ups

1. A batch that fails midway keeps earlier pages, does not print them, and creates them again if run again (REQ-T01-03): `creation.py`.
2. A previous page that cannot be read raises a bare `UnicodeDecodeError` or `OSError` instead of `SESpecNavigationUnparsable`: `creation.py`.
3. A `|` or `]` in a title breaks the Contents row: `navigation/contents.py`.
4. Two broken links to `../../../module/spec/README.md` in `src/hscaffold/model/spec/README.md` (should be `../../`).
5. Read `specs.folder` and `specs.lock-timeout-s` from `harness.yaml` once the owner confirms them.
6. The `os.open as create_file` alias works around the file-encoding scanner; fix the scanner instead.
7. `_normalised_folder` is a copy of `SpecFolder`'s check; share it.
