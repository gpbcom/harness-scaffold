<p align="center">
  <h1 align="center">🎬 <code>packaging/demo/</code></h1>
</p>

<p align="center">
  <img alt="VHS 0.10.0" src="https://img.shields.io/badge/render-VHS%200.10.0-FF5F87">
  <img alt="ffmpeg 7.0.2" src="https://img.shields.io/badge/video-ffmpeg%207.0.2-007808?logo=ffmpeg&logoColor=white">
  <img alt="Playwright" src="https://img.shields.io/badge/cards-Playwright-2EAD33?logo=playwright&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The screencast of Harness-Scaffold</b> is <b>rendered from a script</b>: one storyboard holds every scene, its
  caption and its command, and a bash script turns it into the video, the animated GIF and the captions. Nothing is
  recorded by hand, so the film shows what the engine does today.
</p>

> [!NOTE]
> **Status:** the storyboard, the tape, the captions and the title cards are written, and
> [`render.sh`](render.sh) renders the two cuts in [`demo.yml`](../../.github/workflows/demo.yml) on every pull request
> that changes them. The GIF and the text record are committed to [`assets/demo/`](../../assets/demo/README.md) by
> `render.sh --update`. The MP4 is kept as a CI artefact only. The film is the promotional screencast of
> [REQ-T11-09](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the sources of the screencast of Harness-Scaffold, the promotion the project makes of itself
([D64](../../docs/specs/06-decisions/distribution/d64-promotion.md)). The film shows the engine
in a terminal, with captions and two title cards, and it links each scene to the chapter of the user manual that
describes it ([REQ-T11-03](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md)).

| Delivers | Specification |
| --- | --- |
| A promotional screencast rendered from a script, with its captions and its poster | [REQ-T11-09](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) |
| The promotion of the project | [D64](../../docs/specs/06-decisions/distribution/d64-promotion.md) |
| The logo of the title cards, the owner's ([`assets/`](../../assets/README.md)) | [D23](../../docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) |
| No credential in the sample project or in the record | [REQ-T08-03](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |
| The packaging folder and where this one sits in it ([`packaging/`](../README.md)) | [The repository layout](../../docs/specs/03-technical/repository-layout.md) |

## 💼 Business logic

- **A film that shows only what ships.** Every command of the film is run by the engine in a sample project, and its
  output is the text record. A scene whose output changes fails the check until the script is updated, so the film
  never shows a command the engine does not have.
- **One script, one source of truth.** The storyboard ([`storyboard.yaml`](storyboard.yaml)) holds the order of the
  scenes, their captions and their durations. The tape, the captions and the cards are generated from it or checked
  against it, so a change is made once.
- **Readable for everyone.** The captions are committed beside the film, the terminal text is large, and each colour
  pair meets the contrast the check enforces.
- **Nothing secret is shown.** The sample project runs with its own environment file, which is deleted at the end of
  the run, and the text record is scanned for credentials before it is committed.

## ⚙️ How it works

The render is one bash script, [`render.sh`](render.sh), run by [`demo.yml`](../../.github/workflows/demo.yml) and by
hand. It is bash so that no Python of `packaging/` starts a process
([REQ-T01-10](../../docs/specs/03-technical/t01-engine-core/README.md)).

```mermaid
flowchart TD
    story[storyboard.yaml] --> record[record: pytest tests/layout/documentation/demo/record]
    story --> cards[cards: Playwright screenshots of card/*.svg]
    record --> sample[sample project and sample.env]
    record --> text[hscaffold-demo.txt, the text record]
    sample --> vhs[VHS runs hscaffold-demo.tape in the sample]
    vhs --> terminal[terminal.mp4]
    cards --> ffmpeg[ffmpeg: cards and terminal cut, captions burnt in]
    terminal --> ffmpeg
    ffmpeg --> mp4[hscaffold-demo.mp4]
    mp4 --> gif[ffmpeg: short cut, palette, hscaffold-demo.gif]
    gif --> probe[probe: pytest tests/layout/documentation/demo/probe/test_render.py]
    text --> diff{same as assets/demo/?}
    diff -->|no, without --update| fail[render fails]
```

1. **The record.** The record test writes the text record and the sample project. It fails when the record differs
   from the committed one, unless `--update` is given, and the check of the record is then the only failure passed.
2. **The storyboard's values.** A small Python command reads [`storyboard.yaml`](storyboard.yaml) through the
   `Storyboard` model of the tests and prints the sizes, the durations, one line per scene and the caption style of
   libass. The script reads no other value.
3. **The cards.** Each title card of [`card/`](card/) is screenshot by Playwright at the frame size. The first one is
   the poster.
4. **The terminal.** The sample is created again, the tools `vhs`, `ttyd`, `ffmpeg` and `ffprobe` are linked alone
   into a folder on the `PATH` of the recording, and VHS runs [`hscaffold-demo.tape`](hscaffold-demo.tape) in the
   sample's `demo-project` folder. The recording runs in the manual sandbox's environment, which `sample.env` exports
   (the caller's variables, minus those the sandbox drops, plus its fixed overrides), and `env -i` starts it with no
   other variable.
5. **The main cut.** ffmpeg puts each card for its duration, cuts each run of terminal scenes from the recording, joins
   them and burns in the captions of [`hscaffold-demo.vtt`](hscaffold-demo.vtt). It writes an H.264 MP4 at the
   frame rate of the storyboard.
6. **The short cut.** ffmpeg takes the span of the storyboard's short cut, at 10 frames a second, with a palette, and
   writes the GIF.
7. **The probe.** The render test of the probe checks the two cuts. Then, with `--update`, the GIF and the text record
   are copied to [`assets/demo/`](../../assets/demo/README.md).

The tape and the captions are written from the storyboard by `RecordingTape` and `CaptionTrack`, and the tape says so
at its top. Edit the storyboard, not them.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
demo/
├── README.md                # This page
├── storyboard.yaml          # The script: the scenes, their captions, commands and durations, the style
├── hscaffold-demo.tape      # The VHS tape of the terminal scenes, generated from the storyboard
├── hscaffold-demo.vtt       # The captions, generated from the storyboard, also copied to docs/demo/
├── render.sh                # Renders the screencast: the record, the cards, VHS, ffmpeg, the GIF and the probe
└── card/
    ├── opening.svg          # The opening title card, whose frame is the poster
    └── closing.svg          # The closing title card
```

## 🚀 Usage

Render the screencast, from the root of the repository, with the tools of [`demo.yml`](../../.github/workflows/demo.yml)
installed:

```bash
bash packaging/demo/render.sh
```

The outputs go to `build/demo/`, or to the folder `HSCAFFOLD_DEMO_RENDER` names. They are:

| Output | Committed | Where it goes |
| --- | --- | --- |
| `hscaffold-demo.gif`, the short cut | Yes, with `--update` | [`assets/demo/`](../../assets/demo/README.md), not shown in the root README yet: T9.69 will show it there |
| `hscaffold-demo.txt`, the text record of the terminal scenes | Yes, with `--update` | [`assets/demo/`](../../assets/demo/README.md), compared at each render |
| `hscaffold-demo.mp4`, the main cut | No | The CI artefact `screencast`, kept for seven days |
| `poster.png`, the first title card | No | The CI artefact `screencast` |

To write the committed files again after a change to the scenes, run `bash packaging/demo/render.sh --update`, then
review the diff of the text record before committing it.

The tools and their pinned versions are in [`demo.yml`](../../.github/workflows/demo.yml): VHS 0.10.0 with ttyd 1.7.7,
the static ffmpeg and ffprobe 7.0.2, and the JetBrains Mono font 2.304 under the OFL-1.1 licence. Each download is
checked against its SHA-256 digest before it is installed. `render.sh` needs `uv`, Playwright's Chromium, and those
four tools on the `PATH`, and it stops at once when one is missing.

## ✅ Testing

The checks of the screencast are in [`tests/layout/documentation/demo/`](../../tests/layout/documentation/demo/README.md).
They read this folder, the committed files of `assets/demo/` and `docs/demo/`, and the manual:

- the storyboard and its scenes, with their captions, commands and durations;
- the tape, the captions and the cards, each generated from the storyboard or checked against it;
- the contrast of each colour pair and the size of the text;
- the text record, against the committed one, and its scan for credentials;
- the probe of the two cuts, once rendered.

```bash
uv run pytest tests/layout/documentation/demo -n 2
```

## 📖 Related documentation

- [REQ-T11-09, a promotional screencast rendered from a script](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).
- [D64, promotion](../../docs/specs/06-decisions/distribution/d64-promotion.md) and
  [D23, the logo is provided by the owner](../../docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md).
- [REQ-T11-03, the user manual](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md),
  whose chapters each scene links to.
- The site page of the screencast, [`docs/demo/`](../../docs/demo/index.md).
- [The repository layout](../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../README.md">packaging</a> in <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
