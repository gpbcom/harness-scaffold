## Review of T9.12: Release 1.0

**Verdict:** approve. No blocking findings, three follow-ups.

### What changed
- The project version is now `1.0.0` in `pyproject.toml` and `uv.lock`. New tests check four things: the version is a final `x.y.z` of at least 1.0; `packaging/release/plan.py`'s `ReleasePlan` publishes it for the tag `v<version>`; the lock carries the same version; and so does the installed package.
- The site publishes `docs/head-to-head/result.md` in a new last section, Head-to-head. `/head-to-head/` was removed from `exclude_docs`. The method README stays out of the site through the existing `**/README.md` pattern, and a test checks this on the built site.
- The site's home page now says `Harness-Scaffold 1.0.0`, checked against `pyproject.toml`, and links the head-to-head without claiming a win.
- The claim check (`ClaimCheck.ROOT_PAGES`) now also reads the root `CHANGELOG.md`, so the 1.0 changelog cannot claim a win the result does not show.
- Decision: no agent writes `CHANGELOG.md` or `docs/releases/v1.0.0/`, tags, merges or publishes. The release itself, its channels and the paid head-to-head run are left to the person (REQ-T08-04, BR-F6-03).

### Acceptance criteria
| # | Criterion | Evidence | Result |
| --- | --- | --- | --- |
| 1 | The head-to-head has passed before the release | `docs/head-to-head/result.md` is still in stand-in mode, by the approved plan | Left to the person: the maintainer's paid run must happen before the 1.0 tag |
| 2 | `CHANGELOG.md` has the 1.0 section; `docs/releases/` holds the notes and reports | Written by the person's release flow; the claim check now covers `CHANGELOG.md` (`test_a_claim_in_the_changelog_is_reported`) | Ready; checked after the release |
| 3 | The `1.0.0` tag and its release hold the binaries and `SHA256SUMS` | `test_the_release_tag_of_the_version_publishes_it` (the version matches the tag the pipeline accepts) | Ready; checked after the release |
| 4 | Five channels on clean Windows, macOS and Linux print `1.0.0` | `test_the_installed_package_has_the_project_version`, `test_the_lock_records_the_project_version`, the README quickstart test | Ready; the person checks it on clean machines |
| 5 | The site shows 1.0 | `test_the_home_page_names_the_project_version` | Met in the repository; checked on the published site |
| 6 | The head-to-head is published and no page over-claims | `test_the_navigation_is_exactly_the_planned_one`, `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not`, `test_no_page_of_the_repository_claims_to_beat_a_contender` | Met in the repository |

All checks pass on top of `origin/develop` be49c58a7: ruff, mypy, pytest (44411 passed) and the harness tests (`tests-evidences/verdict.json`). `readmes.py check` prints nothing for the changed folders.

### Look at first
- `mkdocs.yml`: removing `/head-to-head/` publishes that folder's other files too. Today it holds only `README.md`, which stays excluded, and `result.md`. A file added there later would be published.
- `tests/packaging/release/test_version.py`: it uses only the pinned `ReleasePlan` interface (`project_version`, `version`, `release_tag`, `publish`) of `origin/develop`. Nothing new was invented.
- Before tagging `v1.0.0`: `result.md` still reads "Mode: stand-in, the full run pending". Criterion 1 needs the maintainer's full run first. This ticket adds no guard for it (follow-up 3).
- Safety: the ticket touches no company data and no secret. No agent action reserved to the person was taken.

### Assumptions accepted
- The person does the release itself, its channels and the head-to-head full run. Only the person may (REQ-T08-04), and the approved plan says so.
- The Python versions and classifiers stay as they are while Q1 is open.
- Reshaping `docs/head-to-head/README.md` went beyond the brief, but `readmes.py check` (done_when) needed it, and no method text was lost.
- The other assumptions of the agents (lock test, absent `CHANGELOG.md`, README rows and wording) are accurate against the code.

### Follow-ups
1. `tests/layout/documentation/test_site.py` imports `pathspec`, which the project does not declare (it comes through mkdocs). Declare it in the dev group, or drop it.
2. `docs/head-to-head/README.md` says "its exit test is T9.15". The head-to-head is the exit test of 1.0, and T9.15 built it.
3. Add a check that refuses a final version while `result.md` is in stand-in mode, so that criterion 1 is enforced rather than left to the person's memory.
