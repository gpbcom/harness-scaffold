# 🎫 T9.69: The README links the manual, the benchmark and the screencast

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A reader of the front page of the repository reaches the user manual, the demo page and the benchmark from its header, sees the screencast as a GIF, and reads which links are only coming with the 1.0.0 release.
- The home page of the documentation site links the demo page.
- Every release run, dry runs included, renders the screencast from the release commit. The site is built with the video and its captions, and the GitHub release gets the MP4 and the GIF when it lacks them.
- A release stops before anything is published when the published benchmark is more than 90 days old, scores another version, cannot be read, or has a source that does not answer after three tries.
- After a publishing run, every site and release link of the README's header and Documentation section is checked, and a failure names the link.

## 🏗️ How it works

1. **The links a reader sees:** one line of three links to the Markdown in the repository and the GIF linking the demo page on the site, in [`README.md:19-21`](../../../README.md#L19-L21). The Documentation section links each document in the repository and on the site, in [`README.md:278-285`](../../../README.md#L278-L285).
2. **Screencast render:** the `demo` job calls the unchanged [`.github/workflows/demo.yml`](../../../.github/workflows/demo.yml) with no publishing condition, in [`.github/workflows/release.yml:79-84`](../../../.github/workflows/release.yml#L79-L84).
3. **Benchmark gate:** the `benchmark` job runs one pytest file with the planned version in its environment, in [`.github/workflows/release.yml:86-103`](../../../.github/workflows/release.yml#L86-L103).
4. **The gate test:** it skips unless the version is set, takes today's UTC date as the release date and asserts that there are no problems, in [`tests/ci/release/gate/test_benchmark.py:17-31`](../../../tests/ci/release/gate/test_benchmark.py#L17-L31).
5. **The benchmark check:** it reads the data file with the schema of the pull request check, then collects the date problem, the version problem and one problem per silent source, in [`tests/ci/release/benchmark/check.py:101-118`](../../../tests/ci/release/benchmark/check.py#L101-L118).
6. **The probe:** each distinct address gets an HTTP GET, up to three times with a wait between, and a status from 200 to 399 counts as an answer, in [`tests/ci/release/probe/probe.py:100-129`](../../../tests/ci/release/probe/probe.py#L100-L129).
7. **Site with the video:** the `site` job waits for `demo` and passes `video: true`, in [`.github/workflows/release.yml:105-114`](../../../.github/workflows/release.yml#L105-L114). The called workflow downloads the artifact `screencast` and copies the MP4 and the captions into `docs/demo/` before the build, in [`.github/workflows/docs-site.yml:46-56`](../../../.github/workflows/docs-site.yml#L46-L56).
8. **Publishing waits:** `publish-pypi`, the first publishing job, needs `demo` and `benchmark`, in [`.github/workflows/release.yml:249`](../../../.github/workflows/release.yml#L249). `test-site` needs `benchmark`, in [`.github/workflows/release.yml:457`](../../../.github/workflows/release.yml#L457).
9. **GitHub release:** `publish-release` downloads the screencast and uploads the MP4 and the GIF only when `attached.txt` does not name them, in [`.github/workflows/release.yml:342-347`](../../../.github/workflows/release.yml#L342-L347).
10. **Link check:** once the release and the site are out, the `links` job runs the second gate test, in [`.github/workflows/release.yml:481-499`](../../../.github/workflows/release.yml#L481-L499). The test is in [`tests/ci/release/gate/test_published.py:16-26`](../../../tests/ci/release/gate/test_published.py#L16-L26), and the check reads the README outside fenced blocks and probes its site and release links, in [`tests/ci/release/link/check.py:102-133`](../../../tests/ci/release/link/check.py#L102-L133).

```mermaid
flowchart TD
    plan[plan] --> demo[demo: render the screencast]
    plan --> bench[benchmark: gate]
    demo --> site[site: build with the video]
    demo --> pypi[publish-pypi]
    bench --> pypi
    bench --> test[test-site]
    site --> test
    pypi --> release[publish-release: MP4 and GIF]
    release --> pages[publish-site]
    site --> pages
    pages --> links[links: probe the README]
    release --> links
```

The other needs of `publish-pypi` (verify, manifests, Homebrew, winget and Scoop) are left out of the diagram.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/docs-site.yml`](../../../.github/workflows/docs-site.yml) | Modified | [4-6](../../../.github/workflows/docs-site.yml#L4), [24-28](../../../.github/workflows/docs-site.yml#L24), [46-56](../../../.github/workflows/docs-site.yml#L46) | +19 | −1 |
| [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) | Modified | [3-9](../../../.github/workflows/release.yml#L3), [79-88](../../../.github/workflows/release.yml#L79), [90-107](../../../.github/workflows/release.yml#L90), [112](../../../.github/workflows/release.yml#L112), [249](../../../.github/workflows/release.yml#L249), [312-316](../../../.github/workflows/release.yml#L312), [342-347](../../../.github/workflows/release.yml#L342), [457](../../../.github/workflows/release.yml#L457), [481-500](../../../.github/workflows/release.yml#L481), [510-511](../../../.github/workflows/release.yml#L510), [523](../../../.github/workflows/release.yml#L523) | +72 | −8 |
| [`README.md`](../../../README.md) | Modified | [19-22](../../../README.md#L19), [202-203](../../../README.md#L202), [278-279](../../../README.md#L278), [281-285](../../../README.md#L281), [289-290](../../../README.md#L289) | +15 | −3 |
| [`docs/index.md`](../../../docs/index.md) | Modified | [33](../../../docs/index.md#L33) | +1 | −0 |
| [`tests/ci/release/benchmark/check.py`](../../../tests/ci/release/benchmark/check.py) | Added | [1-118](../../../tests/ci/release/benchmark/check.py#L1) | +118 | −0 |
| [`tests/ci/release/benchmark/stand_in_probe.py`](../../../tests/ci/release/benchmark/stand_in_probe.py) | Added | [1-42](../../../tests/ci/release/benchmark/stand_in_probe.py#L1) | +42 | −0 |
| [`tests/ci/release/benchmark/test_check.py`](../../../tests/ci/release/benchmark/test_check.py) | Added | [1-122](../../../tests/ci/release/benchmark/test_check.py#L1) | +122 | −0 |
| [`tests/ci/release/gate/test_benchmark.py`](../../../tests/ci/release/gate/test_benchmark.py) | Added | [1-31](../../../tests/ci/release/gate/test_benchmark.py#L1) | +31 | −0 |
| [`tests/ci/release/gate/test_published.py`](../../../tests/ci/release/gate/test_published.py) | Added | [1-26](../../../tests/ci/release/gate/test_published.py#L1) | +26 | −0 |
| [`tests/ci/release/link/check.py`](../../../tests/ci/release/link/check.py) | Added | [1-133](../../../tests/ci/release/link/check.py#L1) | +133 | −0 |
| [`tests/ci/release/link/stand_in_probe.py`](../../../tests/ci/release/link/stand_in_probe.py) | Added | [1-24](../../../tests/ci/release/link/stand_in_probe.py#L1) | +24 | −0 |
| [`tests/ci/release/link/test_check.py`](../../../tests/ci/release/link/test_check.py) | Added | [1-129](../../../tests/ci/release/link/test_check.py#L1) | +129 | −0 |
| [`tests/ci/release/probe/probe.py`](../../../tests/ci/release/probe/probe.py) | Added | [1-129](../../../tests/ci/release/probe/probe.py#L1) | +129 | −0 |
| [`tests/ci/release/probe/server.py`](../../../tests/ci/release/probe/server.py) | Added | [1-62](../../../tests/ci/release/probe/server.py#L1) | +62 | −0 |
| [`tests/ci/release/probe/test_probe.py`](../../../tests/ci/release/probe/test_probe.py) | Added | [1-62](../../../tests/ci/release/probe/test_probe.py#L1) | +62 | −0 |
| [`tests/ci/release/workflow/test_benchmark.py`](../../../tests/ci/release/workflow/test_benchmark.py) | Added | [1-94](../../../tests/ci/release/workflow/test_benchmark.py#L1) | +94 | −0 |
| [`tests/ci/release/workflow/test_link.py`](../../../tests/ci/release/workflow/test_link.py) | Added | [1-57](../../../tests/ci/release/workflow/test_link.py#L1) | +57 | −0 |
| [`tests/ci/release/workflow/test_video.py`](../../../tests/ci/release/workflow/test_video.py) | Added | [1-126](../../../tests/ci/release/workflow/test_video.py#L1) | +126 | −0 |
| [`tests/layout/documentation/readme/promotion/test_documentation.py`](../../../tests/layout/documentation/readme/promotion/test_documentation.py) | Added | [1-66](../../../tests/layout/documentation/readme/promotion/test_documentation.py#L1) | +66 | −0 |
| [`tests/layout/documentation/readme/promotion/test_header.py`](../../../tests/layout/documentation/readme/promotion/test_header.py) | Added | [1-94](../../../tests/layout/documentation/readme/promotion/test_header.py#L1) | +94 | −0 |
| [`tests/layout/documentation/readme/promotion/test_prose.py`](../../../tests/layout/documentation/readme/promotion/test_prose.py) | Added | [1-50](../../../tests/layout/documentation/readme/promotion/test_prose.py#L1) | +50 | −0 |
| [`tests/layout/documentation/readme/promotion/test_start.py`](../../../tests/layout/documentation/readme/promotion/test_start.py) | Added | [1-30](../../../tests/layout/documentation/readme/promotion/test_start.py#L1) | +30 | −0 |
| [`tests/layout/documentation/site/test_home.py`](../../../tests/layout/documentation/site/test_home.py) | Modified | [5-6](../../../tests/layout/documentation/site/test_home.py#L5), [19-31](../../../tests/layout/documentation/site/test_home.py#L19), [43](../../../tests/layout/documentation/site/test_home.py#L43), [49-54](../../../tests/layout/documentation/site/test_home.py#L49) | +22 | −1 |
| [`tests/packaging/release/workflow/test_build.py`](../../../tests/packaging/release/workflow/test_build.py) | Modified | [84](../../../tests/packaging/release/workflow/test_build.py#L84), [86-90](../../../tests/packaging/release/workflow/test_build.py#L86), [92](../../../tests/packaging/release/workflow/test_build.py#L92), [150](../../../tests/packaging/release/workflow/test_build.py#L150) | +8 | −3 |
| [`tests/packaging/release/workflow/test_publish.py`](../../../tests/packaging/release/workflow/test_publish.py) | Modified | [115](../../../tests/packaging/release/workflow/test_publish.py#L115), [224](../../../tests/packaging/release/workflow/test_publish.py#L224), [309-311](../../../tests/packaging/release/workflow/test_publish.py#L309), [343](../../../tests/packaging/release/workflow/test_publish.py#L343) | +6 | −3 |
| [`tests/packaging/release/workflow/test_summary.py`](../../../tests/packaging/release/workflow/test_summary.py) | Modified | [27-28](../../../tests/packaging/release/workflow/test_summary.py#L27), [40](../../../tests/packaging/release/workflow/test_summary.py#L40) | +3 | −0 |
| [`tests/packaging/release/workflow/test_trigger.py`](../../../tests/packaging/release/workflow/test_trigger.py) | Modified | [24-25](../../../tests/packaging/release/workflow/test_trigger.py#L24), [37](../../../tests/packaging/release/workflow/test_trigger.py#L37) | +3 | −0 |
| [`tests/packaging/site/workflow/test_docs_site.py`](../../../tests/packaging/site/workflow/test_docs_site.py) | Modified | [29-42](../../../tests/packaging/site/workflow/test_docs_site.py#L29), [107](../../../tests/packaging/site/workflow/test_docs_site.py#L107), [109](../../../tests/packaging/site/workflow/test_docs_site.py#L109), [111-114](../../../tests/packaging/site/workflow/test_docs_site.py#L111), [123](../../../tests/packaging/site/workflow/test_docs_site.py#L123), [150](../../../tests/packaging/site/workflow/test_docs_site.py#L150), [153-155](../../../tests/packaging/site/workflow/test_docs_site.py#L153) | +25 | −6 |
| **28 files** | | | **+1569** | **−25** |
<!-- /changes -->

- [`.github/workflows/docs-site.yml`](../../../.github/workflows/docs-site.yml): a boolean input `video`, false by default ([`24-28`](../../../.github/workflows/docs-site.yml#L24-L28)), and the two steps it turns on ([`46-56`](../../../.github/workflows/docs-site.yml#L46-L56)). Pull request builds do not change.
- [`.github/workflows/release.yml`](../../../.github/workflows/release.yml): the header comment says what the new jobs do ([`1-9`](../../../.github/workflows/release.yml#L1-L9)); the jobs `demo` and `benchmark` ([`79-103`](../../../.github/workflows/release.yml#L79-L103)); `site` with the video ([`105-114`](../../../.github/workflows/release.yml#L105-L114)); the download and upload of the two cuts ([`312-316`](../../../.github/workflows/release.yml#L312-L316), [`342-347`](../../../.github/workflows/release.yml#L342-L347)); the job `links` ([`481-499`](../../../.github/workflows/release.yml#L481-L499)); the three new jobs in the needs of `summary` ([`502-523`](../../../.github/workflows/release.yml#L502-L523)).
- [`README.md`](../../../README.md): the header links and GIF ([`19-21`](../../../README.md#L19-L21)), the next step after the first run ([`202`](../../../README.md#L202)) and the Documentation section with its "coming with the 1.0.0 release" marks ([`278-290`](../../../README.md#L278-L290)).
- [`docs/index.md`](../../../docs/index.md): the demo page as the last entry point ([`33`](../../../docs/index.md#L33)).
- [`tests/ci/release/probe/probe.py`](../../../tests/ci/release/probe/probe.py): `UrlProbe`, shared by both checks ([`12-129`](../../../tests/ci/release/probe/probe.py#L12-L129)).
- [`tests/ci/release/benchmark/check.py`](../../../tests/ci/release/benchmark/check.py): `ReleaseBenchmarkCheck`, one helper per rule ([`50-95`](../../../tests/ci/release/benchmark/check.py#L50-L95)).
- [`tests/ci/release/link/check.py`](../../../tests/ci/release/link/check.py): `PublishedLinks`, with its fence-aware cut of the header and the Documentation section ([`47-96`](../../../tests/ci/release/link/check.py#L47-L96)).
- [`tests/ci/release/gate/test_benchmark.py`](../../../tests/ci/release/gate/test_benchmark.py) and [`tests/ci/release/gate/test_published.py`](../../../tests/ci/release/gate/test_published.py): the two gates, skipped unless [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) sets their variable.
- Tests of the checks: [`tests/ci/release/probe/test_probe.py`](../../../tests/ci/release/probe/test_probe.py) with the local server [`tests/ci/release/probe/server.py`](../../../tests/ci/release/probe/server.py), [`tests/ci/release/benchmark/test_check.py`](../../../tests/ci/release/benchmark/test_check.py) with [`tests/ci/release/benchmark/stand_in_probe.py`](../../../tests/ci/release/benchmark/stand_in_probe.py), and [`tests/ci/release/link/test_check.py`](../../../tests/ci/release/link/test_check.py) with [`tests/ci/release/link/stand_in_probe.py`](../../../tests/ci/release/link/stand_in_probe.py).
- Tests of the workflow: [`tests/ci/release/workflow/test_benchmark.py`](../../../tests/ci/release/workflow/test_benchmark.py) walks the chain of needs, [`tests/ci/release/workflow/test_link.py`](../../../tests/ci/release/workflow/test_link.py) pins the `links` job, and [`tests/ci/release/workflow/test_video.py`](../../../tests/ci/release/workflow/test_video.py) runs the Release script with stand-ins for `gh` and `uv` ([`38-69`](../../../tests/ci/release/workflow/test_video.py#L38-L69)).
- Tests of the README: [`tests/layout/documentation/readme/promotion/test_header.py`](../../../tests/layout/documentation/readme/promotion/test_header.py), [`tests/layout/documentation/readme/promotion/test_documentation.py`](../../../tests/layout/documentation/readme/promotion/test_documentation.py), [`tests/layout/documentation/readme/promotion/test_start.py`](../../../tests/layout/documentation/readme/promotion/test_start.py) and [`tests/layout/documentation/readme/promotion/test_prose.py`](../../../tests/layout/documentation/readme/promotion/test_prose.py).
- [`tests/layout/documentation/site/test_home.py`](../../../tests/layout/documentation/site/test_home.py): the demo link among the entry points and a test that its list item names a demo or screencast ([`48-52`](../../../tests/layout/documentation/site/test_home.py#L48-L52)).
- The exact-structure tests, updated for the new jobs, needs and steps: [`tests/packaging/release/workflow/test_build.py`](../../../tests/packaging/release/workflow/test_build.py), [`tests/packaging/release/workflow/test_publish.py`](../../../tests/packaging/release/workflow/test_publish.py), [`tests/packaging/release/workflow/test_summary.py`](../../../tests/packaging/release/workflow/test_summary.py), [`tests/packaging/release/workflow/test_trigger.py`](../../../tests/packaging/release/workflow/test_trigger.py) and [`tests/packaging/site/workflow/test_docs_site.py`](../../../tests/packaging/site/workflow/test_docs_site.py).

## 🧪 How to test it

```bash
# The three checks, their gates (skipped here) and the workflow tests
uv run pytest tests/ci/release -n 2
# The README and the site's home page
uv run pytest tests/layout/documentation -n 2
# The exact structure of the two workflows
uv run pytest tests/packaging/release/workflow -n 2
uv run pytest tests/packaging/site/workflow -n 2
# The README check, which prints nothing
python3 .claude/scripts/docs/readmes.py check
```

No release dry run was made on GitHub: the render, the artifact hand-over between jobs and the time the benchmark gate takes are proven only by these tests.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 60192 passed, 88 skipped, 38 xfailed, 3 warnings.
- [pytest of the harness and CI](tests-evidences/pytest-harness.txt): 4808 passed, 2 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 9321 source files; the command leaves out `tests/harness/` and `tests/ci/`.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 30 files already formatted.
- [onto develop](tests-evidences/onto-develop.txt): the code checks ran on the commit of the shared branch, which holds `origin/develop`.
- [plan check](tests-evidences/plan-view.txt): printed nothing.
- [ticket references](tests-evidences/ticket-refs.txt): printed nothing.
- [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T9.71.

## 🧐 Assumptions accepted

- TICKET: REQ-T11-08, REQ-T11-09 and REQ-T11-10 are proposed; their Proposed values are kept as written (TKT-8, conservative).
- TICKET: criterion 20 of REQ-T11-09 (home page link) is taken here, since only T9.69's areas name [`docs/index.md`](../../../docs/index.md).
- TICKET: the check after publication (REQ-T11-08 criterion 8) belongs to this ticket; no release is published, and the dry run is proven by tests only.
- K01: the link line equals the pinned string on one line and is the only header line with the three targets; GIF width and exact alt or title wording are not asserted; criterion 5 is tested in both [`tests/layout/documentation/readme/promotion/test_header.py`](../../../tests/layout/documentation/readme/promotion/test_header.py) and [`tests/layout/documentation/readme/promotion/test_documentation.py`](../../../tests/layout/documentation/readme/promotion/test_documentation.py); the First run target has no anchor.
- K02: exactly one list item links [`docs/demo/index.md`](../../../docs/demo/index.md); a list item is a `- ` line plus its two-space continuations, matching [`docs/index.md`](../../../docs/index.md).
- K03: only the `ValueError` type is asserted; tests assume no HTTP proxy for 127.0.0.1.
- K04: release day fixed at 2027-06-30 so page dates stay after the sources' read date; "broken data file" covers non-YAML, missing keys and a non-mapping.
- K05: the `ValueError` message names "Documentation"; `https://github.com/gpbcom/harness-scaffold/releases` without a trailing slash is left out (it does not start with `RELEASES`); the real-README test requires at least one link.
- K06: `HSCAFFOLD_RELEASE_VERSION` and `HSCAFFOLD_RELEASE_DATE` are stripped, following "set and not blank".
- K07: the Release step is run with `bash -e`, as GitHub runs it, and tested by behaviour.
- K08: K08 pins only the parts its brief lists, and leaves the rest to K07.
- K09: an unfinishable redirect (`HTTPError`) is a failed try; `ValueError` and `HTTPException` are failed tries, never raised; `STATUS_MIN` and `STATUS_MAX` constants added.
- K10/K11: the collection errors seen before integration are gone ([`docs/tickets/T9.69/tests-evidences/pytest-harness.txt`](tests-evidences/pytest-harness.txt): 4808 passed, 2 skipped, the two gates).
- K11: only the first Documentation section is read.
- K12: [`.github/workflows/README.md`](../../../.github/workflows/README.md) is left unchanged (another open ticket's file); recorded as a follow-up.
- K13: the GIF alt is the doc-writer's own wording, faithful to the pinned content; the MP4 link is the releases URL, marked as coming; the First run line is its own last paragraph.
- K14: the link text "Demo page" names its destination (NFR-ACC-07).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/ci/release/probe/probe.py`](../../../tests/ci/release/probe/probe.py), [`.github/workflows/release.yml`](../../../.github/workflows/release.yml), [`tests/ci/release/probe/test_probe.py`](../../../tests/ci/release/probe/test_probe.py), [`tests/ci/release/workflow/test_benchmark.py`](../../../tests/ci/release/workflow/test_benchmark.py), [`tests/packaging/release/workflow/test_build.py`](../../../tests/packaging/release/workflow/test_build.py) | The benchmark gate probes about 437 distinct source URLs of [`docs/benchmark/benchmark.yaml`](../../../docs/benchmark/benchmark.yaml) one after the other. Each silent one costs up to 3 x 10 s plus 2 x 2 s, and the job has a 10-minute timeout. If the job is cancelled by its timeout, it names no problem. Sites that refuse a non-browser User-Agent (403), and github.com rate limits on runner IPs, would also stop every release. Time the first real dry run. If it comes near the limit, probe in a small thread pool or raise `timeout-minutes`, and decide (in the spec) whether a 403 or 429 from a vendor page counts as "does not answer". Owner: K09, K12. |
| [`tests/ci/release/link/test_check.py`](../../../tests/ci/release/link/test_check.py) | Move the module-level `SITE_URL` and `RELEASES_URL` into `ClassVar` attributes of `TestPublishedLinks`, as the other new test files do. The convention scanner does not reach `tests/ci`, so nothing fails today. Owner: K05. |
| [`tests/layout/README.md`](../../../tests/layout/README.md) | List the new classes of the README promotion tests (`TestReadmeHeader`, `TestReadmeDocumentation`, `TestReadmeNextStep`, `TestReadmePromotionProse`) and the home page's new demo-link test in the file table and its diagram. The README claims nothing false, but it is incomplete. Owner: K01/K02 (the file is outside the plan). |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Add the `demo`, `benchmark` and `links` jobs to the job list of the release workflow (line 47 and section 15), and the `video` input and the Screencast and Video steps to section 16 on the site workflow. The list was already missing `site`, `publish-site` and `test-site` before this ticket. Owner: the ticket that holds the file. |
| [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) | Before T9.70, run one release dry run and one site test tag. This confirms that the demo workflow renders from the tag's commit, that the site workflow finds the same-run artifact `screencast`, and that the benchmark gate stops on a stale page within its timeout. This ticket proves these only by the workflow tests and the check tests. Owner: K12. |
| [`README.md`](../../../README.md) | The Quick start's install-channel marks still read "coming with the 1.0 release", while the new marks read "coming with the 1.0.0 release". Align them when the Quick start is next touched. Owner: K13. |
