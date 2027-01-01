# 🎫 T9.69: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- The root README's centred header has one line linking the manual, the demo page and the benchmark (Markdown in the repository). Below it is the screencast GIF, which links the demo page on the site and is marked as coming with 1.0.0 in its `title`. The Documentation section links the manual, the benchmark and the demo, each in the repository and on the site, and the MP4 of the latest release. Every site or release link is marked "coming with the 1.0.0 release". The Quick start's First run now ends with a pointer to the F1 chapter of the manual.
- The site's home page links `demo/index.md`.
- Every release run, dry runs included, now calls the unchanged `demo.yml` (job `demo`). `docs-site.yml` gains a `video` input, false by default, that copies the rendered MP4 and the captions into `docs/demo/` before the build. `publish-release` uploads the MP4 and the GIF only when the release lacks them, so a re-run stays idempotent.
- A `benchmark` job runs on every run with no `if`: `UrlProbe` plus `ReleaseBenchmarkCheck` (date older than 90 days, wrong version, silent source after three tries). Every publishing job, and `test-site`, waits for it through `publish-pypi`.
- A `links` job runs only when the run publishes, after `publish-release` and `publish-site`. It probes every site and release link of the README's header and Documentation section (`PublishedLinks`). Both gates are pytest files in `tests/ci/release/gate/` that skip everywhere but `release.yml`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Header link line after the pitch, before the status note | `TestReadmeHeader::test_one_line_of_the_header_links_the_manual_the_demo_and_the_benchmark_in_order`, `test_the_line_of_links_follows_the_pitch_inside_the_centred_block`, `test_the_line_of_links_comes_before_the_status_note` (tests-evidences/pytest.txt) | ✅ Pass |
| 2. GIF with text alternative, linking the video page | `TestReadmeHeader::test_the_gif_links_the_page_of_the_video_on_the_site`, `test_the_gif_has_a_text_alternative_of_at_least_six_words`, `test_the_gif_file_of_the_assets_exists` | ✅ Pass |
| 3. Documentation links manual, benchmark, video (repo, site, MP4) | `TestReadmeDocumentation::test_the_documentation_section_links_the_target` (7 targets) | ✅ Pass |
| 4. Unpublished links marked as coming with 1.0.0 | `TestReadmeDocumentation::test_each_link_to_the_site_or_a_release_of_the_*_is_marked_as_coming`, `TestReadmeHeader::test_the_title_of_the_gif_link_marks_the_page_as_coming` | ✅ Pass |
| 5. First run points to the manual | `TestReadmeNextStep::test_the_first_run_ends_with_the_next_step_in_the_user_manual` | ✅ Pass |
| 6. README check prints nothing, relative links resolve | `TestReadmePromotionProse::test_the_readme_check_finds_no_gap`, `test_each_relative_link_of_the_header_the_documentation_and_the_first_run_resolves`; `readmes.py check` prints nothing | ✅ Pass |
| 7. No claim, no em dash | `TestReadmePromotionProse::test_the_readme_makes_no_claim_of_beating_a_contender`, `test_the_readme_holds_no_em_dash` | ✅ Pass |
| 8. Published absolute links answer, a failure names the link | `TestPublishedLinks` (tests/ci/release/link/test_check.py), `TestUrlProbe`, `TestReleasePublishedLinks` (tests-evidences/pytest-harness.txt). The live gate `gate/test_published.py` runs only at a real release | ✅ Pass (by tests) |
| 9. Home page links the demo page | `TestHomePage::test_the_home_page_links_its_entry_points[demo/index.md]`, `test_the_home_page_says_its_demo_link_leads_to_a_screencast` | ✅ Pass |
| 10. Render from the release commit, attach MP4 and GIF, MP4 and captions in the site before the build | `TestReleaseVideo` (runs the Release script with stand-in `gh` and `uv`), `TestDocsSiteWorkflow::test_each_step_is_exactly_as_agreed`, `TestReleaseWorkflowBuild` | ✅ Pass |
| 11. Stale page, wrong version or silent source stops the release and names each | `TestReleaseBenchmarkCheck` (91 and 120 days, version, silent source, order, schema), `TestReleaseBenchmarkGate::test_a_job_that_publishes_comes_after_the_benchmark` | ✅ Pass |
| 12. Dry run on a test tag renders, checks, stops on an old page, publishes nothing | `TestReleaseVideo::test_a_dry_run_renders_the_screencast_too`, `TestReleaseBenchmarkGate::test_the_benchmark_is_checked_on_a_dry_run_and_on_a_test_tag`, `test_the_test_site_waits_for_the_benchmark`. No real dry run was made (TICKET assumption) | ✅ Pass (by tests) |

## 🔦 Look at first

- **The gating graph:** `benchmark` has no `if`, `publish-pypi` needs `demo` and `benchmark`, `test-site` needs `benchmark`, and `links` runs only when the run publishes. Read the `needs` lines of `.github/workflows/release.yml`. `TestReleaseBenchmarkGate::test_no_job_that_runs_when_publishing_skips_the_benchmark` guards them.
- **The Release script's new loop** (`.github/workflows/release.yml`, the `publish-release` Release step): it uploads only the cuts missing from `attached.txt` and sets `state=published` only then.
- **Cost of the source probe:** `tests/ci/release/probe/probe.py` and `tests/ci/release/benchmark/check.py` probe about 437 distinct sources one at a time, inside a 10-minute job. See the first follow-up.
- **Permissions and secrets:** every new job has `contents: read` only and uses no secret. `demo.yml` and `docs-site.yml` keep their own permissions. There is no identity or company data on this path.

## 🧐 Assumptions accepted

- The TICKET assumptions (proposed REQ values kept; criterion 20 and criterion 8 taken here; no release published): accepted. They are conservative and approved with the plan.
- K01, K02: strict one-line link line, one demo list item, list items read with their continuations: accepted. They match the pinned contract.
- K03, K09: HTTPError, malformed URLs and malformed responses are failed tries that never raise; status 200 to 399 counts as an answer; STATUS_MIN and STATUS_MAX were added: accepted. This is the conservative reading of the interface.
- K04: fixed release day 2027-06-30 and the three broken-file cases: accepted.
- K05, K11: the ValueError names the section; the releases URL without a trailing slash is left out; only the first Documentation section is read: accepted.
- K06: blank-stripped environment variables; `datetime.UTC`: accepted.
- K07, K08: the Release step is tested by behaviour under `bash -e`; K08 pins only its brief: accepted.
- K12: `.github/workflows/README.md` is left to its owner: accepted, as a follow-up.
- K13, K14: the alt and link wording, the MP4 link marked as coming, and "Demo page" as link text: accepted. The wording fits NFR-ACC-07 and D65.

## 🔜 Follow-ups

- The benchmark gate probes about 437 sources one at a time under a 10-minute timeout. A timeout names no problem, and 403 responses or github.com rate limits could stop every release. Time the first dry run, then consider a thread pool or a longer timeout, and settle in the spec whether a 403 or 429 counts.
- `tests/ci/release/link/test_check.py`: move the module-level `SITE_URL` and `RELEASES_URL` into ClassVars.
- `tests/layout/README.md`: list the new `readme/promotion/` tests and the home page's demo test.
- `.github/workflows/README.md`: add the jobs `demo`, `benchmark` and `links`, the `video` input, and the two new steps of `docs-site.yml` (the list was already stale before this ticket).
- Before T9.70, run one real dry run and one site test tag to confirm the render, the artifact hand-over and the gate timing.
- Align the Quick start's "coming with the 1.0 release" marks with the new "1.0.0" wording.
