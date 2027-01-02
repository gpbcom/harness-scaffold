# 🎫 T9.11: README with the owner's logo

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.11](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25), no fixed dates (sprints are ordering groups): Documentation published and 1.0 released
- **Epic:** [E9.2 Documentation](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the user manual, the technical documentation and guides, the site published at each release, and the README with the logo

## 🔭 What it delivers

- The root `README.md` in the shape of the source project's, completed from the skeleton of P0, as [REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) states.
- The logo the owner provides, in `assets/`, in place of the placeholder and shown by the README and the site, as [D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) decides.
- A Mermaid diagram of the engine, the packs and the adapters in the Architecture section, as [REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) asks.
- The install command of every channel and the first run, `hscaffold init`, in the Quick start, each command tested, as [REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) asks.
- A link to the documentation site, as the roadmap row says, published as [REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) states.
- A README check that lists each missing or misordered section, each broken relative link and each Mermaid block that does not parse, as [REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) asks.

## 📚 Features, use cases and business rules

- [📌 REQ-T11-01: README in the shape of the source project's](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md): "a `README.md` in the shape of the source project's root README, with the logo that the owner provides".
- [📜 D23: The logo is provided by the owner](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md): "The owner provides the logo; a placeholder stands until then."
- [📜 D31: Repository description and topics, battle tested on the source project](../../specs/06-decisions/distribution/d31-repository-description-and-topics.md): one description "used for the repository and for the README header".
- [📌 REQ-T11-02: Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md): the site the README links.
- [📌 REQ-T11-03: User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md): the requirement REQ-T11-01 cites for testing each command of the Quick start.
- [📌 REQ-T10-01: Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md): a channel whose install command the Quick start shows.
- [📌 REQ-T10-02: PyPI package](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md): a channel whose install command the Quick start shows.
- [📌 REQ-T10-03: Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md): a channel whose install command the Quick start shows.
- [📌 REQ-T10-04: winget and Scoop](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md): channels whose install commands the Quick start shows.
- [📌 REQ-T10-05: Install scripts](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md): a channel whose install command the Quick start shows.

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `assets/` holds "the logo the owner provides, a placeholder until then (D23)".
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md): "A professional README in the shape of the source project's with the logo the owner provides (D23)".

## 🖥️ Screens touched

- ➖ No screen: the ticket changes `README.md` and `assets/`, and no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): folders with a README that passes its check: all (NFR-MAINT-08).
- [📜 Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure): the logo supplied by the owner is used under a licence that allows it, recorded in the repository (NFR-LIC-07, Proposed).

## ☑️ Acceptance criteria

1. **Given** the logo file the owner gave, **when** the README and the site are opened, **then** the file is in `assets/` and both show it. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md), [📜 D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md))
2. **Given** the owner has not provided the logo, **when** the ticket is judged, **then** the placeholder in `assets/` stays in the README and the ticket is not done. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md), [📜 D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md))
3. **Given** the logo shown, **when** it is viewed at 48 pixels and on GitHub's light and dark themes, **then** the mark is legible, in saturated neon colours with a glow. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md), [📜 D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md))
4. **Given** the README, **when** it is read, **then** it has, in this order, the centred header, the table of contents, Overview, Key features, Architecture, Quick start, Roadmap, How it is built, Project structure, Testing and quality, Documentation, Contributing, Security, Licence and the centred footer. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md))
5. **Given** the Architecture section, **when** it is read, **then** it holds at least one Mermaid diagram of the engine, the packs and the adapters. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md))
6. **Given** the Quick start, **when** it is read, **then** it shows the install command of every channel of REQ-T10-01 to REQ-T10-05 and the first run, `hscaffold init`, and each command is tested. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md), [📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md))
7. **Given** the README, **when** it is read, **then** it links the documentation site. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))
8. **Given** the README header and Overview, **when** they are read, **then** the pitch is the description of D31 and the Overview links the project the engine was extracted from as the project the tool was proven on. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md), [📜 D31](../../specs/06-decisions/distribution/d31-repository-description-and-topics.md))
9. **Given** a count, a command or a version named by the README, **when** it is compared with the project, **then** it is the real one, and what does not exist yet is marked as coming with its phase. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md))
10. **Given** the README, **when** the README check runs, **then** it prints nothing if every section is present and in order, every relative link resolves and every Mermaid block parses, and otherwise lists each gap. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md))
11. **Given** the README, **when** it is read, **then** it uses plain British English, short sentences and no em dash. ([📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md))

## 🚫 Out of scope

- The install channels themselves, see [T9.01 to T9.05](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- The documentation site and its publication at each release, see [T9.10](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The 1.0 release, see [T9.12](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).

## 🧐 Assumptions

- The owner has not yet provided the logo: `assets/README.md` calls both files of `assets/` Claude's proposal. The ticket cannot be done until the owner provides a logo, or says that the proposal is kept.
- REQ-T11-01 is still proposed: its section order, the name of the README check and `.github/repository.yaml` are marked "(Proposed)" and wait for the owner. They are followed as written.
- The roadmap row does not say whether this ticket delivers the README of a project generated by `hscaffold init` (criterion 7 of REQ-T11-01). Its area is `README.md` and `assets/`, so the generated README is left out.
- The roadmap row does not give this ticket the release-pipeline check of the repository's description and topics (criterion 10 of REQ-T11-01). It is left out, the pipeline files being outside its area.
- The README shows the install commands as the channel tickets deliver them. The exact tap and bucket names are not decided by the specifications.
