# 🎫 T9.10: Documentation site published at each release

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.10](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25), no fixed dates: documentation published and 1.0 released
- **Epic:** [E9.2 Documentation](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the user manual, the technical documentation and guides, the site published at each release, and the README with the logo

## 🔭 What it delivers

- The MkDocs Material site built from the Markdown of `docs/` and configured by `mkdocs.yml`, with its navigation and its search, as [📌 REQ-T11-02 Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md).
- The home page `docs/index.md` of the site, as [📌 REQ-T11-02 Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md).
- The publication of the site on GitHub Pages by the release pipeline (`.github/workflows/docs-site.yml` and `.github/workflows/release.yml`), as [📜 D18 MkDocs Material documentation site](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md).
- A site built and not published on a dry run or a run that is not a release, as [📌 REQ-T10-07 One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md).

## 📚 Features, use cases and business rules

- [📌 REQ-T11-02 Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md): "publish its documentation as a MkDocs Material site on GitHub Pages at each release".
- [📜 D18 MkDocs Material documentation site](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md): "The site is built by the release pipeline."
- [📌 REQ-T10-07 One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md): a real release tag publishes the channels and the site, a dry run publishes nothing.
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): no page of the site is generated from a file that holds a credential.

## 🏗️ Technical pages it builds on

- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the capability, "published as a MkDocs Material site on GitHub Pages at each release (D18)".
- [🛠️ Technical documentation](../../technical/README.md): the folder `docs/technical/`, one of the parts the site is built from.

## 🖥️ Screens touched

- ➖ No screen: the ticket configures a documentation site and its publication, and changes no front end.

## 📊 Budgets touched

- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): 0 automated accessibility violations on the documentation site, WCAG 2.2 level AA with a text alternative for every image (Proposed, NFR-ACC-07).
- [🎚️ Security](../../specs/05-non-functional/security.md#measure): no secret in the published site, the logs or the files (NFR-SEC-02).
- [🎚️ Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure): the logo, the fonts and the assets of the site are used under a licence recorded in the repository (Proposed, NFR-LIC-07).

## ☑️ Acceptance criteria

1. **Given** `mkdocs.yml`, **when** `mkdocs build --strict` runs, **then** it succeeds with no warning, no missing page and no broken internal link. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))
2. **Given** the built site, **when** it is opened, **then** it has a navigation with the user manual, the technical documentation and the guides, a search box and the logo, which is the placeholder until the owner provides it. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))
3. **Given** a test tag, **when** the release workflow runs, **then** it publishes the site to a test Pages target, and the page of the manual opens at its public address. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))
4. **Given** a release tag, **when** the release pipeline runs, **then** it builds the site and publishes it on GitHub Pages, and the manual page of the release opens at its public address. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md), [📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md))
5. **Given** a dry run or a branch that is not a release, **when** the pipeline runs, **then** the site is built and not published. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md), [📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md))
6. **Given** the built site, **when** it is opened, **then** it shows the version it documents, and the latest release has replaced the one before it. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))
7. **Given** the content of `docs/`, **when** the site is built, **then** `docs/specs/` is left out and no page is generated from a file that holds a credential. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md), [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))
8. **Given** the Mermaid diagrams of the pages, **when** the site is built, **then** they are rendered, not shown as text. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))
9. **Given** a pull request that changes `docs/` or `mkdocs.yml`, **when** CI runs, **then** `mkdocs build --strict` runs and a link check goes over the built site. ([📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))

## 🚫 Out of scope

- The chapters of the user manual, see [T9.08](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The technical documentation and the two guides, see [T9.09](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The README and the owner's logo, see [T9.11](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The release pipeline itself and the other channels, see [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The 1.0 release, with the published site showing 1.0, see [T9.12](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).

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
