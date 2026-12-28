# 🎫 T9.12: Release 1.0

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)
- [📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
- [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)
- [📌 REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)
- [📜 D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [📏 BR-F6-03: A release reaches the main branch by itself](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)
- [📏 BR-F6-01: Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [🗃️ E-F6-03: Release](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)
- [🔀 FL-F6-02: Release a version](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md)
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [GitHub adapter](../../technical/adapters/github.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.12 (Release 1.0) is mostly something the person does. They make the release itself: run the head-to-head in full, run the release flow, push the tag, publish every channel, install on clean machines and check that the site shows 1.0. No agent tags, merges, publishes or starts a release (REQ-T08-04, BR-F6-03). The flow refuses an agent in any case. So no agent writes CHANGELOG.md or docs/releases/ by hand. The plan only gets the repository ready for that release, in 8 tasks:

- **Version:** K01 tests that the project version is a final x.y.z of at least 1.0.0. The test checks that the pipeline's plan.py publishes it for the tag v<version>, and that uv.lock and the installed package carry the same version. K02 sets 1.0.0 in pyproject.toml and uv.lock.
- **Site:** K03 tests that the site gets a Head-to-head section holding docs/head-to-head/result.md and that the home page names the project version. The method README stays out of the site. K04 changes mkdocs.yml and K05 changes docs/index.md.
- **Claim check:** K06 extends the existing check to the root CHANGELOG.md, so the 1.0 changelog cannot claim a win that the result does not show (REQ-T11-06).
- **READMEs:** K07 and K08 update the READMEs above every changed file (TKT-29), including the root README's `hscaffold 1.0.0` output line.

The test tasks K01, K03 and K06 come first. The configuration tasks follow, then the documents.

The relayed request "Update the GitHub board. The PR is merged." was addressed to the coordinator, not to the planner. This plan does nothing for it (TKT-19).

The local checkout (b9289bf80) does not hold T9.10's changes yet: docs-site.yml is missing and mkdocs.yml and docs/index.md are older. Each brief therefore says to edit the files as T9.10 left them on origin/develop.

## 🧐 Assumptions

- The person starts the release, creates what it needs outside the repository (package index, tap, winget and Scoop repositories, tokens, GitHub Pages) and no agent tags, merges or publishes. Whether those settings exist is not verified, so criteria 3 to 6 can be checked only after the person's release.
- How the F6 release flow combines with this repository's `.github/workflows/release.yml`, which starts on a `v*` tag, is not settled for Harness-Scaffold's own 1.0. The most conservative option is to use the existing `release/` branch, automerge and tag pipeline, with no new publishing path.
- The roadmap writes the tag as `1.0.0`; E-F6-03 and `release.yml` use `v<version>`, so the tag is taken to be `v1.0.0`, with its files under `docs/releases/v1.0.0/`.
- `pyproject.toml` holds version `0.1.0.dev0`, and the pipeline refuses a tag that differs from it, so the ticket sets `1.0.0`, though the roadmap row names only `CHANGELOG.md` and `docs/releases/`.
- `docs/head-to-head/result.md` is still a stand-in result with the full run pending. The maintainer runs it with the real tools before 1.0, and no score is written by an agent.
- "Published with the release" may need `docs/head-to-head/` to enter the built site, which `mkdocs.yml` leaves out today; publishing it is taken to be part of this ticket.
- [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) (signing) is open: the release notes say which artefacts are unsigned.
- [Q1](../../specs/07-questions/q1-minimum-python-version.md) (Python versions of the PyPI package) is open: the versions the package declares today are kept.
- The specifications used here are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items.
- The relayed user request "Update the GitHub board. The PR is merged." was addressed to the coordinator. The planner was not asked to do it and did nothing for it (TKT-19).
- The local checkout (b9289bf80) does not hold T9.10's merged changes (`.github/workflows/docs-site.yml` is missing, and `mkdocs.yml` and `docs/index.md` are older). The run is taken to start from a `feature/tickets` synced with `origin/develop`, and K03, K04 and K05 edit `mkdocs.yml`, `docs/index.md` and `tests/layout/documentation/test_site.py` as T9.10 left them.
- No agent writes `CHANGELOG.md` or `docs/releases/v1.0.0/`, tags, merges, publishes or starts the release (REQ-T08-04, BR-F6-03). `ReleaseFlow` refuses an agent, and documents written by hand would stand in for the test reports of BR-F6-03. They are written by the person's run of the release flow of F6, so criteria 2 to 6 are checked only after the person's release.
- This repository has no `harness.yaml` at its root, so `hscaffold release` cannot read a configuration here yet. How the person runs the F6 flow for Harness-Scaffold's own 1.0 is not settled. The most conservative option is kept: the existing `release/` branch, automerge and the `v*` tag pipeline of `.github/workflows/release.yml`, with no new publishing path and no `harness.yaml` added by this ticket.
- The tag is `v1.0.0`, with the files under `docs/releases/v1.0.0/` (E-F6-03, `release.yml`, `packaging/release/plan.py`). The version in `pyproject.toml` and `uv.lock` is set to `1.0.0`. The version test asks for a final x.y.z version of at least 1.0.0, not the literal 1.0.0, so it still holds after the next release.
- "Published with the release" (REQ-T11-06) means that `docs/head-to-head/result.md` enters the built site, under a new last navigation section named Head-to-head. The method page `docs/head-to-head/README.md` stays out, as every README does. The section name is not given by the specifications.
- "The site shows 1.0" (REQ-T11-02) means that the home page `docs/index.md` names `Harness-Scaffold 1.0.0`, checked against the version in `pyproject.toml`. The specifications name no other way to show the version.
- `docs/head-to-head/result.md` stays the stand-in result until the maintainer's paid full run (criterion 1). No task edits it or writes a score, and no page says the engine beats a contender.
- The claim check of T9.15 is extended to the root `CHANGELOG.md`, because the changelog is a page of the release. The release notes under `docs/releases/` are already read by it.
- The marks "coming with the 1.0 release" in the root README stay until the person confirms that each channel of D17 published 1.0. The install on clean machines of Windows, macOS and Linux with the demo's commands is the person's acceptance, after publication, and adds no workflow.
- Q4 (signing) is open. The generic release-notes template of the engine is not changed for one project. The person adds the sentence naming the unsigned binaries to the notes the flow writes on `release/1.0.0`, as `docs/manual/install.md` and `.github/workflows/README.md` already say they are unsigned.
- Q1 is open: the Python versions and classifiers of `pyproject.toml` are kept as they are.
- Settings outside the repository are the person's to create before the release: GitHub Pages and its test repository, PyPI trusted publishing, the tap, winget and Scoop repositories, and their tokens. No task checks them.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K03](#k03), [K06](#k06) | 3 of 3 |
| 2 | [K02](#k02), [K04](#k04), [K08](#k08) | 3 of 3 |
| 3 | [K05](#k05) | 1 of 1 |
| 4 | [K07](#k07) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the project version is the 1.0 release version the pipeline publishes | 🧪 test-writer | none | [K02](#k02), [K08](#k08) |
| 1 | [K03](#k03) Tests: the site publishes the head-to-head result and names the version | 🧪 test-writer | none | [K04](#k04), [K08](#k08), [K05](#k05) |
| 1 | [K06](#k06) The claim check reads the root CHANGELOG.md, with its tests | 🧪 test-writer | none | [K08](#k08) |
| 2 | [K02](#k02) Set the project version to 1.0.0 in pyproject.toml and uv.lock | 🐍 implementer | [K01](#k01) | [K05](#k05), [K07](#k07) |
| 2 | [K04](#k04) Publish the head-to-head result in the site's navigation | 🐍 implementer | [K03](#k03) | [K07](#k07) |
| 2 | [K08](#k08) Test READMEs for the version, site and claim-check tests | 📝 doc-writer | [K01](#k01), [K03](#k03), [K06](#k06) | none |
| 3 | [K05](#k05) The site's home page shows the 1.0 version and links the head-to-head | 📝 doc-writer | [K02](#k02), [K03](#k03) | [K07](#k07) |
| 4 | [K07](#k07) Root, docs and head-to-head READMEs for the 1.0 version and the published result | 📝 doc-writer | [K02](#k02), [K04](#k04), [K05](#k05) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the project version is the 1.0 release version the pipeline publishes"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the site publishes the head-to-head result and names the version"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>The claim check reads the root CHANGELOG.md, with its tests"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K02["K02 · 🐍 implementer<br/>Set the project version to 1.0.0 in pyproject.toml and uv.lock"]:::implementer
    K04["K04 · 🐍 implementer<br/>Publish the head-to-head result in the site's navigation"]:::implementer
    K08["K08 · 📝 doc-writer<br/>Test READMEs for the version, site and claim-check tests"]:::doc_writer
  end
  subgraph W3["Wave 3"]
    direction TB
    K05["K05 · 📝 doc-writer<br/>The site's home page shows the 1.0 version and links the head-to-head"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K07["K07 · 📝 doc-writer<br/>Root, docs and head-to-head READMEs for the 1.0 version and the published result"]:::doc_writer
  end
  K01 --> K02
  K03 --> K04
  K01 --> K08
  K03 --> K08
  K06 --> K08
  K02 --> K05
  K03 --> K05
  K02 --> K07
  K04 --> K07
  K05 --> K07
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the project version is the 1.0 release version the pipeline publishes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K02](#k02), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/test_version.py`

**Done when:** `uv run pytest tests/packaging/release/test_version.py -n 2` collects the 5 tests. They fail only on the version `0.1.0.dev0`, never on an import or a collection error. `uv run ruff check tests/packaging/release/test_version.py` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `tests/packaging/release/test_version.py` with one class `TestProjectVersion`. It checks that the repository carries a final release version that the release pipeline publishes. Specifications: TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, the assumption on `pyproject.toml` and the tag `v1.0.0`); REQ-T10-07 (`docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md`: one tag starts the pipeline, which refuses a tag that differs from the project version); E-F6-03 (`docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md`: version `x.y.z`, tag `v<version>`); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`); the roadmap row of T9.12 (`docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25`).

Tests, each named as a sentence:
1. `test_the_project_version_is_a_final_release_version`: `[project].version` of `pyproject.toml` (read with `tomllib`) matches `^\d+\.\d+\.\d+$`. It has no `.dev`, `a`, `b` or `rc` suffix.
2. `test_the_project_version_is_at_least_one_zero`: its major number is `>= 1`. Write no literal `1.0.0` in the test, so it still holds after the next release.
3. `test_the_release_tag_of_the_version_publishes_it`: load `packaging/release/plan.py` by path, as `tests/packaging/release/test_plan.py` does (`importlib.util.spec_from_file_location`). Build `ReleasePlan("push", "tag", f"v{version}", False, ReleasePlan.project_version(ROOT / "pyproject.toml"))`. Check that `version()` returns the project version and that `publish()` and `release_tag()` are `True`.
4. `test_the_lock_records_the_project_version`: in `uv.lock` (read with `tomllib`), the `[[package]]` named `harness-scaffold` has the version of `pyproject.toml`.
5. `test_the_installed_package_has_the_project_version`: `importlib.metadata.version("harness-scaffold")` equals the version of `pyproject.toml`.

Use `ROOT = Path(__file__).resolve().parents[3]`. Do not use `unittest.mock`, docstrings, banners or import comments, and add no `__init__.py`. The folder then holds 5 Python files, which is the limit. Do not change `test_plan.py` or any other file. Until K02 sets `1.0.0`, tests 1 to 4 fail on the current `0.1.0.dev0`. That is expected, as these tests are written before the change.

Interface (the tests and the code meet on it): Configuration contract (no new module is created):
- `pyproject.toml`: `[project].version` is the string `"1.0.0"`, a final `x.y.z` matching `^\d+\.\d+\.\d+$`, major `>= 1`.
- `uv.lock`: the `[[package]]` table with `name = "harness-scaffold"` has `version = "1.0.0"`.
- After `uv sync`, `importlib.metadata.version("harness-scaffold") == "1.0.0"`.

The existing module the tests use is not changed. It is a script, loaded by path with `importlib.util.spec_from_file_location("plan", ROOT / "packaging" / "release" / "plan.py")`:
- class `ReleasePlan` (no base)
  - `TAG: ClassVar[re.Pattern[str]]` = `^v(\d+\.\d+\.\d+)$`
  - `PYPROJECT: ClassVar[str]` = `"pyproject.toml"`
  - `EVENTS: ClassVar[Tuple[str, ...]]` = `("push", "workflow_dispatch")`
  - `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`
  - `@staticmethod def project_version(pyproject: Path) -> str`, which raises `FileNotFoundError` for a missing file and `ValueError` for a file with no string `[project].version`
  - `def release_tag(self) -> bool`
  - `def version(self) -> str`, which raises `ValueError` when the version is blank or a release tag names another version
  - `def publish(self) -> bool`

Test file: `tests/packaging/release/test_version.py`, class `TestProjectVersion`, with `ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]` and the tests `test_the_project_version_is_a_final_release_version`, `test_the_project_version_is_at_least_one_zero`, `test_the_release_tag_of_the_version_publishes_it`, `test_the_lock_records_the_project_version` and `test_the_installed_package_has_the_project_version`.

### <a id="k03"></a>K03: Tests: the site publishes the head-to-head result and names the version

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K04](#k04), [K08](#k08), [K05](#k05) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/test_site.py`

**Done when:** `uv run pytest tests/layout/documentation/test_site.py -n 2` collects every test. The new or changed ones fail only on the missing Head-to-head section, the `/head-to-head/` exclusion or the home-page version, never on a collection error. `uv run ruff check tests/layout/documentation/test_site.py` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Extend `tests/layout/documentation/test_site.py` (class `TestDocumentationSite`). Start from the file as T9.10 left it on `origin/develop`, and keep every test it holds. The tests check that the 1.0 site publishes the scored head-to-head and shows the version. Specifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`: the result is published with 1.0, its exit test); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`: the site published at each release); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, criteria 5 and 6, and the assumption that `docs/head-to-head/` enters the built site).

Changes:
1. `SECTIONS` becomes `["Home", "User manual", "Technical documentation", "Head-to-head"]`. Add `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = ["head-to-head/result.md"]`. `test_the_navigation_is_exactly_the_planned_one` also asserts `self._paths(nav[3]) == self.HEAD_TO_HEAD_PAGES`.
2. New `test_the_head_to_head_result_is_not_excluded`: no line of `exclude_docs` excludes `head-to-head/` as a folder. Only the `README.md` patterns may still match it.
3. New `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(built_site)`: `site/head-to-head/result/index.html` is a file, and `site/head-to-head/index.html` does not exist.
4. New `test_the_home_page_names_the_project_version`: the text of `docs/index.md` holds `f"Harness-Scaffold {version}"`, where `version` is `[project].version` of `pyproject.toml` (read with `tomllib`).

Keep the class's style: the `built_site` fixture of `tests/layout/documentation/conftest.py`, no mock, no docstring. Change no other file. Until K02, K04 and K05 are integrated, these tests fail on the navigation, the exclusion and the home page. That is expected, as these tests are written before the change.

Interface (the tests and the code meet on it): Site contract (no Python module is created):
- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.
- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.
- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.
- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`
- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.

Test file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:
- `SECTIONS: ClassVar[List[str]] = ["Home", "User manual", "Technical documentation", "Head-to-head"]`
- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = ["head-to-head/result.md"]`
- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.

### <a id="k06"></a>K06: The claim check reads the root CHANGELOG.md, with its tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/claim/claim.py`
- `tests/e2e/benchmark/claim/test_claim.py`

**Done when:** `uv run pytest tests/e2e/benchmark/claim -n 2` passes, the two new tests included. `uv run ruff check tests/e2e/benchmark/claim` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

The 1.0 changelog is written at the root as `CHANGELOG.md` by the release flow (`ReleaseDocuments.CHANGELOG_FILE`). It is a page of the release, but `ClaimCheck.pages()` reads only every `README.md` and the Markdown under `docs/`. Extend the check so that no page of the release claims to beat a contender on a criterion the result does not show. Specifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`, criterion 4); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`: the changelog of a release); E-F6-03 (`docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, criterion 6).

In `tests/e2e/benchmark/claim/claim.py`:
- add `ROOT_PAGES: ClassVar[Tuple[str, ...]] = ("CHANGELOG.md",)`, listed under `Attributes:`;
- make `pages()` also return each file of `ROOT_PAGES` directly under the root that exists, under the same `_checked` rules, sorted and once each;
- update its `Returns:`.

Keep the banners, the Google docstrings and the British English of the file. In `tests/e2e/benchmark/claim/test_claim.py`, add two tests:
- `test_the_changelog_at_the_root_is_a_page`: a root `CHANGELOG.md` is listed by `pages()`, and a missing one is not;
- `test_a_claim_in_the_changelog_is_reported`: a line `Harness-Scaffold beats BMAD.` in the root `CHANGELOG.md` gives `CHANGELOG.md:<line>`.

Keep `test_the_pages_are_the_readmes_and_the_documents_sorted_and_once_each` passing unchanged, as its root has no changelog. `test_no_page_of_the_repository_claims_to_beat_a_contender` must still pass on the repository.

Interface (the tests and the code meet on it): Module `tests/e2e/benchmark/claim/claim.py`, class `ClaimCheck` (no base). What stays unchanged:
- `PATTERN: ClassVar[str]`, `SUBJECT: ClassVar[str] = "harness-scaffold"`
- `EXCLUDED: ClassVar[Tuple[str, ...]] = ("docs/specs/", "docs/tickets/")`
- `SKIPPED: ClassVar[Tuple[str, ...]] = (".git", ".venv", "node_modules", ".graphify", "__pycache__")`
- `def __init__(self, root: Path) -> None` and the attribute `root: Path`
- `def _checked(self, page: Path) -> bool` and `def _shown(self, line: str, matrix: Optional[ScoreMatrix]) -> bool`
- `def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]`, which returns `<path from the root>:<line number>` of each claim the result does not show, sorted

What is added or changed:
- `ROOT_PAGES: ClassVar[Tuple[str, ...]] = ("CHANGELOG.md",)`
- `def pages(self) -> List[Path]` returns every `README.md` under the root, every `*.md` under `root / "docs"` and every name of `ROOT_PAGES` directly under the root that is a file, each filtered by `_checked`, sorted, once each. It raises nothing.

`ScoreMatrix` is imported from `tests.e2e.benchmark.score.matrix`, as now.

Test file: `tests/e2e/benchmark/claim/test_claim.py`, class `TestClaimCheck`, with the new tests `test_the_changelog_at_the_root_is_a_page` and `test_a_claim_in_the_changelog_is_reported`.

### <a id="k02"></a>K02: Set the project version to 1.0.0 in pyproject.toml and uv.lock

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K05](#k05), [K07](#k07) |

**Files** (only this task may change them in its wave):

- `pyproject.toml`
- `uv.lock`

**Done when:** `uv run pytest tests/packaging/release -n 2` passes, `test_version.py` of K01 included. `uv run hscaffold --version` prints `hscaffold 1.0.0`. `git diff uv.lock` shows only the version line of `harness-scaffold` changed.

**Brief:**

Set the version of the engine to the 1.0 release version. In `pyproject.toml`, change only `[project].version` from `"0.1.0.dev0"` to `"1.0.0"`. Then run `uv lock` so that `uv.lock` records `version = "1.0.0"` for the `harness-scaffold` package. Keep every other pin of the lock as it is: do not upgrade (no `--upgrade`). Then run `uv sync`. Change nothing else: no classifier and no `requires-python`. Q1 (`docs/specs/07-questions/q1-minimum-python-version.md`) is open, so the declared Python versions stay as they are.

Specifications: TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`: the pipeline refuses a tag that differs from the project version, so the ticket sets `1.0.0`, with the tag `v1.0.0`); REQ-T10-07 (`docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md`); E-F6-03 (`docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md`); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`); D17 (`docs/specs/06-decisions/distribution/d17-install-channels.md`).

The line `hscaffold 0.1.0.dev0` in the root `README.md` is updated by K07, a doc-writer task. Until then `tests/layout/documentation/readme/test_quickstart.py::test_a_version_shown_as_output_is_that_of_the_project` fails: do not touch `README.md`. Do not tag, commit, push or start a release. The release is the person's (REQ-T08-04, `docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md`).

Interface (the tests and the code meet on it): Configuration contract (no new module is created):
- `pyproject.toml`: `[project].version` is the string `"1.0.0"`, a final `x.y.z` matching `^\d+\.\d+\.\d+$`, major `>= 1`.
- `uv.lock`: the `[[package]]` table with `name = "harness-scaffold"` has `version = "1.0.0"`.
- After `uv sync`, `importlib.metadata.version("harness-scaffold") == "1.0.0"`.

The existing module the tests use is not changed. It is a script, loaded by path with `importlib.util.spec_from_file_location("plan", ROOT / "packaging" / "release" / "plan.py")`:
- class `ReleasePlan` (no base)
  - `TAG: ClassVar[re.Pattern[str]]` = `^v(\d+\.\d+\.\d+)$`
  - `PYPROJECT: ClassVar[str]` = `"pyproject.toml"`
  - `EVENTS: ClassVar[Tuple[str, ...]]` = `("push", "workflow_dispatch")`
  - `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`
  - `@staticmethod def project_version(pyproject: Path) -> str`, which raises `FileNotFoundError` for a missing file and `ValueError` for a file with no string `[project].version`
  - `def release_tag(self) -> bool`
  - `def version(self) -> str`, which raises `ValueError` when the version is blank or a release tag names another version
  - `def publish(self) -> bool`

Test file: `tests/packaging/release/test_version.py`, class `TestProjectVersion`, with `ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]` and the tests `test_the_project_version_is_a_final_release_version`, `test_the_project_version_is_at_least_one_zero`, `test_the_release_tag_of_the_version_publishes_it`, `test_the_lock_records_the_project_version` and `test_the_installed_package_has_the_project_version`.

### <a id="k04"></a>K04: Publish the head-to-head result in the site's navigation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `mkdocs.yml`

**Done when:** `uv run mkdocs build --strict` exits 0 with no `WARNING` line. `uv run pytest tests/layout/documentation/test_site.py -n 2` passes every test but `test_the_home_page_names_the_project_version`, which waits for K02 and K05. `uv run pytest tests/layout/documentation/manual -n 2` passes.

**Brief:**

Edit `mkdocs.yml` as T9.10 left it on `origin/develop`. Read the current file first and keep every other key. Remove the line `/head-to-head/` from `exclude_docs`, and keep `README.md` and `**/README.md`, so that the method page `docs/head-to-head/README.md` stays out. At the end of `nav`, add the section `- Head-to-head:` with the single page `- head-to-head/result.md`. Do not edit `docs/head-to-head/result.md`: the head-to-head run writes it, and no agent writes a score.

Specifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`: the result is published with 1.0); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`); D18 (`docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, criterion 6 and the assumption on `mkdocs.yml`).

The build must stay strict and free of warnings. If `result.md` makes the build warn, report it in `blocked_by` and do not work around it.

Interface (the tests and the code meet on it): Site contract (no Python module is created):
- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.
- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.
- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.
- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`
- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.

Test file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:
- `SECTIONS: ClassVar[List[str]] = ["Home", "User manual", "Technical documentation", "Head-to-head"]`
- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = ["head-to-head/result.md"]`
- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.

### <a id="k08"></a>K08: Test READMEs for the version, site and claim-check tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01), [K03](#k03), [K06](#k06) | none |

**Files** (only this task may change them in its wave):

- `tests/README.md`
- `tests/layout/README.md`
- `tests/e2e/README.md`
- `tests/e2e/benchmark/README.md`

**Done when:** Each of these prints nothing: `python3 .claude/scripts/docs/readmes.py check --folder tests`, `python3 .claude/scripts/docs/readmes.py check --folder tests/layout`, `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` and `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e/benchmark`. `uv run pytest tests/e2e/benchmark/claim -n 2` passes.

**Brief:**

Update the READMEs above the test files this ticket changes (TKT-29, the `readme` skill in `.claude/skills/readme/`).
- **`tests/e2e/benchmark/README.md`:** the `claim/` row, the prose "A claim needs a result" and the Mermaid node say that the claim check also reads the root `CHANGELOG.md`, the changelog of a release (`ClaimCheck.ROOT_PAGES`).
- **`tests/e2e/README.md`:** the benchmark line, if it lists the pages the claim check reads.
- **`tests/layout/README.md`:** the documentation-site tests now check the Head-to-head section, the exclusion of the method README and the version on the home page.
- **`tests/README.md`:** the new `tests/packaging/release/test_version.py`, which checks that the project version is a final release version, at least 1.0.0, that the pipeline publishes for its tag, and that the lock and the installed package carry it.

Change only what these tests changed. Do not touch `.graphify/` folders.

Specifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`); REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`); REQ-T10-07 (`docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`). Write in plain British English, with no em dash and no claim that a contender is beaten.

### <a id="k05"></a>K05: The site's home page shows the 1.0 version and links the head-to-head

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K02](#k02), [K03](#k03) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `docs/index.md`

**Done when:** `uv run pytest tests/layout/documentation/test_site.py -n 2` passes, `test_the_home_page_names_the_project_version` included. `uv run mkdocs build --strict` prints no `WARNING`. `uv run pytest tests/e2e/benchmark/claim -n 2` passes.

**Brief:**

Edit `docs/index.md` as T9.10 left it on `origin/develop`. Read the current page first and keep its title and its links. Add the sentence `This is the documentation of Harness-Scaffold 1.0.0.` so that the published site shows 1.0. Add one plain sentence that links the published result of the head-to-head (`head-to-head/result.md`). It says only that the engine is compared with BMAD and OpenSpec, and that every criterion it does not strictly win is listed as a gap. Write no sentence that says Harness-Scaffold beats, outperforms or wins against a contender. The result is pending the person's full run, and `tests/e2e/benchmark/claim/` refuses such a line.

Specifications: REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`: the site shows the release); REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`: no page claims what the result does not show); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, criteria 5 and 6). Write in plain British English, with no em dash and links relative to `docs/`.

Interface (the tests and the code meet on it): Site contract (no Python module is created):
- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.
- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.
- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.
- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`
- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.

Test file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:
- `SECTIONS: ClassVar[List[str]] = ["Home", "User manual", "Technical documentation", "Head-to-head"]`
- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = ["head-to-head/result.md"]`
- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.

### <a id="k07"></a>K07: Root, docs and head-to-head READMEs for the 1.0 version and the published result

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K02](#k02), [K04](#k04), [K05](#k05) | none |

**Files** (only this task may change them in its wave):

- `README.md`
- `docs/README.md`
- `docs/head-to-head/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder docs` and `python3 .claude/scripts/docs/readmes.py check --folder docs/head-to-head` print nothing, and `python3 .claude/scripts/docs/readmes.py check` lists no gap for the root `README.md`. `uv run pytest tests/layout/documentation/readme -n 2` and `uv run pytest tests/e2e/benchmark/claim -n 2` pass.

**Brief:**

Update the READMEs above the files this ticket changes (TKT-29, the `readme` skill in `.claude/skills/readme/`).
- **Root `README.md`:** under "First run", the shown output becomes `hscaffold 1.0.0`, the version K02 set in `pyproject.toml`. `tests/layout/documentation/readme/test_quickstart.py::test_a_version_shown_as_output_is_that_of_the_project` checks it. Where the README lists the site or the documentation, say that the site now publishes the head-to-head result. Leave the marks "coming with the 1.0 release" of the channels as they are. Each channel is published only by the person's release, and no page claims what it does not show.
- **`docs/README.md`:** say that the site holds a Head-to-head section with `head-to-head/result.md`, the method page `head-to-head/README.md` staying out, and that the home page names the version.
- **`docs/head-to-head/README.md`:** under "Files", say that `result.md` is published on the site, in its Head-to-head section, with each release.

Write no sentence that says Harness-Scaffold beats, outperforms or wins against BMAD or OpenSpec. Do not touch `.graphify/` folders.

Specifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`); REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`); D17 (`docs/specs/06-decisions/distribution/d17-install-channels.md`); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`). Write in plain British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the project version is the 1.0 release version the pipeline publishes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/test_version.py"
    ],
    "brief": "Write `tests/packaging/release/test_version.py` with one class `TestProjectVersion`. It checks that the repository carries a final release version that the release pipeline publishes. Specifications: TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, the assumption on `pyproject.toml` and the tag `v1.0.0`); REQ-T10-07 (`docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md`: one tag starts the pipeline, which refuses a tag that differs from the project version); E-F6-03 (`docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md`: version `x.y.z`, tag `v<version>`); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`); the roadmap row of T9.12 (`docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25`).\n\nTests, each named as a sentence:\n1. `test_the_project_version_is_a_final_release_version`: `[project].version` of `pyproject.toml` (read with `tomllib`) matches `^\\d+\\.\\d+\\.\\d+$`. It has no `.dev`, `a`, `b` or `rc` suffix.\n2. `test_the_project_version_is_at_least_one_zero`: its major number is `>= 1`. Write no literal `1.0.0` in the test, so it still holds after the next release.\n3. `test_the_release_tag_of_the_version_publishes_it`: load `packaging/release/plan.py` by path, as `tests/packaging/release/test_plan.py` does (`importlib.util.spec_from_file_location`). Build `ReleasePlan(\"push\", \"tag\", f\"v{version}\", False, ReleasePlan.project_version(ROOT / \"pyproject.toml\"))`. Check that `version()` returns the project version and that `publish()` and `release_tag()` are `True`.\n4. `test_the_lock_records_the_project_version`: in `uv.lock` (read with `tomllib`), the `[[package]]` named `harness-scaffold` has the version of `pyproject.toml`.\n5. `test_the_installed_package_has_the_project_version`: `importlib.metadata.version(\"harness-scaffold\")` equals the version of `pyproject.toml`.\n\nUse `ROOT = Path(__file__).resolve().parents[3]`. Do not use `unittest.mock`, docstrings, banners or import comments, and add no `__init__.py`. The folder then holds 5 Python files, which is the limit. Do not change `test_plan.py` or any other file. Until K02 sets `1.0.0`, tests 1 to 4 fail on the current `0.1.0.dev0`. That is expected, as these tests are written before the change.\n\nInterface (the tests and the code meet on it): Configuration contract (no new module is created):\n- `pyproject.toml`: `[project].version` is the string `\"1.0.0\"`, a final `x.y.z` matching `^\\d+\\.\\d+\\.\\d+$`, major `>= 1`.\n- `uv.lock`: the `[[package]]` table with `name = \"harness-scaffold\"` has `version = \"1.0.0\"`.\n- After `uv sync`, `importlib.metadata.version(\"harness-scaffold\") == \"1.0.0\"`.\n\nThe existing module the tests use is not changed. It is a script, loaded by path with `importlib.util.spec_from_file_location(\"plan\", ROOT / \"packaging\" / \"release\" / \"plan.py\")`:\n- class `ReleasePlan` (no base)\n  - `TAG: ClassVar[re.Pattern[str]]` = `^v(\\d+\\.\\d+\\.\\d+)$`\n  - `PYPROJECT: ClassVar[str]` = `\"pyproject.toml\"`\n  - `EVENTS: ClassVar[Tuple[str, ...]]` = `(\"push\", \"workflow_dispatch\")`\n  - `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`\n  - `@staticmethod def project_version(pyproject: Path) -> str`, which raises `FileNotFoundError` for a missing file and `ValueError` for a file with no string `[project].version`\n  - `def release_tag(self) -> bool`\n  - `def version(self) -> str`, which raises `ValueError` when the version is blank or a release tag names another version\n  - `def publish(self) -> bool`\n\nTest file: `tests/packaging/release/test_version.py`, class `TestProjectVersion`, with `ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]` and the tests `test_the_project_version_is_a_final_release_version`, `test_the_project_version_is_at_least_one_zero`, `test_the_release_tag_of_the_version_publishes_it`, `test_the_lock_records_the_project_version` and `test_the_installed_package_has_the_project_version`.",
    "done_when": "`uv run pytest tests/packaging/release/test_version.py -n 2` collects the 5 tests. They fail only on the version `0.1.0.dev0`, never on an import or a collection error. `uv run ruff check tests/packaging/release/test_version.py` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Configuration contract (no new module is created):\n- `pyproject.toml`: `[project].version` is the string `\"1.0.0\"`, a final `x.y.z` matching `^\\d+\\.\\d+\\.\\d+$`, major `>= 1`.\n- `uv.lock`: the `[[package]]` table with `name = \"harness-scaffold\"` has `version = \"1.0.0\"`.\n- After `uv sync`, `importlib.metadata.version(\"harness-scaffold\") == \"1.0.0\"`.\n\nThe existing module the tests use is not changed. It is a script, loaded by path with `importlib.util.spec_from_file_location(\"plan\", ROOT / \"packaging\" / \"release\" / \"plan.py\")`:\n- class `ReleasePlan` (no base)\n  - `TAG: ClassVar[re.Pattern[str]]` = `^v(\\d+\\.\\d+\\.\\d+)$`\n  - `PYPROJECT: ClassVar[str]` = `\"pyproject.toml\"`\n  - `EVENTS: ClassVar[Tuple[str, ...]]` = `(\"push\", \"workflow_dispatch\")`\n  - `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`\n  - `@staticmethod def project_version(pyproject: Path) -> str`, which raises `FileNotFoundError` for a missing file and `ValueError` for a file with no string `[project].version`\n  - `def release_tag(self) -> bool`\n  - `def version(self) -> str`, which raises `ValueError` when the version is blank or a release tag names another version\n  - `def publish(self) -> bool`\n\nTest file: `tests/packaging/release/test_version.py`, class `TestProjectVersion`, with `ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]` and the tests `test_the_project_version_is_a_final_release_version`, `test_the_project_version_is_at_least_one_zero`, `test_the_release_tag_of_the_version_publishes_it`, `test_the_lock_records_the_project_version` and `test_the_installed_package_has_the_project_version`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the site publishes the head-to-head result and names the version",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/test_site.py"
    ],
    "brief": "Extend `tests/layout/documentation/test_site.py` (class `TestDocumentationSite`). Start from the file as T9.10 left it on `origin/develop`, and keep every test it holds. The tests check that the 1.0 site publishes the scored head-to-head and shows the version. Specifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`: the result is published with 1.0, its exit test); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`: the site published at each release); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, criteria 5 and 6, and the assumption that `docs/head-to-head/` enters the built site).\n\nChanges:\n1. `SECTIONS` becomes `[\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\"]`. Add `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = [\"head-to-head/result.md\"]`. `test_the_navigation_is_exactly_the_planned_one` also asserts `self._paths(nav[3]) == self.HEAD_TO_HEAD_PAGES`.\n2. New `test_the_head_to_head_result_is_not_excluded`: no line of `exclude_docs` excludes `head-to-head/` as a folder. Only the `README.md` patterns may still match it.\n3. New `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(built_site)`: `site/head-to-head/result/index.html` is a file, and `site/head-to-head/index.html` does not exist.\n4. New `test_the_home_page_names_the_project_version`: the text of `docs/index.md` holds `f\"Harness-Scaffold {version}\"`, where `version` is `[project].version` of `pyproject.toml` (read with `tomllib`).\n\nKeep the class's style: the `built_site` fixture of `tests/layout/documentation/conftest.py`, no mock, no docstring. Change no other file. Until K02, K04 and K05 are integrated, these tests fail on the navigation, the exclusion and the home page. That is expected, as these tests are written before the change.\n\nInterface (the tests and the code meet on it): Site contract (no Python module is created):\n- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.\n- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.\n- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.\n- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`\n- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.\n\nTest file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:\n- `SECTIONS: ClassVar[List[str]] = [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\"]`\n- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = [\"head-to-head/result.md\"]`\n- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.",
    "done_when": "`uv run pytest tests/layout/documentation/test_site.py -n 2` collects every test. The new or changed ones fail only on the missing Head-to-head section, the `/head-to-head/` exclusion or the home-page version, never on a collection error. `uv run ruff check tests/layout/documentation/test_site.py` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Site contract (no Python module is created):\n- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.\n- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.\n- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.\n- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`\n- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.\n\nTest file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:\n- `SECTIONS: ClassVar[List[str]] = [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\"]`\n- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = [\"head-to-head/result.md\"]`\n- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "The claim check reads the root CHANGELOG.md, with its tests",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/claim/claim.py",
      "tests/e2e/benchmark/claim/test_claim.py"
    ],
    "brief": "The 1.0 changelog is written at the root as `CHANGELOG.md` by the release flow (`ReleaseDocuments.CHANGELOG_FILE`). It is a page of the release, but `ClaimCheck.pages()` reads only every `README.md` and the Markdown under `docs/`. Extend the check so that no page of the release claims to beat a contender on a criterion the result does not show. Specifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`, criterion 4); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`: the changelog of a release); E-F6-03 (`docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, criterion 6).\n\nIn `tests/e2e/benchmark/claim/claim.py`:\n- add `ROOT_PAGES: ClassVar[Tuple[str, ...]] = (\"CHANGELOG.md\",)`, listed under `Attributes:`;\n- make `pages()` also return each file of `ROOT_PAGES` directly under the root that exists, under the same `_checked` rules, sorted and once each;\n- update its `Returns:`.\n\nKeep the banners, the Google docstrings and the British English of the file. In `tests/e2e/benchmark/claim/test_claim.py`, add two tests:\n- `test_the_changelog_at_the_root_is_a_page`: a root `CHANGELOG.md` is listed by `pages()`, and a missing one is not;\n- `test_a_claim_in_the_changelog_is_reported`: a line `Harness-Scaffold beats BMAD.` in the root `CHANGELOG.md` gives `CHANGELOG.md:<line>`.\n\nKeep `test_the_pages_are_the_readmes_and_the_documents_sorted_and_once_each` passing unchanged, as its root has no changelog. `test_no_page_of_the_repository_claims_to_beat_a_contender` must still pass on the repository.\n\nInterface (the tests and the code meet on it): Module `tests/e2e/benchmark/claim/claim.py`, class `ClaimCheck` (no base). What stays unchanged:\n- `PATTERN: ClassVar[str]`, `SUBJECT: ClassVar[str] = \"harness-scaffold\"`\n- `EXCLUDED: ClassVar[Tuple[str, ...]] = (\"docs/specs/\", \"docs/tickets/\")`\n- `SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\", \".graphify\", \"__pycache__\")`\n- `def __init__(self, root: Path) -> None` and the attribute `root: Path`\n- `def _checked(self, page: Path) -> bool` and `def _shown(self, line: str, matrix: Optional[ScoreMatrix]) -> bool`\n- `def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]`, which returns `<path from the root>:<line number>` of each claim the result does not show, sorted\n\nWhat is added or changed:\n- `ROOT_PAGES: ClassVar[Tuple[str, ...]] = (\"CHANGELOG.md\",)`\n- `def pages(self) -> List[Path]` returns every `README.md` under the root, every `*.md` under `root / \"docs\"` and every name of `ROOT_PAGES` directly under the root that is a file, each filtered by `_checked`, sorted, once each. It raises nothing.\n\n`ScoreMatrix` is imported from `tests.e2e.benchmark.score.matrix`, as now.\n\nTest file: `tests/e2e/benchmark/claim/test_claim.py`, class `TestClaimCheck`, with the new tests `test_the_changelog_at_the_root_is_a_page` and `test_a_claim_in_the_changelog_is_reported`.",
    "done_when": "`uv run pytest tests/e2e/benchmark/claim -n 2` passes, the two new tests included. `uv run ruff check tests/e2e/benchmark/claim` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `tests/e2e/benchmark/claim/claim.py`, class `ClaimCheck` (no base). What stays unchanged:\n- `PATTERN: ClassVar[str]`, `SUBJECT: ClassVar[str] = \"harness-scaffold\"`\n- `EXCLUDED: ClassVar[Tuple[str, ...]] = (\"docs/specs/\", \"docs/tickets/\")`\n- `SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\", \".graphify\", \"__pycache__\")`\n- `def __init__(self, root: Path) -> None` and the attribute `root: Path`\n- `def _checked(self, page: Path) -> bool` and `def _shown(self, line: str, matrix: Optional[ScoreMatrix]) -> bool`\n- `def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]`, which returns `<path from the root>:<line number>` of each claim the result does not show, sorted\n\nWhat is added or changed:\n- `ROOT_PAGES: ClassVar[Tuple[str, ...]] = (\"CHANGELOG.md\",)`\n- `def pages(self) -> List[Path]` returns every `README.md` under the root, every `*.md` under `root / \"docs\"` and every name of `ROOT_PAGES` directly under the root that is a file, each filtered by `_checked`, sorted, once each. It raises nothing.\n\n`ScoreMatrix` is imported from `tests.e2e.benchmark.score.matrix`, as now.\n\nTest file: `tests/e2e/benchmark/claim/test_claim.py`, class `TestClaimCheck`, with the new tests `test_the_changelog_at_the_root_is_a_page` and `test_a_claim_in_the_changelog_is_reported`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Set the project version to 1.0.0 in pyproject.toml and uv.lock",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "pyproject.toml",
      "uv.lock"
    ],
    "brief": "Set the version of the engine to the 1.0 release version. In `pyproject.toml`, change only `[project].version` from `\"0.1.0.dev0\"` to `\"1.0.0\"`. Then run `uv lock` so that `uv.lock` records `version = \"1.0.0\"` for the `harness-scaffold` package. Keep every other pin of the lock as it is: do not upgrade (no `--upgrade`). Then run `uv sync`. Change nothing else: no classifier and no `requires-python`. Q1 (`docs/specs/07-questions/q1-minimum-python-version.md`) is open, so the declared Python versions stay as they are.\n\nSpecifications: TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`: the pipeline refuses a tag that differs from the project version, so the ticket sets `1.0.0`, with the tag `v1.0.0`); REQ-T10-07 (`docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md`); E-F6-03 (`docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md`); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`); D17 (`docs/specs/06-decisions/distribution/d17-install-channels.md`).\n\nThe line `hscaffold 0.1.0.dev0` in the root `README.md` is updated by K07, a doc-writer task. Until then `tests/layout/documentation/readme/test_quickstart.py::test_a_version_shown_as_output_is_that_of_the_project` fails: do not touch `README.md`. Do not tag, commit, push or start a release. The release is the person's (REQ-T08-04, `docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md`).\n\nInterface (the tests and the code meet on it): Configuration contract (no new module is created):\n- `pyproject.toml`: `[project].version` is the string `\"1.0.0\"`, a final `x.y.z` matching `^\\d+\\.\\d+\\.\\d+$`, major `>= 1`.\n- `uv.lock`: the `[[package]]` table with `name = \"harness-scaffold\"` has `version = \"1.0.0\"`.\n- After `uv sync`, `importlib.metadata.version(\"harness-scaffold\") == \"1.0.0\"`.\n\nThe existing module the tests use is not changed. It is a script, loaded by path with `importlib.util.spec_from_file_location(\"plan\", ROOT / \"packaging\" / \"release\" / \"plan.py\")`:\n- class `ReleasePlan` (no base)\n  - `TAG: ClassVar[re.Pattern[str]]` = `^v(\\d+\\.\\d+\\.\\d+)$`\n  - `PYPROJECT: ClassVar[str]` = `\"pyproject.toml\"`\n  - `EVENTS: ClassVar[Tuple[str, ...]]` = `(\"push\", \"workflow_dispatch\")`\n  - `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`\n  - `@staticmethod def project_version(pyproject: Path) -> str`, which raises `FileNotFoundError` for a missing file and `ValueError` for a file with no string `[project].version`\n  - `def release_tag(self) -> bool`\n  - `def version(self) -> str`, which raises `ValueError` when the version is blank or a release tag names another version\n  - `def publish(self) -> bool`\n\nTest file: `tests/packaging/release/test_version.py`, class `TestProjectVersion`, with `ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]` and the tests `test_the_project_version_is_a_final_release_version`, `test_the_project_version_is_at_least_one_zero`, `test_the_release_tag_of_the_version_publishes_it`, `test_the_lock_records_the_project_version` and `test_the_installed_package_has_the_project_version`.",
    "done_when": "`uv run pytest tests/packaging/release -n 2` passes, `test_version.py` of K01 included. `uv run hscaffold --version` prints `hscaffold 1.0.0`. `git diff uv.lock` shows only the version line of `harness-scaffold` changed.",
    "interface": "Configuration contract (no new module is created):\n- `pyproject.toml`: `[project].version` is the string `\"1.0.0\"`, a final `x.y.z` matching `^\\d+\\.\\d+\\.\\d+$`, major `>= 1`.\n- `uv.lock`: the `[[package]]` table with `name = \"harness-scaffold\"` has `version = \"1.0.0\"`.\n- After `uv sync`, `importlib.metadata.version(\"harness-scaffold\") == \"1.0.0\"`.\n\nThe existing module the tests use is not changed. It is a script, loaded by path with `importlib.util.spec_from_file_location(\"plan\", ROOT / \"packaging\" / \"release\" / \"plan.py\")`:\n- class `ReleasePlan` (no base)\n  - `TAG: ClassVar[re.Pattern[str]]` = `^v(\\d+\\.\\d+\\.\\d+)$`\n  - `PYPROJECT: ClassVar[str]` = `\"pyproject.toml\"`\n  - `EVENTS: ClassVar[Tuple[str, ...]]` = `(\"push\", \"workflow_dispatch\")`\n  - `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`\n  - `@staticmethod def project_version(pyproject: Path) -> str`, which raises `FileNotFoundError` for a missing file and `ValueError` for a file with no string `[project].version`\n  - `def release_tag(self) -> bool`\n  - `def version(self) -> str`, which raises `ValueError` when the version is blank or a release tag names another version\n  - `def publish(self) -> bool`\n\nTest file: `tests/packaging/release/test_version.py`, class `TestProjectVersion`, with `ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]` and the tests `test_the_project_version_is_a_final_release_version`, `test_the_project_version_is_at_least_one_zero`, `test_the_release_tag_of_the_version_publishes_it`, `test_the_lock_records_the_project_version` and `test_the_installed_package_has_the_project_version`.",
    "wave": 2
  },
  {
    "id": "K04",
    "title": "Publish the head-to-head result in the site's navigation",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "mkdocs.yml"
    ],
    "brief": "Edit `mkdocs.yml` as T9.10 left it on `origin/develop`. Read the current file first and keep every other key. Remove the line `/head-to-head/` from `exclude_docs`, and keep `README.md` and `**/README.md`, so that the method page `docs/head-to-head/README.md` stays out. At the end of `nav`, add the section `- Head-to-head:` with the single page `- head-to-head/result.md`. Do not edit `docs/head-to-head/result.md`: the head-to-head run writes it, and no agent writes a score.\n\nSpecifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`: the result is published with 1.0); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`); D18 (`docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, criterion 6 and the assumption on `mkdocs.yml`).\n\nThe build must stay strict and free of warnings. If `result.md` makes the build warn, report it in `blocked_by` and do not work around it.\n\nInterface (the tests and the code meet on it): Site contract (no Python module is created):\n- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.\n- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.\n- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.\n- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`\n- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.\n\nTest file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:\n- `SECTIONS: ClassVar[List[str]] = [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\"]`\n- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = [\"head-to-head/result.md\"]`\n- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.",
    "done_when": "`uv run mkdocs build --strict` exits 0 with no `WARNING` line. `uv run pytest tests/layout/documentation/test_site.py -n 2` passes every test but `test_the_home_page_names_the_project_version`, which waits for K02 and K05. `uv run pytest tests/layout/documentation/manual -n 2` passes.",
    "interface": "Site contract (no Python module is created):\n- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.\n- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.\n- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.\n- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`\n- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.\n\nTest file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:\n- `SECTIONS: ClassVar[List[str]] = [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\"]`\n- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = [\"head-to-head/result.md\"]`\n- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Test READMEs for the version, site and claim-check tests",
    "agent": "doc-writer",
    "depends_on": [
      "K01",
      "K03",
      "K06"
    ],
    "files": [
      "tests/README.md",
      "tests/layout/README.md",
      "tests/e2e/README.md",
      "tests/e2e/benchmark/README.md"
    ],
    "brief": "Update the READMEs above the test files this ticket changes (TKT-29, the `readme` skill in `.claude/skills/readme/`).\n- **`tests/e2e/benchmark/README.md`:** the `claim/` row, the prose \"A claim needs a result\" and the Mermaid node say that the claim check also reads the root `CHANGELOG.md`, the changelog of a release (`ClaimCheck.ROOT_PAGES`).\n- **`tests/e2e/README.md`:** the benchmark line, if it lists the pages the claim check reads.\n- **`tests/layout/README.md`:** the documentation-site tests now check the Head-to-head section, the exclusion of the method README and the version on the home page.\n- **`tests/README.md`:** the new `tests/packaging/release/test_version.py`, which checks that the project version is a final release version, at least 1.0.0, that the pipeline publishes for its tag, and that the lock and the installed package carry it.\n\nChange only what these tests changed. Do not touch `.graphify/` folders.\n\nSpecifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`); REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`); REQ-T10-07 (`docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`). Write in plain British English, with no em dash and no claim that a contender is beaten.",
    "done_when": "Each of these prints nothing: `python3 .claude/scripts/docs/readmes.py check --folder tests`, `python3 .claude/scripts/docs/readmes.py check --folder tests/layout`, `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` and `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e/benchmark`. `uv run pytest tests/e2e/benchmark/claim -n 2` passes.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K05",
    "title": "The site's home page shows the 1.0 version and links the head-to-head",
    "agent": "doc-writer",
    "depends_on": [
      "K02",
      "K03"
    ],
    "files": [
      "docs/index.md"
    ],
    "brief": "Edit `docs/index.md` as T9.10 left it on `origin/develop`. Read the current page first and keep its title and its links. Add the sentence `This is the documentation of Harness-Scaffold 1.0.0.` so that the published site shows 1.0. Add one plain sentence that links the published result of the head-to-head (`head-to-head/result.md`). It says only that the engine is compared with BMAD and OpenSpec, and that every criterion it does not strictly win is listed as a gap. Write no sentence that says Harness-Scaffold beats, outperforms or wins against a contender. The result is pending the person's full run, and `tests/e2e/benchmark/claim/` refuses such a line.\n\nSpecifications: REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`: the site shows the release); REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`: no page claims what the result does not show); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`, criteria 5 and 6). Write in plain British English, with no em dash and links relative to `docs/`.\n\nInterface (the tests and the code meet on it): Site contract (no Python module is created):\n- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.\n- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.\n- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.\n- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`\n- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.\n\nTest file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:\n- `SECTIONS: ClassVar[List[str]] = [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\"]`\n- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = [\"head-to-head/result.md\"]`\n- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.",
    "done_when": "`uv run pytest tests/layout/documentation/test_site.py -n 2` passes, `test_the_home_page_names_the_project_version` included. `uv run mkdocs build --strict` prints no `WARNING`. `uv run pytest tests/e2e/benchmark/claim -n 2` passes.",
    "interface": "Site contract (no Python module is created):\n- `mkdocs.yml` `nav` has its sections in this order: `Home`, `User manual`, `Technical documentation`, `Head-to-head`. The last one is `- Head-to-head:` followed by a list that holds only `head-to-head/result.md`. Every other entry stays as T9.10 left it.\n- `mkdocs.yml` `exclude_docs` no longer has the line `/head-to-head/`. The lines `README.md` and `**/README.md` stay, so `docs/head-to-head/README.md` (the method page) stays out of the site.\n- Built site (`mkdocs build --strict`, no warning): `site/head-to-head/result/index.html` exists and `site/head-to-head/index.html` does not.\n- `docs/index.md` holds the text `Harness-Scaffold <version>`, where `<version>` is `[project].version` of `pyproject.toml` (`1.0.0`). Its pinned sentence is `This is the documentation of Harness-Scaffold 1.0.0.`\n- `docs/head-to-head/result.md` is not edited by any task: it is written by the head-to-head run only.\n\nTest file: `tests/layout/documentation/test_site.py`, class `TestDocumentationSite`:\n- `SECTIONS: ClassVar[List[str]] = [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\"]`\n- `HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = [\"head-to-head/result.md\"]`\n- the new tests `test_the_head_to_head_result_is_not_excluded`, `test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None` and `test_the_home_page_names_the_project_version`.",
    "wave": 3
  },
  {
    "id": "K07",
    "title": "Root, docs and head-to-head READMEs for the 1.0 version and the published result",
    "agent": "doc-writer",
    "depends_on": [
      "K02",
      "K04",
      "K05"
    ],
    "files": [
      "README.md",
      "docs/README.md",
      "docs/head-to-head/README.md"
    ],
    "brief": "Update the READMEs above the files this ticket changes (TKT-29, the `readme` skill in `.claude/skills/readme/`).\n- **Root `README.md`:** under \"First run\", the shown output becomes `hscaffold 1.0.0`, the version K02 set in `pyproject.toml`. `tests/layout/documentation/readme/test_quickstart.py::test_a_version_shown_as_output_is_that_of_the_project` checks it. Where the README lists the site or the documentation, say that the site now publishes the head-to-head result. Leave the marks \"coming with the 1.0 release\" of the channels as they are. Each channel is published only by the person's release, and no page claims what it does not show.\n- **`docs/README.md`:** say that the site holds a Head-to-head section with `head-to-head/result.md`, the method page `head-to-head/README.md` staying out, and that the home page names the version.\n- **`docs/head-to-head/README.md`:** under \"Files\", say that `result.md` is published on the site, in its Head-to-head section, with each release.\n\nWrite no sentence that says Harness-Scaffold beats, outperforms or wins against BMAD or OpenSpec. Do not touch `.graphify/` folders.\n\nSpecifications: REQ-T11-06 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md`); REQ-T11-02 (`docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md`); D17 (`docs/specs/06-decisions/distribution/d17-install-channels.md`); D46 (`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`); UC-F6-06 (`docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md`); TICKET.md of T9.12 (`docs/tickets/T9.12/TICKET.md`). Write in plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder docs` and `python3 .claude/scripts/docs/readmes.py check --folder docs/head-to-head` print nothing, and `python3 .claude/scripts/docs/readmes.py check` lists no gap for the root `README.md`. `uv run pytest tests/layout/documentation/readme -n 2` and `uv run pytest tests/e2e/benchmark/claim -n 2` pass.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
