<p align="center">
  <h1 align="center">🗂️ <code>layout/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The layout tests</b> prove that the repository is laid out as its specification says: every folder of the layout
  exists with its <code>README.md</code>, every package is a Python package, the licence and the GitHub topics are the
  ones decided, pytest and Ruff are configured as <code>AGENT.md</code> needs, the <b>root README</b> keeps its shape and
  the <b>documentation site</b> builds without a warning.
</p>

> [!NOTE]
> **Status:** all of these tests run today. The list of packages in `test_repository_layout.py` is written by hand: a
> package added to the engine is added to it by the ticket that creates the package.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder holds the layout tests and the tests of the technical documentation. The layout tests read the repository tree
and its configuration files (`pyproject.toml`, `mkdocs.yml`, `.gitignore`, `LICENSE`, `.github/repository.yaml`,
`README.md`). The technical tests read the pages of `docs/technical/` and the source of the abstract classes they
describe, and import only the few engine models that the interface pages name. They are part of the `checks` job of
[`ci.yml`](../../.github/workflows/README.md), so a missing README, a broken site or a stale technical page fails a pull
request on every system CI runs.

| Delivers | Specification |
| --- | --- |
| The layout of the repository, folder by folder | [Repository layout](../../docs/specs/03-technical/repository-layout.md) |
| The layers and the one-class-per-entity layout | [D54](../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) |
| Pydantic validators written without `@classmethod` | D37, in [`AGENT.md`](../../AGENT.md) |
| Technical documentation pages, checked against the code | [REQ-T11-04](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |

## 💼 Business logic

- **Every folder explains itself.** A person arriving in any folder of the layout finds its `README.md`. The test lists
  the 37 packages of `src/hscaffold/` that the layout names and 13 other folders (`tests`, `tests/convention`,
  `tests/contract`, `tests/e2e`, `tests/layout`, `packaging`, `docs`, `docs/specs`, `docs/manual`, `docs/technical`,
  `docs/tickets`, `assets`, `.github/workflows`).
- **A package is a package.** Each of the 37 has an `__init__.py`.
- **The licence is Apache-2.0** (`LICENSE` holds "Apache License" and "Version 2.0, January 2004"), and the GitHub
  settings in `.github/repository.yaml` hold 20 topics, including `sdlc`, `bmad-method` and `spec-driven-development`.
- **Two folders may each hold a `test_enums.py`.** pytest is told to import test files by path
  (`--import-mode=importlib` in `addopts`), since `tests/` has no `__init__.py`.
- **A validator takes `cls` without `@classmethod`.** Ruff's `pep8-naming` lists `pydantic.field_validator` and
  `pydantic.model_validator` as class-method decorators (D37).
- **The root README keeps one shape**, so the first thing a visitor reads is the same on every release.
- **The documentation site builds with `--strict`**, and leaves the specifications and the tickets out.
- **The technical pages match the code.** The interface pages of `docs/technical/interfaces/` list the signatures of
  their abstract class, so a change to the class that its page does not follow fails the test, and every page keeps its
  links and its names true.

## ⚙️ How it works

```mermaid
flowchart LR
    pytest[pytest tests/layout] --> files[Reads files of the repository root]
    files --> layout[test_repository_layout: READMEs, __init__.py, LICENSE, topics]
    files --> pyproject[pyproject.toml: pytest and ruff settings]
    files --> readme[documentation/test_root_readme: README.md]
    files --> site[documentation/test_site: mkdocs.yml]
    site --> build[built_site: python -m mkdocs build --strict]
    build --> html[(temporary site folder)]
    files --> technical[documentation/technical: pages of docs/technical]
    technical --> signature[InterfaceSignature: signatures of the abstract classes]
    technical --> links[Links, paths and names of each page]
```

| File | Class | Tests | What it proves |
| --- | --- | --- | --- |
| [`test_repository_layout.py`](test_repository_layout.py) | `TestRepositoryLayout` | `test_every_folder_of_the_layout_exists_with_its_readme`, `test_every_folder_of_the_package_is_a_python_package` (one per folder of its lists), `test_the_licence_is_the_apache_licence_2_0`, `test_the_repository_settings_hold_twenty_topics` | The folders and README files above, the `__init__.py` of each of the 37 packages, the licence text and the 20 topics of `.github/repository.yaml` (counted as the lines starting with two spaces and `- `) |
| [`test_pytest_settings.py`](test_pytest_settings.py) | `TestPytestSettings` | `test_test_files_are_imported_by_path` | `--import-mode=importlib` is in the `addopts` of `[tool.pytest.ini_options]` |
| [`test_ruff_settings.py`](test_ruff_settings.py) | `TestRuffSettings` | `test_both_pydantic_validators_take_cls_without_a_classmethod` | `pydantic.field_validator` and `pydantic.model_validator` are in `lint.pep8-naming.classmethod-decorators` |
| [`documentation/test_root_readme.py`](documentation/test_root_readme.py) | `TestRootReadme` | nine tests | See below |
| [`documentation/test_site.py`](documentation/test_site.py) | `TestDocumentationSite` | twelve tests | See below |
| [`documentation/conftest.py`](documentation/conftest.py) | none | fixture `built_site` | Runs `python -m mkdocs build --strict --config-file mkdocs.yml --site-dir <temporary>` once per session, from the repository root, with a 240 second timeout, and gives its `CompletedProcess` and the site folder |
| [`documentation/technical/test_architecture.py`](documentation/technical/test_architecture.py) | `TestTechnicalPages` | the architecture, layout, configuration and coding rules pages | See below |
| [`documentation/technical/test_interface.py`](documentation/technical/test_interface.py) | `TestInterfacePages` | the four interface pages | See below |
| [`documentation/technical/test_link.py`](documentation/technical/test_link.py) | `TestTechnicalLinks` | every page of `docs/technical/` | See below |
| [`documentation/technical/page/test_page.py`](documentation/technical/page/test_page.py) | `TestTechnicalPage` | the reader of one page | The reader of [`page.py`](documentation/technical/page/page.py) returns the title, the headings outside fences, a section, the blocks of a language, a table, the links and the names in backticks, and it reports a broken relative link or repository URL |
| [`documentation/technical/signature/test_signature.py`](documentation/technical/signature/test_signature.py) | `TestInterfaceSignature` | the signature comparison | See below |

### The root README

`TestRootReadme` reads `README.md` outside its code fences and checks that:

1. the header is a centred `<div>` with the logo (`assets/logo.svg`), exactly one `# ` title naming Harness-Scaffold, and
   a badge from `img.shields.io` or the repository's Actions;
2. a `> [!NOTE]` callout comes before the first `##` section;
3. the `##` sections are exactly, in order: Table of contents, Overview, Key features, Architecture, Quick start,
   Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence;
4. the Quick start has the sub-headings Prerequisites, Install and First run, in that order;
5. the Architecture section holds a Mermaid fence;
6. the footer, from the Licence section on, is a centred block that closes the file;
7. every relative link and `src` or `href` resolves to a file;
8. the file holds no em dash;
9. `assets/logo.svg` exists.

### The documentation site

`TestDocumentationSite` reads `mkdocs.yml` and checks that:

- it loads as plain YAML, the site is named `Harness-Scaffold`, its `repo_url` is `https://github.com/gpbcom/harness-scaffold`
  and its `docs_dir` is `docs`;
- the theme is `material` with the `search` plugin, and the four validation levels (`nav.omitted_files`,
  `nav.not_found`, `links.not_found`, `links.anchors`) are `warn`;
- the navigation is exactly Home, User manual and Technical documentation, with `index.md`, the thirteen manual pages,
  and `technical/index.md` followed by the new technical pages, the four concept pages (architecture, layout,
  configuration and coding rules), the four interface pages and the two guides (`technical/guides/pack.md` and
  `technical/guides/adapter.md`), and then every `technical/adapters/*.md` found on disk;
- each navigation page exists and starts with a `# ` title;
- the build exits 0 and prints no `WARNING`, each manual page is built at `manual/<page>/index.html`, and `specs/` and
  `tickets/` are absent from the site;
- the site's logo is a byte copy of `assets/logo-mark.svg`;
- the `dev` dependency group holds `mkdocs` and `mkdocs-material`, and `.gitignore` holds `/site/`.

A page added to the manual or to the technical adapters must be added to the navigation of `mkdocs.yml`, or the
navigation test fails (the manual list is written in the test).

### The technical documentation

`documentation/technical/` checks the pages of `docs/technical/`, the design that a person reads to know how the engine
is built ([REQ-T11-04](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md)).
Two helpers do the reading, and the tests use them:

1. **TechnicalPage** ([`page/page.py`](documentation/technical/page/page.py)) reads one Markdown page. Its title is the
   first line, which must be a `# ` heading. Its `##` headings and its tables are read outside the fenced blocks, and
   its links and the names in backticks are listed for the link tests.
2. **InterfaceSignature** ([`signature/signature.py`](documentation/technical/signature/signature.py)) reads the abstract
   class that an interface page names, from the source with the `ast` module. It keeps the public methods, the
   `__init__` and the abstract hooks, and renders each signature without its decorators, docstring or line breaks. Its
   `differences` method lists each signature that the page and the code do not share.

**TestTechnicalPages** ([`test_architecture.py`](documentation/technical/test_architecture.py)) checks the architecture,
layout, configuration and coding rules pages. Each has its title and its diagram. The architecture names its concepts
and its six layers, `command`, `module`, `engine`, `extension`, `core` and `model`. The layout names its folders. The
configuration names `harness.yaml`, and its first YAML block is a valid `HarnessConfig`, with every top-level key
explained. The coding rules link [`AGENT.md`](../../AGENT.md) and name the convention tests.

**TestInterfacePages** ([`test_interface.py`](documentation/technical/test_interface.py)) checks the four interface pages
of `docs/technical/interfaces/`: the language pack, Git host, project-management tool and AI coding tool interfaces. Each
starts with a title and has its six headings in order: Operations, Signatures, Models, Errors, Registration and Contract
tests. The signatures of its block match the class, and the block declares that class. The models are Pydantic models,
the errors are `SE` exceptions, and the registration names its entry-point group. Its contract tests are linked and
exist. A test changes one signature on purpose and checks that the difference is reported, so the comparison does not
pass for every page by accident. A page that changes before its class fails here, and so does a class that changes
before its page.

**TestTechnicalLinks** ([`test_link.py`](documentation/technical/test_link.py)) runs over every Markdown page of
`docs/technical/`, including the adapter and guide pages. Every link has a target, every repository path named in
backticks exists, and every `hscaffold` name named in backticks imports.

The page and signature classes have their own tests, [`test_page.py`](documentation/technical/page/test_page.py) and
[`test_signature.py`](documentation/technical/signature/test_signature.py), which build small pages and small classes in
temporary folders.

## 🕸️ Code graph

![graphify graph of tests/layout](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the tests of this folder. Its most
connected nodes are `TechnicalPage` (21 edges), `TestTechnicalPage` (20), `TestInterfacePages` (20), `TestRootReadme`
(18), `TestDocumentationSite` (16), `TestTechnicalPages` (15) and `TestInterfaceSignature` (13).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder tests/layout
```

## 📁 Structure

```text
tests/layout/
├── README.md                       # This page
├── test_pytest_settings.py         # TestPytestSettings: tests are imported by path
├── test_repository_layout.py       # TestRepositoryLayout: the folders, packages, licence and topics
├── test_ruff_settings.py           # TestRuffSettings: the validators take cls without @classmethod
└── documentation/
    ├── conftest.py                 # built_site: the strict build of the site, once per session
    ├── test_root_readme.py         # TestRootReadme: the shape of README.md
    ├── test_site.py                # TestDocumentationSite: mkdocs.yml, the navigation and the build
    └── technical/
        ├── test_architecture.py    # TestTechnicalPages: the architecture, layout, configuration and coding rules pages
        ├── test_interface.py       # TestInterfacePages: the interface pages against their abstract classes
        ├── test_link.py            # TestTechnicalLinks: the links, paths and names of every technical page
        ├── page/
        │   ├── page.py             # TechnicalPage: reads one page, its title, headings, tables and links
        │   └── test_page.py        # TestTechnicalPage: the reader, on small pages of its own
        └── signature/
            ├── signature.py        # InterfaceSignature: compares a page's signatures with the class in the code
            └── test_signature.py   # TestInterfaceSignature: the comparison, on small classes of its own
```

## ✅ Testing

```bash
uv run pytest tests/layout -n 2
```

The technical documentation tests alone run with `uv run pytest tests/layout/documentation/technical -n 2`. They read
the pages of `docs/technical/` and import the engine models that the interface pages name, so `uv sync` must have run.

The site tests need `mkdocs` and `mkdocs-material`, which `uv sync` installs from the `dev` group. Nothing else is
needed: no Git, no network.

## 📖 Related documentation

- [Repository layout](../../docs/specs/03-technical/repository-layout.md) and [D54](../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).
- [`mkdocs.yml`](../../mkdocs.yml) and [`docs/`](../../docs/README.md), which the site tests read.
- [`tests/README.md`](../README.md), the folder above.

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
