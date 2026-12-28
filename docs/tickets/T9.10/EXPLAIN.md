# 🎫 T9.10: Documentation site published at each release

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Every release run builds the documentation site in strict mode, checks its internal links and keeps it for seven days.
- A release tag deploys the site to GitHub Pages, where it replaces the one before and shows its version in the footer.
- A site test tag publishes the site alone to a separate test repository, with no install channel.
- A dry run or a branch builds the site and publishes nothing.
- A pull request that changes the site is checked before it can be merged, and the site has a real home page with
  rendered diagrams.

## 🏗️ How it works

1. **Plan:** the release plan refuses a release tag or a test tag of another version than the project's, in
   [`packaging/release/plan.py:140-143`](../../../packaging/release/plan.py#L140-L143).
2. **Site target:** it chooses `pages`, `test` or `none`, in
   [`packaging/release/plan.py:155-169`](../../../packaging/release/plan.py#L155-L169), and writes it as the
   `site-target` output in [`packaging/release/plan.py:235-238`](../../../packaging/release/plan.py#L235-L238).
3. **Call the site workflow:** the `site` job passes the planned version, and asks for the Pages artifact only when the
   run publishes, in [`.github/workflows/release.yml:77-84`](../../../.github/workflows/release.yml#L77-L84). A pull
   request that changes the site starts the same workflow on its own, in
   [`.github/workflows/docs-site.yml:7-9`](../../../.github/workflows/docs-site.yml#L7-L9).
4. **Build:** MkDocs builds in strict mode, with the footer text taken from `HSCAFFOLD_SITE_COPYRIGHT`, in
   [`.github/workflows/docs-site.yml:39-42`](../../../.github/workflows/docs-site.yml#L39-L42). The configuration reads
   that variable in [`mkdocs.yml:3`](../../../mkdocs.yml#L3) and renders Mermaid fences in
   [`mkdocs.yml:23-28`](../../../mkdocs.yml#L23-L28).
5. **Check the links:** the workflow runs the checker on the built folder, in
   [`.github/workflows/docs-site.yml:43-46`](../../../.github/workflows/docs-site.yml#L43-L46). It reads every HTML
   page, collects its links with the parser ([`packaging/site/parser.py:34`](../../../packaging/site/parser.py#L34)),
   resolves each internal one ([`packaging/site/link.py:104`](../../../packaging/site/link.py#L104)) and reports those
   that name no file inside the site ([`packaging/site/link.py:133`](../../../packaging/site/link.py#L133)). It exits
   with 0, 1 or 2 ([`packaging/site/link.py:157`](../../../packaging/site/link.py#L157)).
6. **Keep the site:** the folder is uploaded as the `documentation-site` artifact, and also as the Pages artifact when
   asked, in [`.github/workflows/docs-site.yml:47-58`](../../../.github/workflows/docs-site.yml#L47-L58).
7. **Publish a release:** `publish-site` waits for the GitHub release and deploys the Pages artifact, in
   [`.github/workflows/release.yml:391-411`](../../../.github/workflows/release.yml#L391-L411).
8. **Publish a test tag:** `test-site` downloads the artifact and pushes it to the test repository, in
   [`.github/workflows/release.yml:414-438`](../../../.github/workflows/release.yml#L414-L438), through
   [`packaging/release/push.sh:22`](../../../packaging/release/push.sh#L22), which reports `not-configured` when the
   repository or the token is missing.
9. **Merge gate:** `automerge` waits for the site workflow of a pull request, in
   [`.github/workflows/automerge.yml:17`](../../../.github/workflows/automerge.yml#L17).

```mermaid
flowchart LR
    tag[Tag or run] --> plan[release plan]
    plan --> site[docs-site.yml: strict build, link check]
    pr[Pull request touching the site] --> site
    site --> art[documentation-site artifact]
    art -->|publish is true, after the GitHub release| pages[publish-site: GitHub Pages]
    art -->|site target is test| test[test-site: test repository]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [198-207](../../../.github/workflows/README.md#L198), [346-347](../../../.github/workflows/README.md#L346), [524-555](../../../.github/workflows/README.md#L524), [580-582](../../../.github/workflows/README.md#L580), [605](../../../.github/workflows/README.md#L605) | +48 | −1 |
| [`.github/workflows/automerge.yml`](../../../.github/workflows/automerge.yml) | Modified | [17](../../../.github/workflows/automerge.yml#L17) | +1 | −1 |
| [`.github/workflows/docs-site.yml`](../../../.github/workflows/docs-site.yml) | Added | [1-58](../../../.github/workflows/docs-site.yml#L1) | +58 | −0 |
| [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) | Modified | [3-6](../../../.github/workflows/release.yml#L3), [37](../../../.github/workflows/release.yml#L37), [76-85](../../../.github/workflows/release.yml#L76), [390-439](../../../.github/workflows/release.yml#L390), [449](../../../.github/workflows/release.yml#L449), [458-459](../../../.github/workflows/release.yml#L458) | +68 | −2 |
| [`docs/index.md`](../../../docs/index.md) | Modified | [3-27](../../../docs/index.md#L3) | +25 | −1 |
| [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md) | Modified | [5-6](../../../docs/technical/adapters/gitlab.md#L5), [8](../../../docs/technical/adapters/gitlab.md#L8), [32](../../../docs/technical/adapters/gitlab.md#L32), [64](../../../docs/technical/adapters/gitlab.md#L64), [66](../../../docs/technical/adapters/gitlab.md#L66), [75](../../../docs/technical/adapters/gitlab.md#L75), [83-85](../../../docs/technical/adapters/gitlab.md#L83), [91](../../../docs/technical/adapters/gitlab.md#L91), [108](../../../docs/technical/adapters/gitlab.md#L108), [113](../../../docs/technical/adapters/gitlab.md#L113), [116](../../../docs/technical/adapters/gitlab.md#L116) | +14 | −14 |
| [`docs/technical/architecture.md`](../../../docs/technical/architecture.md) | Modified | [10](../../../docs/technical/architecture.md#L10), [36](../../../docs/technical/architecture.md#L36), [49](../../../docs/technical/architecture.md#L49), [83](../../../docs/technical/architecture.md#L83), [110](../../../docs/technical/architecture.md#L110) | +5 | −5 |
| [`docs/technical/coding-rules.md`](../../../docs/technical/coding-rules.md) | Modified | [6](../../../docs/technical/coding-rules.md#L6) | +1 | −1 |
| [`docs/technical/configuration.md`](../../../docs/technical/configuration.md) | Modified | [5](../../../docs/technical/configuration.md#L5), [123](../../../docs/technical/configuration.md#L123), [154](../../../docs/technical/configuration.md#L154), [159](../../../docs/technical/configuration.md#L159), [164](../../../docs/technical/configuration.md#L164), [167](../../../docs/technical/configuration.md#L167) | +6 | −6 |
| [`docs/technical/guides/pack.md`](../../../docs/technical/guides/pack.md) | Modified | [9-10](../../../docs/technical/guides/pack.md#L9), [324](../../../docs/technical/guides/pack.md#L324), [354](../../../docs/technical/guides/pack.md#L354) | +4 | −4 |
| [`docs/technical/interfaces/ai-tool.md`](../../../docs/technical/interfaces/ai-tool.md) | Modified | [5](../../../docs/technical/interfaces/ai-tool.md#L5), [7](../../../docs/technical/interfaces/ai-tool.md#L7), [119](../../../docs/technical/interfaces/ai-tool.md#L119), [129](../../../docs/technical/interfaces/ai-tool.md#L129), [137](../../../docs/technical/interfaces/ai-tool.md#L137), [177](../../../docs/technical/interfaces/ai-tool.md#L177) | +6 | −6 |
| [`docs/technical/interfaces/git-host.md`](../../../docs/technical/interfaces/git-host.md) | Modified | [7](../../../docs/technical/interfaces/git-host.md#L7), [91](../../../docs/technical/interfaces/git-host.md#L91), [187](../../../docs/technical/interfaces/git-host.md#L187) | +3 | −3 |
| [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md) | Modified | [6](../../../docs/technical/interfaces/language-pack.md#L6), [108](../../../docs/technical/interfaces/language-pack.md#L108) | +2 | −2 |
| [`docs/technical/interfaces/pm-tool.md`](../../../docs/technical/interfaces/pm-tool.md) | Modified | [5](../../../docs/technical/interfaces/pm-tool.md#L5), [40](../../../docs/technical/interfaces/pm-tool.md#L40), [59-60](../../../docs/technical/interfaces/pm-tool.md#L59), [176](../../../docs/technical/interfaces/pm-tool.md#L176) | +5 | −5 |
| [`docs/technical/layout.md`](../../../docs/technical/layout.md) | Modified | [4](../../../docs/technical/layout.md#L4), [47](../../../docs/technical/layout.md#L47), [68](../../../docs/technical/layout.md#L68) | +3 | −3 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [2-3](../../../mkdocs.yml#L2), [8](../../../mkdocs.yml#L8), [23-28](../../../mkdocs.yml#L23) | +9 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [68](../../../packaging/README.md#L68), [331-359](../../../packaging/README.md#L331), [435-443](../../../packaging/README.md#L435) | +39 | −5 |
| [`packaging/release/plan.py`](../../../packaging/release/plan.py) | Modified | [15](../../../packaging/release/plan.py#L15), [19-21](../../../packaging/release/plan.py#L19), [36-39](../../../packaging/release/plan.py#L36), [43-44](../../../packaging/release/plan.py#L43), [118-125](../../../packaging/release/plan.py#L118), [133-134](../../../packaging/release/plan.py#L133), [140-141](../../../packaging/release/plan.py#L140), [155-170](../../../packaging/release/plan.py#L155), [184-188](../../../packaging/release/plan.py#L184), [235-238](../../../packaging/release/plan.py#L235) | +47 | −5 |
| [`packaging/site/broken.py`](../../../packaging/site/broken.py) | Added | [1-28](../../../packaging/site/broken.py#L1) | +28 | −0 |
| [`packaging/site/link.py`](../../../packaging/site/link.py) | Added | [1-181](../../../packaging/site/link.py#L1) | +181 | −0 |
| [`packaging/site/parser.py`](../../../packaging/site/parser.py) | Added | [1-47](../../../packaging/site/parser.py#L1) | +47 | −0 |
| [`tests/ci/workflows/test_gitflow_workflows.py`](../../../tests/ci/workflows/test_gitflow_workflows.py) | Modified | [16](../../../tests/ci/workflows/test_gitflow_workflows.py#L16) | +1 | −1 |
| [`tests/layout/README.md`](../../../tests/layout/README.md) | Modified | [134-148](../../../tests/layout/README.md#L134), [209-214](../../../tests/layout/README.md#L209) | +21 | −1 |
| [`tests/layout/documentation/site/conftest.py`](../../../tests/layout/documentation/site/conftest.py) | Added | [1-38](../../../tests/layout/documentation/site/conftest.py#L1) | +38 | −0 |
| [`tests/layout/documentation/site/test_content.py`](../../../tests/layout/documentation/site/test_content.py) | Added | [1-55](../../../tests/layout/documentation/site/test_content.py#L1) | +55 | −0 |
| [`tests/layout/documentation/site/test_home.py`](../../../tests/layout/documentation/site/test_home.py) | Added | [1-39](../../../tests/layout/documentation/site/test_home.py#L1) | +39 | −0 |
| [`tests/layout/documentation/site/test_render.py`](../../../tests/layout/documentation/site/test_render.py) | Added | [1-83](../../../tests/layout/documentation/site/test_render.py#L1) | +83 | −0 |
| [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py) | Modified | [7](../../../tests/layout/documentation/test_site.py#L7), [48-57](../../../tests/layout/documentation/test_site.py#L48), [60](../../../tests/layout/documentation/test_site.py#L60), [80](../../../tests/layout/documentation/test_site.py#L80), [83-107](../../../tests/layout/documentation/test_site.py#L83) | +38 | −3 |
| [`tests/packaging/release/test_plan.py`](../../../tests/packaging/release/test_plan.py) | Modified | [83-88](../../../tests/packaging/release/test_plan.py#L83), [94](../../../tests/packaging/release/test_plan.py#L94), [101](../../../tests/packaging/release/test_plan.py#L101), [108](../../../tests/packaging/release/test_plan.py#L108), [121](../../../tests/packaging/release/test_plan.py#L121), [127](../../../tests/packaging/release/test_plan.py#L127), [190](../../../tests/packaging/release/test_plan.py#L190), [203-211](../../../tests/packaging/release/test_plan.py#L203), [213](../../../tests/packaging/release/test_plan.py#L213), [217](../../../tests/packaging/release/test_plan.py#L217), [231-299](../../../tests/packaging/release/test_plan.py#L231) | +92 | −10 |
| [`tests/packaging/release/workflow/test_build.py`](../../../tests/packaging/release/workflow/test_build.py) | Modified | [84-89](../../../tests/packaging/release/workflow/test_build.py#L84), [129](../../../tests/packaging/release/workflow/test_build.py#L129), [145](../../../tests/packaging/release/workflow/test_build.py#L145) | +8 | −1 |
| [`tests/packaging/release/workflow/test_publish.py`](../../../tests/packaging/release/workflow/test_publish.py) | Modified | [29](../../../tests/packaging/release/workflow/test_publish.py#L29), [55-70](../../../tests/packaging/release/workflow/test_publish.py#L55), [120](../../../tests/packaging/release/workflow/test_publish.py#L120), [137-139](../../../tests/packaging/release/workflow/test_publish.py#L137), [162-165](../../../tests/packaging/release/workflow/test_publish.py#L162), [190-193](../../../tests/packaging/release/workflow/test_publish.py#L190), [213](../../../tests/packaging/release/workflow/test_publish.py#L213), [228](../../../tests/packaging/release/workflow/test_publish.py#L228), [326-361](../../../tests/packaging/release/workflow/test_publish.py#L326), [381](../../../tests/packaging/release/workflow/test_publish.py#L381), [383](../../../tests/packaging/release/workflow/test_publish.py#L383) | +69 | −3 |
| [`tests/packaging/release/workflow/test_summary.py`](../../../tests/packaging/release/workflow/test_summary.py) | Modified | [27](../../../tests/packaging/release/workflow/test_summary.py#L27), [36-37](../../../tests/packaging/release/workflow/test_summary.py#L36) | +3 | −0 |
| [`tests/packaging/release/workflow/test_trigger.py`](../../../tests/packaging/release/workflow/test_trigger.py) | Modified | [24](../../../tests/packaging/release/workflow/test_trigger.py#L24), [33-34](../../../tests/packaging/release/workflow/test_trigger.py#L33), [114-118](../../../tests/packaging/release/workflow/test_trigger.py#L114) | +8 | −2 |
| [`tests/packaging/site/test_link.py`](../../../tests/packaging/site/test_link.py) | Added | [1-221](../../../tests/packaging/site/test_link.py#L1) | +221 | −0 |
| [`tests/packaging/site/test_parser.py`](../../../tests/packaging/site/test_parser.py) | Added | [1-82](../../../tests/packaging/site/test_parser.py#L1) | +82 | −0 |
| [`tests/packaging/site/workflow/test_docs_site.py`](../../../tests/packaging/site/workflow/test_docs_site.py) | Added | [1-150](../../../tests/packaging/site/workflow/test_docs_site.py#L1) | +150 | −0 |
| **36 files** | | | **+1508** | **−85** |
<!-- /changes -->

- [`.github/workflows/docs-site.yml`](../../../.github/workflows/docs-site.yml), lines
  [`1-58`](../../../.github/workflows/docs-site.yml#L1-L58): new reusable workflow, the one place the site is built and
  checked. It reads no secret.
- [`.github/workflows/release.yml`](../../../.github/workflows/release.yml): the `site` job
  ([`76-84`](../../../.github/workflows/release.yml#L76-L84)), the `publish-site` and `test-site` jobs
  ([`390-438`](../../../.github/workflows/release.yml#L390-L438)), the three of them in the summary's `needs`
  ([`449`](../../../.github/workflows/release.yml#L449), [`458-459`](../../../.github/workflows/release.yml#L458-L459))
  and the `site-target` output ([`37`](../../../.github/workflows/release.yml#L37)).
- [`.github/workflows/automerge.yml`](../../../.github/workflows/automerge.yml), line
  [`17`](../../../.github/workflows/automerge.yml#L17): `Documentation site` is added to the workflows waited for.
- [`.github/workflows/README.md`](../../../.github/workflows/README.md): the diagram
  ([`198-207`](../../../.github/workflows/README.md#L198-L207)), the release jobs and the person's actions
  ([`524-540`](../../../.github/workflows/README.md#L524-L540)), a section for the new workflow
  ([`542-554`](../../../.github/workflows/README.md#L542-L554)) and the settings table
  ([`580-582`](../../../.github/workflows/README.md#L580-L582)).
- [`mkdocs.yml`](../../../mkdocs.yml): the public address and the copyright line
  ([`2-3`](../../../mkdocs.yml#L2-L3)), no third-party font ([`8`](../../../mkdocs.yml#L8)) and the Mermaid fence
  ([`23-28`](../../../mkdocs.yml#L23-L28)).
- [`docs/index.md`](../../../docs/index.md), lines [`3-27`](../../../docs/index.md#L3-L27): the home page, with a
  diagram and a link to each entry point.
- [`docs/technical/architecture.md`](../../../docs/technical/architecture.md),
  [`docs/technical/layout.md`](../../../docs/technical/layout.md),
  [`docs/technical/coding-rules.md`](../../../docs/technical/coding-rules.md),
  [`docs/technical/configuration.md`](../../../docs/technical/configuration.md),
  [`docs/technical/guides/pack.md`](../../../docs/technical/guides/pack.md),
  [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md),
  [`docs/technical/interfaces/ai-tool.md`](../../../docs/technical/interfaces/ai-tool.md),
  [`docs/technical/interfaces/git-host.md`](../../../docs/technical/interfaces/git-host.md),
  [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md) and
  [`docs/technical/interfaces/pm-tool.md`](../../../docs/technical/interfaces/pm-tool.md): relative links to pages the
  site leaves out now point to the develop branch on GitHub, so that the strict build passes
  (for example [`docs/technical/architecture.md:10`](../../../docs/technical/architecture.md#L10)).
- [`packaging/release/plan.py`](../../../packaging/release/plan.py): the test tag pattern and targets
  ([`43-44`](../../../packaging/release/plan.py#L43-L44)), `test_tag`
  ([`118-124`](../../../packaging/release/plan.py#L118-L124)), `site_target`
  ([`155-169`](../../../packaging/release/plan.py#L155-L169)), the test tag sentence
  ([`184-188`](../../../packaging/release/plan.py#L184-L188)) and the output
  ([`235-238`](../../../packaging/release/plan.py#L235-L238)).
- [`packaging/site/link.py`](../../../packaging/site/link.py), [`packaging/site/parser.py`](../../../packaging/site/parser.py)
  and [`packaging/site/broken.py`](../../../packaging/site/broken.py): new standard-library link checker, one class per
  file.
- [`packaging/README.md`](../../../packaging/README.md): the site's subsection
  ([`331-359`](../../../packaging/README.md#L331-L359)) and the structure tree
  ([`435-443`](../../../packaging/README.md#L435-L443)).
- [`tests/packaging/site/test_link.py`](../../../tests/packaging/site/test_link.py),
  [`tests/packaging/site/test_parser.py`](../../../tests/packaging/site/test_parser.py) and
  [`tests/packaging/site/workflow/test_docs_site.py`](../../../tests/packaging/site/workflow/test_docs_site.py): new
  tests of the checker and of the workflow.
- [`tests/packaging/release/test_plan.py`](../../../tests/packaging/release/test_plan.py),
  [`tests/packaging/release/workflow/test_build.py`](../../../tests/packaging/release/workflow/test_build.py),
  [`tests/packaging/release/workflow/test_publish.py`](../../../tests/packaging/release/workflow/test_publish.py),
  [`tests/packaging/release/workflow/test_summary.py`](../../../tests/packaging/release/workflow/test_summary.py),
  [`tests/packaging/release/workflow/test_trigger.py`](../../../tests/packaging/release/workflow/test_trigger.py) and
  [`tests/ci/workflows/test_gitflow_workflows.py`](../../../tests/ci/workflows/test_gitflow_workflows.py): the site
  target, the three site jobs and the new workflow waited for.
- [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py): reads
  [`mkdocs.yml`](../../../mkdocs.yml) with its custom tags
  ([`48-56`](../../../tests/layout/documentation/test_site.py#L48-L56)) and checks the new settings
  ([`80-106`](../../../tests/layout/documentation/test_site.py#L80-L106)).
- [`tests/layout/documentation/site/conftest.py`](../../../tests/layout/documentation/site/conftest.py),
  [`tests/layout/documentation/site/test_render.py`](../../../tests/layout/documentation/site/test_render.py),
  [`tests/layout/documentation/site/test_content.py`](../../../tests/layout/documentation/site/test_content.py) and
  [`tests/layout/documentation/site/test_home.py`](../../../tests/layout/documentation/site/test_home.py): tests of
  the built site and the home page.
- [`tests/layout/README.md`](../../../tests/layout/README.md): describes these tests
  ([`134-147`](../../../tests/layout/README.md#L134-L147), [`209-214`](../../../tests/layout/README.md#L209-L214)).

## 🧪 How to test it

The site and packaging tests, which build the site with MkDocs in strict mode:

```bash
uv run pytest tests/layout/documentation -n 2
uv run pytest tests/packaging -n 2
```

The same build and link check as the workflow, by hand:

```bash
uv run --locked mkdocs build --strict --site-dir site
HSCAFFOLD_SITE_FOLDER=site uv run --no-project python packaging/site/link.py
```

The workflows were not run on GitHub. Before the first release, the person turns on GitHub Pages, allows the `v*` tags
in the `github-pages` environment, and creates the test repository and its token.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 43821 passed, 59 skipped, 73 xfailed.
- [pytest of the harness and CI](tests-evidences/pytest-harness.txt): 4366 passed.
- [mypy](tests-evidences/mypy.txt): no issues in 7049 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 18 files already formatted.
- [Onto develop](tests-evidences/onto-develop.txt): the checks ran on a commit holding `origin/develop`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): passed.
- [Verdict](tests-evidences/verdict.json): every check passed.

## 🧐 Assumptions accepted

- K01: one closing sentence on a clean site too; exit 2 and no traceback for a missing folder; `resolve()` compared
  after `Path.resolve()`: consistent with the pinned `main()` and `resolve()` contract.
- K02: the refusal of a test tag of another version is only required to name the tag, and the dry-run and
  out-of-`EVENTS` reason sentences of a test tag are untested: the interface pins neither.
- K03: no top-level key beyond `name`, `on`, `permissions` and `jobs`; free one-sentence descriptions; one-line `run`
  scalars: these match the pinned workflow contract.
- K05: [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py) free to edit (T5.27
  merged); Mermaid pages found by scanning `docs/` with the `exclude_docs` list; manual pages expected in the search
  index; `HSCAFFOLD_SITE_COPYRIGHT` unset when the tests run: all reasonable.
- K07: the test-tag reason sentence for any event outside a dry run
  ([`.github/workflows/release.yml`](../../../.github/workflows/release.yml) never runs on `pull_request`); a test tag
  in a dry run keeps the not-a-release sentence; a test tag of another version is refused in a dry run too, as a release
  tag is: conservative and consistent.
- K08: [`mkdocs.yml`](../../../mkdocs.yml) free to edit, with T5.27's parity page entry kept in the navigation:
  accepted.
- K09: repository link to `gpbcom/harness-scaffold` and the introduction taken from the Overview of
  [`README.md`](../../../README.md): no invented fact.
- K10: free wording of the input descriptions and opening comment; a pull request that changes `.github/workflows/` is
  left to the person by automerge (TKT-15): accepted.
- K06: the pending K06 patch applied unchanged; links from `docs/technical` to excluded pages (`docs/specs`, README
  files) rewritten as GitHub develop URLs, as [`docs/index.md`](../../../docs/index.md) and the manual already do;
  footer links kept as GitHub URLs: needed for the strict build of AC1.
- K11: the workflow was not run on GitHub, and Pages, the test repository variable and its token are the person's
  settings: matches the [TICKET.md](TICKET.md) assumption on AC3 and AC4.
- K12: a new section 16 for [`.github/workflows/docs-site.yml`](../../../.github/workflows/docs-site.yml) with no
  renumbering; person actions named in the release section; exit codes taken from
  [`packaging/site/link.py`](../../../packaging/site/link.py); tag, variable and secret names taken from the code:
  accepted.
- TICKET: a site test tag publishes the site alone to a test target and no channel, which never touches the public
  site. This settles the gap between REQ-T11-02's test tag and REQ-T10-07's "publishes nothing": accepted, since
  `site_target()` is `test` only for that tag, outside a dry run, and `publish()` stays false.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/packaging/site/test_link.py`](../../../tests/packaging/site/test_link.py), [`tests/layout/documentation/site/test_render.py`](../../../tests/layout/documentation/site/test_render.py) | Nothing in the tests runs the checker over the real strict build. Add a test that runs [`packaging/site/link.py`](../../../packaging/site/link.py) with `HSCAFFOLD_SITE_FOLDER` set to the `built_site` folder and expects exit 0. Also add a unit test for the sitemap public-path branch of `SiteLinkCheck.resolve` and `_public_path`, for example a `404.html` linking `/harness-scaffold/assets/x.css` with a `sitemap.xml` under `https://host/harness-scaffold/`. Today that branch is only checked by CI on GitHub. (K06, K01) |
| [`packaging/site/link.py`](../../../packaging/site/link.py) | `_public_path()` reads and parses `sitemap.xml` again for every root-relative link. Compute it once per `broken()` run, for example by passing it to `resolve`. It also misses the bare public path with no trailing slash (`/harness-scaffold`). (K06) |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | The person's actions should also say that the `github-pages` environment's deployment rules must allow the release tags (`v*`). By default the environment only allows the default branch, so `publish-site` on a tag would be refused at the first release (AC4). (K12) |
| [`packaging/release/push.sh`](../../../packaging/release/push.sh), [`.github/workflows/README.md`](../../../.github/workflows/README.md) | The script copies the site into `docs/` of the test repository and never removes stale files, so the test target keeps pages an earlier test tag published. Also, `site_url` points at the production address, so `404.html` and the canonical links of the test copy lead to the production site. Either clear the target folder before the copy for the site, or document both limits. (K11, K12) |
| [`mkdocs.yml`](../../../mkdocs.yml), [`.github/workflows/docs-site.yml`](../../../.github/workflows/docs-site.yml) | The default copyright is "Harness-Scaffold, development version" (with a comma) and the workflow writes "Harness-Scaffold development version" (without one). Pick one form. (K08, K10) |
