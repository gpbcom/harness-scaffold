# 🎫 T9.10: Documentation site published at each release

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-02 Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)
- [📜 D18 MkDocs Material documentation site](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md)
- [📌 REQ-T10-07 One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
- [Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.10 makes the MkDocs Material site build strictly with rendered Mermaid diagrams, the documented version in its footer, a home page and an internal link check, and publishes it from the release pipeline. The plan has five test-first tasks in wave 1 (link checker, release plan site target, docs-site.yml with the automerge wait list, release.yml site jobs, mkdocs configuration and home page). Wave 2 has five implementation tasks: packaging/site/ link checker, packaging/release/plan.py, mkdocs.yml, docs/index.md, and docs-site.yml with automerge.yml. Wave 3 is release.yml (a reusable `site` build, `publish-site` to GitHub Pages after PyPI and the GitHub release, `test-site` to a test repository on a `v<version>-site-test.<n>` tag). Wave 4 is the README update. mkdocs.yml (the ticket's own area) and tests/layout/documentation/test_site.py are held by T5.27, whose push is approved, so T9.10 starts once T5.27 merges. The relayed user request (scheduling the remaining tickets in parallel) was addressed to the coordinator, and nothing in this plan was changed for it.

## 🧐 Assumptions

- The command `mkdocs build --strict` is Proposed in REQ-T11-02, and is used as proposed.
- The latest release replaces the one before it and older versions are not kept (Proposed in REQ-T11-02).
- `docs/specs/` is left out of the site until the owner decides (Proposed in REQ-T11-02).
- The specifications do not name the test Pages target or say how a test tag publishes to it while REQ-T10-07 publishes nothing for a tag that is not a release tag: the test publication never touches the project's public site, and the plan states how the target is chosen.
- The roadmap names `.github/workflows/docs-site.yml` without saying what it holds: it is taken as the workflow that builds and publishes the site, called by `release.yml`.
- The order of publication of REQ-T10-07 (PyPI and the release first) is Proposed: the site is published after them.
- Turning on GitHub Pages and pushing a test tag are actions of the person, so the public address of acceptance criterion 3 and 4 can only be checked once they are done.
- The accessibility level of the site (NFR-ACC-07) and the record of the licences of its assets (NFR-LIC-07) are Proposed and Should: they are kept as budgets to respect, and the owner has not confirmed them.
- The items of REQ-T11-02 marked Proposed wait for the owner's confirmation.
- mkdocs.yml (the ticket's own area on the roadmap) and tests/layout/documentation/test_site.py are held by T5.27. No plan can deliver T9.10 without mkdocs.yml, so the start rule holds T9.10 until T5.27 merges. The person has approved T5.27's push. K05 and K08 edit those files only once T5.27 has released them.
- Running in parallel: T9.10 avoids docs/manual/ (T9.08), README.md and assets/ (T9.11). If T9.08's plan also changes mkdocs.yml or test_site.py (for example its manual navigation), T9.08 and T9.10 cannot run at the same time. They will then run one after the other under the start rule.
- The test Pages target is a separate repository, named by the variable HSCAFFOLD_PAGES_TEST_REPOSITORY and written with the secret HSCAFFOLD_PAGES_TEST_TOKEN, with GitHub Pages serving its docs/ folder. packaging/release/push.sh pushes the site there, so the test never touches the project's public site. When the variable or the token is unset, the job reports not-configured.
- A test tag is v<project version>-site-test.<n>. release.yml already runs for it (it matches v*). plan.py recognises it, and for it the run builds and verifies every channel and publishes none (publish=false). Only the site goes to the test target (site-target=test). A dry run publishes nothing, not even to the test target.
- The site shows the version it documents in the Material footer, through copyright: !ENV [HSCAFFOLD_SITE_COPYRIGHT, ...]. docs-site.yml sets it to "Harness-Scaffold <version>". A local or pull-request build shows "development version". Older versions are not kept: each Pages deployment replaces the previous one (Proposed in REQ-T11-02).
- site_url is https://gpbcom.github.io/harness-scaffold/, GitHub's default Pages address for the repository. The specifications name no custom domain.
- Mermaid is rendered with Material's documented pymdownx.superfences custom fence, which needs the !!python/name: tag. test_site.py's plain-YAML check is therefore replaced by a load that accepts the mkdocs tags.
- theme.font is set to false so the site loads no Google Fonts. Its assets are then only the logo, Material's own files and the system fonts. This is the conservative reading of NFR-LIC-07 (Proposed, Should).
- The link check covers the internal links of the built site only. External links are not fetched, so CI does not depend on the network. mkdocs build --strict already checks the links and anchors between Markdown pages.
- CI checks a pull request that changes the site through docs-site.yml's own pull_request trigger, which is added to the workflows automerge.yml waits for. ci.yml is not changed: tests/ci/workflows/test_ci_workflow.py requires every one of its jobs to carry timeout-minutes, which a reusable-workflow call cannot have.
- The site is published after PyPI and the GitHub release (publish-site needs publish-release), and does not wait for the tap, winget or Scoop jobs. This order is Proposed in REQ-T10-07.
- packaging/release/summary.py is not changed: its channel table stays as it is. The three site jobs are added to the summary job's needs, so a failure in them shows in the summary's list of failed jobs.
- The check that no page comes from a file holding a credential is a pattern scan over the built site in the tests, on top of the existing exclusion of specs/, tickets/ and harness/ (REQ-T08-03).
- The person does the following: turns on GitHub Pages with GitHub Actions as its source and its github-pages environment, creates the test repository and its token, and pushes a test tag. Criteria 3 and 4 (the manual opens at its public address) can only be checked after that.
- The relayed user request ("schedule the remaining ticket so that that can run in parallel") was addressed to the coordinator, not to the planner. Nothing in this plan was changed for it beyond keeping T9.10 off the files of T9.08 and T9.11 (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 5 of 5 |
| 3 | [K11](#k11) | 1 of 1 |
| 4 | [K12](#k12) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the internal link check over the built site | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of the release plan's site target | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests of the docs-site.yml workflow and the automerge wait list | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the site jobs of release.yml | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the site configuration, its rendering, its content and its home page | 🧪 test-writer | none | [K08](#k08), [K09](#k09) |
| 2 | [K06](#k06) The internal link check of the built site | 🐍 implementer | [K01](#k01) | [K12](#k12) |
| 2 | [K07](#k07) The release plan decides the site target | 🐍 implementer | [K02](#k02) | [K11](#k11), [K12](#k12) |
| 2 | [K08](#k08) mkdocs.yml: Mermaid, the documented version, the public address | 🐍 implementer | [K05](#k05) | [K12](#k12) |
| 2 | [K09](#k09) The home page of the site | 📝 doc-writer | [K05](#k05) | none |
| 2 | [K10](#k10) The docs-site.yml workflow and the automerge wait list | 🐍 implementer | [K03](#k03) | [K11](#k11), [K12](#k12) |
| 3 | [K11](#k11) release.yml builds the site and publishes it | 🐍 implementer | [K04](#k04), [K07](#k07), [K10](#k10) | [K12](#k12) |
| 4 | [K12](#k12) READMEs of the workflows, the packaging and the layout tests | 📝 doc-writer | [K06](#k06), [K07](#k07), [K08](#k08), [K10](#k10), [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the internal link check over the built site"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the release plan's site target"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the docs-site.yml workflow and the automerge wait list"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the site jobs of release.yml"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the site configuration, its rendering, its content and its home page"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>The internal link check of the built site"]:::implementer
    K07["K07 · 🐍 implementer<br/>The release plan decides the site target"]:::implementer
    K08["K08 · 🐍 implementer<br/>mkdocs.yml: Mermaid, the documented version, the public address"]:::implementer
    K09["K09 · 📝 doc-writer<br/>The home page of the site"]:::doc_writer
    K10["K10 · 🐍 implementer<br/>The docs-site.yml workflow and the automerge wait list"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>release.yml builds the site and publishes it"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 📝 doc-writer<br/>READMEs of the workflows, the packaging and the layout tests"]:::doc_writer
  end
  K01 --> K06
  K02 --> K07
  K05 --> K08
  K05 --> K09
  K03 --> K10
  K04 --> K11
  K07 --> K11
  K10 --> K11
  K06 --> K12
  K07 --> K12
  K08 --> K12
  K10 --> K12
  K11 --> K12
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the internal link check over the built site

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/packaging/site/test_link.py`
- `tests/packaging/site/test_parser.py`

**Done when:** `uv run pytest tests/packaging/site/test_link.py tests/packaging/site/test_parser.py --collect-only -q` collects every test, and `uv run pytest tests/packaging/site -n 2` fails only because packaging/site/ does not exist yet; `uv run ruff check tests/packaging/site` passes.

**Brief:**

Write the tests of the link checker that CI and the release pipeline run over the built documentation site. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md ("a build that fails on a broken link", Tests: "A link check over the built site"), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, the T11 capability docs/specs/03-technical/t11-documentation/README.md. Rules: AGENT.md Tests section (one Test&lt;Subject> class per file, sentences as test names, no unittest.mock, pytest.mark.parametrize for cases of one behaviour), TKT-4 (tests first, they must load before hand-off).

The code lives in packaging/site/, which is never a package: load each module by path with importlib.util.spec_from_file_location as tests/packaging/release/test_plan.py does (link.py imports parser.py and broken.py from its own folder, so put packaging/site on sys.path inside the loader helper, never at module level), and run link.py as a child process with sys.executable for main().

tests/packaging/site/test_parser.py, class TestLinkParser: the parser collects, in document order, the href of a and link elements and the src of img and script elements; it ignores elements and attributes outside TAGS, and an attribute with no value.

tests/packaging/site/test_link.py, class TestSiteLinkCheck, with a small site written in tmp_path: pages() lists every .html file sorted and raises FileNotFoundError for a missing folder; internal() is False for http:, https:, mailto:, data:, javascript:, tel:, // links, an empty link and a pure #fragment, and True for a relative or root-relative path; resolve() strips the query and the fragment, percent-decodes the path, resolves relative to the page's folder (a leading / relative to the site root), and maps a trailing / or a folder to its index.html; broken() returns BrokenLink(page, target) for a missing file and for a link resolving outside the site folder, ordered by page then by appearance, and nothing for a clean site; BrokenLink.line() is "&lt;page>: &lt;target>"; main() with HSCAFFOLD_SITE_FOLDER exits 0 on a clean site, 1 and prints each broken link line on a broken one, 2 when the folder is missing, and defaults to the folder site in the working folder.

Interface (the tests and the code meet on it): Module packaging/site/broken.py (standard library only, run by path, never imported as a package):
  class BrokenLink(NamedTuple):
    page: str    # the HTML page holding the link, relative to the site folder, POSIX separators
    target: str  # the link exactly as written in the page
    def line(self) -> str  # returns f"{page}: {target}"

Module packaging/site/parser.py:
  class LinkParser(html.parser.HTMLParser):
    TAGS: ClassVar[Dict[str, str]] = {"a": "href", "link": "href", "img": "src", "script": "src"}
    links: List[str]  # the collected values, in document order
    def __init__(self, logger: Optional[Logger] = None) -> None
    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None  # appends the value of the attribute TAGS names for the tag; skips other tags and a missing or None value

Module packaging/site/link.py (imports BrokenLink and LinkParser from its own folder):
  class SiteLinkCheck:
    EXTERNAL: ClassVar[Tuple[str, ...]] = ("http:", "https:", "mailto:", "data:", "javascript:", "tel:", "//")
    FOLDER_VARIABLE: ClassVar[str] = "HSCAFFOLD_SITE_FOLDER"
    FOLDER: ClassVar[str] = "site"
    site: Path
    logger: Logger
    def __init__(self, site: Path, logger: Optional[Logger] = None) -> None
    def pages(self) -> List[Path]  # every *.html file below site, sorted; raises FileNotFoundError when site is not a folder
    def internal(self, target: str) -> bool  # False for a link starting with one of EXTERNAL, an empty one or one starting with "#"; True otherwise
    def resolve(self, page: Path, target: str) -> Path  # the file a link names: query and fragment stripped, urllib.parse.unquote applied, relative to page.parent, a leading "/" relative to site; a target ending in "/" or naming a folder gives its index.html
    def broken(self) -> List[BrokenLink]  # every internal link whose resolved file does not exist or lies outside site, by page (sorted) then order of appearance; raises FileNotFoundError when site is not a folder
    @staticmethod
    def main() -> int  # reads HSCAFFOLD_SITE_FOLDER (default "site", relative to the working folder); writes each BrokenLink.line() then one closing sentence to stdout; returns 0 when no link is broken, 1 when one is, 2 when the folder does not exist; logs go to stderr
  if __name__ == "__main__": sys.exit(SiteLinkCheck.main())

### <a id="k02"></a>K02: Tests of the release plan's site target

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/test_plan.py`

**Done when:** `uv run pytest tests/packaging/release/test_plan.py --collect-only -q` collects every test, and the new tests fail only because ReleasePlan has no TEST_TAG, test_tag() or site_target() yet; `uv run ruff check tests/packaging/release/test_plan.py` passes.

**Brief:**

Extend tests/packaging/release/test_plan.py (class TestReleasePlan) for the site target the release plan now decides. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 3 and 4, Tests: "a publication on a test tag to a test Pages target"), REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md (a dry run and a non-release ref publish nothing), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md. Rules: AGENT.md Tests, TKT-4, TKT-8.

Keep every existing test; update the ones that assert the exact GITHUB_OUTPUT content, which gains a fourth line site-target=&lt;value>. Add tests, loading the module by path and running the script as a child process as the file already does:
- site_target() is "pages" for a release tag v1.2.3 pushed (publish() True);
- it is "test" for the test tag v1.2.3-site-test.1 on push or workflow_dispatch, and publish() stays False for it;
- it is "none" for a dry run (release tag or test tag), a branch, an event outside EVENTS, and a tag matching neither pattern;
- test_tag() is True only for a tag ref matching TEST_TAG;
- version() raises ValueError when a test tag names another version than the project version (v9.9.9-site-test.1 against 1.2.3);
- reason() for a test tag outside a dry run says it is a site test tag and that only the site is published, to the test target;
- main() writes site-target=test, publish=false for a test tag, and site-target=pages for a release tag.

Interface (the tests and the code meet on it): Module packaging/release/plan.py (standard library only, run by path), class ReleasePlan, existing members kept unchanged (TAG, PYPROJECT, EVENTS, __init__(event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None), project_version(pyproject: Path) -> str, release_tag() -> bool, publish() -> bool, main() -> int), with these additions and changes:
  TEST_TAG: ClassVar[re.Pattern[str]] = re.compile(r"^v(\d+\.\d+\.\d+)-site-test\.(\d+)$")
  SITE_TARGETS: ClassVar[Tuple[str, ...]] = ("pages", "test", "none")
  def test_tag(self) -> bool  # True when ref_type == "tag" and TEST_TAG matches ref_name
  def site_target(self) -> str  # "pages" when publish(); "test" when test_tag() and not dry_run and event in EVENTS; "none" otherwise
  def version(self) -> str  # unchanged, and also raises ValueError (logged at ERROR) when a test tag's captured version differs from the stripped project version
  def reason(self) -> str  # unchanged sentences, plus for a test tag outside a dry run: f"The tag {ref_name} is a site test tag: version {version} is built and verified, and only the site is published, to the test target."
  main() appends to GITHUB_OUTPUT: version=&lt;v>\ntag=v&lt;v>\npublish=&lt;true|false>\nsite-target=&lt;pages|test|none>\n

### <a id="k03"></a>K03: Tests of the docs-site.yml workflow and the automerge wait list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/packaging/site/workflow/test_docs_site.py`
- `tests/ci/workflows/test_gitflow_workflows.py`

**Done when:** `uv run pytest tests/packaging/site/workflow tests/ci/workflows/test_gitflow_workflows.py --collect-only -q` collects every test, and the new assertions fail only because docs-site.yml does not exist and automerge.yml does not list it yet; `uv run ruff check tests/packaging/site/workflow tests/ci/workflows/test_gitflow_workflows.py` passes.

**Brief:**

Write the static tests of the new workflow .github/workflows/docs-site.yml, which builds the site strictly, checks its links, and uploads it, on every pull request that changes the site and when release.yml calls it. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criterion 1, Tests: mkdocs build --strict on every pull request that changes docs/ or mkdocs.yml, a link check over the built site), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, NFR-SEC-02 docs/specs/05-non-functional/security.md (no secret in the workflow). The roadmap row of T9.10 names the file: docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md. Rules: AGENT.md Tests, TKT-4.

tests/packaging/site/workflow/test_docs_site.py, class TestDocsSiteWorkflow: read the YAML as tests/packaging/release/workflow/test_publish.py does, validate it against the GitHub schema with tests.extension.adapter.git.pipeline.host_schema.HostSchema as test_trigger.py does, and assert every key of the interface below: name, the pull_request paths, the workflow_call inputs with their types and defaults, the top-level permissions, the single build job with its keys, and each step exactly (no secrets., no set -x, no secrets: inherit).

tests/ci/workflows/test_gitflow_workflows.py: add "Documentation site" to WAITED_FOR (automerge.yml must wait for every workflow that checks a pull request; the existing test_automerge_runs_again_when_any_workflow_that_checks_a_pull_request_finishes then covers it). Change nothing else in that file.

Interface (the tests and the code meet on it): .github/workflows/docs-site.yml (workflow contract, no Python module):
name: Documentation site
on:
  pull_request:
    paths: ["docs/**", "mkdocs.yml", "assets/**", "packaging/site/**", ".github/workflows/docs-site.yml"]
  workflow_call:
    inputs:
      version: {description: &lt;one sentence>, type: string, required: false, default: ""}
      pages: {description: &lt;one sentence>, type: boolean, required: false, default: false}
permissions: {contents: read}
jobs:
  build:
    name: Build
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions: {contents: read}
    steps, in this order:
      - {uses: actions/checkout@v5}
      - {uses: astral-sh/setup-uv@v6, with: {python-version: "3.11", enable-cache: true}}
      - {name: Build, env: {HSCAFFOLD_SITE_COPYRIGHT: "Harness-Scaffold ${{ inputs.version || 'development version' }}"}, run: uv run --locked mkdocs build --strict --site-dir site}
      - {name: Links, env: {HSCAFFOLD_SITE_FOLDER: site}, run: uv run --no-project python packaging/site/link.py}
      - {name: Upload, uses: actions/upload-artifact@v4, with: {name: documentation-site, path: site, if-no-files-found: error, retention-days: 7}}
      - {name: Pages, if: inputs.pages, uses: actions/upload-pages-artifact@v3, with: {path: site}}
.github/workflows/automerge.yml: on.workflow_run.workflows becomes [CI, gitflow, "Package binaries", "Package Homebrew", "Documentation site"].

### <a id="k04"></a>K04: Tests of the site jobs of release.yml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/workflow/test_publish.py`
- `tests/packaging/release/workflow/test_build.py`
- `tests/packaging/release/workflow/test_summary.py`
- `tests/packaging/release/workflow/test_trigger.py`

**Done when:** `uv run pytest tests/packaging/release/workflow --collect-only -q` collects every test, and the only failing tests are the ones about the site jobs and the plan's site-target output, which release.yml does not have yet; `uv run ruff check tests/packaging/release/workflow` passes.

**Brief:**

Update the static tests of .github/workflows/release.yml for the three site jobs it gains: site (calls docs-site.yml), publish-site (deploys to GitHub Pages on a release tag, after PyPI and the GitHub release) and test-site (pushes the built site to the test target on a site test tag). Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 3, 4 and 5), REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md (a dry run or a non-release ref publishes nothing; PyPI and the release first), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md ("The site is built by the release pipeline"), NFR-SEC-02 docs/specs/05-non-functional/security.md. Rules: AGENT.md Tests, TKT-4. The folder tests/packaging/release/workflow/ already holds five Python files: add no file there, extend the four listed.

- test_trigger.py: JOB_ORDER becomes the order of the interface; holders of id-token write become [pypi, checksums, publish-pypi, publish-site], of contents write stay [publish-release], and add pages write held by [publish-site] only.
- test_build.py: the plan job's outputs gain site-target; the reusable calls gain site exactly as the interface gives it.
- test_publish.py: PUBLISH_JOBS gains publish-site last; its if is the PUBLISH_IF, its needs, keys, values, environment, permissions, outputs and steps are exact; add test-site with its if on site-target, its needs, its steps and its Push env; the secret count becomes 4 (the fourth is HSCAFFOLD_PAGES_TEST_TOKEN); the needs chain asserts publish-release is an ancestor of publish-site; no secret in a run line still holds.
- test_summary.py: OTHER_JOBS and the summary needs become the order of the interface (summary last).

Interface (the tests and the code meet on it): .github/workflows/release.yml (workflow contract, no Python module); every existing job is kept as it is except where stated.
Job order in the file: plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site, summary.
plan.outputs gains: site-target: ${{ steps.plan.outputs.site-target }} (written by packaging/release/plan.py: pages, test or none).
site:
  needs: plan
  uses: ./.github/workflows/docs-site.yml
  with: {version: "${{ needs.plan.outputs.version }}", pages: "${{ needs.plan.outputs.publish == 'true' }}"}
  permissions: {contents: read}
publish-site:
  name: Publish · Documentation site
  needs: [plan, site, publish-release]
  if: needs.plan.outputs.publish == 'true'
  runs-on: ubuntu-latest
  timeout-minutes: 10
  environment: {name: github-pages, url: "${{ steps.deploy.outputs.page_url }}"}
  permissions: {pages: write, id-token: write}
  outputs: {state: "${{ steps.state.outputs.state }}"}
  steps: [{name: Deploy, id: deploy, uses: actions/deploy-pages@v4}, {name: State, id: state, run: echo "state=published" >> "$GITHUB_OUTPUT"}]
test-site:
  name: Publish · Test site
  needs: [plan, site]
  if: needs.plan.outputs.site-target == 'test'
  runs-on: ubuntu-latest
  timeout-minutes: 10
  permissions: {contents: read}
  outputs: {state: "${{ steps.push.outputs.state }}"}
  steps: [{uses: actions/checkout@v5}, {uses: actions/download-artifact@v4, with: {name: documentation-site, path: build/documentation-site}}, {name: Push, id: push, run: bash packaging/release/push.sh, env: {REPOSITORY: "${{ vars.HSCAFFOLD_PAGES_TEST_REPOSITORY }}", TOKEN: "${{ secrets.HSCAFFOLD_PAGES_TEST_TOKEN }}", VERSION: "${{ needs.plan.outputs.version }}", SOURCE: build/documentation-site, TARGET: docs}}]
summary.needs: [plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site]; the summary steps are unchanged.
Writers: id-token write = [pypi, checksums, publish-pypi, publish-site]; contents write = [publish-release]; pages write = [publish-site]. Exactly four "secrets." in the file.

### <a id="k05"></a>K05: Tests of the site configuration, its rendering, its content and its home page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/test_site.py`
- `tests/layout/documentation/site/conftest.py`
- `tests/layout/documentation/site/test_render.py`
- `tests/layout/documentation/site/test_content.py`
- `tests/layout/documentation/site/test_home.py`

**Done when:** `uv run pytest tests/layout/documentation --collect-only -q` collects every test, and the failing tests are only the ones about the new mkdocs.yml keys, the footer version, Mermaid rendering, Google Fonts and the home page; `uv run ruff check tests/layout/documentation` passes.

**Brief:**

Write the tests of the MkDocs Material site itself. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 1, 2, 5, 6, 7), REQ-T08-03 docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (no page generated from a file holding a credential), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, the budgets NFR-ACC-07 docs/specs/05-non-functional/accessibility.md (text alternative for every image), NFR-SEC-02 docs/specs/05-non-functional/security.md, NFR-LIC-07 docs/specs/05-non-functional/licences-of-dependencies.md (no third-party font fetched). Rules: AGENT.md Tests, TKT-4, TKT-8.

tests/layout/documentation/test_site.py is held by T5.27 until it merges; edit the version on feature/tickets once it is free. mkdocs.yml now holds the tags !ENV and !!python/name:, so replace test_the_configuration_loads_as_plain_yaml by a test that loads it with a yaml.SafeLoader-based loading that accepts those two tags (build the loader inside a method of the test class, never at module level, or load with mkdocs.config.load_config), and make _get use it. Add asserts for site_url, theme.font false, the copyright !ENV variable and default, and the superfences Mermaid fence. Keep every other test.

tests/layout/documentation/site/conftest.py: a session fixture versioned_site that runs `python -m mkdocs build --strict --config-file mkdocs.yml --site-dir <tmp>` as the parent conftest's built_site does, with HSCAFFOLD_SITE_COPYRIGHT="Harness-Scaffold 9.8.7" in the environment, returning (CompletedProcess, Path). The parent fixture built_site (tests/layout/documentation/conftest.py, unchanged) builds without the variable.

test_render.py, class TestSiteRender: every built page whose Markdown source holds a &#96;&#96;&#96;mermaid fence holds &lt;pre class="mermaid"> and neither language-mermaid nor the fence text, and at least one such page exists (docs/technical/architecture.md has one); the versioned build shows 9.8.7 in index.html and manual/index.html; the default build shows "development version"; search/search_index.json exists and lists the manual pages; every &lt;img> of index.html has a non-empty alt.

test_content.py, class TestSiteContent: the built site holds no specs/, tickets/ or harness/ folder; no built .html file nor search/search_index.json matches a credential pattern (ghp_ followed by 36 alphanumerics, github_pat_, glpat-, AKIA followed by 16 upper-case alphanumerics, -----BEGIN ... PRIVATE KEY-----, xox[baprs]-, sk-ant-); no built page references fonts.googleapis.com.

test_home.py, class TestHomePage, reading docs/index.md: its first line starts with "# "; it links manual/index.md, manual/install.md, technical/index.md, technical/guides/pack.md and technical/guides/adapter.md; it holds exactly one &#96;&#96;&#96;mermaid fence; it no longer says the site "will hold" the documentation.

Interface (the tests and the code meet on it): mkdocs.yml contract (configuration, no Python module); every existing key (site_name, repo_url, docs_dir, theme.name material, theme.custom_dir assets, theme.logo and favicon logo-mark.svg, palette, plugins [search], validation levels warn, exclude_docs, nav) is kept, and it gains:
  site_url: https://gpbcom.github.io/harness-scaffold/
  copyright: !ENV [HSCAFFOLD_SITE_COPYRIGHT, "Harness-Scaffold, development version"]
  theme.font: false
  markdown_extensions:
    - pymdownx.superfences:
        custom_fences:
          - name: mermaid
            class: mermaid
            format: !!python/name:pymdownx.superfences.fence_code_format
The Material footer renders copyright on every page. The build command is `mkdocs build --strict`; HSCAFFOLD_SITE_COPYRIGHT is set by docs-site.yml to "Harness-Scaffold &lt;version>".
docs/index.md contract: first line "# 🧰 Harness-Scaffold"; links to manual/index.md, manual/install.md, technical/index.md, technical/guides/pack.md, technical/guides/adapter.md; exactly one &#96;&#96;&#96;mermaid fence; present tense, no "will hold".

### <a id="k06"></a>K06: The internal link check of the built site

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `packaging/site/link.py`
- `packaging/site/parser.py`
- `packaging/site/broken.py`
- `docs/technical/adapters/gitlab.md`
- `docs/technical/architecture.md`
- `docs/technical/coding-rules.md`
- `docs/technical/configuration.md`
- `docs/technical/guides/pack.md`
- `docs/technical/interfaces/ai-tool.md`
- `docs/technical/interfaces/git-host.md`
- `docs/technical/interfaces/language-pack.md`
- `docs/technical/interfaces/pm-tool.md`
- `docs/technical/layout.md`

**Done when:** `uv run pytest tests/packaging/site/test_link.py tests/packaging/site/test_parser.py -n 2` passes; `uv run ruff check packaging/site` and `uv run ruff format --check packaging/site` pass; after `uv run mkdocs build --strict --site-dir site`, `HSCAFFOLD_SITE_FOLDER=site uv run --no-project python packaging/site/link.py` exits 0 (remove site/ afterwards).

**Brief:**

Create packaging/site/, the link check that docs-site.yml runs over the built site as `uv run --no-project python packaging/site/link.py` with HSCAFFOLD_SITE_FOLDER=site. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md ("a build that fails on a broken link", Tests: "A link check over the built site"), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, T11 docs/specs/03-technical/t11-documentation/README.md. Follow the interface exactly; it is what the tests of K01 (tests/packaging/site/test_link.py, test_parser.py) were written against.

Write it like packaging/release/plan.py: standard library only (run by path with --no-project, never imported as a package; link.py puts its own folder first on sys.path inside main or a loader method, never at module level beyond the `if __name__ == "__main__":` block), one class per file, Google docstrings with Attributes/Args/Returns/Raises, the two banners, a logger stored as self.logger = logger if logger else getLogger(__name__), lazy log arguments, ERROR log before each raise, logs to stderr in main(), no public method returning a dictionary, typing from typing (List, Optional, Tuple, Dict), British English. External links are never fetched (no network): only files inside the built site are checked.

Interface (the tests and the code meet on it): Module packaging/site/broken.py (standard library only, run by path, never imported as a package):
  class BrokenLink(NamedTuple):
    page: str    # the HTML page holding the link, relative to the site folder, POSIX separators
    target: str  # the link exactly as written in the page
    def line(self) -> str  # returns f"{page}: {target}"

Module packaging/site/parser.py:
  class LinkParser(html.parser.HTMLParser):
    TAGS: ClassVar[Dict[str, str]] = {"a": "href", "link": "href", "img": "src", "script": "src"}
    links: List[str]  # the collected values, in document order
    def __init__(self, logger: Optional[Logger] = None) -> None
    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None  # appends the value of the attribute TAGS names for the tag; skips other tags and a missing or None value

Module packaging/site/link.py (imports BrokenLink and LinkParser from its own folder):
  class SiteLinkCheck:
    EXTERNAL: ClassVar[Tuple[str, ...]] = ("http:", "https:", "mailto:", "data:", "javascript:", "tel:", "//")
    FOLDER_VARIABLE: ClassVar[str] = "HSCAFFOLD_SITE_FOLDER"
    FOLDER: ClassVar[str] = "site"
    site: Path
    logger: Logger
    def __init__(self, site: Path, logger: Optional[Logger] = None) -> None
    def pages(self) -> List[Path]  # every *.html file below site, sorted; raises FileNotFoundError when site is not a folder
    def internal(self, target: str) -> bool  # False for a link starting with one of EXTERNAL, an empty one or one starting with "#"; True otherwise
    def resolve(self, page: Path, target: str) -> Path  # the file a link names: query and fragment stripped, urllib.parse.unquote applied, relative to page.parent, a leading "/" relative to site; a target ending in "/" or naming a folder gives its index.html
    def broken(self) -> List[BrokenLink]  # every internal link whose resolved file does not exist or lies outside site, by page (sorted) then order of appearance; raises FileNotFoundError when site is not a folder
    @staticmethod
    def main() -> int  # reads HSCAFFOLD_SITE_FOLDER (default "site", relative to the working folder); writes each BrokenLink.line() then one closing sentence to stdout; returns 0 when no link is broken, 1 when one is, 2 when the folder does not exist; logs go to stderr
  if __name__ == "__main__": sys.exit(SiteLinkCheck.main())

### <a id="k07"></a>K07: The release plan decides the site target

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `packaging/release/plan.py`

**Done when:** `uv run pytest tests/packaging/release/test_plan.py -n 2` passes; `uv run ruff check packaging/release/plan.py` and `uv run ruff format --check packaging/release/plan.py` pass.

**Brief:**

Extend ReleasePlan in packaging/release/plan.py so the release pipeline knows where the site goes: the project's GitHub Pages on a release tag, the test target on a site test tag v&lt;project version>-site-test.&lt;n>, nowhere on a dry run or any other ref. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 3, 4, 5; Tests: a publication on a test tag to a test Pages target), REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md (only a release tag publishes the channels; a test tag publishes no channel), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md. Follow the interface exactly; it is what the tests of K02 (tests/packaging/release/test_plan.py) were written against. Keep the file standard library only and every existing behaviour; update the class docstring's Attributes and Notes (the test tag and the site target), Google docstrings on the new methods, ERROR log before the new raise, DEBUG logs for the decisions, British English.

Interface (the tests and the code meet on it): Module packaging/release/plan.py (standard library only, run by path), class ReleasePlan, existing members kept unchanged (TAG, PYPROJECT, EVENTS, __init__(event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None), project_version(pyproject: Path) -> str, release_tag() -> bool, publish() -> bool, main() -> int), with these additions and changes:
  TEST_TAG: ClassVar[re.Pattern[str]] = re.compile(r"^v(\d+\.\d+\.\d+)-site-test\.(\d+)$")
  SITE_TARGETS: ClassVar[Tuple[str, ...]] = ("pages", "test", "none")
  def test_tag(self) -> bool  # True when ref_type == "tag" and TEST_TAG matches ref_name
  def site_target(self) -> str  # "pages" when publish(); "test" when test_tag() and not dry_run and event in EVENTS; "none" otherwise
  def version(self) -> str  # unchanged, and also raises ValueError (logged at ERROR) when a test tag's captured version differs from the stripped project version
  def reason(self) -> str  # unchanged sentences, plus for a test tag outside a dry run: f"The tag {ref_name} is a site test tag: version {version} is built and verified, and only the site is published, to the test target."
  main() appends to GITHUB_OUTPUT: version=&lt;v>\ntag=v&lt;v>\npublish=&lt;true|false>\nsite-target=&lt;pages|test|none>\n

### <a id="k08"></a>K08: mkdocs.yml: Mermaid, the documented version, the public address

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `mkdocs.yml`

**Done when:** `uv run pytest tests/layout/documentation/test_site.py tests/layout/documentation/site/test_render.py tests/layout/documentation/site/test_content.py -n 2` passes, and `uv run mkdocs build --strict --site-dir site` prints no WARNING (remove site/ afterwards).

**Brief:**

Complete mkdocs.yml so that `mkdocs build --strict` renders the Mermaid diagrams, shows the version the site documents in the footer of every page, knows its public address, and fetches no third-party font. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 1, 2, 5, 6, 7), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, REQ-T08-03 docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (keep the exclusion of specs/, tickets/, harness/ and the other excluded files), NFR-LIC-07 docs/specs/05-non-functional/licences-of-dependencies.md (no Google Fonts: theme.font false), NFR-ACC-07 docs/specs/05-non-functional/accessibility.md. mkdocs.yml is held by T5.27 until it merges: edit the version on feature/tickets once it is free, keeping T5.27's nav entry technical/parity.md. Follow the contract exactly; it is what K05's tests were written against. Change no other key: nav, logo, palette, validation and exclude_docs stay. pymdown-extensions ships with mkdocs-material, so pyproject.toml and uv.lock are not changed.

Interface (the tests and the code meet on it): mkdocs.yml contract (configuration, no Python module); every existing key (site_name, repo_url, docs_dir, theme.name material, theme.custom_dir assets, theme.logo and favicon logo-mark.svg, palette, plugins [search], validation levels warn, exclude_docs, nav) is kept, and it gains:
  site_url: https://gpbcom.github.io/harness-scaffold/
  copyright: !ENV [HSCAFFOLD_SITE_COPYRIGHT, "Harness-Scaffold, development version"]
  theme.font: false
  markdown_extensions:
    - pymdownx.superfences:
        custom_fences:
          - name: mermaid
            class: mermaid
            format: !!python/name:pymdownx.superfences.fence_code_format
The Material footer renders copyright on every page. The build command is `mkdocs build --strict`; HSCAFFOLD_SITE_COPYRIGHT is set by docs-site.yml to "Harness-Scaffold &lt;version>".

### <a id="k09"></a>K09: The home page of the site

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K05](#k05) | none |

**Files** (only this task may change them in its wave):

- `docs/index.md`

**Done when:** `uv run pytest tests/layout/documentation/site/test_home.py -n 2` passes and `uv run mkdocs build --strict --site-dir site` prints no WARNING (remove site/ afterwards).

**Brief:**

Rewrite docs/index.md, the home page of the documentation site, now that the manual, the technical documentation and the guides exist. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criterion 2: a navigation with the user manual, the technical documentation and the guides), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, the T11 capability docs/specs/03-technical/t11-documentation/README.md, NFR-ACC-07 docs/specs/05-non-functional/accessibility.md (any image has a text alternative). State nothing the specifications do not state (TKT-8).

Contract (tests/layout/documentation/site/test_home.py checks it): the first line is "# 🧰 Harness-Scaffold"; a short present-tense introduction of what the tool is (as README.md and the T11 page say); links, relative to docs/, to manual/index.md, manual/install.md, technical/index.md, technical/guides/pack.md and technical/guides/adapter.md, each with one sentence on what it holds; exactly one &#96;&#96;&#96;mermaid diagram showing the three parts of the site (user manual, technical documentation, guides) and where the reader starts; no "will hold" or other future tense about the documentation; a link to the repository may stay. Plain British English, no em dash, lines up to 120 characters. Only links that resolve inside the site, since the build is strict.

### <a id="k10"></a>K10: The docs-site.yml workflow and the automerge wait list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `.github/workflows/docs-site.yml`
- `.github/workflows/automerge.yml`

**Done when:** `uv run pytest tests/packaging/site/workflow tests/ci/workflows -n 2` passes.

**Brief:**

Create .github/workflows/docs-site.yml, the one definition of how the site is built and checked: on every pull request that changes the site, and as a reusable workflow that release.yml calls with the version and whether to prepare the GitHub Pages artifact. Add its name to the workflows automerge.yml waits for, so a pull request is merged only after the site build. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 1, 5 and 9 of TICKET.md; Tests: mkdocs build --strict on every pull request that changes docs/ or mkdocs.yml, and a link check over the built site), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, NFR-SEC-02 docs/specs/05-non-functional/security.md (no secret: the workflow uses none), the roadmap row of T9.10 docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md. Follow the contract exactly; it is what K03's tests were written against. Open the file with a comment block that says what it does, as release.yml does. In automerge.yml change only the workflow_run.workflows list. packaging/site/link.py is delivered by another task of this ticket; the workflow only runs it by path.

Interface (the tests and the code meet on it): .github/workflows/docs-site.yml (workflow contract, no Python module):
name: Documentation site
on:
  pull_request:
    paths: ["docs/**", "mkdocs.yml", "assets/**", "packaging/site/**", ".github/workflows/docs-site.yml"]
  workflow_call:
    inputs:
      version: {description: &lt;one sentence>, type: string, required: false, default: ""}
      pages: {description: &lt;one sentence>, type: boolean, required: false, default: false}
permissions: {contents: read}
jobs:
  build:
    name: Build
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions: {contents: read}
    steps, in this order:
      - {uses: actions/checkout@v5}
      - {uses: astral-sh/setup-uv@v6, with: {python-version: "3.11", enable-cache: true}}
      - {name: Build, env: {HSCAFFOLD_SITE_COPYRIGHT: "Harness-Scaffold ${{ inputs.version || 'development version' }}"}, run: uv run --locked mkdocs build --strict --site-dir site}
      - {name: Links, env: {HSCAFFOLD_SITE_FOLDER: site}, run: uv run --no-project python packaging/site/link.py}
      - {name: Upload, uses: actions/upload-artifact@v4, with: {name: documentation-site, path: site, if-no-files-found: error, retention-days: 7}}
      - {name: Pages, if: inputs.pages, uses: actions/upload-pages-artifact@v3, with: {path: site}}
.github/workflows/automerge.yml: on.workflow_run.workflows becomes [CI, gitflow, "Package binaries", "Package Homebrew", "Documentation site"].

### <a id="k11"></a>K11: release.yml builds the site and publishes it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K07](#k07), [K10](#k10) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `.github/workflows/release.yml`

**Done when:** `uv run pytest tests/packaging/release -n 2` passes.

**Brief:**

Add the site to the release pipeline: the site job calls docs-site.yml for every run (so a dry run or a non-release ref builds the site and publishes nothing), publish-site deploys it to GitHub Pages on a release tag after PyPI and the GitHub release, and test-site pushes the built site to the test target repository on a site test tag. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 3, 4, 5: the latest release replaces the one before, which a Pages deployment does), REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md (one pipeline, PyPI and the release first, nothing published on a dry run), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, NFR-SEC-02 docs/specs/05-non-functional/security.md (the test token only in env, never in a run line, never echoed). Follow the contract exactly; it is what K04's tests were written against. The plan job's site-target output comes from packaging/release/plan.py (pages, test or none); packaging/release/push.sh already reports not-configured when the test repository or token is unset. Update the comment block at the top of the file to name the site and the test tag v&lt;version>-site-test.&lt;n>, and add a one-line comment above each new job as the file does. packaging/release/summary.py is not changed: it ignores needs it does not map.

Interface (the tests and the code meet on it): .github/workflows/release.yml (workflow contract, no Python module); every existing job is kept as it is except where stated.
Job order in the file: plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site, summary.
plan.outputs gains: site-target: ${{ steps.plan.outputs.site-target }} (written by packaging/release/plan.py: pages, test or none).
site:
  needs: plan
  uses: ./.github/workflows/docs-site.yml
  with: {version: "${{ needs.plan.outputs.version }}", pages: "${{ needs.plan.outputs.publish == 'true' }}"}
  permissions: {contents: read}
publish-site:
  name: Publish · Documentation site
  needs: [plan, site, publish-release]
  if: needs.plan.outputs.publish == 'true'
  runs-on: ubuntu-latest
  timeout-minutes: 10
  environment: {name: github-pages, url: "${{ steps.deploy.outputs.page_url }}"}
  permissions: {pages: write, id-token: write}
  outputs: {state: "${{ steps.state.outputs.state }}"}
  steps: [{name: Deploy, id: deploy, uses: actions/deploy-pages@v4}, {name: State, id: state, run: echo "state=published" >> "$GITHUB_OUTPUT"}]
test-site:
  name: Publish · Test site
  needs: [plan, site]
  if: needs.plan.outputs.site-target == 'test'
  runs-on: ubuntu-latest
  timeout-minutes: 10
  permissions: {contents: read}
  outputs: {state: "${{ steps.push.outputs.state }}"}
  steps: [{uses: actions/checkout@v5}, {uses: actions/download-artifact@v4, with: {name: documentation-site, path: build/documentation-site}}, {name: Push, id: push, run: bash packaging/release/push.sh, env: {REPOSITORY: "${{ vars.HSCAFFOLD_PAGES_TEST_REPOSITORY }}", TOKEN: "${{ secrets.HSCAFFOLD_PAGES_TEST_TOKEN }}", VERSION: "${{ needs.plan.outputs.version }}", SOURCE: build/documentation-site, TARGET: docs}}]
summary.needs: [plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site]; the summary steps are unchanged.
Writers: id-token write = [pypi, checksums, publish-pypi, publish-site]; contents write = [publish-release]; pages write = [publish-site]. Exactly four "secrets." in the file.

### <a id="k12"></a>K12: READMEs of the workflows, the packaging and the layout tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K06](#k06), [K07](#k07), [K08](#k08), [K10](#k10), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `.github/workflows/README.md`
- `packaging/README.md`
- `tests/layout/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` and `python3 .claude/scripts/docs/readmes.py check --folder tests/layout` print nothing, and packaging/README.md names packaging/site/ and the site target.

**Brief:**

Update the READMEs of the folders this ticket changed (TKT-29), in the shape the readme skill gives (.claude/skills/readme/): header, sections in order, prose on how it works, a Mermaid diagram. Draw no graph and touch no .graphify/ folder. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md, D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md.

- .github/workflows/README.md: add docs-site.yml (pull request trigger and its paths, the reusable call, the strict build, the link check, the documentation-site artifact, the Pages artifact when asked), the site, publish-site and test-site jobs of release.yml with the site test tag v&lt;version>-site-test.&lt;n>, the variable HSCAFFOLD_PAGES_TEST_REPOSITORY and secret HSCAFFOLD_PAGES_TEST_TOKEN, the github-pages environment, and automerge.yml now waiting for "Documentation site"; update its diagram.
- packaging/README.md: add packaging/site/ (SiteLinkCheck, LinkParser, BrokenLink; how it is run and its exit codes) and the site target that packaging/release/plan.py now writes.
- tests/layout/README.md: add the tests of tests/layout/documentation/site/ (rendering, content, home page) and the changed test_site.py.
Person actions to name where they belong: turning on GitHub Pages with GitHub Actions as its source, creating the test repository with Pages on its docs/ folder, and pushing a test tag. Plain British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the internal link check over the built site",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/site/test_link.py",
      "tests/packaging/site/test_parser.py"
    ],
    "brief": "Write the tests of the link checker that CI and the release pipeline run over the built documentation site. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (\"a build that fails on a broken link\", Tests: \"A link check over the built site\"), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, the T11 capability docs/specs/03-technical/t11-documentation/README.md. Rules: AGENT.md Tests section (one Test<Subject> class per file, sentences as test names, no unittest.mock, pytest.mark.parametrize for cases of one behaviour), TKT-4 (tests first, they must load before hand-off).\n\nThe code lives in packaging/site/, which is never a package: load each module by path with importlib.util.spec_from_file_location as tests/packaging/release/test_plan.py does (link.py imports parser.py and broken.py from its own folder, so put packaging/site on sys.path inside the loader helper, never at module level), and run link.py as a child process with sys.executable for main().\n\ntests/packaging/site/test_parser.py, class TestLinkParser: the parser collects, in document order, the href of a and link elements and the src of img and script elements; it ignores elements and attributes outside TAGS, and an attribute with no value.\n\ntests/packaging/site/test_link.py, class TestSiteLinkCheck, with a small site written in tmp_path: pages() lists every .html file sorted and raises FileNotFoundError for a missing folder; internal() is False for http:, https:, mailto:, data:, javascript:, tel:, // links, an empty link and a pure #fragment, and True for a relative or root-relative path; resolve() strips the query and the fragment, percent-decodes the path, resolves relative to the page's folder (a leading / relative to the site root), and maps a trailing / or a folder to its index.html; broken() returns BrokenLink(page, target) for a missing file and for a link resolving outside the site folder, ordered by page then by appearance, and nothing for a clean site; BrokenLink.line() is \"<page>: <target>\"; main() with HSCAFFOLD_SITE_FOLDER exits 0 on a clean site, 1 and prints each broken link line on a broken one, 2 when the folder is missing, and defaults to the folder site in the working folder.\n\nInterface (the tests and the code meet on it): Module packaging/site/broken.py (standard library only, run by path, never imported as a package):\n  class BrokenLink(NamedTuple):\n    page: str    # the HTML page holding the link, relative to the site folder, POSIX separators\n    target: str  # the link exactly as written in the page\n    def line(self) -> str  # returns f\"{page}: {target}\"\n\nModule packaging/site/parser.py:\n  class LinkParser(html.parser.HTMLParser):\n    TAGS: ClassVar[Dict[str, str]] = {\"a\": \"href\", \"link\": \"href\", \"img\": \"src\", \"script\": \"src\"}\n    links: List[str]  # the collected values, in document order\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None  # appends the value of the attribute TAGS names for the tag; skips other tags and a missing or None value\n\nModule packaging/site/link.py (imports BrokenLink and LinkParser from its own folder):\n  class SiteLinkCheck:\n    EXTERNAL: ClassVar[Tuple[str, ...]] = (\"http:\", \"https:\", \"mailto:\", \"data:\", \"javascript:\", \"tel:\", \"//\")\n    FOLDER_VARIABLE: ClassVar[str] = \"HSCAFFOLD_SITE_FOLDER\"\n    FOLDER: ClassVar[str] = \"site\"\n    site: Path\n    logger: Logger\n    def __init__(self, site: Path, logger: Optional[Logger] = None) -> None\n    def pages(self) -> List[Path]  # every *.html file below site, sorted; raises FileNotFoundError when site is not a folder\n    def internal(self, target: str) -> bool  # False for a link starting with one of EXTERNAL, an empty one or one starting with \"#\"; True otherwise\n    def resolve(self, page: Path, target: str) -> Path  # the file a link names: query and fragment stripped, urllib.parse.unquote applied, relative to page.parent, a leading \"/\" relative to site; a target ending in \"/\" or naming a folder gives its index.html\n    def broken(self) -> List[BrokenLink]  # every internal link whose resolved file does not exist or lies outside site, by page (sorted) then order of appearance; raises FileNotFoundError when site is not a folder\n    @staticmethod\n    def main() -> int  # reads HSCAFFOLD_SITE_FOLDER (default \"site\", relative to the working folder); writes each BrokenLink.line() then one closing sentence to stdout; returns 0 when no link is broken, 1 when one is, 2 when the folder does not exist; logs go to stderr\n  if __name__ == \"__main__\": sys.exit(SiteLinkCheck.main())",
    "done_when": "`uv run pytest tests/packaging/site/test_link.py tests/packaging/site/test_parser.py --collect-only -q` collects every test, and `uv run pytest tests/packaging/site -n 2` fails only because packaging/site/ does not exist yet; `uv run ruff check tests/packaging/site` passes.",
    "interface": "Module packaging/site/broken.py (standard library only, run by path, never imported as a package):\n  class BrokenLink(NamedTuple):\n    page: str    # the HTML page holding the link, relative to the site folder, POSIX separators\n    target: str  # the link exactly as written in the page\n    def line(self) -> str  # returns f\"{page}: {target}\"\n\nModule packaging/site/parser.py:\n  class LinkParser(html.parser.HTMLParser):\n    TAGS: ClassVar[Dict[str, str]] = {\"a\": \"href\", \"link\": \"href\", \"img\": \"src\", \"script\": \"src\"}\n    links: List[str]  # the collected values, in document order\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None  # appends the value of the attribute TAGS names for the tag; skips other tags and a missing or None value\n\nModule packaging/site/link.py (imports BrokenLink and LinkParser from its own folder):\n  class SiteLinkCheck:\n    EXTERNAL: ClassVar[Tuple[str, ...]] = (\"http:\", \"https:\", \"mailto:\", \"data:\", \"javascript:\", \"tel:\", \"//\")\n    FOLDER_VARIABLE: ClassVar[str] = \"HSCAFFOLD_SITE_FOLDER\"\n    FOLDER: ClassVar[str] = \"site\"\n    site: Path\n    logger: Logger\n    def __init__(self, site: Path, logger: Optional[Logger] = None) -> None\n    def pages(self) -> List[Path]  # every *.html file below site, sorted; raises FileNotFoundError when site is not a folder\n    def internal(self, target: str) -> bool  # False for a link starting with one of EXTERNAL, an empty one or one starting with \"#\"; True otherwise\n    def resolve(self, page: Path, target: str) -> Path  # the file a link names: query and fragment stripped, urllib.parse.unquote applied, relative to page.parent, a leading \"/\" relative to site; a target ending in \"/\" or naming a folder gives its index.html\n    def broken(self) -> List[BrokenLink]  # every internal link whose resolved file does not exist or lies outside site, by page (sorted) then order of appearance; raises FileNotFoundError when site is not a folder\n    @staticmethod\n    def main() -> int  # reads HSCAFFOLD_SITE_FOLDER (default \"site\", relative to the working folder); writes each BrokenLink.line() then one closing sentence to stdout; returns 0 when no link is broken, 1 when one is, 2 when the folder does not exist; logs go to stderr\n  if __name__ == \"__main__\": sys.exit(SiteLinkCheck.main())",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the release plan's site target",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/test_plan.py"
    ],
    "brief": "Extend tests/packaging/release/test_plan.py (class TestReleasePlan) for the site target the release plan now decides. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 3 and 4, Tests: \"a publication on a test tag to a test Pages target\"), REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md (a dry run and a non-release ref publish nothing), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md. Rules: AGENT.md Tests, TKT-4, TKT-8.\n\nKeep every existing test; update the ones that assert the exact GITHUB_OUTPUT content, which gains a fourth line site-target=<value>. Add tests, loading the module by path and running the script as a child process as the file already does:\n- site_target() is \"pages\" for a release tag v1.2.3 pushed (publish() True);\n- it is \"test\" for the test tag v1.2.3-site-test.1 on push or workflow_dispatch, and publish() stays False for it;\n- it is \"none\" for a dry run (release tag or test tag), a branch, an event outside EVENTS, and a tag matching neither pattern;\n- test_tag() is True only for a tag ref matching TEST_TAG;\n- version() raises ValueError when a test tag names another version than the project version (v9.9.9-site-test.1 against 1.2.3);\n- reason() for a test tag outside a dry run says it is a site test tag and that only the site is published, to the test target;\n- main() writes site-target=test, publish=false for a test tag, and site-target=pages for a release tag.\n\nInterface (the tests and the code meet on it): Module packaging/release/plan.py (standard library only, run by path), class ReleasePlan, existing members kept unchanged (TAG, PYPROJECT, EVENTS, __init__(event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None), project_version(pyproject: Path) -> str, release_tag() -> bool, publish() -> bool, main() -> int), with these additions and changes:\n  TEST_TAG: ClassVar[re.Pattern[str]] = re.compile(r\"^v(\\d+\\.\\d+\\.\\d+)-site-test\\.(\\d+)$\")\n  SITE_TARGETS: ClassVar[Tuple[str, ...]] = (\"pages\", \"test\", \"none\")\n  def test_tag(self) -> bool  # True when ref_type == \"tag\" and TEST_TAG matches ref_name\n  def site_target(self) -> str  # \"pages\" when publish(); \"test\" when test_tag() and not dry_run and event in EVENTS; \"none\" otherwise\n  def version(self) -> str  # unchanged, and also raises ValueError (logged at ERROR) when a test tag's captured version differs from the stripped project version\n  def reason(self) -> str  # unchanged sentences, plus for a test tag outside a dry run: f\"The tag {ref_name} is a site test tag: version {version} is built and verified, and only the site is published, to the test target.\"\n  main() appends to GITHUB_OUTPUT: version=<v>\\ntag=v<v>\\npublish=<true|false>\\nsite-target=<pages|test|none>\\n",
    "done_when": "`uv run pytest tests/packaging/release/test_plan.py --collect-only -q` collects every test, and the new tests fail only because ReleasePlan has no TEST_TAG, test_tag() or site_target() yet; `uv run ruff check tests/packaging/release/test_plan.py` passes.",
    "interface": "Module packaging/release/plan.py (standard library only, run by path), class ReleasePlan, existing members kept unchanged (TAG, PYPROJECT, EVENTS, __init__(event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None), project_version(pyproject: Path) -> str, release_tag() -> bool, publish() -> bool, main() -> int), with these additions and changes:\n  TEST_TAG: ClassVar[re.Pattern[str]] = re.compile(r\"^v(\\d+\\.\\d+\\.\\d+)-site-test\\.(\\d+)$\")\n  SITE_TARGETS: ClassVar[Tuple[str, ...]] = (\"pages\", \"test\", \"none\")\n  def test_tag(self) -> bool  # True when ref_type == \"tag\" and TEST_TAG matches ref_name\n  def site_target(self) -> str  # \"pages\" when publish(); \"test\" when test_tag() and not dry_run and event in EVENTS; \"none\" otherwise\n  def version(self) -> str  # unchanged, and also raises ValueError (logged at ERROR) when a test tag's captured version differs from the stripped project version\n  def reason(self) -> str  # unchanged sentences, plus for a test tag outside a dry run: f\"The tag {ref_name} is a site test tag: version {version} is built and verified, and only the site is published, to the test target.\"\n  main() appends to GITHUB_OUTPUT: version=<v>\\ntag=v<v>\\npublish=<true|false>\\nsite-target=<pages|test|none>\\n",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the docs-site.yml workflow and the automerge wait list",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/site/workflow/test_docs_site.py",
      "tests/ci/workflows/test_gitflow_workflows.py"
    ],
    "brief": "Write the static tests of the new workflow .github/workflows/docs-site.yml, which builds the site strictly, checks its links, and uploads it, on every pull request that changes the site and when release.yml calls it. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criterion 1, Tests: mkdocs build --strict on every pull request that changes docs/ or mkdocs.yml, a link check over the built site), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, NFR-SEC-02 docs/specs/05-non-functional/security.md (no secret in the workflow). The roadmap row of T9.10 names the file: docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md. Rules: AGENT.md Tests, TKT-4.\n\ntests/packaging/site/workflow/test_docs_site.py, class TestDocsSiteWorkflow: read the YAML as tests/packaging/release/workflow/test_publish.py does, validate it against the GitHub schema with tests.extension.adapter.git.pipeline.host_schema.HostSchema as test_trigger.py does, and assert every key of the interface below: name, the pull_request paths, the workflow_call inputs with their types and defaults, the top-level permissions, the single build job with its keys, and each step exactly (no secrets., no set -x, no secrets: inherit).\n\ntests/ci/workflows/test_gitflow_workflows.py: add \"Documentation site\" to WAITED_FOR (automerge.yml must wait for every workflow that checks a pull request; the existing test_automerge_runs_again_when_any_workflow_that_checks_a_pull_request_finishes then covers it). Change nothing else in that file.\n\nInterface (the tests and the code meet on it): .github/workflows/docs-site.yml (workflow contract, no Python module):\nname: Documentation site\non:\n  pull_request:\n    paths: [\"docs/**\", \"mkdocs.yml\", \"assets/**\", \"packaging/site/**\", \".github/workflows/docs-site.yml\"]\n  workflow_call:\n    inputs:\n      version: {description: <one sentence>, type: string, required: false, default: \"\"}\n      pages: {description: <one sentence>, type: boolean, required: false, default: false}\npermissions: {contents: read}\njobs:\n  build:\n    name: Build\n    runs-on: ubuntu-latest\n    timeout-minutes: 15\n    permissions: {contents: read}\n    steps, in this order:\n      - {uses: actions/checkout@v5}\n      - {uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}\n      - {name: Build, env: {HSCAFFOLD_SITE_COPYRIGHT: \"Harness-Scaffold ${{ inputs.version || 'development version' }}\"}, run: uv run --locked mkdocs build --strict --site-dir site}\n      - {name: Links, env: {HSCAFFOLD_SITE_FOLDER: site}, run: uv run --no-project python packaging/site/link.py}\n      - {name: Upload, uses: actions/upload-artifact@v4, with: {name: documentation-site, path: site, if-no-files-found: error, retention-days: 7}}\n      - {name: Pages, if: inputs.pages, uses: actions/upload-pages-artifact@v3, with: {path: site}}\n.github/workflows/automerge.yml: on.workflow_run.workflows becomes [CI, gitflow, \"Package binaries\", \"Package Homebrew\", \"Documentation site\"].",
    "done_when": "`uv run pytest tests/packaging/site/workflow tests/ci/workflows/test_gitflow_workflows.py --collect-only -q` collects every test, and the new assertions fail only because docs-site.yml does not exist and automerge.yml does not list it yet; `uv run ruff check tests/packaging/site/workflow tests/ci/workflows/test_gitflow_workflows.py` passes.",
    "interface": ".github/workflows/docs-site.yml (workflow contract, no Python module):\nname: Documentation site\non:\n  pull_request:\n    paths: [\"docs/**\", \"mkdocs.yml\", \"assets/**\", \"packaging/site/**\", \".github/workflows/docs-site.yml\"]\n  workflow_call:\n    inputs:\n      version: {description: <one sentence>, type: string, required: false, default: \"\"}\n      pages: {description: <one sentence>, type: boolean, required: false, default: false}\npermissions: {contents: read}\njobs:\n  build:\n    name: Build\n    runs-on: ubuntu-latest\n    timeout-minutes: 15\n    permissions: {contents: read}\n    steps, in this order:\n      - {uses: actions/checkout@v5}\n      - {uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}\n      - {name: Build, env: {HSCAFFOLD_SITE_COPYRIGHT: \"Harness-Scaffold ${{ inputs.version || 'development version' }}\"}, run: uv run --locked mkdocs build --strict --site-dir site}\n      - {name: Links, env: {HSCAFFOLD_SITE_FOLDER: site}, run: uv run --no-project python packaging/site/link.py}\n      - {name: Upload, uses: actions/upload-artifact@v4, with: {name: documentation-site, path: site, if-no-files-found: error, retention-days: 7}}\n      - {name: Pages, if: inputs.pages, uses: actions/upload-pages-artifact@v3, with: {path: site}}\n.github/workflows/automerge.yml: on.workflow_run.workflows becomes [CI, gitflow, \"Package binaries\", \"Package Homebrew\", \"Documentation site\"].",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the site jobs of release.yml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/workflow/test_publish.py",
      "tests/packaging/release/workflow/test_build.py",
      "tests/packaging/release/workflow/test_summary.py",
      "tests/packaging/release/workflow/test_trigger.py"
    ],
    "brief": "Update the static tests of .github/workflows/release.yml for the three site jobs it gains: site (calls docs-site.yml), publish-site (deploys to GitHub Pages on a release tag, after PyPI and the GitHub release) and test-site (pushes the built site to the test target on a site test tag). Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 3, 4 and 5), REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md (a dry run or a non-release ref publishes nothing; PyPI and the release first), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md (\"The site is built by the release pipeline\"), NFR-SEC-02 docs/specs/05-non-functional/security.md. Rules: AGENT.md Tests, TKT-4. The folder tests/packaging/release/workflow/ already holds five Python files: add no file there, extend the four listed.\n\n- test_trigger.py: JOB_ORDER becomes the order of the interface; holders of id-token write become [pypi, checksums, publish-pypi, publish-site], of contents write stay [publish-release], and add pages write held by [publish-site] only.\n- test_build.py: the plan job's outputs gain site-target; the reusable calls gain site exactly as the interface gives it.\n- test_publish.py: PUBLISH_JOBS gains publish-site last; its if is the PUBLISH_IF, its needs, keys, values, environment, permissions, outputs and steps are exact; add test-site with its if on site-target, its needs, its steps and its Push env; the secret count becomes 4 (the fourth is HSCAFFOLD_PAGES_TEST_TOKEN); the needs chain asserts publish-release is an ancestor of publish-site; no secret in a run line still holds.\n- test_summary.py: OTHER_JOBS and the summary needs become the order of the interface (summary last).\n\nInterface (the tests and the code meet on it): .github/workflows/release.yml (workflow contract, no Python module); every existing job is kept as it is except where stated.\nJob order in the file: plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site, summary.\nplan.outputs gains: site-target: ${{ steps.plan.outputs.site-target }} (written by packaging/release/plan.py: pages, test or none).\nsite:\n  needs: plan\n  uses: ./.github/workflows/docs-site.yml\n  with: {version: \"${{ needs.plan.outputs.version }}\", pages: \"${{ needs.plan.outputs.publish == 'true' }}\"}\n  permissions: {contents: read}\npublish-site:\n  name: Publish · Documentation site\n  needs: [plan, site, publish-release]\n  if: needs.plan.outputs.publish == 'true'\n  runs-on: ubuntu-latest\n  timeout-minutes: 10\n  environment: {name: github-pages, url: \"${{ steps.deploy.outputs.page_url }}\"}\n  permissions: {pages: write, id-token: write}\n  outputs: {state: \"${{ steps.state.outputs.state }}\"}\n  steps: [{name: Deploy, id: deploy, uses: actions/deploy-pages@v4}, {name: State, id: state, run: echo \"state=published\" >> \"$GITHUB_OUTPUT\"}]\ntest-site:\n  name: Publish · Test site\n  needs: [plan, site]\n  if: needs.plan.outputs.site-target == 'test'\n  runs-on: ubuntu-latest\n  timeout-minutes: 10\n  permissions: {contents: read}\n  outputs: {state: \"${{ steps.push.outputs.state }}\"}\n  steps: [{uses: actions/checkout@v5}, {uses: actions/download-artifact@v4, with: {name: documentation-site, path: build/documentation-site}}, {name: Push, id: push, run: bash packaging/release/push.sh, env: {REPOSITORY: \"${{ vars.HSCAFFOLD_PAGES_TEST_REPOSITORY }}\", TOKEN: \"${{ secrets.HSCAFFOLD_PAGES_TEST_TOKEN }}\", VERSION: \"${{ needs.plan.outputs.version }}\", SOURCE: build/documentation-site, TARGET: docs}}]\nsummary.needs: [plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site]; the summary steps are unchanged.\nWriters: id-token write = [pypi, checksums, publish-pypi, publish-site]; contents write = [publish-release]; pages write = [publish-site]. Exactly four \"secrets.\" in the file.",
    "done_when": "`uv run pytest tests/packaging/release/workflow --collect-only -q` collects every test, and the only failing tests are the ones about the site jobs and the plan's site-target output, which release.yml does not have yet; `uv run ruff check tests/packaging/release/workflow` passes.",
    "interface": ".github/workflows/release.yml (workflow contract, no Python module); every existing job is kept as it is except where stated.\nJob order in the file: plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site, summary.\nplan.outputs gains: site-target: ${{ steps.plan.outputs.site-target }} (written by packaging/release/plan.py: pages, test or none).\nsite:\n  needs: plan\n  uses: ./.github/workflows/docs-site.yml\n  with: {version: \"${{ needs.plan.outputs.version }}\", pages: \"${{ needs.plan.outputs.publish == 'true' }}\"}\n  permissions: {contents: read}\npublish-site:\n  name: Publish · Documentation site\n  needs: [plan, site, publish-release]\n  if: needs.plan.outputs.publish == 'true'\n  runs-on: ubuntu-latest\n  timeout-minutes: 10\n  environment: {name: github-pages, url: \"${{ steps.deploy.outputs.page_url }}\"}\n  permissions: {pages: write, id-token: write}\n  outputs: {state: \"${{ steps.state.outputs.state }}\"}\n  steps: [{name: Deploy, id: deploy, uses: actions/deploy-pages@v4}, {name: State, id: state, run: echo \"state=published\" >> \"$GITHUB_OUTPUT\"}]\ntest-site:\n  name: Publish · Test site\n  needs: [plan, site]\n  if: needs.plan.outputs.site-target == 'test'\n  runs-on: ubuntu-latest\n  timeout-minutes: 10\n  permissions: {contents: read}\n  outputs: {state: \"${{ steps.push.outputs.state }}\"}\n  steps: [{uses: actions/checkout@v5}, {uses: actions/download-artifact@v4, with: {name: documentation-site, path: build/documentation-site}}, {name: Push, id: push, run: bash packaging/release/push.sh, env: {REPOSITORY: \"${{ vars.HSCAFFOLD_PAGES_TEST_REPOSITORY }}\", TOKEN: \"${{ secrets.HSCAFFOLD_PAGES_TEST_TOKEN }}\", VERSION: \"${{ needs.plan.outputs.version }}\", SOURCE: build/documentation-site, TARGET: docs}}]\nsummary.needs: [plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site]; the summary steps are unchanged.\nWriters: id-token write = [pypi, checksums, publish-pypi, publish-site]; contents write = [publish-release]; pages write = [publish-site]. Exactly four \"secrets.\" in the file.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the site configuration, its rendering, its content and its home page",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/test_site.py",
      "tests/layout/documentation/site/conftest.py",
      "tests/layout/documentation/site/test_render.py",
      "tests/layout/documentation/site/test_content.py",
      "tests/layout/documentation/site/test_home.py"
    ],
    "brief": "Write the tests of the MkDocs Material site itself. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 1, 2, 5, 6, 7), REQ-T08-03 docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (no page generated from a file holding a credential), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, the budgets NFR-ACC-07 docs/specs/05-non-functional/accessibility.md (text alternative for every image), NFR-SEC-02 docs/specs/05-non-functional/security.md, NFR-LIC-07 docs/specs/05-non-functional/licences-of-dependencies.md (no third-party font fetched). Rules: AGENT.md Tests, TKT-4, TKT-8.\n\ntests/layout/documentation/test_site.py is held by T5.27 until it merges; edit the version on feature/tickets once it is free. mkdocs.yml now holds the tags !ENV and !!python/name:, so replace test_the_configuration_loads_as_plain_yaml by a test that loads it with a yaml.SafeLoader-based loading that accepts those two tags (build the loader inside a method of the test class, never at module level, or load with mkdocs.config.load_config), and make _get use it. Add asserts for site_url, theme.font false, the copyright !ENV variable and default, and the superfences Mermaid fence. Keep every other test.\n\ntests/layout/documentation/site/conftest.py: a session fixture versioned_site that runs `python -m mkdocs build --strict --config-file mkdocs.yml --site-dir <tmp>` as the parent conftest's built_site does, with HSCAFFOLD_SITE_COPYRIGHT=\"Harness-Scaffold 9.8.7\" in the environment, returning (CompletedProcess, Path). The parent fixture built_site (tests/layout/documentation/conftest.py, unchanged) builds without the variable.\n\ntest_render.py, class TestSiteRender: every built page whose Markdown source holds a ```mermaid fence holds <pre class=\"mermaid\"> and neither language-mermaid nor the fence text, and at least one such page exists (docs/technical/architecture.md has one); the versioned build shows 9.8.7 in index.html and manual/index.html; the default build shows \"development version\"; search/search_index.json exists and lists the manual pages; every <img> of index.html has a non-empty alt.\n\ntest_content.py, class TestSiteContent: the built site holds no specs/, tickets/ or harness/ folder; no built .html file nor search/search_index.json matches a credential pattern (ghp_ followed by 36 alphanumerics, github_pat_, glpat-, AKIA followed by 16 upper-case alphanumerics, -----BEGIN ... PRIVATE KEY-----, xox[baprs]-, sk-ant-); no built page references fonts.googleapis.com.\n\ntest_home.py, class TestHomePage, reading docs/index.md: its first line starts with \"# \"; it links manual/index.md, manual/install.md, technical/index.md, technical/guides/pack.md and technical/guides/adapter.md; it holds exactly one ```mermaid fence; it no longer says the site \"will hold\" the documentation.\n\nInterface (the tests and the code meet on it): mkdocs.yml contract (configuration, no Python module); every existing key (site_name, repo_url, docs_dir, theme.name material, theme.custom_dir assets, theme.logo and favicon logo-mark.svg, palette, plugins [search], validation levels warn, exclude_docs, nav) is kept, and it gains:\n  site_url: https://gpbcom.github.io/harness-scaffold/\n  copyright: !ENV [HSCAFFOLD_SITE_COPYRIGHT, \"Harness-Scaffold, development version\"]\n  theme.font: false\n  markdown_extensions:\n    - pymdownx.superfences:\n        custom_fences:\n          - name: mermaid\n            class: mermaid\n            format: !!python/name:pymdownx.superfences.fence_code_format\nThe Material footer renders copyright on every page. The build command is `mkdocs build --strict`; HSCAFFOLD_SITE_COPYRIGHT is set by docs-site.yml to \"Harness-Scaffold <version>\".\ndocs/index.md contract: first line \"# 🧰 Harness-Scaffold\"; links to manual/index.md, manual/install.md, technical/index.md, technical/guides/pack.md, technical/guides/adapter.md; exactly one ```mermaid fence; present tense, no \"will hold\".",
    "done_when": "`uv run pytest tests/layout/documentation --collect-only -q` collects every test, and the failing tests are only the ones about the new mkdocs.yml keys, the footer version, Mermaid rendering, Google Fonts and the home page; `uv run ruff check tests/layout/documentation` passes.",
    "interface": "mkdocs.yml contract (configuration, no Python module); every existing key (site_name, repo_url, docs_dir, theme.name material, theme.custom_dir assets, theme.logo and favicon logo-mark.svg, palette, plugins [search], validation levels warn, exclude_docs, nav) is kept, and it gains:\n  site_url: https://gpbcom.github.io/harness-scaffold/\n  copyright: !ENV [HSCAFFOLD_SITE_COPYRIGHT, \"Harness-Scaffold, development version\"]\n  theme.font: false\n  markdown_extensions:\n    - pymdownx.superfences:\n        custom_fences:\n          - name: mermaid\n            class: mermaid\n            format: !!python/name:pymdownx.superfences.fence_code_format\nThe Material footer renders copyright on every page. The build command is `mkdocs build --strict`; HSCAFFOLD_SITE_COPYRIGHT is set by docs-site.yml to \"Harness-Scaffold <version>\".\ndocs/index.md contract: first line \"# 🧰 Harness-Scaffold\"; links to manual/index.md, manual/install.md, technical/index.md, technical/guides/pack.md, technical/guides/adapter.md; exactly one ```mermaid fence; present tense, no \"will hold\".",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "The internal link check of the built site",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "packaging/site/link.py",
      "packaging/site/parser.py",
      "packaging/site/broken.py",
      "docs/technical/adapters/gitlab.md",
      "docs/technical/architecture.md",
      "docs/technical/coding-rules.md",
      "docs/technical/configuration.md",
      "docs/technical/guides/pack.md",
      "docs/technical/interfaces/ai-tool.md",
      "docs/technical/interfaces/git-host.md",
      "docs/technical/interfaces/language-pack.md",
      "docs/technical/interfaces/pm-tool.md",
      "docs/technical/layout.md"
    ],
    "brief": "Create packaging/site/, the link check that docs-site.yml runs over the built site as `uv run --no-project python packaging/site/link.py` with HSCAFFOLD_SITE_FOLDER=site. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (\"a build that fails on a broken link\", Tests: \"A link check over the built site\"), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, T11 docs/specs/03-technical/t11-documentation/README.md. Follow the interface exactly; it is what the tests of K01 (tests/packaging/site/test_link.py, test_parser.py) were written against.\n\nWrite it like packaging/release/plan.py: standard library only (run by path with --no-project, never imported as a package; link.py puts its own folder first on sys.path inside main or a loader method, never at module level beyond the `if __name__ == \"__main__\":` block), one class per file, Google docstrings with Attributes/Args/Returns/Raises, the two banners, a logger stored as self.logger = logger if logger else getLogger(__name__), lazy log arguments, ERROR log before each raise, logs to stderr in main(), no public method returning a dictionary, typing from typing (List, Optional, Tuple, Dict), British English. External links are never fetched (no network): only files inside the built site are checked.\n\nInterface (the tests and the code meet on it): Module packaging/site/broken.py (standard library only, run by path, never imported as a package):\n  class BrokenLink(NamedTuple):\n    page: str    # the HTML page holding the link, relative to the site folder, POSIX separators\n    target: str  # the link exactly as written in the page\n    def line(self) -> str  # returns f\"{page}: {target}\"\n\nModule packaging/site/parser.py:\n  class LinkParser(html.parser.HTMLParser):\n    TAGS: ClassVar[Dict[str, str]] = {\"a\": \"href\", \"link\": \"href\", \"img\": \"src\", \"script\": \"src\"}\n    links: List[str]  # the collected values, in document order\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None  # appends the value of the attribute TAGS names for the tag; skips other tags and a missing or None value\n\nModule packaging/site/link.py (imports BrokenLink and LinkParser from its own folder):\n  class SiteLinkCheck:\n    EXTERNAL: ClassVar[Tuple[str, ...]] = (\"http:\", \"https:\", \"mailto:\", \"data:\", \"javascript:\", \"tel:\", \"//\")\n    FOLDER_VARIABLE: ClassVar[str] = \"HSCAFFOLD_SITE_FOLDER\"\n    FOLDER: ClassVar[str] = \"site\"\n    site: Path\n    logger: Logger\n    def __init__(self, site: Path, logger: Optional[Logger] = None) -> None\n    def pages(self) -> List[Path]  # every *.html file below site, sorted; raises FileNotFoundError when site is not a folder\n    def internal(self, target: str) -> bool  # False for a link starting with one of EXTERNAL, an empty one or one starting with \"#\"; True otherwise\n    def resolve(self, page: Path, target: str) -> Path  # the file a link names: query and fragment stripped, urllib.parse.unquote applied, relative to page.parent, a leading \"/\" relative to site; a target ending in \"/\" or naming a folder gives its index.html\n    def broken(self) -> List[BrokenLink]  # every internal link whose resolved file does not exist or lies outside site, by page (sorted) then order of appearance; raises FileNotFoundError when site is not a folder\n    @staticmethod\n    def main() -> int  # reads HSCAFFOLD_SITE_FOLDER (default \"site\", relative to the working folder); writes each BrokenLink.line() then one closing sentence to stdout; returns 0 when no link is broken, 1 when one is, 2 when the folder does not exist; logs go to stderr\n  if __name__ == \"__main__\": sys.exit(SiteLinkCheck.main())",
    "done_when": "`uv run pytest tests/packaging/site/test_link.py tests/packaging/site/test_parser.py -n 2` passes; `uv run ruff check packaging/site` and `uv run ruff format --check packaging/site` pass; after `uv run mkdocs build --strict --site-dir site`, `HSCAFFOLD_SITE_FOLDER=site uv run --no-project python packaging/site/link.py` exits 0 (remove site/ afterwards).",
    "interface": "Module packaging/site/broken.py (standard library only, run by path, never imported as a package):\n  class BrokenLink(NamedTuple):\n    page: str    # the HTML page holding the link, relative to the site folder, POSIX separators\n    target: str  # the link exactly as written in the page\n    def line(self) -> str  # returns f\"{page}: {target}\"\n\nModule packaging/site/parser.py:\n  class LinkParser(html.parser.HTMLParser):\n    TAGS: ClassVar[Dict[str, str]] = {\"a\": \"href\", \"link\": \"href\", \"img\": \"src\", \"script\": \"src\"}\n    links: List[str]  # the collected values, in document order\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None  # appends the value of the attribute TAGS names for the tag; skips other tags and a missing or None value\n\nModule packaging/site/link.py (imports BrokenLink and LinkParser from its own folder):\n  class SiteLinkCheck:\n    EXTERNAL: ClassVar[Tuple[str, ...]] = (\"http:\", \"https:\", \"mailto:\", \"data:\", \"javascript:\", \"tel:\", \"//\")\n    FOLDER_VARIABLE: ClassVar[str] = \"HSCAFFOLD_SITE_FOLDER\"\n    FOLDER: ClassVar[str] = \"site\"\n    site: Path\n    logger: Logger\n    def __init__(self, site: Path, logger: Optional[Logger] = None) -> None\n    def pages(self) -> List[Path]  # every *.html file below site, sorted; raises FileNotFoundError when site is not a folder\n    def internal(self, target: str) -> bool  # False for a link starting with one of EXTERNAL, an empty one or one starting with \"#\"; True otherwise\n    def resolve(self, page: Path, target: str) -> Path  # the file a link names: query and fragment stripped, urllib.parse.unquote applied, relative to page.parent, a leading \"/\" relative to site; a target ending in \"/\" or naming a folder gives its index.html\n    def broken(self) -> List[BrokenLink]  # every internal link whose resolved file does not exist or lies outside site, by page (sorted) then order of appearance; raises FileNotFoundError when site is not a folder\n    @staticmethod\n    def main() -> int  # reads HSCAFFOLD_SITE_FOLDER (default \"site\", relative to the working folder); writes each BrokenLink.line() then one closing sentence to stdout; returns 0 when no link is broken, 1 when one is, 2 when the folder does not exist; logs go to stderr\n  if __name__ == \"__main__\": sys.exit(SiteLinkCheck.main())",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "The release plan decides the site target",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "packaging/release/plan.py"
    ],
    "brief": "Extend ReleasePlan in packaging/release/plan.py so the release pipeline knows where the site goes: the project's GitHub Pages on a release tag, the test target on a site test tag v<project version>-site-test.<n>, nowhere on a dry run or any other ref. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 3, 4, 5; Tests: a publication on a test tag to a test Pages target), REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md (only a release tag publishes the channels; a test tag publishes no channel), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md. Follow the interface exactly; it is what the tests of K02 (tests/packaging/release/test_plan.py) were written against. Keep the file standard library only and every existing behaviour; update the class docstring's Attributes and Notes (the test tag and the site target), Google docstrings on the new methods, ERROR log before the new raise, DEBUG logs for the decisions, British English.\n\nInterface (the tests and the code meet on it): Module packaging/release/plan.py (standard library only, run by path), class ReleasePlan, existing members kept unchanged (TAG, PYPROJECT, EVENTS, __init__(event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None), project_version(pyproject: Path) -> str, release_tag() -> bool, publish() -> bool, main() -> int), with these additions and changes:\n  TEST_TAG: ClassVar[re.Pattern[str]] = re.compile(r\"^v(\\d+\\.\\d+\\.\\d+)-site-test\\.(\\d+)$\")\n  SITE_TARGETS: ClassVar[Tuple[str, ...]] = (\"pages\", \"test\", \"none\")\n  def test_tag(self) -> bool  # True when ref_type == \"tag\" and TEST_TAG matches ref_name\n  def site_target(self) -> str  # \"pages\" when publish(); \"test\" when test_tag() and not dry_run and event in EVENTS; \"none\" otherwise\n  def version(self) -> str  # unchanged, and also raises ValueError (logged at ERROR) when a test tag's captured version differs from the stripped project version\n  def reason(self) -> str  # unchanged sentences, plus for a test tag outside a dry run: f\"The tag {ref_name} is a site test tag: version {version} is built and verified, and only the site is published, to the test target.\"\n  main() appends to GITHUB_OUTPUT: version=<v>\\ntag=v<v>\\npublish=<true|false>\\nsite-target=<pages|test|none>\\n",
    "done_when": "`uv run pytest tests/packaging/release/test_plan.py -n 2` passes; `uv run ruff check packaging/release/plan.py` and `uv run ruff format --check packaging/release/plan.py` pass.",
    "interface": "Module packaging/release/plan.py (standard library only, run by path), class ReleasePlan, existing members kept unchanged (TAG, PYPROJECT, EVENTS, __init__(event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None), project_version(pyproject: Path) -> str, release_tag() -> bool, publish() -> bool, main() -> int), with these additions and changes:\n  TEST_TAG: ClassVar[re.Pattern[str]] = re.compile(r\"^v(\\d+\\.\\d+\\.\\d+)-site-test\\.(\\d+)$\")\n  SITE_TARGETS: ClassVar[Tuple[str, ...]] = (\"pages\", \"test\", \"none\")\n  def test_tag(self) -> bool  # True when ref_type == \"tag\" and TEST_TAG matches ref_name\n  def site_target(self) -> str  # \"pages\" when publish(); \"test\" when test_tag() and not dry_run and event in EVENTS; \"none\" otherwise\n  def version(self) -> str  # unchanged, and also raises ValueError (logged at ERROR) when a test tag's captured version differs from the stripped project version\n  def reason(self) -> str  # unchanged sentences, plus for a test tag outside a dry run: f\"The tag {ref_name} is a site test tag: version {version} is built and verified, and only the site is published, to the test target.\"\n  main() appends to GITHUB_OUTPUT: version=<v>\\ntag=v<v>\\npublish=<true|false>\\nsite-target=<pages|test|none>\\n",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "mkdocs.yml: Mermaid, the documented version, the public address",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "mkdocs.yml"
    ],
    "brief": "Complete mkdocs.yml so that `mkdocs build --strict` renders the Mermaid diagrams, shows the version the site documents in the footer of every page, knows its public address, and fetches no third-party font. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 1, 2, 5, 6, 7), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, REQ-T08-03 docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (keep the exclusion of specs/, tickets/, harness/ and the other excluded files), NFR-LIC-07 docs/specs/05-non-functional/licences-of-dependencies.md (no Google Fonts: theme.font false), NFR-ACC-07 docs/specs/05-non-functional/accessibility.md. mkdocs.yml is held by T5.27 until it merges: edit the version on feature/tickets once it is free, keeping T5.27's nav entry technical/parity.md. Follow the contract exactly; it is what K05's tests were written against. Change no other key: nav, logo, palette, validation and exclude_docs stay. pymdown-extensions ships with mkdocs-material, so pyproject.toml and uv.lock are not changed.\n\nInterface (the tests and the code meet on it): mkdocs.yml contract (configuration, no Python module); every existing key (site_name, repo_url, docs_dir, theme.name material, theme.custom_dir assets, theme.logo and favicon logo-mark.svg, palette, plugins [search], validation levels warn, exclude_docs, nav) is kept, and it gains:\n  site_url: https://gpbcom.github.io/harness-scaffold/\n  copyright: !ENV [HSCAFFOLD_SITE_COPYRIGHT, \"Harness-Scaffold, development version\"]\n  theme.font: false\n  markdown_extensions:\n    - pymdownx.superfences:\n        custom_fences:\n          - name: mermaid\n            class: mermaid\n            format: !!python/name:pymdownx.superfences.fence_code_format\nThe Material footer renders copyright on every page. The build command is `mkdocs build --strict`; HSCAFFOLD_SITE_COPYRIGHT is set by docs-site.yml to \"Harness-Scaffold <version>\".",
    "done_when": "`uv run pytest tests/layout/documentation/test_site.py tests/layout/documentation/site/test_render.py tests/layout/documentation/site/test_content.py -n 2` passes, and `uv run mkdocs build --strict --site-dir site` prints no WARNING (remove site/ afterwards).",
    "interface": "mkdocs.yml contract (configuration, no Python module); every existing key (site_name, repo_url, docs_dir, theme.name material, theme.custom_dir assets, theme.logo and favicon logo-mark.svg, palette, plugins [search], validation levels warn, exclude_docs, nav) is kept, and it gains:\n  site_url: https://gpbcom.github.io/harness-scaffold/\n  copyright: !ENV [HSCAFFOLD_SITE_COPYRIGHT, \"Harness-Scaffold, development version\"]\n  theme.font: false\n  markdown_extensions:\n    - pymdownx.superfences:\n        custom_fences:\n          - name: mermaid\n            class: mermaid\n            format: !!python/name:pymdownx.superfences.fence_code_format\nThe Material footer renders copyright on every page. The build command is `mkdocs build --strict`; HSCAFFOLD_SITE_COPYRIGHT is set by docs-site.yml to \"Harness-Scaffold <version>\".",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The home page of the site",
    "agent": "doc-writer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "docs/index.md"
    ],
    "brief": "Rewrite docs/index.md, the home page of the documentation site, now that the manual, the technical documentation and the guides exist. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criterion 2: a navigation with the user manual, the technical documentation and the guides), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, the T11 capability docs/specs/03-technical/t11-documentation/README.md, NFR-ACC-07 docs/specs/05-non-functional/accessibility.md (any image has a text alternative). State nothing the specifications do not state (TKT-8).\n\nContract (tests/layout/documentation/site/test_home.py checks it): the first line is \"# 🧰 Harness-Scaffold\"; a short present-tense introduction of what the tool is (as README.md and the T11 page say); links, relative to docs/, to manual/index.md, manual/install.md, technical/index.md, technical/guides/pack.md and technical/guides/adapter.md, each with one sentence on what it holds; exactly one ```mermaid diagram showing the three parts of the site (user manual, technical documentation, guides) and where the reader starts; no \"will hold\" or other future tense about the documentation; a link to the repository may stay. Plain British English, no em dash, lines up to 120 characters. Only links that resolve inside the site, since the build is strict.",
    "done_when": "`uv run pytest tests/layout/documentation/site/test_home.py -n 2` passes and `uv run mkdocs build --strict --site-dir site` prints no WARNING (remove site/ afterwards).",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The docs-site.yml workflow and the automerge wait list",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      ".github/workflows/docs-site.yml",
      ".github/workflows/automerge.yml"
    ],
    "brief": "Create .github/workflows/docs-site.yml, the one definition of how the site is built and checked: on every pull request that changes the site, and as a reusable workflow that release.yml calls with the version and whether to prepare the GitHub Pages artifact. Add its name to the workflows automerge.yml waits for, so a pull request is merged only after the site build. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 1, 5 and 9 of TICKET.md; Tests: mkdocs build --strict on every pull request that changes docs/ or mkdocs.yml, and a link check over the built site), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, NFR-SEC-02 docs/specs/05-non-functional/security.md (no secret: the workflow uses none), the roadmap row of T9.10 docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md. Follow the contract exactly; it is what K03's tests were written against. Open the file with a comment block that says what it does, as release.yml does. In automerge.yml change only the workflow_run.workflows list. packaging/site/link.py is delivered by another task of this ticket; the workflow only runs it by path.\n\nInterface (the tests and the code meet on it): .github/workflows/docs-site.yml (workflow contract, no Python module):\nname: Documentation site\non:\n  pull_request:\n    paths: [\"docs/**\", \"mkdocs.yml\", \"assets/**\", \"packaging/site/**\", \".github/workflows/docs-site.yml\"]\n  workflow_call:\n    inputs:\n      version: {description: <one sentence>, type: string, required: false, default: \"\"}\n      pages: {description: <one sentence>, type: boolean, required: false, default: false}\npermissions: {contents: read}\njobs:\n  build:\n    name: Build\n    runs-on: ubuntu-latest\n    timeout-minutes: 15\n    permissions: {contents: read}\n    steps, in this order:\n      - {uses: actions/checkout@v5}\n      - {uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}\n      - {name: Build, env: {HSCAFFOLD_SITE_COPYRIGHT: \"Harness-Scaffold ${{ inputs.version || 'development version' }}\"}, run: uv run --locked mkdocs build --strict --site-dir site}\n      - {name: Links, env: {HSCAFFOLD_SITE_FOLDER: site}, run: uv run --no-project python packaging/site/link.py}\n      - {name: Upload, uses: actions/upload-artifact@v4, with: {name: documentation-site, path: site, if-no-files-found: error, retention-days: 7}}\n      - {name: Pages, if: inputs.pages, uses: actions/upload-pages-artifact@v3, with: {path: site}}\n.github/workflows/automerge.yml: on.workflow_run.workflows becomes [CI, gitflow, \"Package binaries\", \"Package Homebrew\", \"Documentation site\"].",
    "done_when": "`uv run pytest tests/packaging/site/workflow tests/ci/workflows -n 2` passes.",
    "interface": ".github/workflows/docs-site.yml (workflow contract, no Python module):\nname: Documentation site\non:\n  pull_request:\n    paths: [\"docs/**\", \"mkdocs.yml\", \"assets/**\", \"packaging/site/**\", \".github/workflows/docs-site.yml\"]\n  workflow_call:\n    inputs:\n      version: {description: <one sentence>, type: string, required: false, default: \"\"}\n      pages: {description: <one sentence>, type: boolean, required: false, default: false}\npermissions: {contents: read}\njobs:\n  build:\n    name: Build\n    runs-on: ubuntu-latest\n    timeout-minutes: 15\n    permissions: {contents: read}\n    steps, in this order:\n      - {uses: actions/checkout@v5}\n      - {uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}\n      - {name: Build, env: {HSCAFFOLD_SITE_COPYRIGHT: \"Harness-Scaffold ${{ inputs.version || 'development version' }}\"}, run: uv run --locked mkdocs build --strict --site-dir site}\n      - {name: Links, env: {HSCAFFOLD_SITE_FOLDER: site}, run: uv run --no-project python packaging/site/link.py}\n      - {name: Upload, uses: actions/upload-artifact@v4, with: {name: documentation-site, path: site, if-no-files-found: error, retention-days: 7}}\n      - {name: Pages, if: inputs.pages, uses: actions/upload-pages-artifact@v3, with: {path: site}}\n.github/workflows/automerge.yml: on.workflow_run.workflows becomes [CI, gitflow, \"Package binaries\", \"Package Homebrew\", \"Documentation site\"].",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "release.yml builds the site and publishes it",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07",
      "K10"
    ],
    "files": [
      ".github/workflows/release.yml"
    ],
    "brief": "Add the site to the release pipeline: the site job calls docs-site.yml for every run (so a dry run or a non-release ref builds the site and publishes nothing), publish-site deploys it to GitHub Pages on a release tag after PyPI and the GitHub release, and test-site pushes the built site to the test target repository on a site test tag. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md (criteria 3, 4, 5: the latest release replaces the one before, which a Pages deployment does), REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md (one pipeline, PyPI and the release first, nothing published on a dry run), D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, NFR-SEC-02 docs/specs/05-non-functional/security.md (the test token only in env, never in a run line, never echoed). Follow the contract exactly; it is what K04's tests were written against. The plan job's site-target output comes from packaging/release/plan.py (pages, test or none); packaging/release/push.sh already reports not-configured when the test repository or token is unset. Update the comment block at the top of the file to name the site and the test tag v<version>-site-test.<n>, and add a one-line comment above each new job as the file does. packaging/release/summary.py is not changed: it ignores needs it does not map.\n\nInterface (the tests and the code meet on it): .github/workflows/release.yml (workflow contract, no Python module); every existing job is kept as it is except where stated.\nJob order in the file: plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site, summary.\nplan.outputs gains: site-target: ${{ steps.plan.outputs.site-target }} (written by packaging/release/plan.py: pages, test or none).\nsite:\n  needs: plan\n  uses: ./.github/workflows/docs-site.yml\n  with: {version: \"${{ needs.plan.outputs.version }}\", pages: \"${{ needs.plan.outputs.publish == 'true' }}\"}\n  permissions: {contents: read}\npublish-site:\n  name: Publish · Documentation site\n  needs: [plan, site, publish-release]\n  if: needs.plan.outputs.publish == 'true'\n  runs-on: ubuntu-latest\n  timeout-minutes: 10\n  environment: {name: github-pages, url: \"${{ steps.deploy.outputs.page_url }}\"}\n  permissions: {pages: write, id-token: write}\n  outputs: {state: \"${{ steps.state.outputs.state }}\"}\n  steps: [{name: Deploy, id: deploy, uses: actions/deploy-pages@v4}, {name: State, id: state, run: echo \"state=published\" >> \"$GITHUB_OUTPUT\"}]\ntest-site:\n  name: Publish · Test site\n  needs: [plan, site]\n  if: needs.plan.outputs.site-target == 'test'\n  runs-on: ubuntu-latest\n  timeout-minutes: 10\n  permissions: {contents: read}\n  outputs: {state: \"${{ steps.push.outputs.state }}\"}\n  steps: [{uses: actions/checkout@v5}, {uses: actions/download-artifact@v4, with: {name: documentation-site, path: build/documentation-site}}, {name: Push, id: push, run: bash packaging/release/push.sh, env: {REPOSITORY: \"${{ vars.HSCAFFOLD_PAGES_TEST_REPOSITORY }}\", TOKEN: \"${{ secrets.HSCAFFOLD_PAGES_TEST_TOKEN }}\", VERSION: \"${{ needs.plan.outputs.version }}\", SOURCE: build/documentation-site, TARGET: docs}}]\nsummary.needs: [plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site]; the summary steps are unchanged.\nWriters: id-token write = [pypi, checksums, publish-pypi, publish-site]; contents write = [publish-release]; pages write = [publish-site]. Exactly four \"secrets.\" in the file.",
    "done_when": "`uv run pytest tests/packaging/release -n 2` passes.",
    "interface": ".github/workflows/release.yml (workflow contract, no Python module); every existing job is kept as it is except where stated.\nJob order in the file: plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site, summary.\nplan.outputs gains: site-target: ${{ steps.plan.outputs.site-target }} (written by packaging/release/plan.py: pages, test or none).\nsite:\n  needs: plan\n  uses: ./.github/workflows/docs-site.yml\n  with: {version: \"${{ needs.plan.outputs.version }}\", pages: \"${{ needs.plan.outputs.publish == 'true' }}\"}\n  permissions: {contents: read}\npublish-site:\n  name: Publish · Documentation site\n  needs: [plan, site, publish-release]\n  if: needs.plan.outputs.publish == 'true'\n  runs-on: ubuntu-latest\n  timeout-minutes: 10\n  environment: {name: github-pages, url: \"${{ steps.deploy.outputs.page_url }}\"}\n  permissions: {pages: write, id-token: write}\n  outputs: {state: \"${{ steps.state.outputs.state }}\"}\n  steps: [{name: Deploy, id: deploy, uses: actions/deploy-pages@v4}, {name: State, id: state, run: echo \"state=published\" >> \"$GITHUB_OUTPUT\"}]\ntest-site:\n  name: Publish · Test site\n  needs: [plan, site]\n  if: needs.plan.outputs.site-target == 'test'\n  runs-on: ubuntu-latest\n  timeout-minutes: 10\n  permissions: {contents: read}\n  outputs: {state: \"${{ steps.push.outputs.state }}\"}\n  steps: [{uses: actions/checkout@v5}, {uses: actions/download-artifact@v4, with: {name: documentation-site, path: build/documentation-site}}, {name: Push, id: push, run: bash packaging/release/push.sh, env: {REPOSITORY: \"${{ vars.HSCAFFOLD_PAGES_TEST_REPOSITORY }}\", TOKEN: \"${{ secrets.HSCAFFOLD_PAGES_TEST_TOKEN }}\", VERSION: \"${{ needs.plan.outputs.version }}\", SOURCE: build/documentation-site, TARGET: docs}}]\nsummary.needs: [plan, binaries, pypi, homebrew, winget-scoop, site, checksums, verify, manifests, publish-pypi, publish-release, publish-tap, publish-winget, publish-scoop, publish-site, test-site]; the summary steps are unchanged.\nWriters: id-token write = [pypi, checksums, publish-pypi, publish-site]; contents write = [publish-release]; pages write = [publish-site]. Exactly four \"secrets.\" in the file.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "READMEs of the workflows, the packaging and the layout tests",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K07",
      "K08",
      "K10",
      "K11"
    ],
    "files": [
      ".github/workflows/README.md",
      "packaging/README.md",
      "tests/layout/README.md"
    ],
    "brief": "Update the READMEs of the folders this ticket changed (TKT-29), in the shape the readme skill gives (.claude/skills/readme/): header, sections in order, prose on how it works, a Mermaid diagram. Draw no graph and touch no .graphify/ folder. Specifications applied: REQ-T11-02 docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md, D18 docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md, REQ-T10-07 docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md.\n\n- .github/workflows/README.md: add docs-site.yml (pull request trigger and its paths, the reusable call, the strict build, the link check, the documentation-site artifact, the Pages artifact when asked), the site, publish-site and test-site jobs of release.yml with the site test tag v<version>-site-test.<n>, the variable HSCAFFOLD_PAGES_TEST_REPOSITORY and secret HSCAFFOLD_PAGES_TEST_TOKEN, the github-pages environment, and automerge.yml now waiting for \"Documentation site\"; update its diagram.\n- packaging/README.md: add packaging/site/ (SiteLinkCheck, LinkParser, BrokenLink; how it is run and its exit codes) and the site target that packaging/release/plan.py now writes.\n- tests/layout/README.md: add the tests of tests/layout/documentation/site/ (rendering, content, home page) and the changed test_site.py.\nPerson actions to name where they belong: turning on GitHub Pages with GitHub Actions as its source, creating the test repository with Pages on its docs/ folder, and pushing a test tag. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` and `python3 .claude/scripts/docs/readmes.py check --folder tests/layout` print nothing, and packaging/README.md names packaging/site/ and the site target.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
