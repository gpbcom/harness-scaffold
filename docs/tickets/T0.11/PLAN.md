# 🎫 T0.11: Plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)
- [📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)
- [📜 D18 MkDocs Material documentation site](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md)
- [📜 D23 The logo is provided by the owner](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
<!-- /ticket:specs -->

## 📑 Summary

T0.11 makes no Python module in `src/`. It writes documents and configuration, and the tests check them. There are five tasks in three waves.

Wave 1 has two test-writer tasks. K01 tests the root README in `tests/layout/documentation/test_root_readme.py`. K02 tests the MkDocs site in `tests/layout/documentation/test_documentation_site.py` and its `conftest.py`, which builds the site once into a temporary folder.

Wave 2 has two doc-writer tasks. K03 writes the empty site pages: `docs/index.md`, `docs/manual/index.md`, an install page, one chapter for each of F1 to F11, and `docs/technical/index.md`. It also updates `docs/README.md` and `docs/manual/README.md`. K05 rewrites the root `README.md` in the shape of the source project's: the centred header with `assets/logo.svg`, the NOTE callout, 13 sections in order, a Mermaid diagram and a centred footer.

Wave 3 has one implementer task, K04. It writes `mkdocs.yml` (Material theme, search, strict validation, a fixed navigation, every `README.md` and `specs/`, `tickets/` and `harness/` left out, the logo-mark placeholder as the site logo). It adds `mkdocs` and `mkdocs-material` to the dev group of `pyproject.toml`, regenerates `uv.lock` and ignores `/site/`. It must pass `uv run mkdocs build --strict` and K02's tests.

Pinned interfaces:

- The README contract is shared by K01 and K05.
- The site contract is shared by K02, K03 and K04.
- Each is written in full in every task's interface and repeated word for word in its brief.

Shared files:

- `pyproject.toml` and `uv.lock` go to K04 only.
- `README.md` goes to K05 only.

No folder is at the five-file limit. The new tests go in a sub-folder, `tests/layout/documentation/`, because `tests/layout/` already holds three test files.

TKT-29 needs no README task. `readmes.py` leaves out the root README and every README under `docs/`, and no code folder with a README changes. Container READMEs are left to `integrate`.

## 🧐 Assumptions

- README sections are the Proposed list of REQ-T11-01 criterion 1; sections about unbuilt features are short placeholders marked as coming with their phase.
- `uv run mkdocs build --strict` is a Proposed command; mkdocs and mkdocs-material must be added to the dev dependencies.
- "A section of the manual" is read as one empty page per chapter and install page of REQ-T11-03 (F1 to F11 and an install page), since no other list exists.
- The placeholder logo is D23's first design already in `assets/` (`logo.svg`, `logo-mark.svg`); no new logo is drawn.
- No CI job for the site build is in this ticket, as the roadmap row names only `README.md`, `assets/`, `docs/` and `mkdocs.yml`.
- No use case, business rule, entity or flow applies; acceptance criteria cite technical requirements and decisions instead.
- The README's `## ` headings are the Proposed list of REQ-T11-01 criterion 1, as the ticket assumes. The header and the footer are centred HTML blocks. The table of contents is a `## Table of contents` section. Quick start has the sub-sections Prerequisites, Install and First run. The test reads each heading with its leading emoji removed, so the emojis are free.
- The current README's "Working on tickets" table is kept as a `###` sub-section of Contributing, so that the bootstrap harness commands stay documented.
- REQ-T11-01 criterion 9 asks for the D31 description as the pitch. The README uses it, but no test checks it: TICKET.md puts the tests on `.github/repository.yaml` out of scope (P9). Criterion 2 (real counts, commands and versions) is kept by the doc-writer and checked by the reviewer. The README check command belongs to P9.
- The manual's sections are an install page and one chapter for each of F1 to F11 (REQ-T11-03 criterion 1, as the ticket assumes). Each chapter's file is named after its specification folder in kebab-case: `docs/manual/f01-project-setup.md` and so on.
- The site is built from `docs/` (`docs_dir: docs`). Its pages are new `index.md` files beside the folder READMEs. `exclude_docs` leaves out every README.md, plus `specs/`, `tickets/`, `harness/`, `INTERVIEW.md` and `BENCHMARK.md`. This follows REQ-T11-02 criterion 6 (Proposed: specs left out). The READMEs stay as they are for GitHub, with no README/index conflict.
- Site pages link documents outside the site (specs, roadmap) by absolute GitHub URLs on `develop`. Relative links would be broken on the published site.
- The skeleton's navigation is Home, User manual and Technical documentation (one empty page). The guides of REQ-T11-05, Mermaid rendering (REQ-T11-02 criterion 7, which needs a `!!python/name` tag) and the version shown by the site (criterion 5) come in P9. So `mkdocs.yml` stays plain YAML that `yaml.safe_load` reads.
- The site logo is the existing placeholder `assets/logo-mark.svg` (D23), used through `theme.custom_dir: assets` or a byte-identical copy in `docs/assets/`. A test checks that the built logo is the same bytes as `assets/logo-mark.svg`, so a logo the owner provides later cannot drift between the README and the site.
- `mkdocs>=1.6` and `mkdocs-material>=9.5` join the dev dependency group (the ticket's assumption). `/site/` is added to `.gitignore` for the default build folder. If a Material release logs a warning that breaks `--strict`, the implementer may add an upper bound and record why.
- No dedicated CI job is added (the ticket's assumption). The new tests in `tests/layout/documentation/` run `mkdocs build --strict`, so the existing pytest job of `ci.yml` builds the site on Windows, macOS and Linux anyway.
- The tests go in a new sub-folder, `tests/layout/documentation/`, because `tests/layout/` already holds three test files.
- No README task is planned under TKT-29. `readmes.py` leaves out the root README and every README under `docs/`, the ticket adds no package, and no code folder that has a README changes (`tests/` folders are left out too).
- T0.09 and T0.10 have untracked ticket folders but no open lock in the planner facts. `pyproject.toml` and `uv.lock` are free and go to K04 only. Any later overlap with T0.10 (cx_Freeze) is left to the start rule (TKT-16).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02) | 2 of 2 |
| 2 | [K03](#k03), [K05](#k05) | 2 of 2 |
| 3 | [K04](#k04) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the root README in the shape of the source project's | 🧪 test-writer | none | [K05](#k05) |
| 1 | [K02](#k02) Tests of the MkDocs Material site skeleton | 🧪 test-writer | none | [K03](#k03), [K04](#k04) |
| 2 | [K03](#k03) Empty pages of the documentation site: home, manual chapters, install, technical | 📝 doc-writer | [K02](#k02) | [K04](#k04) |
| 2 | [K05](#k05) Root README rewritten in the shape of the source project's, with the logo placeholder | 📝 doc-writer | [K01](#k01) | none |
| 3 | [K04](#k04) mkdocs.yml, the MkDocs dev dependencies and the ignored site folder | 🐍 implementer | [K02](#k02), [K03](#k03) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the root README in the shape of the source project's"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the MkDocs Material site skeleton"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K03["K03 · 📝 doc-writer<br/>Empty pages of the documentation site: home, manual chapters, install, technical"]:::doc_writer
    K05["K05 · 📝 doc-writer<br/>Root README rewritten in the shape of the source project's, with the logo placeholder"]:::doc_writer
  end
  subgraph W3["Wave 3"]
    direction TB
    K04["K04 · 🐍 implementer<br/>mkdocs.yml, the MkDocs dev dependencies and the ignored site folder"]:::implementer
  end
  K02 --> K03
  K01 --> K05
  K02 --> K04
  K03 --> K04
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the root README in the shape of the source project's

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/test_root_readme.py`

**Done when:** `uv run pytest tests/layout/documentation/test_root_readme.py --collect-only -q` collects the TestRootReadme tests with no error. `uv run ruff check tests/layout/documentation/test_root_readme.py`, `uv run ruff format --check tests/layout/documentation/test_root_readme.py` and `uv run mypy tests/layout/documentation/test_root_readme.py` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Write the tests of the root README.md before it is rewritten (TKT-4). One class, TestRootReadme, in tests/layout/documentation/test_root_readme.py. There is no __init__.py, and the house test rules of AGENT.md (Tests) apply: sentence names, `from __future__ import annotations` first, typed signatures for mypy, `typing.List` and not `list[str]`, `encoding="utf-8"` on every read, no unittest.mock, parametrize for cases of one behaviour.

The tests apply these specification pages:
- REQ-T11-01, criteria 1, 2, 4, 5 and 8: docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md
- D23, the logo placeholder in assets/: docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md
- The ticket's acceptance criteria 1 and 3: docs/tickets/T0.11/TICKET.md

Read README.md as UTF-8 text. When you look for headings and links, skip every line inside a &#96;&#96;&#96; fence, including the fence lines.

Write one test for each rule of the contract below:
- the centred header block with the logo, the H1, a badge and the `</div>` close, before the first `## `;
- the `> [!NOTE]` callout before the first `## `;
- the exact list of `## ` headings, in order;
- the Quick start sub-headings, in order;
- a mermaid fence inside the Architecture section;
- the footer `<div align="center">` after the Licence heading, with `</div>` as the last non-empty line;
- every relative link resolves (parametrize on the targets found, or assert the list of missing targets is empty);
- no U+2014 em dash.

To read a heading's name, drop the leading characters up to the first ASCII letter: `## 🧭 Overview` reads `Overview`.

The current README has not been rewritten yet, so most tests fail now. That is expected.

Write no other file. Do not run ruff format on any file but yours.

Interface:
Contract of the root README.md (no Python module of src/ is created; the tests read README.md as UTF-8 text and ignore every line inside a &#96;&#96;&#96; fence when they look for headings and links):
- Test class: TestRootReadme in tests/layout/documentation/test_root_readme.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) and README = ROOT / "README.md" as ClassVar[Path] attributes.
- Header, before the first "## " heading: a line `<div align="center">`; inside it an `<img` whose `src="assets/logo.svg"` (the file exists), one H1 line starting with "# " and containing "Harness-Scaffold", at least one badge image whose URL starts with "https://img.shields.io/" or "https://github.com/gpbcom/harness-scaffold/actions/", the one-paragraph pitch, then a line `</div>`; then, still before the first "## ", a line that is exactly "> [!NOTE]".
- The "## " headings, outside fences, are exactly these, in this order and no other, each read after removing its leading characters up to the first ASCII letter (an emoji and a space): Table of contents, Overview, Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence.
- Between "Quick start" and the next "## ", the "### " headings include, in this order, read the same way: Prerequisites, Install, First run.
- Between "Architecture" and the next "## ", there is at least one fence opened by a line that is exactly "&#96;&#96;&#96;mermaid".
- Footer: after the "Licence" heading, a line `<div align="center">`; the last non-empty line of the file is `</div>`.
- Every relative link target outside fences resolves, from the repository root, to an existing file or folder once its "#anchor" part is removed. This covers Markdown `](target)` targets and HTML `src="target"` and `href="target"` targets that do not start with http://, https://, mailto: or #.
- The file holds no em dash (U+2014).

### <a id="k02"></a>K02: Tests of the MkDocs Material site skeleton

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K03](#k03), [K04](#k04) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/test_documentation_site.py`
- `tests/layout/documentation/conftest.py`

**Done when:** `uv run pytest tests/layout/documentation/test_documentation_site.py --collect-only -q` collects the TestDocumentationSite tests with no error. `uv run ruff check tests/layout/documentation`, `uv run ruff format --check tests/layout/documentation/test_documentation_site.py tests/layout/documentation/conftest.py` and `uv run mypy tests/layout/documentation` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Write the tests of the MkDocs Material site skeleton before it exists (TKT-4). One class, TestDocumentationSite, in tests/layout/documentation/test_documentation_site.py. Put one session-scoped fixture, `built_site`, in tests/layout/documentation/conftest.py: module-level fixture functions are allowed in a conftest, as in tests/registry/conftest.py.

The house test rules of AGENT.md (Tests) apply:
- no __init__.py, sentence names, `from __future__ import annotations` first;
- typed signatures for mypy, `typing` generics;
- `encoding="utf-8"`, `yaml.safe_load`, `tomllib` (Python 3.11 is the lowest version CI runs);
- no unittest.mock;
- run MkDocs for real with `subprocess.run`, never a mock.

The tests apply these specification pages:
- REQ-T11-02, criteria 1, 2, 6 and 8 for the P0 skeleton: docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md
- REQ-T11-03, criterion 1, for the list of manual chapters and the install page: docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md
- D18: docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md
- D23, the logo placeholder: docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md
- The repository layout, with docs/ and mkdocs.yml at the root: docs/specs/03-technical/repository-layout.md
- The ticket's acceptance criteria 4 and 5: docs/tickets/T0.11/TICKET.md

The `built_site` fixture builds the site once per session with `tmp_path_factory` and the build command of the contract, with a timeout of 240 seconds. It returns the `subprocess.CompletedProcess` and the site folder; give it a precise return type, never Any or object.

Write one test for each rule of the contract below:
- mkdocs.yml loads with `yaml.safe_load`;
- the site's identity keys;
- the material theme and the search plugin;
- the validation levels;
- the exact navigation: flatten it to its page paths, in order, and check the three section names;
- every navigation page exists under docs/, its first line starting with "# ";
- the build exits 0 and prints no line containing "WARNING";
- each manual page is built at its HTML path;
- no specs/ and no tickets/ folder in the built site;
- the theme logo in the built site is byte-identical to assets/logo-mark.svg;
- the dev dependency group of pyproject.toml holds an entry for mkdocs and one for mkdocs-material (match the name before any version specifier);
- .gitignore holds the line "/site/".

None of these files exist yet, so the tests fail now. That is expected.

Write no other file.

Interface:
Contract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):
- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.
- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:
  - site_name: "Harness-Scaffold"; repo_url: "https://github.com/gpbcom/harness-scaffold"; docs_dir: "docs".
  - theme.name: "material"; theme.logo: a path L such that &lt;site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: "assets" with L = "logo-mark.svg", or a copy docs/assets/logo-mark.svg with L = "assets/logo-mark.svg".
  - plugins: a list that holds "search" (a string or a one-key mapping).
  - validation.nav.omitted_files == "warn", validation.nav.not_found == "warn", validation.links.not_found == "warn", validation.links.anchors == "warn".
  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.
  - nav: a list of one-key mappings, exactly these three, in order: "Home" -> "index.md"; "User manual" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; "Technical documentation" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping "&lt;title>: &lt;path>".
- Pages: each nav page exists under docs/; its first line starts with "# "; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).
- Build command, run with cwd = ROOT: [sys.executable, "-m", "mkdocs", "build", "--strict", "--config-file", str(ROOT / "mkdocs.yml"), "--site-dir", str(&lt;tmp>/"site")]. It exits 0 and its stdout and stderr hold no line containing "WARNING". It writes &lt;site>/index.html, &lt;site>/manual/index.html, &lt;site>/manual/&lt;name>/index.html for every other manual page (name = the file name without .md) and &lt;site>/technical/index.html. It writes no &lt;site>/specs and no &lt;site>/tickets folder.
- pyproject.toml: [dependency-groups].dev holds "mkdocs>=1.6" and "mkdocs-material>=9.5" (an upper bound may be added). .gitignore holds the line "/site/".

### <a id="k03"></a>K03: Empty pages of the documentation site: home, manual chapters, install, technical

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K02](#k02) | [K04](#k04) |

**Files** (only this task may change them in its wave):

- `docs/index.md`
- `docs/manual/index.md`
- `docs/manual/install.md`
- `docs/manual/f01-project-setup.md`
- `docs/manual/f02-project-adoption.md`
- `docs/manual/f03-harness-lifecycle.md`
- `docs/manual/f04-specifications.md`
- `docs/manual/f05-tickets.md`
- `docs/manual/f06-board-gitflow-and-release.md`
- `docs/manual/f07-rules-and-enforcement.md`
- `docs/manual/f08-qa-persona-fleet.md`
- `docs/manual/f09-team-collaboration.md`
- `docs/manual/f10-ui-mock-ups-and-screenshots.md`
- `docs/manual/f11-requirements-interview.md`
- `docs/technical/index.md`
- `docs/manual/README.md`
- `docs/README.md`

**Done when:** The 15 pages listed in files exist, each with a first line starting with "# ". `grep -rn $'—' docs/index.md docs/manual docs/technical/index.md docs/README.md` prints nothing. No page of docs/index.md, docs/manual/*.md (README.md excepted) or docs/technical/index.md holds a relative link to specs/, tickets/ or a README.md: `grep -nE '\]\((\.\./)*(specs|tickets)/|README\.md\)' docs/index.md docs/manual/[a-z]*.md docs/technical/index.md | grep -v 'https://'` prints nothing.

**Brief:**

Write the pages of the MkDocs Material site skeleton. Each is an empty page: a title and a short paragraph, no manual content. The manual is written in P9 (out of scope).

Apply these specification pages:
- REQ-T11-02, criteria 2 and 8 (the P0 skeleton has empty pages and builds): docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md
- REQ-T11-03, criterion 1 (one chapter for each of F1 to F11) and criterion 2 (the install page): docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md
- D18: docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md
- T11: docs/specs/03-technical/t11-documentation/README.md
- The repository layout: docs/specs/03-technical/repository-layout.md
- The ticket's acceptance criterion 5: docs/tickets/T0.11/TICKET.md

Pages and titles:
- docs/index.md: "# 🧰 Harness-Scaffold". One paragraph saying what the site will hold (the user manual and the technical documentation), with relative links to manual/index.md and technical/index.md.
- docs/manual/index.md: "# 📖 User manual". One paragraph and a list of relative links to the 12 other manual pages.
- docs/manual/install.md: "# Install". It names the channels of D17 (binary, PyPI, Homebrew, winget and Scoop, install scripts) as coming in P9 and gives no command. Link https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/distribution/d17-install-channels.md.
- One chapter for each capability, titled after its specification folder. Read each title in docs/specs/02-functional/fNN-*/README.md: "# F1 Project setup", ..., "# F6 Board, GitFlow and release", ..., "# F11 Requirements interview". Each says the chapter is written in P9 and links its capability page with the absolute URL https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/&lt;folder>/README.md.
- docs/technical/index.md: "# 🛠️ Technical documentation", written in P9. Link the T11 page by its absolute URL.

Every page links the P9 phase page by its absolute URL: https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md.

Links to documents outside the site are absolute GitHub URLs, because MkDocs leaves specs/, tickets/ and every README.md out of the site. Links between site pages are relative.

Also update the two folder READMEs, which GitHub shows and the site leaves out:
- docs/manual/README.md lists the new pages with relative links and says the site is built by `uv run mkdocs build --strict` from `mkdocs.yml` at the root.
- docs/README.md says the site is built from index.md, manual/ and technical/, and leaves specs/ and tickets/ out.

Write plain British English in short sentences, with no em dash (AGENT.md, Formatting and prose; REQ-T11-01 criterion 8). Invent nothing (TKT-8). Do not touch docs/technical/README.md, docs/specs/ (read-only) or any other file.

Interface:
Contract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):
- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.
- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:
  - site_name: "Harness-Scaffold"; repo_url: "https://github.com/gpbcom/harness-scaffold"; docs_dir: "docs".
  - theme.name: "material"; theme.logo: a path L such that &lt;site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: "assets" with L = "logo-mark.svg", or a copy docs/assets/logo-mark.svg with L = "assets/logo-mark.svg".
  - plugins: a list that holds "search" (a string or a one-key mapping).
  - validation.nav.omitted_files == "warn", validation.nav.not_found == "warn", validation.links.not_found == "warn", validation.links.anchors == "warn".
  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.
  - nav: a list of one-key mappings, exactly these three, in order: "Home" -> "index.md"; "User manual" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; "Technical documentation" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping "&lt;title>: &lt;path>".
- Pages: each nav page exists under docs/; its first line starts with "# "; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).
- Build command, run with cwd = ROOT: [sys.executable, "-m", "mkdocs", "build", "--strict", "--config-file", str(ROOT / "mkdocs.yml"), "--site-dir", str(&lt;tmp>/"site")]. It exits 0 and its stdout and stderr hold no line containing "WARNING". It writes &lt;site>/index.html, &lt;site>/manual/index.html, &lt;site>/manual/&lt;name>/index.html for every other manual page (name = the file name without .md) and &lt;site>/technical/index.html. It writes no &lt;site>/specs and no &lt;site>/tickets folder.
- pyproject.toml: [dependency-groups].dev holds "mkdocs>=1.6" and "mkdocs-material>=9.5" (an upper bound may be added). .gitignore holds the line "/site/".

### <a id="k05"></a>K05: Root README rewritten in the shape of the source project's, with the logo placeholder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01) | none |

**Files** (only this task may change them in its wave):

- `README.md`

**Done when:** `uv run pytest tests/layout/documentation/test_root_readme.py -n 2` passes. Every command shown in Quick start and Testing and quality as working today runs as shown with `uv run`.

**Brief:**

Rewrite the root README.md in the shape of the source project's root README, so that the tests of tests/layout/documentation/test_root_readme.py pass.

Apply these specification pages:
- REQ-T11-01, criteria 1, 2, 3, 4, 5, 8 and 9: docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md
- D23, the logo placeholder assets/logo.svg: docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md
- D31, the pitch is the repository description, battle tested and used to build the project the engine was extracted from: docs/specs/06-decisions/distribution/d31-repository-description-and-topics.md. The text is in .github/repository.yaml; put its key words in bold.
- D18: docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md
- The repository layout, for Project structure and the Architecture diagram: docs/specs/03-technical/repository-layout.md
- T11: docs/specs/03-technical/t11-documentation/README.md
- The roadmap phases, P0 to P10, for Roadmap and for marking what comes later: docs/specs/00-vision/roadmap/phases/
- The ticket's acceptance criteria 1, 2 and 3 and its assumptions: docs/tickets/T0.11/TICKET.md

The shape, in this order:
1. A centred header in a `<div align="center">` block: `<img src="assets/logo.svg" ...>`, the H1 "# 🧰 Harness-Scaffold", and badges only for what the tool really uses. For example: the CI workflow badge https://github.com/gpbcom/harness-scaffold/actions/workflows/ci.yml/badge.svg, Python 3.11+ (pyproject.toml), the Apache-2.0 licence, uv, Typer and Pydantic, as shields.io images. Then the pitch paragraph and `</div>`.
2. A `> [!NOTE]` status callout: the engine is being built and is in P0, with links to the specifications and the roadmap.
3. Then the `## ` sections, each with an emoji, in this exact order: Table of contents (anchor links to the other sections), Overview (link the source project as the project it was proven on, D31), Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence.
   - Architecture holds a Mermaid diagram of the engine, the packs and the adapters (REQ-T11-01 criterion 2), drawn from the repository layout.
   - Quick start has the sub-headings Prerequisites, Install and First run. Show only commands that work today: `uv sync`, `uv run hscaffold --version` and `uv run hscaffold --help`. Run them to copy their real output. List each install channel of REQ-T10-01 to REQ-T10-05 (docs/specs/03-technical/t10-distribution/requirements/) as coming in P9, with a link to its page. Show `hscaffold init` marked as coming with the phase the roadmap gives it.
   - Testing and quality gives the real commands of .github/workflows/ci.yml and AGENT.md, such as `uv run pytest tests/conventions -n 2`.
   - Documentation names `uv run mkdocs build --strict` and `uv run mkdocs serve`, the site built from docs/ by `mkdocs.yml` (D18). Name `mkdocs.yml` and the pages of docs/manual/ in code spans, not as links: another task of this ticket creates them. Link docs/manual/README.md, which exists.
   - Contributing keeps the current "Working on tickets" table and the `tickets.py setup` line, as a `### ` sub-section.
   - Security states only what exists. No credential is ever written to a file or a log (T8: docs/specs/03-technical/t08-credentials-and-safety/README.md). Do not invent a SECURITY.md or a reporting address.
   - Licence links LICENSE (Apache License 2.0).
4. A centred footer in a `<div align="center">` block. The last non-empty line of the file is `</div>`.

Every count, command and version is the real one. What does not exist yet is marked as coming with its phase (REQ-T11-01 criterion 5; TKT-8: invent nothing). Every relative link resolves. Write plain British English in short sentences, with no em dash. Do not touch any other file. docs/specs/ is read-only.

Interface:
Contract of the root README.md (no Python module of src/ is created; the tests read README.md as UTF-8 text and ignore every line inside a &#96;&#96;&#96; fence when they look for headings and links):
- Test class: TestRootReadme in tests/layout/documentation/test_root_readme.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) and README = ROOT / "README.md" as ClassVar[Path] attributes.
- Header, before the first "## " heading: a line `<div align="center">`; inside it an `<img` whose `src="assets/logo.svg"` (the file exists), one H1 line starting with "# " and containing "Harness-Scaffold", at least one badge image whose URL starts with "https://img.shields.io/" or "https://github.com/gpbcom/harness-scaffold/actions/", the one-paragraph pitch, then a line `</div>`; then, still before the first "## ", a line that is exactly "> [!NOTE]".
- The "## " headings, outside fences, are exactly these, in this order and no other, each read after removing its leading characters up to the first ASCII letter (an emoji and a space): Table of contents, Overview, Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence.
- Between "Quick start" and the next "## ", the "### " headings include, in this order, read the same way: Prerequisites, Install, First run.
- Between "Architecture" and the next "## ", there is at least one fence opened by a line that is exactly "&#96;&#96;&#96;mermaid".
- Footer: after the "Licence" heading, a line `<div align="center">`; the last non-empty line of the file is `</div>`.
- Every relative link target outside fences resolves, from the repository root, to an existing file or folder once its "#anchor" part is removed. This covers Markdown `](target)` targets and HTML `src="target"` and `href="target"` targets that do not start with http://, https://, mailto: or #.
- The file holds no em dash (U+2014).

### <a id="k04"></a>K04: mkdocs.yml, the MkDocs dev dependencies and the ignored site folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K03](#k03) | none |

**Files** (only this task may change them in its wave):

- `mkdocs.yml`
- `pyproject.toml`
- `uv.lock`
- `.gitignore`
- `docs/assets/logo-mark.svg`

**Done when:** `uv sync --locked` passes. `uv run mkdocs build --strict --site-dir <scratch folder>` exits 0 and prints no WARNING line. `uv run pytest tests/layout/documentation/test_documentation_site.py -n 2` passes. `uv run pytest tests/layout -n 2` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Configure the MkDocs Material site skeleton so that `uv run mkdocs build --strict` passes with no warning, and the tests of tests/layout/documentation/test_documentation_site.py pass.

Apply these specification pages:
- REQ-T11-02, criteria 1, 2, 6 and 8: docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md
- D18, a MkDocs Material site built from docs/: docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md
- D23, the logo placeholder of assets/ shown by the site: docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md
- The repository layout, with mkdocs.yml at the root: docs/specs/03-technical/repository-layout.md
- The ticket's acceptance criteria 4 and 5 and its assumptions: docs/tickets/T0.11/TICKET.md

What to do:

1. pyproject.toml: add "mkdocs>=1.6" and "mkdocs-material>=9.5" to [dependency-groups].dev, keeping the list sorted. Then run `uv lock` to regenerate uv.lock. CI runs `uv sync --locked` on Windows, macOS and Linux with Python 3.11 to 3.13 (.github/workflows/ci.yml). If a Material release logs a warning that breaks `--strict`, add an upper bound that builds cleanly and say why in your result. Change nothing else in pyproject.toml.

2. mkdocs.yml at the root. Write plain YAML with no !!python/ tag, because the tests read it with yaml.safe_load: Mermaid rendering through a superfences custom fence comes in P9.
   - site_name, repo_url and docs_dir: docs.
   - theme: material, with a light and a dark palette if you like, and the logo.
   - plugins: search.
   - validation, set to warn as in the contract.
   - exclude_docs.
   - The exact nav.
   Each README.md is left out of the site so that it does not conflict with the index.md of its folder: MkDocs drops a README.md that is excluded without a warning. MkDocs reports links to excluded pages at INFO, never WARNING; check this on the real build.

3. The logo. The site shows assets/logo-mark.svg, the placeholder of D23. Do not draw a new logo. Prefer `theme.custom_dir: assets` with `logo: logo-mark.svg`, which copies the file into the site root with no duplicate. If Material does not render it, or the build warns, copy assets/logo-mark.svg byte for byte to docs/assets/logo-mark.svg and set `logo: assets/logo-mark.svg`. The test checks that the built logo is byte-identical to assets/logo-mark.svg. Set the favicon to the same file.

4. .gitignore: add a line "/site/" for the default build folder.

The pages of docs/ belong to K03. If the build fails because of a page, report it in blocked_by with the file and the MkDocs message, and do not edit the page (TKT-19). Do not touch README.md, assets/ or docs/specs/ (read-only).

Interface:
Contract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):
- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.
- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:
  - site_name: "Harness-Scaffold"; repo_url: "https://github.com/gpbcom/harness-scaffold"; docs_dir: "docs".
  - theme.name: "material"; theme.logo: a path L such that &lt;site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: "assets" with L = "logo-mark.svg", or a copy docs/assets/logo-mark.svg with L = "assets/logo-mark.svg".
  - plugins: a list that holds "search" (a string or a one-key mapping).
  - validation.nav.omitted_files == "warn", validation.nav.not_found == "warn", validation.links.not_found == "warn", validation.links.anchors == "warn".
  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.
  - nav: a list of one-key mappings, exactly these three, in order: "Home" -> "index.md"; "User manual" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; "Technical documentation" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping "&lt;title>: &lt;path>".
- Pages: each nav page exists under docs/; its first line starts with "# "; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).
- Build command, run with cwd = ROOT: [sys.executable, "-m", "mkdocs", "build", "--strict", "--config-file", str(ROOT / "mkdocs.yml"), "--site-dir", str(&lt;tmp>/"site")]. It exits 0 and its stdout and stderr hold no line containing "WARNING". It writes &lt;site>/index.html, &lt;site>/manual/index.html, &lt;site>/manual/&lt;name>/index.html for every other manual page (name = the file name without .md) and &lt;site>/technical/index.html. It writes no &lt;site>/specs and no &lt;site>/tickets folder.
- pyproject.toml: [dependency-groups].dev holds "mkdocs>=1.6" and "mkdocs-material>=9.5" (an upper bound may be added). .gitignore holds the line "/site/".

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the root README in the shape of the source project's",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/test_root_readme.py"
    ],
    "brief": "Write the tests of the root README.md before it is rewritten (TKT-4). One class, TestRootReadme, in tests/layout/documentation/test_root_readme.py. There is no __init__.py, and the house test rules of AGENT.md (Tests) apply: sentence names, `from __future__ import annotations` first, typed signatures for mypy, `typing.List` and not `list[str]`, `encoding=\"utf-8\"` on every read, no unittest.mock, parametrize for cases of one behaviour.\n\nThe tests apply these specification pages:\n- REQ-T11-01, criteria 1, 2, 4, 5 and 8: docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md\n- D23, the logo placeholder in assets/: docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md\n- The ticket's acceptance criteria 1 and 3: docs/tickets/T0.11/TICKET.md\n\nRead README.md as UTF-8 text. When you look for headings and links, skip every line inside a ``` fence, including the fence lines.\n\nWrite one test for each rule of the contract below:\n- the centred header block with the logo, the H1, a badge and the `</div>` close, before the first `## `;\n- the `> [!NOTE]` callout before the first `## `;\n- the exact list of `## ` headings, in order;\n- the Quick start sub-headings, in order;\n- a mermaid fence inside the Architecture section;\n- the footer `<div align=\"center\">` after the Licence heading, with `</div>` as the last non-empty line;\n- every relative link resolves (parametrize on the targets found, or assert the list of missing targets is empty);\n- no U+2014 em dash.\n\nTo read a heading's name, drop the leading characters up to the first ASCII letter: `## 🧭 Overview` reads `Overview`.\n\nThe current README has not been rewritten yet, so most tests fail now. That is expected.\n\nWrite no other file. Do not run ruff format on any file but yours.\n\nInterface:\nContract of the root README.md (no Python module of src/ is created; the tests read README.md as UTF-8 text and ignore every line inside a ``` fence when they look for headings and links):\n- Test class: TestRootReadme in tests/layout/documentation/test_root_readme.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) and README = ROOT / \"README.md\" as ClassVar[Path] attributes.\n- Header, before the first \"## \" heading: a line `<div align=\"center\">`; inside it an `<img` whose `src=\"assets/logo.svg\"` (the file exists), one H1 line starting with \"# \" and containing \"Harness-Scaffold\", at least one badge image whose URL starts with \"https://img.shields.io/\" or \"https://github.com/gpbcom/harness-scaffold/actions/\", the one-paragraph pitch, then a line `</div>`; then, still before the first \"## \", a line that is exactly \"> [!NOTE]\".\n- The \"## \" headings, outside fences, are exactly these, in this order and no other, each read after removing its leading characters up to the first ASCII letter (an emoji and a space): Table of contents, Overview, Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence.\n- Between \"Quick start\" and the next \"## \", the \"### \" headings include, in this order, read the same way: Prerequisites, Install, First run.\n- Between \"Architecture\" and the next \"## \", there is at least one fence opened by a line that is exactly \"```mermaid\".\n- Footer: after the \"Licence\" heading, a line `<div align=\"center\">`; the last non-empty line of the file is `</div>`.\n- Every relative link target outside fences resolves, from the repository root, to an existing file or folder once its \"#anchor\" part is removed. This covers Markdown `](target)` targets and HTML `src=\"target\"` and `href=\"target\"` targets that do not start with http://, https://, mailto: or #.\n- The file holds no em dash (U+2014).",
    "done_when": "`uv run pytest tests/layout/documentation/test_root_readme.py --collect-only -q` collects the TestRootReadme tests with no error. `uv run ruff check tests/layout/documentation/test_root_readme.py`, `uv run ruff format --check tests/layout/documentation/test_root_readme.py` and `uv run mypy tests/layout/documentation/test_root_readme.py` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Contract of the root README.md (no Python module of src/ is created; the tests read README.md as UTF-8 text and ignore every line inside a ``` fence when they look for headings and links):\n- Test class: TestRootReadme in tests/layout/documentation/test_root_readme.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) and README = ROOT / \"README.md\" as ClassVar[Path] attributes.\n- Header, before the first \"## \" heading: a line `<div align=\"center\">`; inside it an `<img` whose `src=\"assets/logo.svg\"` (the file exists), one H1 line starting with \"# \" and containing \"Harness-Scaffold\", at least one badge image whose URL starts with \"https://img.shields.io/\" or \"https://github.com/gpbcom/harness-scaffold/actions/\", the one-paragraph pitch, then a line `</div>`; then, still before the first \"## \", a line that is exactly \"> [!NOTE]\".\n- The \"## \" headings, outside fences, are exactly these, in this order and no other, each read after removing its leading characters up to the first ASCII letter (an emoji and a space): Table of contents, Overview, Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence.\n- Between \"Quick start\" and the next \"## \", the \"### \" headings include, in this order, read the same way: Prerequisites, Install, First run.\n- Between \"Architecture\" and the next \"## \", there is at least one fence opened by a line that is exactly \"```mermaid\".\n- Footer: after the \"Licence\" heading, a line `<div align=\"center\">`; the last non-empty line of the file is `</div>`.\n- Every relative link target outside fences resolves, from the repository root, to an existing file or folder once its \"#anchor\" part is removed. This covers Markdown `](target)` targets and HTML `src=\"target\"` and `href=\"target\"` targets that do not start with http://, https://, mailto: or #.\n- The file holds no em dash (U+2014).",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the MkDocs Material site skeleton",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/test_documentation_site.py",
      "tests/layout/documentation/conftest.py"
    ],
    "brief": "Write the tests of the MkDocs Material site skeleton before it exists (TKT-4). One class, TestDocumentationSite, in tests/layout/documentation/test_documentation_site.py. Put one session-scoped fixture, `built_site`, in tests/layout/documentation/conftest.py: module-level fixture functions are allowed in a conftest, as in tests/registry/conftest.py.\n\nThe house test rules of AGENT.md (Tests) apply:\n- no __init__.py, sentence names, `from __future__ import annotations` first;\n- typed signatures for mypy, `typing` generics;\n- `encoding=\"utf-8\"`, `yaml.safe_load`, `tomllib` (Python 3.11 is the lowest version CI runs);\n- no unittest.mock;\n- run MkDocs for real with `subprocess.run`, never a mock.\n\nThe tests apply these specification pages:\n- REQ-T11-02, criteria 1, 2, 6 and 8 for the P0 skeleton: docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md\n- REQ-T11-03, criterion 1, for the list of manual chapters and the install page: docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md\n- D18: docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md\n- D23, the logo placeholder: docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md\n- The repository layout, with docs/ and mkdocs.yml at the root: docs/specs/03-technical/repository-layout.md\n- The ticket's acceptance criteria 4 and 5: docs/tickets/T0.11/TICKET.md\n\nThe `built_site` fixture builds the site once per session with `tmp_path_factory` and the build command of the contract, with a timeout of 240 seconds. It returns the `subprocess.CompletedProcess` and the site folder; give it a precise return type, never Any or object.\n\nWrite one test for each rule of the contract below:\n- mkdocs.yml loads with `yaml.safe_load`;\n- the site's identity keys;\n- the material theme and the search plugin;\n- the validation levels;\n- the exact navigation: flatten it to its page paths, in order, and check the three section names;\n- every navigation page exists under docs/, its first line starting with \"# \";\n- the build exits 0 and prints no line containing \"WARNING\";\n- each manual page is built at its HTML path;\n- no specs/ and no tickets/ folder in the built site;\n- the theme logo in the built site is byte-identical to assets/logo-mark.svg;\n- the dev dependency group of pyproject.toml holds an entry for mkdocs and one for mkdocs-material (match the name before any version specifier);\n- .gitignore holds the line \"/site/\".\n\nNone of these files exist yet, so the tests fail now. That is expected.\n\nWrite no other file.\n\nInterface:\nContract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):\n- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.\n- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:\n  - site_name: \"Harness-Scaffold\"; repo_url: \"https://github.com/gpbcom/harness-scaffold\"; docs_dir: \"docs\".\n  - theme.name: \"material\"; theme.logo: a path L such that <site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: \"assets\" with L = \"logo-mark.svg\", or a copy docs/assets/logo-mark.svg with L = \"assets/logo-mark.svg\".\n  - plugins: a list that holds \"search\" (a string or a one-key mapping).\n  - validation.nav.omitted_files == \"warn\", validation.nav.not_found == \"warn\", validation.links.not_found == \"warn\", validation.links.anchors == \"warn\".\n  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.\n  - nav: a list of one-key mappings, exactly these three, in order: \"Home\" -> \"index.md\"; \"User manual\" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; \"Technical documentation\" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping \"<title>: <path>\".\n- Pages: each nav page exists under docs/; its first line starts with \"# \"; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).\n- Build command, run with cwd = ROOT: [sys.executable, \"-m\", \"mkdocs\", \"build\", \"--strict\", \"--config-file\", str(ROOT / \"mkdocs.yml\"), \"--site-dir\", str(<tmp>/\"site\")]. It exits 0 and its stdout and stderr hold no line containing \"WARNING\". It writes <site>/index.html, <site>/manual/index.html, <site>/manual/<name>/index.html for every other manual page (name = the file name without .md) and <site>/technical/index.html. It writes no <site>/specs and no <site>/tickets folder.\n- pyproject.toml: [dependency-groups].dev holds \"mkdocs>=1.6\" and \"mkdocs-material>=9.5\" (an upper bound may be added). .gitignore holds the line \"/site/\".",
    "done_when": "`uv run pytest tests/layout/documentation/test_documentation_site.py --collect-only -q` collects the TestDocumentationSite tests with no error. `uv run ruff check tests/layout/documentation`, `uv run ruff format --check tests/layout/documentation/test_documentation_site.py tests/layout/documentation/conftest.py` and `uv run mypy tests/layout/documentation` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Contract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):\n- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.\n- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:\n  - site_name: \"Harness-Scaffold\"; repo_url: \"https://github.com/gpbcom/harness-scaffold\"; docs_dir: \"docs\".\n  - theme.name: \"material\"; theme.logo: a path L such that <site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: \"assets\" with L = \"logo-mark.svg\", or a copy docs/assets/logo-mark.svg with L = \"assets/logo-mark.svg\".\n  - plugins: a list that holds \"search\" (a string or a one-key mapping).\n  - validation.nav.omitted_files == \"warn\", validation.nav.not_found == \"warn\", validation.links.not_found == \"warn\", validation.links.anchors == \"warn\".\n  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.\n  - nav: a list of one-key mappings, exactly these three, in order: \"Home\" -> \"index.md\"; \"User manual\" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; \"Technical documentation\" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping \"<title>: <path>\".\n- Pages: each nav page exists under docs/; its first line starts with \"# \"; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).\n- Build command, run with cwd = ROOT: [sys.executable, \"-m\", \"mkdocs\", \"build\", \"--strict\", \"--config-file\", str(ROOT / \"mkdocs.yml\"), \"--site-dir\", str(<tmp>/\"site\")]. It exits 0 and its stdout and stderr hold no line containing \"WARNING\". It writes <site>/index.html, <site>/manual/index.html, <site>/manual/<name>/index.html for every other manual page (name = the file name without .md) and <site>/technical/index.html. It writes no <site>/specs and no <site>/tickets folder.\n- pyproject.toml: [dependency-groups].dev holds \"mkdocs>=1.6\" and \"mkdocs-material>=9.5\" (an upper bound may be added). .gitignore holds the line \"/site/\".",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Empty pages of the documentation site: home, manual chapters, install, technical",
    "agent": "doc-writer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "docs/index.md",
      "docs/manual/index.md",
      "docs/manual/install.md",
      "docs/manual/f01-project-setup.md",
      "docs/manual/f02-project-adoption.md",
      "docs/manual/f03-harness-lifecycle.md",
      "docs/manual/f04-specifications.md",
      "docs/manual/f05-tickets.md",
      "docs/manual/f06-board-gitflow-and-release.md",
      "docs/manual/f07-rules-and-enforcement.md",
      "docs/manual/f08-qa-persona-fleet.md",
      "docs/manual/f09-team-collaboration.md",
      "docs/manual/f10-ui-mock-ups-and-screenshots.md",
      "docs/manual/f11-requirements-interview.md",
      "docs/technical/index.md",
      "docs/manual/README.md",
      "docs/README.md"
    ],
    "brief": "Write the pages of the MkDocs Material site skeleton. Each is an empty page: a title and a short paragraph, no manual content. The manual is written in P9 (out of scope).\n\nApply these specification pages:\n- REQ-T11-02, criteria 2 and 8 (the P0 skeleton has empty pages and builds): docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md\n- REQ-T11-03, criterion 1 (one chapter for each of F1 to F11) and criterion 2 (the install page): docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md\n- D18: docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md\n- T11: docs/specs/03-technical/t11-documentation/README.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n- The ticket's acceptance criterion 5: docs/tickets/T0.11/TICKET.md\n\nPages and titles:\n- docs/index.md: \"# 🧰 Harness-Scaffold\". One paragraph saying what the site will hold (the user manual and the technical documentation), with relative links to manual/index.md and technical/index.md.\n- docs/manual/index.md: \"# 📖 User manual\". One paragraph and a list of relative links to the 12 other manual pages.\n- docs/manual/install.md: \"# Install\". It names the channels of D17 (binary, PyPI, Homebrew, winget and Scoop, install scripts) as coming in P9 and gives no command. Link https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/distribution/d17-install-channels.md.\n- One chapter for each capability, titled after its specification folder. Read each title in docs/specs/02-functional/fNN-*/README.md: \"# F1 Project setup\", ..., \"# F6 Board, GitFlow and release\", ..., \"# F11 Requirements interview\". Each says the chapter is written in P9 and links its capability page with the absolute URL https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/<folder>/README.md.\n- docs/technical/index.md: \"# 🛠️ Technical documentation\", written in P9. Link the T11 page by its absolute URL.\n\nEvery page links the P9 phase page by its absolute URL: https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md.\n\nLinks to documents outside the site are absolute GitHub URLs, because MkDocs leaves specs/, tickets/ and every README.md out of the site. Links between site pages are relative.\n\nAlso update the two folder READMEs, which GitHub shows and the site leaves out:\n- docs/manual/README.md lists the new pages with relative links and says the site is built by `uv run mkdocs build --strict` from `mkdocs.yml` at the root.\n- docs/README.md says the site is built from index.md, manual/ and technical/, and leaves specs/ and tickets/ out.\n\nWrite plain British English in short sentences, with no em dash (AGENT.md, Formatting and prose; REQ-T11-01 criterion 8). Invent nothing (TKT-8). Do not touch docs/technical/README.md, docs/specs/ (read-only) or any other file.\n\nInterface:\nContract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):\n- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.\n- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:\n  - site_name: \"Harness-Scaffold\"; repo_url: \"https://github.com/gpbcom/harness-scaffold\"; docs_dir: \"docs\".\n  - theme.name: \"material\"; theme.logo: a path L such that <site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: \"assets\" with L = \"logo-mark.svg\", or a copy docs/assets/logo-mark.svg with L = \"assets/logo-mark.svg\".\n  - plugins: a list that holds \"search\" (a string or a one-key mapping).\n  - validation.nav.omitted_files == \"warn\", validation.nav.not_found == \"warn\", validation.links.not_found == \"warn\", validation.links.anchors == \"warn\".\n  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.\n  - nav: a list of one-key mappings, exactly these three, in order: \"Home\" -> \"index.md\"; \"User manual\" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; \"Technical documentation\" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping \"<title>: <path>\".\n- Pages: each nav page exists under docs/; its first line starts with \"# \"; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).\n- Build command, run with cwd = ROOT: [sys.executable, \"-m\", \"mkdocs\", \"build\", \"--strict\", \"--config-file\", str(ROOT / \"mkdocs.yml\"), \"--site-dir\", str(<tmp>/\"site\")]. It exits 0 and its stdout and stderr hold no line containing \"WARNING\". It writes <site>/index.html, <site>/manual/index.html, <site>/manual/<name>/index.html for every other manual page (name = the file name without .md) and <site>/technical/index.html. It writes no <site>/specs and no <site>/tickets folder.\n- pyproject.toml: [dependency-groups].dev holds \"mkdocs>=1.6\" and \"mkdocs-material>=9.5\" (an upper bound may be added). .gitignore holds the line \"/site/\".",
    "done_when": "The 15 pages listed in files exist, each with a first line starting with \"# \". `grep -rn $'—' docs/index.md docs/manual docs/technical/index.md docs/README.md` prints nothing. No page of docs/index.md, docs/manual/*.md (README.md excepted) or docs/technical/index.md holds a relative link to specs/, tickets/ or a README.md: `grep -nE '\\]\\((\\.\\./)*(specs|tickets)/|README\\.md\\)' docs/index.md docs/manual/[a-z]*.md docs/technical/index.md | grep -v 'https://'` prints nothing.",
    "interface": "Contract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):\n- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.\n- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:\n  - site_name: \"Harness-Scaffold\"; repo_url: \"https://github.com/gpbcom/harness-scaffold\"; docs_dir: \"docs\".\n  - theme.name: \"material\"; theme.logo: a path L such that <site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: \"assets\" with L = \"logo-mark.svg\", or a copy docs/assets/logo-mark.svg with L = \"assets/logo-mark.svg\".\n  - plugins: a list that holds \"search\" (a string or a one-key mapping).\n  - validation.nav.omitted_files == \"warn\", validation.nav.not_found == \"warn\", validation.links.not_found == \"warn\", validation.links.anchors == \"warn\".\n  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.\n  - nav: a list of one-key mappings, exactly these three, in order: \"Home\" -> \"index.md\"; \"User manual\" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; \"Technical documentation\" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping \"<title>: <path>\".\n- Pages: each nav page exists under docs/; its first line starts with \"# \"; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).\n- Build command, run with cwd = ROOT: [sys.executable, \"-m\", \"mkdocs\", \"build\", \"--strict\", \"--config-file\", str(ROOT / \"mkdocs.yml\"), \"--site-dir\", str(<tmp>/\"site\")]. It exits 0 and its stdout and stderr hold no line containing \"WARNING\". It writes <site>/index.html, <site>/manual/index.html, <site>/manual/<name>/index.html for every other manual page (name = the file name without .md) and <site>/technical/index.html. It writes no <site>/specs and no <site>/tickets folder.\n- pyproject.toml: [dependency-groups].dev holds \"mkdocs>=1.6\" and \"mkdocs-material>=9.5\" (an upper bound may be added). .gitignore holds the line \"/site/\".",
    "wave": 2
  },
  {
    "id": "K05",
    "title": "Root README rewritten in the shape of the source project's, with the logo placeholder",
    "agent": "doc-writer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "README.md"
    ],
    "brief": "Rewrite the root README.md in the shape of the source project's root README, so that the tests of tests/layout/documentation/test_root_readme.py pass.\n\nApply these specification pages:\n- REQ-T11-01, criteria 1, 2, 3, 4, 5, 8 and 9: docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md\n- D23, the logo placeholder assets/logo.svg: docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md\n- D31, the pitch is the repository description, battle tested and used to build the source project: docs/specs/06-decisions/distribution/d31-repository-description-and-topics.md. The text is in .github/repository.yaml; put its key words in bold.\n- D18: docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md\n- The repository layout, for Project structure and the Architecture diagram: docs/specs/03-technical/repository-layout.md\n- T11: docs/specs/03-technical/t11-documentation/README.md\n- The roadmap phases, P0 to P10, for Roadmap and for marking what comes later: docs/specs/00-vision/roadmap/phases/\n- The ticket's acceptance criteria 1, 2 and 3 and its assumptions: docs/tickets/T0.11/TICKET.md\n\nThe shape, in this order:\n1. A centred header in a `<div align=\"center\">` block: `<img src=\"assets/logo.svg\" ...>`, the H1 \"# 🧰 Harness-Scaffold\", and badges only for what the tool really uses. For example: the CI workflow badge https://github.com/gpbcom/harness-scaffold/actions/workflows/ci.yml/badge.svg, Python 3.11+ (pyproject.toml), the Apache-2.0 licence, uv, Typer and Pydantic, as shields.io images. Then the pitch paragraph and `</div>`.\n2. A `> [!NOTE]` status callout: the engine is being built and is in P0, with links to the specifications and the roadmap.\n3. Then the `## ` sections, each with an emoji, in this exact order: Table of contents (anchor links to the other sections), Overview (link the source project as the project it was proven on, D31), Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence.\n   - Architecture holds a Mermaid diagram of the engine, the packs and the adapters (REQ-T11-01 criterion 2), drawn from the repository layout.\n   - Quick start has the sub-headings Prerequisites, Install and First run. Show only commands that work today: `uv sync`, `uv run hscaffold --version` and `uv run hscaffold --help`. Run them to copy their real output. List each install channel of REQ-T10-01 to REQ-T10-05 (docs/specs/03-technical/t10-distribution/requirements/) as coming in P9, with a link to its page. Show `hscaffold init` marked as coming with the phase the roadmap gives it.\n   - Testing and quality gives the real commands of .github/workflows/ci.yml and AGENT.md, such as `uv run pytest tests/conventions -n 2`.\n   - Documentation names `uv run mkdocs build --strict` and `uv run mkdocs serve`, the site built from docs/ by `mkdocs.yml` (D18). Name `mkdocs.yml` and the pages of docs/manual/ in code spans, not as links: another task of this ticket creates them. Link docs/manual/README.md, which exists.\n   - Contributing keeps the current \"Working on tickets\" table and the `tickets.py setup` line, as a `### ` sub-section.\n   - Security states only what exists. No credential is ever written to a file or a log (T8: docs/specs/03-technical/t08-credentials-and-safety/README.md). Do not invent a SECURITY.md or a reporting address.\n   - Licence links LICENSE (Apache License 2.0).\n4. A centred footer in a `<div align=\"center\">` block. The last non-empty line of the file is `</div>`.\n\nEvery count, command and version is the real one. What does not exist yet is marked as coming with its phase (REQ-T11-01 criterion 5; TKT-8: invent nothing). Every relative link resolves. Write plain British English in short sentences, with no em dash. Do not touch any other file. docs/specs/ is read-only.\n\nInterface:\nContract of the root README.md (no Python module of src/ is created; the tests read README.md as UTF-8 text and ignore every line inside a ``` fence when they look for headings and links):\n- Test class: TestRootReadme in tests/layout/documentation/test_root_readme.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) and README = ROOT / \"README.md\" as ClassVar[Path] attributes.\n- Header, before the first \"## \" heading: a line `<div align=\"center\">`; inside it an `<img` whose `src=\"assets/logo.svg\"` (the file exists), one H1 line starting with \"# \" and containing \"Harness-Scaffold\", at least one badge image whose URL starts with \"https://img.shields.io/\" or \"https://github.com/gpbcom/harness-scaffold/actions/\", the one-paragraph pitch, then a line `</div>`; then, still before the first \"## \", a line that is exactly \"> [!NOTE]\".\n- The \"## \" headings, outside fences, are exactly these, in this order and no other, each read after removing its leading characters up to the first ASCII letter (an emoji and a space): Table of contents, Overview, Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence.\n- Between \"Quick start\" and the next \"## \", the \"### \" headings include, in this order, read the same way: Prerequisites, Install, First run.\n- Between \"Architecture\" and the next \"## \", there is at least one fence opened by a line that is exactly \"```mermaid\".\n- Footer: after the \"Licence\" heading, a line `<div align=\"center\">`; the last non-empty line of the file is `</div>`.\n- Every relative link target outside fences resolves, from the repository root, to an existing file or folder once its \"#anchor\" part is removed. This covers Markdown `](target)` targets and HTML `src=\"target\"` and `href=\"target\"` targets that do not start with http://, https://, mailto: or #.\n- The file holds no em dash (U+2014).",
    "done_when": "`uv run pytest tests/layout/documentation/test_root_readme.py -n 2` passes. Every command shown in Quick start and Testing and quality as working today runs as shown with `uv run`.",
    "interface": "Contract of the root README.md (no Python module of src/ is created; the tests read README.md as UTF-8 text and ignore every line inside a ``` fence when they look for headings and links):\n- Test class: TestRootReadme in tests/layout/documentation/test_root_readme.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) and README = ROOT / \"README.md\" as ClassVar[Path] attributes.\n- Header, before the first \"## \" heading: a line `<div align=\"center\">`; inside it an `<img` whose `src=\"assets/logo.svg\"` (the file exists), one H1 line starting with \"# \" and containing \"Harness-Scaffold\", at least one badge image whose URL starts with \"https://img.shields.io/\" or \"https://github.com/gpbcom/harness-scaffold/actions/\", the one-paragraph pitch, then a line `</div>`; then, still before the first \"## \", a line that is exactly \"> [!NOTE]\".\n- The \"## \" headings, outside fences, are exactly these, in this order and no other, each read after removing its leading characters up to the first ASCII letter (an emoji and a space): Table of contents, Overview, Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence.\n- Between \"Quick start\" and the next \"## \", the \"### \" headings include, in this order, read the same way: Prerequisites, Install, First run.\n- Between \"Architecture\" and the next \"## \", there is at least one fence opened by a line that is exactly \"```mermaid\".\n- Footer: after the \"Licence\" heading, a line `<div align=\"center\">`; the last non-empty line of the file is `</div>`.\n- Every relative link target outside fences resolves, from the repository root, to an existing file or folder once its \"#anchor\" part is removed. This covers Markdown `](target)` targets and HTML `src=\"target\"` and `href=\"target\"` targets that do not start with http://, https://, mailto: or #.\n- The file holds no em dash (U+2014).",
    "wave": 2
  },
  {
    "id": "K04",
    "title": "mkdocs.yml, the MkDocs dev dependencies and the ignored site folder",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K03"
    ],
    "files": [
      "mkdocs.yml",
      "pyproject.toml",
      "uv.lock",
      ".gitignore",
      "docs/assets/logo-mark.svg"
    ],
    "brief": "Configure the MkDocs Material site skeleton so that `uv run mkdocs build --strict` passes with no warning, and the tests of tests/layout/documentation/test_documentation_site.py pass.\n\nApply these specification pages:\n- REQ-T11-02, criteria 1, 2, 6 and 8: docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md\n- D18, a MkDocs Material site built from docs/: docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md\n- D23, the logo placeholder of assets/ shown by the site: docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md\n- The repository layout, with mkdocs.yml at the root: docs/specs/03-technical/repository-layout.md\n- The ticket's acceptance criteria 4 and 5 and its assumptions: docs/tickets/T0.11/TICKET.md\n\nWhat to do:\n\n1. pyproject.toml: add \"mkdocs>=1.6\" and \"mkdocs-material>=9.5\" to [dependency-groups].dev, keeping the list sorted. Then run `uv lock` to regenerate uv.lock. CI runs `uv sync --locked` on Windows, macOS and Linux with Python 3.11 to 3.13 (.github/workflows/ci.yml). If a Material release logs a warning that breaks `--strict`, add an upper bound that builds cleanly and say why in your result. Change nothing else in pyproject.toml.\n\n2. mkdocs.yml at the root. Write plain YAML with no !!python/ tag, because the tests read it with yaml.safe_load: Mermaid rendering through a superfences custom fence comes in P9.\n   - site_name, repo_url and docs_dir: docs.\n   - theme: material, with a light and a dark palette if you like, and the logo.\n   - plugins: search.\n   - validation, set to warn as in the contract.\n   - exclude_docs.\n   - The exact nav.\n   Each README.md is left out of the site so that it does not conflict with the index.md of its folder: MkDocs drops a README.md that is excluded without a warning. MkDocs reports links to excluded pages at INFO, never WARNING; check this on the real build.\n\n3. The logo. The site shows assets/logo-mark.svg, the placeholder of D23. Do not draw a new logo. Prefer `theme.custom_dir: assets` with `logo: logo-mark.svg`, which copies the file into the site root with no duplicate. If Material does not render it, or the build warns, copy assets/logo-mark.svg byte for byte to docs/assets/logo-mark.svg and set `logo: assets/logo-mark.svg`. The test checks that the built logo is byte-identical to assets/logo-mark.svg. Set the favicon to the same file.\n\n4. .gitignore: add a line \"/site/\" for the default build folder.\n\nThe pages of docs/ belong to K03. If the build fails because of a page, report it in blocked_by with the file and the MkDocs message, and do not edit the page (TKT-19). Do not touch README.md, assets/ or docs/specs/ (read-only).\n\nInterface:\nContract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):\n- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.\n- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:\n  - site_name: \"Harness-Scaffold\"; repo_url: \"https://github.com/gpbcom/harness-scaffold\"; docs_dir: \"docs\".\n  - theme.name: \"material\"; theme.logo: a path L such that <site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: \"assets\" with L = \"logo-mark.svg\", or a copy docs/assets/logo-mark.svg with L = \"assets/logo-mark.svg\".\n  - plugins: a list that holds \"search\" (a string or a one-key mapping).\n  - validation.nav.omitted_files == \"warn\", validation.nav.not_found == \"warn\", validation.links.not_found == \"warn\", validation.links.anchors == \"warn\".\n  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.\n  - nav: a list of one-key mappings, exactly these three, in order: \"Home\" -> \"index.md\"; \"User manual\" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; \"Technical documentation\" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping \"<title>: <path>\".\n- Pages: each nav page exists under docs/; its first line starts with \"# \"; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).\n- Build command, run with cwd = ROOT: [sys.executable, \"-m\", \"mkdocs\", \"build\", \"--strict\", \"--config-file\", str(ROOT / \"mkdocs.yml\"), \"--site-dir\", str(<tmp>/\"site\")]. It exits 0 and its stdout and stderr hold no line containing \"WARNING\". It writes <site>/index.html, <site>/manual/index.html, <site>/manual/<name>/index.html for every other manual page (name = the file name without .md) and <site>/technical/index.html. It writes no <site>/specs and no <site>/tickets folder.\n- pyproject.toml: [dependency-groups].dev holds \"mkdocs>=1.6\" and \"mkdocs-material>=9.5\" (an upper bound may be added). .gitignore holds the line \"/site/\".",
    "done_when": "`uv sync --locked` passes. `uv run mkdocs build --strict --site-dir <scratch folder>` exits 0 and prints no WARNING line. `uv run pytest tests/layout/documentation/test_documentation_site.py -n 2` passes. `uv run pytest tests/layout -n 2` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Contract of the documentation site (no Python module of src/ is created; the tests read files and run MkDocs as a child process):\n- Test class: TestDocumentationSite in tests/layout/documentation/test_documentation_site.py, with ROOT = Path(__file__).resolve().parents[3] (the repository root) as a ClassVar[Path]; fixture `built_site` (session scope) in tests/layout/documentation/conftest.py.\n- mkdocs.yml at the repository root, readable by yaml.safe_load (no !!python/ tag), with:\n  - site_name: \"Harness-Scaffold\"; repo_url: \"https://github.com/gpbcom/harness-scaffold\"; docs_dir: \"docs\".\n  - theme.name: \"material\"; theme.logo: a path L such that <site_dir>/L, after the build, is byte-identical to assets/logo-mark.svg. Either theme.custom_dir: \"assets\" with L = \"logo-mark.svg\", or a copy docs/assets/logo-mark.svg with L = \"assets/logo-mark.svg\".\n  - plugins: a list that holds \"search\" (a string or a one-key mapping).\n  - validation.nav.omitted_files == \"warn\", validation.nav.not_found == \"warn\", validation.links.not_found == \"warn\", validation.links.anchors == \"warn\".\n  - exclude_docs: leaves out of the site every README.md, specs/, tickets/, harness/, INTERVIEW.md and BENCHMARK.md.\n  - nav: a list of one-key mappings, exactly these three, in order: \"Home\" -> \"index.md\"; \"User manual\" -> a list of these 13 pages in this order: manual/index.md, manual/install.md, manual/f01-project-setup.md, manual/f02-project-adoption.md, manual/f03-harness-lifecycle.md, manual/f04-specifications.md, manual/f05-tickets.md, manual/f06-board-gitflow-and-release.md, manual/f07-rules-and-enforcement.md, manual/f08-qa-persona-fleet.md, manual/f09-team-collaboration.md, manual/f10-ui-mock-ups-and-screenshots.md, manual/f11-requirements-interview.md; \"Technical documentation\" -> a list holding technical/index.md. Each item of a section is a bare path or a one-key mapping \"<title>: <path>\".\n- Pages: each nav page exists under docs/; its first line starts with \"# \"; it says in a short paragraph that it is written in P9. Links to documents outside the site (specs, roadmap, tickets) are absolute https://github.com/gpbcom/harness-scaffold/blob/develop/... URLs. Links between site pages are relative. No page holds an em dash (U+2014).\n- Build command, run with cwd = ROOT: [sys.executable, \"-m\", \"mkdocs\", \"build\", \"--strict\", \"--config-file\", str(ROOT / \"mkdocs.yml\"), \"--site-dir\", str(<tmp>/\"site\")]. It exits 0 and its stdout and stderr hold no line containing \"WARNING\". It writes <site>/index.html, <site>/manual/index.html, <site>/manual/<name>/index.html for every other manual page (name = the file name without .md) and <site>/technical/index.html. It writes no <site>/specs and no <site>/tickets folder.\n- pyproject.toml: [dependency-groups].dev holds \"mkdocs>=1.6\" and \"mkdocs-material>=9.5\" (an upper bound may be added). .gitignore holds the line \"/site/\".",
    "wave": 3
  }
]
```

</details>
