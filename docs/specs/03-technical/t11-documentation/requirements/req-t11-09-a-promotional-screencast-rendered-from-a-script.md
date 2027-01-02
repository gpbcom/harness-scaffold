🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-09 A promotional screencast rendered from a script

# 📌 REQ-T11-09 A promotional screencast rendered from a script

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

Harness-Scaffold must have a professional promotional screencast, rendered from a script by a ticket or CI and never
filmed: a storyboard, title cards with the logo of [D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md),
narration-free captions, and the tested commands of the user manual run in its sample project, in colour. The main cut,
in MP4 for the site and the release page, shows the top-level help, then every command and group of `hscaffold` with its
own menu, and a real run of each one the sample project can run, its interactive screens included, in chapters that
follow the user manual; it lasts as long as that needs (Proposed: 6 to 12 minutes). A short GIF, a teaser of 20 to 30
seconds, plays in the README.

## 💭 Why

The owner asked on 2026-12-29 for a professional video on GitHub that shows how to use Harness-Scaffold and what can be
done with it, and chose a scripted screencast ([D64](../../../06-decisions/distribution/d64-promotion.md)). A video that
shows a command the tool no longer has, or an output it no longer prints, lies to the visitor it means to win. Taking
every command from the manual, whose commands run in tests ([REQ-T11-03](req-t11-03-user-manual.md)), and recording them
from a script, keeps the video as true as the manual and lets it be rendered again at each change. On 2027-01-02 the
owner found the first cut too short, most commands never shown, and without colour, and asked for every menu to be
displayed and for the film to show the tool's real colours, the text record compared by CI staying plain ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## ☑️ Acceptance criteria

**Sources and render**

1. Given the sources of the video (Proposed: `packaging/demo/`), when they are read, then they hold the storyboard (each
   scene in order: its kind, its duration, its caption, the command it runs and the manual chapter it comes from), the
   recording script, the captions as WebVTT, and the title cards drawn from `assets/logo.svg` and `assets/logo-mark.svg`.
2. Given the recording script, when it is rendered, then a terminal recorder driven by a script renders it with no
   person at the keyboard (Proposed: VHS, MIT licence, a tape file, <https://github.com/charmbracelet/vhs>, read on
   2026-12-29: it renders GIF, MP4 and WebM, and a text record for golden tests, and needs `ffmpeg`), with the
   recorder, `ffmpeg` and the font pinned by version in the render job.
3. Given a render, when it ends, then it writes the main cut as MP4, the short cut as GIF, a poster image (the first
   title card) and the text record of every screen shown, and the same sources give the same text record twice.
4. Given a pull request that changes the sources of the video, `docs/manual/`, `assets/logo.svg` or the command line of
   the engine, when CI runs, then a job renders the text record and compares it with the committed one, and renders the
   two cuts as artefacts of the run (Proposed: `.github/workflows/demo.yml`, on Linux).

**It stays true**

5. Given the recording script, when it is checked, then every command it types in a shown part is, character for
   character, a `$ hscaffold` command of a `console` block of `docs/manual/`, every answer it types at an interactive
   screen is the one the manual's transcript of that screen gives, and the part a viewer does not see only prepares the
   sample project the way the manual's sandbox does. The help of each command and group the video shows is in a
   `console` block of the manual, which the ticket adds where one is missing.
6. Given the recording, when it runs, then it runs in the manual's sample project and environment: the same project, the
   same commit identity, no AI coding tool on the `PATH`, no credential and no network ([REQ-T11-03](req-t11-03-user-manual.md)).
   The one exception is colour: the filmed terminal has colour on (`NO_COLOR` unset and a 256-colour `TERM`, Proposed:
   `xterm-256color`), so that the film shows the real colours, icons and badges, while the text record is rendered with
   the manual's plain environment, so that the comparison of criteria 7 and 9 is unchanged.
7. Given the text record, when it is compared with the manual, then the output of each command matches the output its
   `console` block shows, with the same masks for the volatile parts.
8. Given a command that cannot run in the sample project (an install, a paid agent run), when the storyboard names it,
   then it appears only as text on a title card or in a caption, never as a terminal run, and never with an output. A
   command or group whose help the sample can print still shows its menu: the plumbing commands an AI tool or Git calls
   (`hscaffold hook`, `hscaffold git-hook`, `hscaffold status-line`, `hscaffold mcp`) show their help, with a caption that
   says what calls them.
9. Given the committed text record (Proposed: `assets/demo/hscaffold-demo.txt`, beside the GIF), when the rendered text
   record differs from it, then the check fails and says to render the video again; a change of the manual's prose that
   changes no command and no output does not fail it.

**Quality bar**

10. Given the main cut, when it is probed, then it lasts as long as its scenes need (Proposed: 6 to 12 minutes), is 1920 by 1080 pixels at 30 frames a second,
    H.264 with its index at the start so that it plays while it loads, has no audio track (Proposed), and weighs at
    most 100 MB (Proposed).
11. Given the GIF, when it is probed, then it lasts 20 to 30 seconds, loops, is at most 1200 pixels wide and weighs at
    most 5 MB (Proposed), so that it plays in the README on GitHub.
12. Given the terminal scenes, when they are shown, then they use one monospaced font under the SIL Open Font Licence
    (Proposed: JetBrains Mono), at least 22 pixels high in the main cut, a terminal of at most 100 columns, the
    project's colours from the logo on a dark background, and a plain prompt that shows no user, host or path. The
    commands' own colours, icons and badges are those the terminal shows a person, with no colour added or removed by
    the render.
