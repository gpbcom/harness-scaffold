🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 📦 [Distribution and documentation](README.md) › 📜 D64 Promotion

# 📜 D64 Promotion

**Status:** ✅ decided by the owner on 2026-12-29

## 🗺️ Context

The README, the user manual, the documentation site and the head-to-head exist
([REQ-T11-01](../../03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) to
[REQ-T11-06](../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)),
but nothing shows a visitor what the tool does before they install it. The README does not link the manual, and the
benchmark of the contenders, which the project keeps for its own planning, is not published. On 2026-12-29 the owner
asked for three things: a link to the user manual in the root README, a professional promotional video on GitHub that
shows how to use Harness-Scaffold and what it can do, and the benchmark published and linked from the README, in a
promotional form.

A promotional page can still say nothing false. [D46](../vision/d46-scope-of-v2-and-the-head-to-head.md) rules out a
claim of "beats" that the head-to-head does not show, and
[REQ-T11-01](../../03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)
(criterion 5) rules out a count, a command or a version that is not the real one. Agents can write a script and render
a recording, but they cannot film a person or record a voice.

## ⚖️ Options

| Part | Option | Trade-off |
|---|---|---|
| Video | **A scripted screencast: a storyboard, title cards, narration-free captions, the manual's commands run in a sample project and recorded from a script** | Professional and rendered again whenever the commands change, by a ticket or CI. No voice and no face |
| Video | A filmed video with a voice-over | Warmer, but agents cannot make it, and it goes out of date at the next change of a command |
| Video | No video, screenshots only | Nothing to maintain, but nothing shows the tool at work |
| Benchmark | **A page of the documentation site, promotional in layout, every claim sourced and dated, the engine's measured figures taken from the head-to-head** | Persuasive and defensible. It needs a check that keeps it true |
| Benchmark | Publish the head-to-head result only | Already true, but it compares two contenders and reads as a test report |
| Benchmark | Publish the project's planning benchmark as it is | Complete, but it scores promises as delivered and names private files |
| README | **Links to the manual, the benchmark and the video inside the sections REQ-T11-01 keeps** | The README check and its shape stay as they are |
| README | A new section for the demo | More room, but a change to the shape of REQ-T11-01 |

## 🔑 Choice

Harness-Scaffold is promoted by a scripted screencast rendered from the manual's tested commands
([REQ-T11-09](../../03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md)),
a published benchmark on the documentation site, promotional in layout and true in every claim
([REQ-T11-10](../../03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md)), and a README
that links the user manual, the benchmark and the video
([REQ-T11-08](../../03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md)).

## 🖋️ Decided by

The owner, on 2026-12-29: the request for the three parts, and the scripted screencast chosen among the options
offered for the video. How each part is built and kept true is proposed by Claude and marked "(Proposed)" in its
requirement.

## 🌱 Consequences

- The video shows only real output: every command it runs is a command of a `console` block of `docs/manual/`, run in
  the manual's sample project, so a change of a command or of its output fails a check until the video is rendered
  again (Proposed).
- Since [D70](../product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md) (2027-01-02), the main cut shows
  every command and group with its own menu and runs in colour, in chapters that follow the manual, while the text
  record CI compares stays plain; the README's GIF stays a short teaser (T9.81).
- The published benchmark scores the engine as the version it documents, never as its roadmap: a capability the
  release does not hold is not scored. Every fact about a contender carries its public source and the date it was read.
- No published page names or links a file that is not tracked by the repository, and the claim check of
  [REQ-T11-06](../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)
  covers every contender the benchmark names (Proposed).
- The benchmark keeps a short, fair section of where other tools are a better fit.
- The video and the benchmark are first published with the 1.0.0 release
  ([D65](d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)). Until then, the README marks their links on
  the site as coming with that release, as it does for the install channels.
- It rules out a filmed video, a narrated one, and a promotional claim that no source or measure supports.

## 🔗 Related

[D18 MkDocs Material documentation site](d18-mkdocs-material-site.md),
[D23 The logo is provided by the owner](d23-logo-provided-by-the-owner.md),
[D31 Repository description and topics, battle tested on the source project](d31-repository-description-and-topics.md),
[D46](../vision/d46-scope-of-v2-and-the-head-to-head.md),
[D65 The first published release is 1.0.0, with every P9 epic](d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md),
[T11 Documentation](../../03-technical/t11-documentation/README.md)

---

⬅️ [D51 The repository goes public once P5 is done](d51-the-repository-goes-public-once-p5-is-done.md) · ⬆️ [Up](README.md) · ➡️ [D65 The first published release is 1.0.0, with every P9 epic](d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)
