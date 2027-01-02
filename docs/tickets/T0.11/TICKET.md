# 🎫 T0.11: README skeleton with the logo placeholder, and the MkDocs Material site skeleton

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T0.11](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03) in [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Phase:** [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Sprint:** [S03](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03), no fixed dates (sprints are ordering groups): The terminal kit, a first binary and the documentation base
- **Epic:** [E0.4 Documentation base](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#epics): the README skeleton, the logo placeholder and the MkDocs Material skeleton

## 🔭 What it delivers

- The root `README.md` in the shape of the source project's root README: its sections in order, with the placeholder of the logo the owner will provide kept in `assets/`, as [REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) states (Proposed list of sections, from the source project's root README).
- The MkDocs Material skeleton: `mkdocs.yml` at the root and an empty page per section of the manual in `docs/`, with a navigation, so that `mkdocs build --strict` (Proposed command) passes, as [REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) states for the P0 skeleton (criterion 8).
- The folders of the roadmap row, `README.md`, `assets/`, `docs/` and `mkdocs.yml`, placed as [🗂️ Repository layout](../../specs/03-technical/repository-layout.md) draws them.

## 📚 Features, use cases and business rules

- [📌 REQ-T11-01 README in the shape of the source project's](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)
- [📌 REQ-T11-02 Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)
- [📜 D18 MkDocs Material documentation site](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md)
- [📜 D23 The logo is provided by the owner](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)

## 🏗️ Technical pages it builds on

- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the README and the site skeletons are the P0 foundations of this capability, completed in P9.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `docs/` holds `manual/`, `technical/`, `specs/` and `tickets/<ID>/` with `mkdocs.yml` at the root, and `assets/` holds the logo the owner provides, a placeholder until then.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a README and a documentation site skeleton, and changes no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** the root `README.md`, **when** it is read, **then** it has the sections of the root README of the project the engine was extracted from in order, and shows the placeholder logo of `assets/`. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md), [📜 D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md))
2. **Given** the README, **when** it names a count, a command or a version, **then** it is the real one, and what does not exist yet is marked as coming with its phase. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md))
3. **Given** the README, **when** it is read, **then** it uses plain British English, short sentences and no em dash. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md))
4. **Given** `mkdocs.yml`, **when** `uv run mkdocs build --strict` runs (Proposed command), **then** it succeeds with no warning, no missing page and no broken internal link. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md), [📜 D18](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md))
5. **Given** the built site, **when** it is opened, **then** it has an empty page per section of the manual, listed in its navigation, and shows the logo placeholder. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md), [📜 D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md))

## 🚫 Out of scope

- The final logo, which the owner provides, see [D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) and [T9.11](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md).
- The content of the manual, the technical documentation and the guides, and the publication of the site at each release, see [P9](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md).
- The README check command, the tests of the commands shown in the README and the repository description and topics of `.github/repository.yaml`, which REQ-T11-01 places beyond the skeleton, see [P9](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md).

## 🧐 Assumptions

- The sections of the README are the Proposed list of REQ-T11-01 criterion 1; the roadmap says only "the sections of the root README of the source project in order". Sections about what is not built yet are kept as short placeholders marked as coming with their phase.
- The command `uv run mkdocs build --strict` is Proposed in the roadmap, and `mkdocs` and `mkdocs-material` must be added to the project's development dependencies to run it.
- "A section of the manual" is read as one empty page for each chapter and install page that REQ-T11-03 lists (one per capability F1 to F11 and an install page), since no other list exists; the owner may change it.
- The placeholder logo is the first design of D23 (`assets/logo.svg`, `assets/logo-mark.svg`), already in `assets/`; the ticket draws no new logo.
- A CI job that runs the site build is not part of this ticket, because the roadmap row names only `README.md`, `assets/`, `docs/` and `mkdocs.yml`.