13. Given the pacing, when the video plays, then each command is typed at a steady speed (Proposed: 40 to 60 ms a
    character), each output stays on screen at least 2.5 seconds and long enough to read its caption (Proposed: at least
    one second for every three words), and no scene is shorter than 3 seconds.
14. Given the captions, when they are shown, then they are burnt into both cuts and also given as a WebVTT track on the
    site, with one chapter cue per chapter of the main cut (Proposed: a WebVTT chapters track); each cue holds at most two lines of at most 42 characters, in plain British English with no em dash, and the
    text of every caption and card has a contrast of at least 4.5 to 1 against its background ([NFR-ACC-07](../../../05-non-functional/accessibility.md)).
15. Given the title cards, when they are shown, then the opening card shows the logo and the tagline of the logo of
    [D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md), and the closing card shows the install
    command of the manual's install page, the address of the documentation site and of the repository, and the version
    the video shows.
16. Given the storyboard, when it is read, then it shows what the tool does as well as how to use it: the top-level
    help, then, chapter by chapter in the order of the user manual, every command and group of `hscaffold --help` (24
    on 2027-01-02: `upgrade`, `uninstall`, `doctor`, `whoami`, `init`, `interview`, `adopt`, `hook`, `git-hook`,
    `status-line`, `release`, `own`, `rule`, `credentials`, `spec`, `ticket`, `board`, `claim`, `telemetry`, `qa`,
    `workflow`, `pack`, `mcp`, `company`) with its own menu, and a real run of each one the sample project can run,
    its interactive screens shown step by step (Proposed: the menus of the `init` wizard, the scan and the rule review of
    `adopt`, the preview of `upgrade`, the board); a caption or card names what the screencast cannot run live, such as
    tickets run by parallel agents, with the manual chapter to read. A command added to the command line without a
    scene fails the check of criterion 5 (Proposed).
17. Given an optional scene of the documentation site, when the storyboard holds one, then it is recorded by a script in
    a browser from the local build of the site, with no network (Proposed: Playwright, as the capture of
    [T12](../../t12-rendering-and-capture/README.md)).

**No secret, no personal data**

18. Given the text record and the recording script, when they are scanned, then they hold no credential (the patterns of
    [REQ-T08-03](../../t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)),
    no path of the machine that rendered them, no user or host name, and no e-mail address but the sample's
    `example.invalid` one.

**Where it is shown**

19. Given a release, when the release pipeline of [REQ-T10-07](../../t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
    runs, then it renders the video from the release commit, attaches the MP4 and the GIF to the GitHub release, and puts
    the MP4 and its captions in the site before the site is built; a dry run renders them and publishes nothing.
20. Given the site, when it is built, then a page (Proposed: `docs/demo/index.md`) plays the MP4 with its captions track
    and its poster, lists the chapters, each a link that starts the video at its time, and the scenes as text with the
    manual chapter of each, and the site's home page links it; a build
    with no rendered video shows the poster and the text, and passes `mkdocs build --strict`.
21. Given the GIF (Proposed: `assets/demo/hscaffold-demo.gif`), when the video is rendered again, then the GIF and the
    text record are committed together, and the README shows the GIF ([REQ-T11-08](req-t11-08-the-readme-links-the-user-manual.md)).
    The MP4 is not committed (Proposed).

## 📊 Measure

Commands shown that are not tested commands of the manual: 0. Outputs shown that differ from the manual's: 0. Commands
and groups of `hscaffold --help` with no scene: 0. Main cut: 6 to 12 minutes (Proposed), 1920 by 1080, in colour. GIF: 20
to 30 seconds, at most 5 MB. Credentials, machine paths and personal data in the text record: 0.
Renders that need a person: 0.

## 🚦 Priority

Must, before the 1.0.0 release ([D65](../../../06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)).

## 🔗 Capabilities served

[T11 Documentation](../README.md) is the capability, with [T10 Distribution](../../t10-distribution/README.md), whose
release pipeline renders and attaches the video. It shows [F1 Project setup](../../../02-functional/f01-project-setup/README.md),
[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md),
[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md),
[F4 Specifications](../../../02-functional/f04-specifications/README.md),
[F5 Tickets](../../../02-functional/f05-tickets/README.md) and
[F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md) to a visitor before they install.

## 🧪 Tests

- A check of the recording script against the manual's transcripts: every shown command is a `console` command of
  `docs/manual/` (Proposed: `tests/layout/documentation/demo/`, beside the manual's tests, reusing their transcript
  reader and their sandbox).
- The render job of criterion 4 on Linux: the text record compared with the committed one and with the manual's
  outputs, the scan of criterion 18, and a probe of both cuts for duration, size, frame rate, codec and weight.
- A check of the captions file: cue lengths, line lengths, durations, the chapters, and the contrast of the colours the
  storyboard names.
- A check that every command and group of the command line has its scene, and that the filmed part runs with colour on
  while the text record runs with the manual's environment.
- The release dry run of [REQ-T10-07](../../t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
  on a test tag, which renders and attaches nothing.
- The video plays on the three systems' usual browsers; the render itself runs on Linux only.

## ❓ Open questions

None.

---

⬅️ [REQ-T11-08 The README links the user manual](req-t11-08-the-readme-links-the-user-manual.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T11-10 The published benchmark](req-t11-10-the-published-benchmark.md)
