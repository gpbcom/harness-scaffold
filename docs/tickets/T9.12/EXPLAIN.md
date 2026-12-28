# 🎫 T9.12: Release 1.0

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The repository is ready for the 1.0 release: the engine's version is `1.0.0` everywhere the release pipeline and the installer read it.
- The documentation site names version 1.0.0 on its home page and publishes the head-to-head result in a Head-to-head section.
- The check against over-claiming now also reads the root changelog of a release.
- The release itself is not made: the changelog, the release notes, the tag, the channels, the clean-machine installs and the paid head-to-head run stay with the person.

## 🏗️ How it works

1. **The version is set once:** the project version is `1.0.0`, in [`pyproject.toml:3`](../../../pyproject.toml#L3), and the lock records the same version for the engine, in [`uv.lock`](../../../uv.lock).
2. **A version tag starts the pipeline:** a pushed `v*` tag triggers [`.github/workflows/release.yml:9-11`](../../../.github/workflows/release.yml#L9-L11), whose plan job runs the plan script, in [`.github/workflows/release.yml:48`](../../../.github/workflows/release.yml#L48).
3. **The pipeline accepts only a matching tag:** the version is read from the project file and a release tag naming another version is refused, in [`packaging/release/plan.py:136-145`](../../../packaging/release/plan.py#L136-L145). A release tag outside a dry run publishes, in [`packaging/release/plan.py:153`](../../../packaging/release/plan.py#L153).
4. **The version is guarded by tests:** the tests ask for a final version of at least 1.0, a tag the pipeline publishes, and the same version in the lock and in the installed package, in [`tests/packaging/release/test_version.py:28-54`](../../../tests/packaging/release/test_version.py#L28-L54).
5. **The site is built with the result:** the folder of the head-to-head is no longer in the exclusion list, [`mkdocs.yml:36-44`](../../../mkdocs.yml#L36-L44), and the navigation ends with a Head-to-head section holding only the result page, in [`mkdocs.yml:81-82`](../../../mkdocs.yml#L81-L82). The method page stays out through the README patterns, in [`mkdocs.yml:37-38`](../../../mkdocs.yml#L37-L38).
6. **The home page names the version and links the result:** in [`docs/index.md:7-11`](../../../docs/index.md#L7-L11).
7. **The claim check reads the root changelog:** `ROOT_PAGES` names it, in [`tests/e2e/benchmark/claim/claim.py:32`](../../../tests/e2e/benchmark/claim/claim.py#L32), and `pages()` adds it to the candidates, in [`tests/e2e/benchmark/claim/claim.py:90-92`](../../../tests/e2e/benchmark/claim/claim.py#L90-L92). A missing file is dropped by the `is_file` test of `_checked`, in [`tests/e2e/benchmark/claim/claim.py:58`](../../../tests/e2e/benchmark/claim/claim.py#L58). Each claim the result does not show is then reported, in [`tests/e2e/benchmark/claim/claim.py:103-109`](../../../tests/e2e/benchmark/claim/claim.py#L103-L109).

```mermaid
flowchart LR
    V[Project version 1.0.0] --> T[Tag v1.0.0, pushed by the person]
    T --> P[Release plan compares tag and version]
    V --> H[Home page names the version]
    R[Head-to-head result page] --> S[Site navigation]
    H --> S
    C[Root changelog, written by the release flow] --> K[Claim check]
    R --> S
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`README.md`](../../../README.md) | Modified | [155](../../../README.md#L155), [248-250](../../../README.md#L248) | +4 | −1 |
| [`docs/README.md`](../../../docs/README.md) | Modified | [37-40](../../../docs/README.md#L37) | +4 | −2 |
| [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md) | Modified | [1-25](../../../docs/head-to-head/README.md#L1), [28](../../../docs/head-to-head/README.md#L28), [30-45](../../../docs/head-to-head/README.md#L30), [47-57](../../../docs/head-to-head/README.md#L47), [59](../../../docs/head-to-head/README.md#L59), [64](../../../docs/head-to-head/README.md#L64), [78](../../../docs/head-to-head/README.md#L78), [96](../../../docs/head-to-head/README.md#L96), [112](../../../docs/head-to-head/README.md#L112), [125](../../../docs/head-to-head/README.md#L125), [136](../../../docs/head-to-head/README.md#L136), [142](../../../docs/head-to-head/README.md#L142), [148](../../../docs/head-to-head/README.md#L148), [159](../../../docs/head-to-head/README.md#L159), [184-188](../../../docs/head-to-head/README.md#L184), [190-201](../../../docs/head-to-head/README.md#L190), [205-206](../../../docs/head-to-head/README.md#L205) | +82 | −32 |
| [`docs/index.md`](../../../docs/index.md) | Modified | [7-11](../../../docs/index.md#L7) | +5 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [81-82](../../../mkdocs.yml#L81), [removed after 43](../../../mkdocs.yml#L43) | +2 | −1 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [3](../../../pyproject.toml#L3) | +1 | −1 |
| [`tests/README.md`](../../../tests/README.md) | Modified | [55](../../../tests/README.md#L55), [281-285](../../../tests/README.md#L281) | +6 | −1 |
| [`tests/e2e/benchmark/README.md`](../../../tests/e2e/benchmark/README.md) | Modified | [56](../../../tests/e2e/benchmark/README.md#L56), [74-75](../../../tests/e2e/benchmark/README.md#L74), [93](../../../tests/e2e/benchmark/README.md#L93), [100](../../../tests/e2e/benchmark/README.md#L100) | +5 | −4 |
| [`tests/e2e/benchmark/claim/claim.py`](../../../tests/e2e/benchmark/claim/claim.py) | Modified | [21](../../../tests/e2e/benchmark/claim/claim.py#L21), [32](../../../tests/e2e/benchmark/claim/claim.py#L32), [87-88](../../../tests/e2e/benchmark/claim/claim.py#L87), [91](../../../tests/e2e/benchmark/claim/claim.py#L91) | +5 | −2 |
| [`tests/e2e/benchmark/claim/test_claim.py`](../../../tests/e2e/benchmark/claim/test_claim.py) | Modified | [123-134](../../../tests/e2e/benchmark/claim/test_claim.py#L123) | +12 | −0 |
| [`tests/layout/README.md`](../../../tests/layout/README.md) | Modified | [231-232](../../../tests/layout/README.md#L231), [234-235](../../../tests/layout/README.md#L234), [237-239](../../../tests/layout/README.md#L237), [256-258](../../../tests/layout/README.md#L256) | +10 | −5 |
| [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py) | Modified | [11](../../../tests/layout/documentation/test_site.py#L11), [47-48](../../../tests/layout/documentation/test_site.py#L47), [147](../../../tests/layout/documentation/test_site.py#L147), [176-196](../../../tests/layout/documentation/test_site.py#L176) | +25 | −1 |
| [`tests/packaging/release/test_version.py`](../../../tests/packaging/release/test_version.py) | Added | [1-54](../../../tests/packaging/release/test_version.py#L1) | +54 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +1 | −1 |
| **14 files** | | | **+216** | **−51** |
<!-- /changes -->

- [`README.md`](../../../README.md), lines [`README.md:155`](../../../README.md#L155) and [`README.md:248-250`](../../../README.md#L248-L250): the quick start shows `hscaffold 1.0.0`, which [`tests/layout/documentation/readme/test_quickstart.py:150-158`](../../../tests/layout/documentation/readme/test_quickstart.py#L150-L158) compares with the project version, and the documentation section says that the site publishes the head-to-head result.
- [`docs/README.md`](../../../docs/README.md), lines [`docs/README.md:37-40`](../../../docs/README.md#L37-L40): describes the version on the home page and the Head-to-head section.
- [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md), lines [`docs/head-to-head/README.md:1-59`](../../../docs/head-to-head/README.md#L1-L59) and [`docs/head-to-head/README.md:184-206`](../../../docs/head-to-head/README.md#L184-L206): reshaped to the sections of the `readme` skill; the former method sections are sub-sections of "How it works", and the publication on the site is stated.
- [`docs/index.md`](../../../docs/index.md), lines [`docs/index.md:7-11`](../../../docs/index.md#L7-L11): the pinned version sentence and the link to the result.
- [`mkdocs.yml`](../../../mkdocs.yml), lines [`mkdocs.yml:81-82`](../../../mkdocs.yml#L81-L82): the new navigation section, with the `/head-to-head/` exclusion removed.
- [`pyproject.toml`](../../../pyproject.toml), line [`pyproject.toml:3`](../../../pyproject.toml#L3), and [`uv.lock`](../../../uv.lock) (generated): version `1.0.0`.
- [`tests/README.md`](../../../tests/README.md), lines [`tests/README.md:55`](../../../tests/README.md#L55) and [`tests/README.md:281-285`](../../../tests/README.md#L281-L285): the packaging tests now cover the release version.
- [`tests/e2e/benchmark/README.md`](../../../tests/e2e/benchmark/README.md), lines [`tests/e2e/benchmark/README.md:56`](../../../tests/e2e/benchmark/README.md#L56), [`tests/e2e/benchmark/README.md:74-75`](../../../tests/e2e/benchmark/README.md#L74-L75), [`tests/e2e/benchmark/README.md:93`](../../../tests/e2e/benchmark/README.md#L93) and [`tests/e2e/benchmark/README.md:100`](../../../tests/e2e/benchmark/README.md#L100): the claim check also reads the root changelog.
- [`tests/e2e/benchmark/claim/claim.py`](../../../tests/e2e/benchmark/claim/claim.py), lines [`tests/e2e/benchmark/claim/claim.py:32`](../../../tests/e2e/benchmark/claim/claim.py#L32) and [`tests/e2e/benchmark/claim/claim.py:83-92`](../../../tests/e2e/benchmark/claim/claim.py#L83-L92): `ROOT_PAGES` and its use in `pages()`.
- [`tests/e2e/benchmark/claim/test_claim.py`](../../../tests/e2e/benchmark/claim/test_claim.py), lines [`tests/e2e/benchmark/claim/test_claim.py:123-133`](../../../tests/e2e/benchmark/claim/test_claim.py#L123-L133): the changelog is a page only when it exists, and a claim in it is reported with its line.
- [`tests/layout/README.md`](../../../tests/layout/README.md), lines [`tests/layout/README.md:231-239`](../../../tests/layout/README.md#L231-L239) and [`tests/layout/README.md:256-258`](../../../tests/layout/README.md#L256-L258): the site's navigation, exclusion and home page tests.
- [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py), lines [`tests/layout/documentation/test_site.py:47-48`](../../../tests/layout/documentation/test_site.py#L47-L48), [`tests/layout/documentation/test_site.py:147`](../../../tests/layout/documentation/test_site.py#L147) and [`tests/layout/documentation/test_site.py:176-196`](../../../tests/layout/documentation/test_site.py#L176-L196): the fourth section, the exclusion, the built pages and the version on the home page. Line [`tests/layout/documentation/test_site.py:11`](../../../tests/layout/documentation/test_site.py#L11) imports `pathspec`.
- [`tests/packaging/release/test_version.py`](../../../tests/packaging/release/test_version.py), lines [`tests/packaging/release/test_version.py:1-54`](../../../tests/packaging/release/test_version.py#L1-L54): the new tests of the release version.

## 🧪 How to test it

The version, the claim check and the site:

```bash
uv sync
uv run pytest tests/packaging/release/test_version.py -n 2
uv run pytest tests/e2e/benchmark/claim -n 2
uv run pytest tests/layout/documentation -n 2
```

The whole suites, as the gate ran them:

```bash
uv run pytest tests -n 2 --ignore=tests/harness --ignore=tests/ci
uv run pytest -n 2 tests/harness tests/ci
```

## 🧾 Evidence

The checks ran on the ticket's own files on top of `origin/develop` be49c58a7 ([verdict](tests-evidences/verdict.json), [base](tests-evidences/onto-develop.txt)).

- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): passed, 4 files already formatted.
- [mypy](tests-evidences/mypy.txt): no issues in 7075 source files.
- [pytest](tests-evidences/pytest.txt): 44411 passed, 59 skipped, 73 xfailed.
- [pytest harness](tests-evidences/pytest-harness.txt): 4378 passed.
- [ticket references](tests-evidences/ticket-refs.txt): passed.
- [plan view](tests-evidences/plan-view.txt): passed.
- [planner facts](tests-evidences/planner-facts.md): the existing interfaces the plan relied on.

## 🧐 Assumptions accepted

- K01: the test that the lock matches [`pyproject.toml`](../../../pyproject.toml) passed on `0.1.0.dev0`. It compares the two files with no literal version, as the brief asks, and fails if the lock drifts.
- K03: the version test reads the project version, so the home page sentence follows [`pyproject.toml`](../../../pyproject.toml). Both say 1.0.0.
- K06: there is no root changelog yet. The whole-repository claim test covers it once the release flow writes it, and two new unit tests cover it with a temporary root.
- K02: the Python versions and classifiers are left unchanged, because Q1 is open (TKT-8).
- K02: the version line checked by [`tests/layout/documentation/readme/test_quickstart.py`](../../../tests/layout/documentation/readme/test_quickstart.py) depends on [`README.md`](../../../README.md). K07 updated it, and the full pytest run passes.
- K04: [`docs/head-to-head/result.md`](../../../docs/head-to-head/result.md) is published as the stand-in result. Only the maintainer's full run writes scores (ticket assumption, REQ-T08-04). The person should do that run before releasing 1.0.
- K08: [`tests/e2e/README.md`](../../../tests/e2e/README.md) needed no edit, since it does not list the pages the claim check reads.
- K08: the packaging row of [`tests/README.md`](../../../tests/README.md) now reads "The frozen binary and the release". This is accurate.
- K08: the workflow sub-folder is described only as "the other files of the folder". This is acceptable.
- K05: the head-to-head sentence on the home page claims no win, and the claim check passes.
- K05: only the two sentences were added, and the title, diagram and links were kept.
- K07: the Head-to-head section exists in the navigation of [`mkdocs.yml`](../../../mkdocs.yml), and the home page links it.
- K07: [`docs/index.md`](../../../docs/index.md) names 1.0.0, so the statement of [`docs/README.md`](../../../docs/README.md) is true.
- K07: reshaping [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md) to the sections of the `readme` skill was needed for the README check. No method content was lost: the sections became sub-sections of "How it works".

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py), [`pyproject.toml`](../../../pyproject.toml), [`uv.lock`](../../../uv.lock) | The exclusion test ([`tests/layout/documentation/test_site.py:11`](../../../tests/layout/documentation/test_site.py#L11), [`tests/layout/documentation/test_site.py:176-184`](../../../tests/layout/documentation/test_site.py#L176-L184)) imports `pathspec.gitignore.GitIgnoreSpec`, which the project does not declare; the review says it reaches the environment through mkdocs. Declare `pathspec` in the dev group and re-lock, or match the `exclude_docs` lines without it. Owner: K03. |
| [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md) | The Overview says the head-to-head's "exit test is T9.15" ([`docs/head-to-head/README.md:30-31`](../../../docs/head-to-head/README.md#L30-L31)). T9.15 is the ticket that built it, and the head-to-head is itself the exit test of 1.0. Reword, for example: "It was built by T9.15 and is the exit test of 1.0." Owner: K07. |
| [`tests/packaging/release/test_version.py`](../../../tests/packaging/release/test_version.py), [`docs/head-to-head/result.md`](../../../docs/head-to-head/result.md) | Nothing stops a final release while the result still reads "Mode: stand-in, the full run pending" ([`docs/head-to-head/result.md:5`](../../../docs/head-to-head/result.md#L5)). The plan leaves criterion 1 to the maintainer's paid run, so this does not block the merge. A later ticket could fail on a final version while the result is in stand-in mode. |
