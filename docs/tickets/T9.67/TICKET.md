# 🎫 T9.67: The published benchmark

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.67](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, with the benchmark among them
- **Epic:** [E9.9 Promotion](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the README's links to the user manual, the published benchmark and a promotional screencast rendered from a script

## 🔭 What it delivers

- The benchmark page of the documentation site, `docs/benchmark/index.md`, promotional in layout and true in every claim, as [REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) states, but its criterion 21.
- Its data file `docs/benchmark/benchmark.yaml` and its charts in `docs/benchmark/chart/`, with the tables and charts rendered from the data and from the head-to-head's result, as [REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) states.
- A section on where the other tools are a better fit, with every contender's facts sourced and dated, as [D64](../../specs/06-decisions/distribution/d64-promotion.md) decides.
- The check of the page in `tests/layout/documentation/benchmark/`, with its broken fixtures, as [REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) states.
- The claim check of `tests/e2e/benchmark/claim/` extended to every contender of the data file, as [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) criterion 4 states.
- The page in the navigation of `mkdocs.yml`, beside the head-to-head, as [REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T11-10: The published benchmark](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md): "publish a benchmark of itself against the other AI-agent harnesses and spec-driven tools as a page of the documentation site".
- [📌 REQ-T11-06: The head-to-head against BMAD and OpenSpec](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): "the claim check covers every contender that the published benchmark of REQ-T11-10 names (Proposed)".
- [📌 REQ-T11-02: Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md): the site "has a navigation with the user manual, the technical documentation, the guides, the benchmark of REQ-T11-10".
- [📜 D64: Promotion](../../specs/06-decisions/distribution/d64-promotion.md): "The published benchmark scores the engine as the version it documents, never as its roadmap".
- [📜 D46: Scope of v2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): rules out a claim of "beats" that no measure shows.

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): `docs/` holds `benchmark/`, and `mkdocs.yml` is at the root (T11).
- [📖 T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the published benchmark is part of the documentation capability, with the head-to-head, the exit test of 1.0.

## 🖥️ Screens touched

- ➖ No screen: the ticket writes a page of the documentation site and its checks, and changes no front end.

## 📊 Budgets touched

- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): automated accessibility violations on the documentation site: 0 (NFR-ACC-07: the charts have a text alternative and read on the light and dark themes).

## ☑️ Acceptance criteria

1. **Given** the repository, **when** it is read, **then** the benchmark is a page of the site with its source in `docs/benchmark/index.md`, listed in the navigation of `mkdocs.yml` beside the head-to-head, and `mkdocs build --strict` passes. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 1)
2. **Given** `docs/benchmark/benchmark.yaml`, **when** it is read, **then** it holds in kebab-case keys the page's date, the engine version scored, each contender with its version and sources, each criterion with its group and each cell with its score, words and sources; the matrix scores BMAD, OpenSpec, Spec Kit, GSD Core, Kiro, Superpowers, Claude Code, Codex, GitHub Copilot, Tessl and ECC; and the tables and charts are rendered from that file and the head-to-head's result. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 2)
3. **Given** the page, **when** it is read, **then** its sections are, in order: a header with the pitch, the date read, the version scored and three to five key figures; what Harness-Scaffold does best; the measured head-to-head; who is best for what; the matrix by group; tool by tool; where others are a better fit; the method; the sources; and a call to install. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 3)
4. **Given** "what Harness-Scaffold does best", **when** it is read, **then** each item names the capability, why it matters, the nearest contender with its source and the evidence in the released version; and every key figure and number of the prose comes from the data file or the head-to-head's result. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criteria 4 and 5)
5. **Given** the measured head-to-head, **when** the page is rendered, **then** a chart and a table show each contender's tokens, time, person's minutes, defects after the merge and ambiguities found, with their spread and versions; while the full run has not been made, the section says the result is pending and shows no score. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 6)
6. **Given** the charts, **when** they are shown, **then** each is an SVG rendered from the data into `docs/benchmark/chart/`, has a text alternative and the table it is drawn from, and reads on the site's light and dark themes. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 7)
7. **Given** the call to install, **when** it is read, **then** it shows the install command of the manual's install page and links the manual, its install page and the video of REQ-T11-09. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 8)
8. **Given** a cell of a contender, **when** it is read, **then** it names at least one public source, the date it was read and the contender's version; a vendor's claim is marked "(vendor)", and no fact read only through a search summary is used. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 9)
9. **Given** a cell of Harness-Scaffold, **when** it is scored, **then** it rests only on what the documented version holds, with its evidence linked; a capability not held is unscored and may appear under "Coming next" with its roadmap ticket; and a result resting on an agent's judgement is 🟡, as the method says. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criteria 10 and 11)
10. **Given** a row the head-to-head measures, **when** the page is rendered, **then** the engine's cell and each measured contender's cell take their value from the head-to-head's result, a changed result moves the rows, key figures and charts with no hand edit, and the method says how to reproduce it with the commands of `docs/head-to-head/`. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criteria 12 and 22)
11. **Given** a sentence of the form "the only tool read that...", **when** another contender has the same top score on that row, **then** the check fails. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 13)
12. **Given** the claim check, **when** it runs over the README and `docs/`, **then** it covers every contender the page names and finds no line saying the engine beats, outperforms or is better than a contender on a criterion the head-to-head does not show. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 14, [📌 REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) criterion 4)
13. **Given** the method section, **when** it is read, **then** it gives the groups and criteria, the legend of the scores and their order (✅ above 🔌 above 🟡 above ❌, while ❔ and ➖ are not compared), the stricter rule for the engine, the limits and who wrote the page: the project, with an AI assistant that also designs the engine. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 15)
14. **Given** every row on which a contender scores above the engine, **when** the page is rendered, **then** a line of "where others are a better fit" covers it, naming the need, the tools that fit it better and why, with their sources, grouped by need, in at most ten lines. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 16)
15. **Given** the page, its data and charts, **when** they are checked, **then** they link and name no untracked or ignored file, quote no private note, every relative link resolves, the text is plain British English with no em dash, and no personal data appears but the public names of the tools, their makers and the project's repository. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criteria 17 and 18)
16. **Given** the page, **when** it is shown, **then** it says the date its sources were read, the version of the engine it scores and each contender's version. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 19)
17. **Given** a pull request that changes `docs/benchmark/` or `docs/head-to-head/`, **when** CI runs, **then** the check of `tests/layout/documentation/benchmark/` fails if the data breaks its schema, a contender's cell has no source or date, a source is dated after the page, the rendered tables or charts differ from the data, a measured row differs from the head-to-head's result, or criterion 13, 14, 16 or 17 of REQ-T11-10 fails; each broken fixture fails exactly once. ([📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 20)

## 🚫 Out of scope

- The release check of REQ-T11-10 criterion 21 (page age, version released, sources answering) and the README's links, see [T9.69](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).
- The screencast, its GIF and its site page, see [T9.68](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32).
- Running the head-to-head again and publishing the site with 1.0.0, see [T9.70](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).

## 🧐 Assumptions

- REQ-T11-10 is proposed, waiting for the owner's confirmation; its Proposed paths, contender list, section order, score order and limits are kept as written.
- The full head-to-head has not been made (`docs/head-to-head/result.md` is a stand-in run): the measured section says the result is pending, and the measured rows show no score.
- The video of REQ-T11-09 does not exist before T9.68: the call to install names it as coming with the 1.0.0 release, with no link, so that the strict build passes, as D64 does for the README. No roadmap row says which ticket adds the link on this page.
- No release is published yet: the page scores only what is merged in the repository when it is built, and states the version the repository declares; T9.70 and the release check of T9.69 bring it up to date.
- The contenders' facts are read from their public sources at the time of the build; a fact with no public source is not stated, and the private planning benchmark is neither linked nor quoted.
- The ticket's areas name no CI workflow: the check of criterion 17 is taken to run with the existing test jobs of CI, and a change to a workflow is added only if the plan shows they do not reach it.
