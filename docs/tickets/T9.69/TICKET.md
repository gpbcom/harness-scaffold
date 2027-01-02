# 🎫 T9.69: The README links the manual, the benchmark and the screencast

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.69](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S33](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33), no fixed dates (sprints are ordering groups): the convention rules of the agent calls and the runnables, and the README's links with the release steps of promotion
- **Epic:** [E9.9 Promotion](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the README's links to the user manual, the published benchmark and a promotional screencast rendered from a script

## 🔭 What it delivers

- The links of the root `README.md` to the user manual, the published benchmark and the screencast, with the screencast's GIF in its header, as [REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) states.
- The link from the site's home page, `docs/index.md`, to the demo page, as [REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 20 states.
- The release step that renders the video from the release commit, attaches it to the GitHub release and puts it in the site, as [REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 19 states.
- The benchmark's release check, as [REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 21 states.
- The check after publication of the README's absolute links, as [REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criterion 8 states.
- The tests of the README, the site and the release in `tests/layout/documentation/readme/`, `tests/layout/documentation/site/` and `tests/ci/release/`, as [REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) (Tests) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T11-08: The README links the user manual](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md): "The root `README.md` must link the user manual, the published benchmark and the promotional video".
- [📌 REQ-T11-01: README in the shape of the source project's](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md): the header and the Documentation section "hold the links to the user manual, the video and the benchmark, and the GIF of the video".
- [📌 REQ-T11-09: A promotional screencast rendered from a script](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md): the release pipeline "renders the video from the release commit, attaches the MP4 and the GIF to the GitHub release".
- [📌 REQ-T11-10: The published benchmark](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md): the release pipeline "stops before publishing if the page's date is more than 90 days before the release".
- [📌 REQ-T11-06: The head-to-head against BMAD and OpenSpec](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): its claim check, which REQ-T11-08 criterion 9 says "finds nothing in the README".
- [📌 REQ-T10-07: One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md): "a dry run that builds everything and publishes nothing, and with a failure at any step stopping the pipeline before anything is published".
- [📜 D64: Promotion](../../specs/06-decisions/distribution/d64-promotion.md): "a README that links the user manual, the benchmark and the video".
- [📜 D65: The first published release is 1.0.0, with every P9 epic](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md): until the release, the links to the site "are marked as coming with that release" (D64, Consequences).

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): `.github/workflows/` holds the release pipeline (T10).
- [📖 T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the README, the site and the promotion are part of the documentation capability.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the README, the site's home page, tests and the release pipeline, and no front end.

## 📊 Budgets touched

- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): NFR-ACC-07: the documentation site, its home page included, meets WCAG 2.2 level AA, with a text alternative for every image.

## ☑️ Acceptance criteria

1. **Given** the centred header of the README, **when** it is read, **then** after the pitch and before the status callout it holds one centred line of links to the user manual, the video and the benchmark. ([📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criterion 1)
2. **Given** the header, **when** it is read, **then** it shows the GIF `assets/demo/hscaffold-demo.gif` with a text alternative that says what it shows, and the GIF links to the full video's page on the site. ([📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criterion 2, [📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 21)
3. **Given** the Documentation section, **when** it is read, **then** it links the manual's `docs/manual/index.md` and its site page, the benchmark's Markdown source and its site page, and the video's site page and the MP4 of the latest release. ([📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criteria 3 and 4)
4. **Given** a link to the site or to a release that is not published yet, **when** the README is read, **then** the link is marked as coming with the 1.0.0 release. ([📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criterion 5)
5. **Given** the Quick start, **when** its first run ends, **then** a line points to the manual for the next step. ([📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criterion 6)
6. **Given** the new README, **when** the README check runs, **then** it prints nothing: no section is added or moved, and every relative link of the new lines resolves. ([📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criterion 7, [📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) criterion 6)
7. **Given** the lines added, **when** they are read and the claim check runs, **then** they make no claim of beating a contender and use plain British English, short sentences and no em dash. ([📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criteria 9 and 10, [📌 REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
8. **Given** the published site and release, **when** the release pipeline has published them, **then** each absolute link of criteria 1 to 3 answers with a success status, and a failure names the link. ([📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md) criterion 8)
9. **Given** the built site, **when** its home page is read, **then** it links the demo page `docs/demo/index.md`. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 20)
10. **Given** a release, **when** the release pipeline runs, **then** it renders the video from the release commit, attaches the MP4 and the GIF to the GitHub release, and puts the MP4 and its captions in the site before the site is built. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 19)
11. **Given** a release, **when** the benchmark page's date is more than 90 days before it, the version it scores is not the version released, or a source does not answer after three tries, **then** the pipeline stops before publishing and names each. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 21)
12. **Given** a release dry run on a test tag, **when** it runs, **then** it renders the video, runs the benchmark check, stops on a page dated more than 90 days before the release, and publishes nothing. ([T9.69](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33), done when; [📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md) criterion 4)

## 🚫 Out of scope

- The benchmark page, its data and its check on pull requests, see [T9.67](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The video's sources, render, GIF, demo page and render job, see [T9.68](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32).
- Publishing 1.0.0, see [T9.70](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s35).

## 🧐 Assumptions

- REQ-T11-08, REQ-T11-09 and REQ-T11-10 are proposed, waiting for the owner's confirmation; their Proposed values (the header's link line, paths, site and release addresses, the Quick start's target chapter F1, the 90 days, three tries, the link check after publication) are kept as written.
- The link from the site's home page to the demo page (REQ-T11-09 criterion 20) is taken by this ticket: the roadmap row of T9.68 lists criterion 20, but only T9.69's areas name `docs/index.md`.
- The link check after publication (REQ-T11-08 criterion 8) is taken to be part of this ticket, since the roadmap row names REQ-T11-08 as a whole and `release.yml` is in its areas.
- No release is published by this ticket: the release steps are proven by a dry run, and the check of the published links runs only at a real release.
