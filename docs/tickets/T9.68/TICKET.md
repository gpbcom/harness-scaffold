# 🎫 T9.68: The promotional screencast and its render

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.68](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32), no fixed dates (sprints are ordering groups): the project-management adapters as coroutines, and the promotional screencast once the commands are final
- **Epic:** [E9.9 Promotion](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the README's links to the user manual, the published benchmark and a promotional screencast rendered from a script

## 🔭 What it delivers

- The sources of the video in `packaging/demo/`: the storyboard, the recording script, the captions as WebVTT and the title cards, as [REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criteria 1 and 2 state.
- The render: the main cut in MP4, the short cut in GIF, a poster image and the text record, with the GIF and its text record committed in `assets/demo/`, as [REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criteria 3, 10, 11 and 21 state.
- The site page of the demo in `docs/demo/`, listed through `mkdocs.yml`, as [REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 20 states.
- The render job in `.github/workflows/demo.yml`, as [REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 4 states.
- The checks in `tests/layout/documentation/demo/` that every command shown is a command of the manual and its output the manual's, as [REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criteria 5 to 9 state.

## 📚 Features, use cases and business rules

- [📌 REQ-T11-09: A promotional screencast rendered from a script](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md): "a professional promotional screencast, rendered from a script by a ticket or CI and never filmed".
- [📌 REQ-T11-03: User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md): "every command shown is run by a test", the commands the screencast takes.
- [📌 REQ-T11-08: The README links the user manual](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md): the README shows "the short cut of the video that plays on GitHub", the GIF this ticket renders.
- [📌 REQ-T11-02: Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md): the site has a navigation with "the demo of REQ-T11-09".
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): "No credential may be written to `harness.yaml`, to any other file the tool writes", the patterns the scan of the text record and the recording script uses.
- [📜 D64: Promotion](../../specs/06-decisions/distribution/d64-promotion.md): "The video shows only real output: every command it runs is a command of a `console` block of `docs/manual/`".
- [📜 D23: The logo is provided by the owner](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md): the title cards carry the logo and its tagline.
- [📜 D65: The first published release is 1.0.0, with every P9 epic](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md): the screencast is a Must before the 1.0.0 release.

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): `packaging/` holds `demo/`, the screencast's sources, `docs/` holds `demo/`, and `assets/` holds `demo/`, the screencast's GIF.
- [📖 T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the screencast is part of the documentation capability.

## 🖥️ Screens touched

- ➖ No screen: the ticket renders a video, writes a page of the documentation site, a CI job and checks, and changes no front end.

## 📊 Budgets touched

- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): NFR-ACC-07: the text of every caption and card has a contrast of at least 4.5 to 1, and the documentation site, the demo page included, meets WCAG 2.2 level AA with a text alternative for every image.

## ☑️ Acceptance criteria

1. **Given** the sources in `packaging/demo/`, **when** they are read, **then** they hold the storyboard (each scene in order with its kind, duration, caption, command and manual chapter), the recording script, the captions as WebVTT and the title cards drawn from `assets/logo.svg` and `assets/logo-mark.svg`. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 1)
2. **Given** the recording script, **when** it is rendered, **then** a terminal recorder driven by a script renders it with no person at the keyboard, with the recorder, `ffmpeg` and the font pinned by version in the render job. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 2)
3. **Given** a render, **when** it ends, **then** it has written the MP4 main cut, the GIF short cut, a poster image (the first title card) and the text record of every screen shown, and the same sources give the same text record twice. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 3)
4. **Given** a pull request that changes the video's sources, `docs/manual/`, `assets/logo.svg` or the engine's command line, **when** CI runs, **then** a Linux job renders the text record, compares it with the committed one and renders the two cuts as artefacts of the run. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 4)
5. **Given** the recording script, **when** it is checked, **then** every command typed in a shown part is, character for character, a `$ hscaffold` command of a `console` block of `docs/manual/`, and the unseen part only prepares the sample project the way the manual's sandbox does. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 5)
6. **Given** the recording, **when** it runs, **then** it runs in the manual's sample project and environment, with the same commit identity, no AI coding tool on the `PATH`, no credential and no network. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 6)
7. **Given** the text record, **when** it is compared with the manual, **then** each command's output matches its `console` block, with the same masks for the volatile parts. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 7)
8. **Given** a command that cannot run in the sample project, **when** the storyboard names it, **then** it appears only as text on a title card or in a caption, never as a terminal run and never with an output. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 8)
9. **Given** the committed text record `assets/demo/hscaffold-demo.txt`, **when** the rendered one differs, **then** the check fails and says to render the video again, and a change of the manual's prose that changes no command and no output does not fail it. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 9)
10. **Given** the main cut, **when** it is probed, **then** it lasts 60 to 120 seconds, is 1920 by 1080 at 30 frames a second, is H.264 with its index at the start, has no audio track and weighs at most 25 MB. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 10)
11. **Given** the GIF, **when** it is probed, **then** it lasts 10 to 30 seconds, loops, is at most 1200 pixels wide and weighs at most 5 MB. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 11)
12. **Given** the terminal scenes, **when** they are shown, **then** they use one monospaced font under the SIL Open Font Licence, at least 22 pixels high in the main cut, a terminal of at most 100 columns, the logo's colours on a dark background and a prompt that shows no user, host or path. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 12)
13. **Given** the video, **when** it plays, **then** each command is typed at a steady 40 to 60 ms a character, each output stays at least 2.5 seconds and long enough to read its caption (at least one second for every three words), and no scene is shorter than 3 seconds. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 13)
14. **Given** the captions, **when** they are shown, **then** they are burnt into both cuts and given as a WebVTT track on the site, each cue has at most two lines of at most 42 characters in plain British English with no em dash, and every caption and card text has a contrast of at least 4.5 to 1. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 14)
15. **Given** the title cards, **when** they are shown, **then** the opening card shows the logo and its tagline, and the closing card shows the install command of the manual's install page, the addresses of the documentation site and the repository, and the version shown. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 15)
16. **Given** the storyboard, **when** it is read, **then** it shows what the tool does as well as how to use it (the version, a health check, the specifications checked and a change's impact, a rule added and checked, the workflow explained, a ticket opened, an upgrade previewed, an existing project adopted in a dry run), and a caption or card names what cannot run live, with the manual chapter to read. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 16)
17. **Given** a storyboard that holds the optional scene of the documentation site, **when** it is recorded, **then** a script in a browser records it from the local build of the site with no network. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 17)
18. **Given** the text record and the recording script, **when** they are scanned, **then** they hold no credential, no path of the rendering machine, no user or host name and no e-mail address but the sample's `example.invalid` one. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 18, [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))
19. **Given** the site, **when** it is built, **then** `docs/demo/index.md` plays the MP4 with its captions track and poster and lists the scenes as text with the manual chapter of each, and a build with no rendered video shows the poster and the text and passes `mkdocs build --strict`. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 20)
20. **Given** a new render of the video, **when** it is committed, **then** the GIF `assets/demo/hscaffold-demo.gif` and the text record are committed together and the MP4 is not. ([📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) criterion 21)
21. **Given** each broken fixture of the checks, **when** the check runs on it, **then** it fails exactly once. ([T9.68](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32), done when)

## 🚫 Out of scope

- The release pipeline that renders and attaches the video (REQ-T11-09 criterion 19) and the README's links and GIF, see [T9.69](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).
- The published benchmark, see [T9.67](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- Publishing 1.0.0 with the video, see [T9.70](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s35).

## 🧐 Assumptions

- REQ-T11-09 is proposed, waiting for the owner's confirmation; its Proposed values (paths, VHS as the recorder, JetBrains Mono, sizes, pacing, no audio track, scenes) are kept as written.
- The optional documentation-site scene of criterion 17 is optional: the storyboard may leave it out.
- REQ-T11-09 criterion 20 also says the site's home page links the demo page, and the roadmap areas of this ticket do not name `docs/index.md`, which is in the area of T9.69: the home page link is taken to be left to T9.69.
- REQ-T11-09 criterion 21 says the README shows the GIF, and `README.md` is in the area of T9.69: this ticket commits the GIF and its text record only.
- The ticket graph makes T9.68 wait for the tickets that add or change a command the manual shows: it is run only once they are merged.
