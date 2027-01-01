<p align="center">
  <h1 align="center">🎨 <code>assets/</code></h1>
</p>

<p align="center">
  <img alt="SVG" src="https://img.shields.io/badge/format-SVG-FFB13B?logo=svg&logoColor=white">
  <img alt="MkDocs Material" src="https://img.shields.io/badge/docs-MkDocs%20Material-526CFE?logo=materialformkdocs&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The logo of Harness-Scaffold</b>, in two vector files: the <b>mark with its wordmark</b> for the README, and the
  <b>mark alone</b> for the documentation site. No code lives here.
</p>

> [!NOTE]
> **Status:** both files are **Claude's proposal**, drawn on 2026-12-03. The owner kept it on 2026-12-28, so both files
> are the owner's logo under [D23](../docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md), and no
> placeholder remains. The README meets
> [REQ-T11-01](../docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder sits at the root of the repository, beside `src/`, as the [repository layout](../docs/specs/03-technical/repository-layout.md)
says. Three things read it:

| Reader | What it takes | Where it is set |
| --- | --- | --- |
| The [root README](../README.md) | `logo.svg`, shown at a width of 760 pixels | `<img src="assets/logo.svg" ...>` on its third line |
| The documentation site, built by MkDocs Material | `logo-mark.svg`, for the header logo and the favicon | `custom_dir: assets`, `logo: logo-mark.svg` and `favicon: logo-mark.svg` in [`mkdocs.yml`](../mkdocs.yml) |
| The documentation site, built by MkDocs Material | `demo/`, the committed GIF and text record of the screencast, which the site copies with the rest of the folder | `custom_dir: assets` in [`mkdocs.yml`](../mkdocs.yml), which copies the folder into the site |

Delivered by T0.11, with [D23](../docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) as its
decision and [REQ-T11-01](../docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)
as the requirement the README meets.

## 💼 Business logic

- **The owner decides the logo.** D23 says the owner provides it. On 2026-12-28 the owner kept Claude's proposal, so
  the files here are the owner's logo for the README and the site. Any later logo from the owner replaces them.
- **It must be fancy and flashy.** The owner asked on 2026-12-03 that the logo be bright and memorable: saturated neon
  colours with a glow, a mark that reads from 48 pixels up, and a wordmark that works on light and dark backgrounds.
- **One mark, two files.** The site needs the mark alone, small and square. The README needs the mark with the name.
  Keeping them apart means neither reader crops an image.

## ⚙️ How it works

The two files are plain SVG, with no script and no external file. The wordmark file embeds a copy of the mark, with
every gradient and filter id prefixed `m-` so that the ids of the mark and of the wordmark never clash.

```mermaid
flowchart LR
    mark[logo-mark.svg, 256 by 256] --> site[MkDocs Material header and favicon]
    full[logo.svg, 1080 by 256] --> readme[Root README.md, width 760]
    full -. embeds a copy of .-> mark
    owner[The owner's own logo] -. replaces, when provided .-> full
    owner -. replaces, when provided .-> mark
```

1. **The mark** ([`logo-mark.svg`](logo-mark.svg)) is a 256 by 256 square. A dark rounded square (`#2a0f5c` fading to
   `#05061a`) holds a neon hexagon whose stroke runs from pink `#ff2bd6` through amber `#ffb800` to cyan `#00e5ff`.
   Inside it are three vertical bars, two horizontal planks, four diagonals and six nodes: the scaffold. Three nodes
   are dotted cyan and three pink, for the agents. A yellow bolt cuts the upper right corner.
2. **The wordmark** ([`logo.svg`](logo.svg)) is 1080 by 256. It places the mark in a nested `<svg>` at the left, then
   writes `Harness` in a gradient from cyan `#00e5ff` to violet `#7c4dff`, a short dash, and `Scaffold` from pink through
   orange `#ff6a3d` to amber. The font is Segoe UI, Helvetica Neue or Arial, at weight 800. Under it, in violet `#9b8cff`,
   runs the line `SPEC-DRIVEN · AGENT-POWERED · BATTLE-TESTED`.
3. **To replace the logo**, when the owner provides another one, overwrite both files with it, keep their names so the
   README and `mkdocs.yml` need no change, and check the result against the tests named under Related documentation.

## 🕸️ Code graph

> No code graph: this folder holds two SVG images and no code, so graphify has nothing to draw.

## 📁 Structure

```text
assets/
├── README.md        # This page
├── logo-mark.svg    # The mark alone, 256 by 256: the header logo and favicon of the documentation site
├── logo.svg         # The mark and the wordmark with its tagline, 1080 by 256: the logo of the root README
└── demo/
    ├── hscaffold-demo.gif   # The short cut of the screencast, written by render.sh --update
    └── hscaffold-demo.txt   # The text record of the terminal scenes, compared at each render
```

## 📖 Related documentation

- [D23, the logo is provided by the owner](../docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md).
- Tests of the logo: [`tests/layout/documentation/readme/test_logo.py`](../tests/layout/documentation/readme/test_logo.py)
  checks the square mark, the glow filter, the saturated neon colours, the background shape for light and dark themes,
  and that no external file is used. [`tests/layout/documentation/test_site.py`](../tests/layout/documentation/test_site.py)
  checks the logo of the documentation site.
- [T11 Documentation](../docs/specs/03-technical/t11-documentation/README.md) and
  [REQ-T11-01, a README in the shape of SimpleERP's](../docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md).
- [The repository layout](../docs/specs/03-technical/repository-layout.md).
- [NFR-LIC-07, the logo under a licence recorded in the repository](../docs/specs/05-non-functional/licences-of-dependencies.md)
  (Proposed). The files here are under the licence the repository records, as the badge above shows.

<p align="center"><sub>Part of <a href="../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
