🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-10 The published benchmark

# 📌 REQ-T11-10 The published benchmark

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must publish a benchmark of itself against the other AI-agent harnesses and spec-driven tools as a page
of the documentation site, with its source in `docs/`, promotional in tone and layout but true in every claim: each
contender's fact carries its public source and the date it was read, the method is published, the engine is scored as
the version the page documents, its measured figures are those of the head-to-head
([REQ-T11-06](req-t11-06-the-head-to-head-against-bmad-and-openspec.md)), and a short, fair section says where other
tools are a better fit.

## 💭 Why

The owner asked on 2026-12-29 for the benchmark to be published, linked from the README and promotional
([D64](../../../06-decisions/distribution/d64-promotion.md)). A reader who finds one unsupported claim distrusts the
rest, and [D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md) rules out a claim of "beats" that
no measure shows. The project's planning benchmark scores the engine as its roadmap promises and cites private notes, so
it cannot be published as it is: the page re-scores the engine on what its released version holds, and leads with that.

## ☑️ Acceptance criteria

**Where it lives**

1. Given the repository, when it is read, then the benchmark is a page of the site with its source in `docs/` (Proposed:
   `docs/benchmark/index.md`, published at `https://gpbcom.github.io/harness-scaffold/benchmark/`), listed in the
   navigation of `mkdocs.yml` beside the head-to-head ([REQ-T11-02](req-t11-02-documentation-site-published-at-each-release.md)).
2. Given the page's facts, when they are read, then they are data in one file beside the page (Proposed:
   `docs/benchmark/benchmark.yaml`, kebab-case keys as [D38](../../../06-decisions/technical/d38-kebab-case-data-names.md)
   asks): the page's date, the engine version scored, each contender with its version and its sources, each criterion
   with its group, and each cell with its score, its words and its sources. The page's tables and charts are rendered
   from that file and from the head-to-head's result, and its prose is written by hand. Every contender of the file is
   scored in the matrix on every criterion the head-to-head does not measure, as the owner asked on 2026-12-30: BMAD and
   OpenSpec, those of the head-to-head, and each tool of "tool by tool". The matrix shows the tools as rows and the
   criteria as columns, so that it reads with that many tools.

**Promotional layout**

3. Given the page, when it is read, then its sections are, in this order (Proposed): a header with the pitch, the date
   read, the version scored and three to five key figures; what Harness-Scaffold does best; the measured head-to-head;
   who is best for what; the matrix by group; tool by tool; where others are a better fit; the method; the sources; and
   a call to install.
4. Given "what Harness-Scaffold does best", when it is read, then each item names the capability, why it matters, the
   nearest contender with its source, and the evidence in the released version: a chapter of the user manual, a page of
   the technical documentation or a row of the head-to-head.
5. Given the key figures and every number of the prose, when they are checked, then each comes from the data file or the
   head-to-head's result, and none is typed by hand.
