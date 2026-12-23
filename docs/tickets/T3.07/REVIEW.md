# 🎫 T3.07: Review note

**Verdict:** ✅ Approved (round 2, fixes confirmed) · **Branch:** `feature/tickets`, uncommitted

This round checked only the three blocking findings of round 1 and the diff that fixes them. All three are resolved, and the fixes introduce no blocking defect. The recorded checks pass on the ticket merged onto `origin/develop` (14191 tests passed, 16 skipped). I read the code and the evidence, and ran no test myself.

## 🆕 What changed

- `hscaffold spec check` runs five structural checks on every specification page: sections, IDs, links, navigation and flowcharts.
- It prints one line per finding with its page, line, check and message, and nothing on a clean tree. It exits 0, 1 or 2.
- Fixed this round: an empty page is now reported at line 1. Before, it stopped the whole run on an internal error.
- Fixed this round: a title must hold the exact ID of its file name, so `D12` no longer passes for `D1`.
- Fixed this round: the README now agrees with the code on blank sections, skipped code and the number of known findings.

## ☑️ Acceptance criteria

The results rest on the named tests, which are part of the passing run in `tests-evidences/pytest.txt`. Unless another file is given, they are in `tests/module/spec/check/test_check.py`.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Given a tree that keeps its templates, the check prints nothing and exits 0 | `test_a_tree_whose_pages_keep_their_template_prints_nothing_and_exits_0` | ✅ Pass |
| 2. Given a blank section, it exits 1 and names the page and the line | `test_a_blank_section_exits_1_and_names_the_page_and_the_line_of_its_heading` | ✅ Pass |
| 3. Given two pages with the same ID, it reports both files | `test_two_pages_with_the_same_id_are_both_reported`; `test_a_title_that_holds_a_longer_id_is_reported` in `structure/test_id.py` | ✅ Pass |
| 4. Given a cited ID that no page holds, it reports the line and the ID | `test_a_cited_id_that_no_page_holds_is_reported_with_its_line` | ✅ Pass |
| 5. Given a missing file and a missing anchor, it reports both and fetches no remote link | `test_a_link_to_a_missing_file_and_a_link_to_a_missing_anchor_are_both_reported`, `test_a_remote_link_is_not_fetched_and_is_not_reported` | ✅ Pass |
| 6. Given no breadcrumb, no footer or no Contents entry, it reports the page or the folder README | `test_a_page_with_no_breadcrumb_is_reported`, `test_a_page_with_no_footer_is_reported`, `test_an_empty_page_exits_1_and_is_reported_by_its_path`, `test_a_page_absent_from_the_contents_of_its_folder_is_reported_on_the_readme` | ✅ Pass |
| 7. Given a missing or empty diagram, it reports it under flowcharts | `test_a_use_case_with_a_missing_or_empty_diagram_is_reported_under_flowcharts` | ✅ Pass |
| 8. Given a folder that does not exist, it names `specs.folder` and exits 2 | `test_a_folder_that_does_not_exist_is_refused_with_exit_code_2_and_names_specs_folder` | ✅ Pass |
| 9. Given this repository's `docs/specs/`, every finding is fixed or listed | `test_every_finding_of_the_repository_is_listed` in `repository/test_repository.py` | ✅ Pass, all listed and none fixed |

## 🔦 Look at first

- **What counts as a page's ID:** the title match, the duplicates and the citations. `src/hscaffold/module/spec/check/structure/id.py`, with the ID boundaries in `src/hscaffold/module/spec/check/tree/tree.py`.
- **The known findings:** 122 entries accept today's defects in `docs/specs/`. A later edit that adds an unlisted finding fails the test. `tests/module/spec/check/repository/known-findings.yaml`.
- **The speed test:** it fails at 15 seconds, not 10, because the Measure of NFR-PERF-03 allows 50 percent above the budget. `tests/module/spec/check/test_speed.py`.
- **Identity, permissions and company data:** the round 2 fixes touch none of them.

## 🧐 Assumptions accepted

- The command name, the exit codes and the 10 second budget are Proposed: accepted as the specifications write them, for the owner to confirm.
- The options `--path`, `--changed --base`, `--format json`, `--summary` and `specs.checks` are not delivered: accepted, as they are Proposed and not in the roadmap row. The JSON criterion of UC-F4-03 stays open.
- `--folder` is added: accepted, as `spec init` and `spec new` already take it.
- The findings on `docs/specs/` are listed and not fixed: accepted, as criterion 9 allows either.
- Every page but a README needs an ID in its file name: accepted as the literal reading of BR-F4-01. The vision and roadmap pages that have none are therefore listed.

## 🔜 Follow-ups

Those of this round only. The follow-ups of round 1 were not part of this brief.

- Wrap lines 438 and 439 of `src/hscaffold/module/spec/README.md` at 120 characters.
- Simplify `in [item for item in found]` to `in found` in `tests/module/spec/check/structure/test_navigation.py`, line 106.
