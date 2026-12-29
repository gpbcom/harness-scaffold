# 🎫 T9.67: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- `docs/benchmark/index.md` is a page of the site, placed in the navigation after Head-to-head. Its tables, its SVG charts (one light-background file each) and its tool sections are rendered from `benchmark.yaml` and the head-to-head result, between `<!-- benchmark:* -->` markers. Its prose is written by hand.
- The scored set is the ten tools of the 23 December matrix. Codex, GitHub Copilot, Tessl and ECC are profiled but not scored (an approved plan change). Harness-Scaffold is scored as 1.0.0, and a cell that rests on a P0 to P9 ticket is tagged `ships in 1.0.0`.
- `BenchmarkCheck` (tests/layout/documentation/benchmark/) checks every rule of criterion 20: the schema, sources and dates, late sources, the measured rows, stale blocks and charts, sections, the "only" claims, the better fits, private links and the prose. Each rule has one broken fixture that fails once.
- The claim check now builds its pattern from every contender of the data file, 32 tools besides the subject, and keeps BMAD and OpenSpec when there is no data file.
- The previous round's two blocking findings are fixed: the superiority wording in the ambiguity prose, and the false lines in the two READMEs.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Page in nav beside the head-to-head, strict build | `test_site.py::test_the_benchmark_page_and_its_charts_are_built`, `test_the_benchmark_page_is_not_excluded`, tests-evidences/pytest.txt | ✅ Pass |
| 2. Data file in kebab-case; matrix scores the named tools; rendered from data and result | `test_schema.py`, `test_benchmark.py::test_the_matrix_scores_its_nine_contenders`, `test_render.py` | ✅ Pass, with the scored set of the approved plan change (TICKET.md not yet updated: follow-up) |
| 3. Sections in order | `BenchmarkCheck` section rule, `test_content.py::test_each_sub_section_sits_in_its_section` | ✅ Pass |
| 4. Best items name capability, why, nearest contender, evidence; numbers from data | page lines 19 to 47, `HandProse` (no number in hand prose) | ✅ Pass |
| 5. Head-to-head pending, no score | `test_a_stand_in_result_is_shown_as_pending`, `test_a_pending_head_to_head_shows_no_image` | ✅ Pass |
| 6. SVG charts, text alternative, both themes | `test_every_image_of_the_benchmark_page_has_a_text_alternative`, `test_every_chart_reads_on_any_background`, `test_palette.py` | ✅ Pass |
| 7. Call to install | `test_the_call_to_install_shows_the_command_and_the_manual` | ✅ Pass (the video waits for T9.68, an accepted assumption) |
| 8. Contender cells sourced, dated, vendor marked | `CellEvidence` and the source, date and late fixtures | ✅ Pass |
| 9. Engine cells rest on 1.0.0, judgement is 🟡, Coming next | `test_every_engine_cell_rests_on_a_published_page_or_a_roadmap_ticket`, coming-next block | ✅ Pass |
| 10. Measured rows from result, no hand edit, reproduce | `MeasuredRow`, the measure fixture, `test_the_method_states` | ✅ Pass |
| 11. Only-claim check | `OnlyClaim` and the only fixture | ✅ Pass (the earlier paraphrased claim is removed) |
| 12. Claim check over every contender | `test_claim.py` (new data-driven tests), `test_no_page_of_the_repository_claims_to_beat_a_contender` | ✅ Pass |
| 13. Method content | `test_the_method_gives_the_symbols_in_their_order`, `test_the_method_states` | ✅ Pass |
| 14. Better-fit covers each row a contender leads, at most ten lines | `BetterFit` and the fit fixture | ✅ Pass |
| 15. Links, privacy, British English, no em dash | `PrivateLink`, `HandProse`, `test_the_page_and_its_data_hold_no_private_framing`, `test_..._no_em_dash` | ✅ Pass |
| 16. Date, engine version, contender versions | `test_the_header_states_the_date_read_and_the_version_scored`, profiles | ✅ Pass |
| 17. CI check, each broken fixture fails once | `test_a_broken_set_has_exactly_the_problem_of_its_rule` (14 cases), `test_the_published_page_passes`, tests-evidences/verdict.json | ✅ Pass |

## 🔦 Look at first

- **Engine cells scored as 1.0.0.** In `docs/benchmark/benchmark.yaml`, the `harness-scaffold` cells tagged `ships in 1.0.0` include T9.38, T9.39 and T9.42, which are still running. This is your decision, but check that it is the claim you want published.
- **The OpenCode adapter is built** (T5.26 is merged), yet the page calls it not built or still to ship. This is an understatement, recorded as a follow-up.
- **The claim pattern built from the data:** `tests/e2e/benchmark/claim/claim.py`, `contenders()` and `pattern()`. Names are escaped and bounded, but some are common words (`factory`, `pi`).
- **The hand-written prose under "Ambiguity, wording and scale"** (index.md lines 251 to 258) is now true to the cells.
- **No identity, permission or company data isolation code is touched.** No secret appears in the code, the data or the logs.

## 🧐 Assumptions accepted

- **K35, the README tables and rows:** accepted. The rows exist, and the rewritten claim/ row describes the code truly.
- **K35, the duplicated bullet left in place:** accepted. It was there before this ticket.
- **The scored set and the 1.0.0 scoring:** accepted. The person approved both plan changes, and they are the conservative reading of TKT-8.
- **A pending head-to-head, and the video with no link:** accepted, as TICKET.md states.

## 🔜 Follow-ups

- Record the approved scored set in TICKET.md, criterion 2.
- Say the OpenCode adapter is built, in the contexts and in the AI tools cell.
- Replace the 67 "The benchmark of 2026-12-23 gives this score with no note." cells and the legend-only words with sourced words.
- Align the "Sources cited" figure with the sources block, and show names, not ids, in the pending head-to-head table.
- Guard the claim check against contender names that are common words.
- Wording: the navigation bullet of tests/layout/README.md, "stand apart" and "lead to no other tool".