6. Given the measured head-to-head, when the page is rendered, then a chart and a table show, for each contender, the
   measures of the head-to-head (tokens, time, the person's minutes, defects after the merge, ambiguities found) with
   their spread and the versions run, and when the full run has not been made, the section says the result is pending
   and shows no score.
7. Given the charts (Proposed: SVG files rendered from the data into `docs/benchmark/chart/`), when they are shown, then
   each has a text alternative and the table it is drawn from, and reads on the site's light and dark themes
   ([NFR-ACC-07](../../../05-non-functional/accessibility.md)).
8. Given the call to install, when it is read, then it shows the install command of the manual's install page and links
   the manual, its install page and the video of [REQ-T11-09](req-t11-09-a-promotional-screencast-rendered-from-a-script.md).

**Every claim true and sourced**

9. Given a cell of a contender, when it is read, then it names at least one public source (an address) and the date it
   was read, and the contender's version; a vendor's claim is marked "(vendor)", and a fact read only through a search
   summary is not used (Proposed).
10. Given a cell of Harness-Scaffold, when it is scored, then it rests only on what the version the page documents
    holds, with its evidence linked as in criterion 4; a capability that version does not hold is not scored, and may
    appear under "Coming next" with its roadmap ticket and no score.
11. Given a cell whose result rests on an agent's judgement, when Harness-Scaffold is scored, then it is 🟡 however
    complete it is, the stricter rule of the planning benchmark kept, and the method says so.
12. Given a row the head-to-head measures, when the page is rendered, then the engine's cell and each measured
    contender's cell take their value from the head-to-head's result, and the method says how to reproduce it (the
    commands of `docs/head-to-head/`).
13. Given a sentence of the form "the only tool read that...", when the page is checked, then the data shows no other
    contender with the same top score on that row; otherwise the check fails.
14. Given the claim check of [REQ-T11-06](req-t11-06-the-head-to-head-against-bmad-and-openspec.md), when it runs, then
    it covers every contender the page names, not only BMAD and OpenSpec, and finds no line that says the engine beats,
    outperforms or is better than a contender on a criterion the head-to-head does not show.
15. Given the method section, when it is read, then it gives the groups and criteria, the legend of the scores and their
    order (Proposed: ✅ above 🔌 above 🟡 above ❌, while ❔ and ➖ are not compared), the stricter rule for the engine, the
    limits (the contenders are read from their sources and not run, except where the head-to-head runs them), and who
    wrote the page: the project,
    with an AI assistant that also designs the engine, so the reader checks the sources.

**Where others are a better fit**

16. Given the data, when the page is rendered, then every row on which a contender scores above the engine is covered by
    a line of "where others are a better fit", which names the need, the tools that fit it better and why, with their
    sources; the section is grouped by need (Proposed: at most fifteen lines) and in the same tone as the rest.

**Nothing private**

17. Given the page, its data and its charts, when they are checked, then they link no file that Git does not track or
    that `.gitignore` ignores, name no such path, and quote no private note; every relative link resolves.
18. Given the page, when it is read, then it uses plain British English, short sentences and no em dash, and holds no
    personal data but the public names of the tools, their makers and the project's repository.

**Kept current**

19. Given the page, when it is shown, then it says the date its sources were read and the version of the engine it
    scores, and each contender's version.
20. Given a pull request that changes `docs/benchmark/` or `docs/head-to-head/`, when CI runs, then a check (Proposed:
    `tests/layout/documentation/benchmark/`) fails if the data file breaks its schema, a contender's cell has no source
    or no date, a source's date is after the page's date, the rendered tables or charts differ from the data, a measured
    row differs from the head-to-head's result, or one of criteria 13, 14, 16 and 17 fails.
21. Given a release, when the release pipeline of [REQ-T10-07](../../t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
    runs, then it stops before publishing if the page's date is more than 90 days before the release (Proposed), if the
    version it scores is not the version released, or if a source does not answer after three tries, and names each.
22. Given the head-to-head run again for a release ([D65](../../../06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)),
    when its result changes, then the measured rows, the key figures and the charts follow it with no hand edit.

## 📊 Measure

Contender cells without a source or a date: 0. Engine cells without evidence in the released version: 0. Numbers not
drawn from the data or the head-to-head: 0. Claims the claim check finds: 0. Rows where a contender scores higher and
that "where others are a better fit" does not cover: 0. Links to untracked or ignored files: 0. Age of the sources at
release: 90 days at most (Proposed).

## 🚦 Priority

Must, published with the 1.0.0 release ([D65](../../../06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)).

## 🔗 Capabilities served

[T11 Documentation](../README.md) is the capability, with the head-to-head of
[REQ-T11-06](req-t11-06-the-head-to-head-against-bmad-and-openspec.md) as its measured part. It serves the visitor who
chooses a tool, the [team lead](../../../01-users/personas/u01-team-lead.md) and the
[platform engineer](../../../01-users/personas/u04-platform-engineer.md) first, and is linked from the README
([REQ-T11-08](req-t11-08-the-readme-links-the-user-manual.md)).

## 🧪 Tests

- The check of criterion 20, on every pull request that changes `docs/benchmark/` or `docs/head-to-head/`, with broken
  fixtures for each failure it names: a cell with no source, a source dated after the page, a stale chart, a measured
  row that differs, an "only" claim another contender shares, a link to an ignored file.
- The claim check of [REQ-T11-06](req-t11-06-the-head-to-head-against-bmad-and-openspec.md), extended to every
  contender of the data file, run over the README and `docs/`.
- `mkdocs build --strict` with the page in the navigation, and the site's accessibility check
  ([NFR-ACC-07](../../../05-non-functional/accessibility.md)).
- The release checks of criterion 21 in the release dry run, on a test tag; the source check reaches the network, so it
  runs in the release pipeline only, never on a pull request.
- On Linux in CI, since the checks read files only.

## ❓ Open questions

None.

---

⬅️ [REQ-T11-09 A promotional screencast rendered from a script](req-t11-09-a-promotional-screencast-rendered-from-a-script.md) · ⬆️ [Up](README.md)
