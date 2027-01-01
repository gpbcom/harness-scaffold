🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-08 The README links the user manual

# 📌 REQ-T11-08 The README links the user manual

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

The root `README.md` must link the user manual, the published benchmark and the promotional video, and show the short
cut of the video that plays on GitHub, inside the sections that
[REQ-T11-01](req-t11-01-readme-in-the-shape-of-simpleerp-s.md) keeps and without changing their order.

## 💭 Why

The owner asked on 2026-12-29 for a link to the user manual in the root README, and for the video and the benchmark to
be reached from it ([D64](../../../06-decisions/distribution/d64-promotion.md)). Today the README says the manual "comes
with the site" and links neither its Markdown nor its page. A visitor decides in the first screen whether to read on,
so the links and the short cut go in the header, and the Documentation section repeats them for the reader who looks
there.

## ☑️ Acceptance criteria

1. Given the centred header of the README, when it is read, then it holds, after the pitch of
   [D31](../../../06-decisions/distribution/d31-repository-description-and-topics.md) and before the status callout, one
   centred line of links: the user manual, the video and the benchmark (Proposed: `📖 User manual · 🎬 Watch the demo ·
   📊 Benchmark`).
2. Given the header, when it is read, then it shows the GIF of
   [REQ-T11-09](req-t11-09-a-promotional-screencast-rendered-from-a-script.md) from `assets/demo/` (Proposed path
   `assets/demo/hscaffold-demo.gif`), with a text alternative that says what it shows, and the GIF is a link to the
   video's page: its Markdown in the repository, `docs/demo/index.md`, until the 1.0.0 release is published, then its
   page on the site (criterion 11).
3. Given the Documentation section, when it is read, then the user manual has its Markdown in the repository,
   `docs/manual/index.md`, and its page on the site, `https://gpbcom.github.io/harness-scaffold/manual/`.
4. Given the Documentation section, when it is read, then the benchmark has two links: its Markdown source of
   [REQ-T11-10](req-t11-10-the-published-benchmark.md) and its page on the site (Proposed:
   `https://gpbcom.github.io/harness-scaffold/benchmark/`); and the video has its page on the site and the MP4 of the
   latest release (Proposed:
   `https://github.com/gpbcom/harness-scaffold/releases/latest/download/hscaffold-demo.mp4`).
5. Given an address on the site or of a release, when the site or the release is not published yet, then the README
   writes it as text, never as a link, marked as coming with the 1.0.0 release
   ([D65](../../../06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)), as the
   install channels are, and the link to the Markdown in the repository carries the reader until then: no link of the
   README leads to a page that does not answer yet.
6. Given the Quick start, when its first run ends, then a line points to the manual for the next step (Proposed: to the
   chapter of [F1 Project setup](../../../02-functional/f01-project-setup/README.md)).
7. Given the README check of [REQ-T11-01](req-t11-01-readme-in-the-shape-of-simpleerp-s.md) (criterion 6), when it
   runs, then it still prints nothing: no section is added, none moves, and every relative link of the new lines
   resolves.
8. Given the published site and the release, when the release pipeline has published them, then each absolute link of
   criteria 1 to 4 answers with a success status, and a failure names the link (Proposed: a step after publication in
   [REQ-T10-07](../../t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).
9. Given the lines added, when they are read, then they make no claim of beating a contender: the claim check of
   [REQ-T11-06](req-t11-06-the-head-to-head-against-bmad-and-openspec.md) finds nothing in the README.
10. Given the lines added, when they are read, then they use plain British English, short sentences and no em dash.
11. Given the 1.0.0 release, when it is published ([T9.70](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)),
    then the release commit turns the addresses of criteria 2 to 4 into links, the GIF links the video's page on the
    site, the marks "coming with the 1.0.0 release" go, and the tests of the README follow, so that the check of
    criterion 8 reads those links.

## 📊 Measure

Links and addresses of criteria 1 to 4 present: 9 of 9 (the header's three, the manual's two, the benchmark's two, the
video's two). Links of the README to a page not published yet: 0.
README check: 0 findings. Relative links that do not resolve: 0. Absolute links failing after the release: 0.

## 🚦 Priority

Must, before the 1.0.0 release ([D65](../../../06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)).

## 🔗 Capabilities served

[T11 Documentation](../README.md) is the capability. It serves every reader of the repository, the
[platform engineer](../../../01-users/personas/u04-platform-engineer.md) and the
[developer](../../../01-users/personas/u02-developer.md) first, by leading them to the
[user manual](req-t11-03-user-manual.md), the [video](req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and
the [benchmark](req-t11-10-the-published-benchmark.md).

## 🧪 Tests

- Tests of the README in `tests/layout/documentation/readme/`: the header holds the line of links and the GIF with its
  text alternative and its link; the Documentation section holds the repository link and the site address of the
  manual and of the benchmark, and the two addresses of the video; until the release, no link of the README targets the
  site or a release, and each such address is marked as coming; the file of each relative link exists.
- The README check of [REQ-T11-01](req-t11-01-readme-in-the-shape-of-simpleerp-s.md) and the claim check of
  [REQ-T11-06](req-t11-06-the-head-to-head-against-bmad-and-openspec.md), unchanged, on the new README.
- The link check of the release pipeline after publication, on a test tag first (Proposed).
- On Linux in CI, since the tests read files only.

## ❓ Open questions

None.

---

⬅️ [REQ-T11-07 A replay suite and a plain-session baseline](req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T11-09 A promotional screencast rendered from a script](req-t11-09-a-promotional-screencast-rendered-from-a-script.md)
