<h1 align="center">📖 User manual</h1>

<p align="center">
  <strong>The chapters of the documentation site that tell a person how to install and use Harness-Scaffold.</strong>
</p>

The user manual of **Harness-Scaffold** is the first half of the documentation site. It is not a code folder: it holds
Markdown pages and no source file, so this README has no badges and no code graph. It is specified in
[T11 Documentation](../specs/03-technical/t11-documentation/README.md) and written in P9 of the
[roadmap](../specs/00-vision/roadmap/README.md).

> [!NOTE]
> **Status:** the structure exists and the text does not. Every page is a title and one paragraph that says it is
> written in P9 and links to the specification of its capability, except [index.md](index.md), which lists the chapters.
> No command is documented yet: the install page names the channels of D17 and says that no command is given yet.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Pages](#-pages)

## 🔭 Overview

There are thirteen pages: the home page, the install page, and one chapter for each functional capability F1 to F11 of
[`docs/specs/02-functional/`](../specs/02-functional/README.md). A chapter takes the name of its capability, so a reader
who knows the specification finds the chapter, and a person who writes the chapter knows which specification to follow.

## 💼 Business logic

- **One chapter per capability.** What a user can do is specified once, in the capability's use cases, flows and
  screens. The chapter tells it as a guide. It does not restate a rule: it links the specification instead.
- **Install comes first.** The channels are fixed by [D17](../specs/06-decisions/distribution/d17-install-channels.md): a
  frozen binary, PyPI, Homebrew, winget and Scoop, and install scripts.
- **No command is documented before it exists.** The chapters carry no command yet, and the install page says so, so the
  manual states nothing the specifications do not (TKT-8).

## ⚙️ How it works

```mermaid
flowchart LR
    Index[index.md] --> Install[install.md]
    Index --> Chapters[f01 to f11]
    Chapters -->|link to| Specs[docs/specs F1 to F11]
    Mkdocs[mkdocs.yml nav] -->|lists every page| Site[(Documentation site)]
```

1. **The navigation lists the pages.** [`mkdocs.yml`](../../mkdocs.yml) names each page under "User manual", in the order
   of the table below. A page missing from the navigation, or a navigation entry without a page, fails the build.
2. **A page is a Markdown file starting with `# `.** Every navigation page must start with a title line.
3. **The site is built with `uv run mkdocs build --strict`.** The `validation` levels of `mkdocs.yml` are `warn`, and
   `--strict` turns each warning into a failure. A link to a specification is an absolute GitHub URL, since `specs/` is
   not part of the site.
4. **The tests read it.** [`tests/layout/documentation/test_site.py`](../../tests/layout/documentation/test_site.py) holds
   the list of the thirteen pages, builds the site, and checks that each page is built at `manual/<page>/index.html`.
   Adding a chapter means adding it to `mkdocs.yml` and to that list.
5. **`README.md` is not a page.** `exclude_docs` leaves every `README.md` out of the site, so this file is read on GitHub
   only.

## 🕸️ Code graph

> No code graph: this folder holds documentation pages and no code.

## 📁 Structure

```text
docs/manual/
├── README.md                               # This page
├── index.md                                # The manual's home: the list of chapters
├── install.md                              # The install channels (D17)
├── f01-project-setup.md                    # F1 Project setup
├── f02-project-adoption.md                 # F2 Project adoption
├── f03-harness-lifecycle.md                # F3 Harness lifecycle
├── f04-specifications.md                   # F4 Specifications
├── f05-tickets.md                          # F5 Tickets
├── f06-board-gitflow-and-release.md        # F6 Board, GitFlow and release
├── f07-rules-and-enforcement.md            # F7 Rules and enforcement
├── f08-qa-persona-fleet.md                 # F8 QA persona fleet
├── f09-team-collaboration.md               # F9 Team collaboration
├── f10-ui-mock-ups-and-screenshots.md      # F10 UI mock-ups and screenshots
└── f11-requirements-interview.md           # F11 Requirements interview
```

## 📄 Pages

| Page | Chapter | Its specification |
| --- | --- | --- |
| [index.md](index.md) | The manual's home, with the list of chapters | [T11 Documentation](../specs/03-technical/t11-documentation/README.md) |
| [install.md](install.md) | Install | [D17, install channels](../specs/06-decisions/distribution/d17-install-channels.md) |
| [f01-project-setup.md](f01-project-setup.md) | F1 Project setup | [F1](../specs/02-functional/f01-project-setup/README.md) |
| [f02-project-adoption.md](f02-project-adoption.md) | F2 Project adoption | [F2](../specs/02-functional/f02-project-adoption/README.md) |
| [f03-harness-lifecycle.md](f03-harness-lifecycle.md) | F3 Harness lifecycle | [F3](../specs/02-functional/f03-harness-lifecycle/README.md) |
| [f04-specifications.md](f04-specifications.md) | F4 Specifications | [F4](../specs/02-functional/f04-specifications/README.md) |
| [f05-tickets.md](f05-tickets.md) | F5 Tickets | [F5](../specs/02-functional/f05-tickets/README.md) |
| [f06-board-gitflow-and-release.md](f06-board-gitflow-and-release.md) | F6 Board, GitFlow and release | [F6](../specs/02-functional/f06-board-gitflow-and-release/README.md) |
| [f07-rules-and-enforcement.md](f07-rules-and-enforcement.md) | F7 Rules and enforcement | [F7](../specs/02-functional/f07-rules-and-enforcement/README.md) |
| [f08-qa-persona-fleet.md](f08-qa-persona-fleet.md) | F8 QA persona fleet | [F8](../specs/02-functional/f08-qa-persona-fleet/README.md) |
| [f09-team-collaboration.md](f09-team-collaboration.md) | F9 Team collaboration | [F9](../specs/02-functional/f09-team-collaboration/README.md) |
| [f10-ui-mock-ups-and-screenshots.md](f10-ui-mock-ups-and-screenshots.md) | F10 UI mock-ups and screenshots | [F10](../specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md) |
| [f11-requirements-interview.md](f11-requirements-interview.md) | F11 Requirements interview | [F11](../specs/02-functional/f11-requirements-interview/README.md) |

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
