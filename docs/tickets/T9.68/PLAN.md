# 🎫 T9.68: The promotional screencast and its render

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md)
- [📌 REQ-T11-03: User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md)
- [📌 REQ-T11-08: The README links the user manual](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md)
- [📌 REQ-T11-02: Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📜 D64: Promotion](../../specs/06-decisions/distribution/d64-promotion.md)
- [📜 D23: The logo is provided by the owner](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)
- [📜 D65: The first published release is 1.0.0, with every P9 epic](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.68 adds the promotional screencast of REQ-T11-09. packaging/demo/ holds the sources: storyboard.yaml (the single source), the VHS tape and the WebVTT captions (both generated from the storyboard and committed), and two SVG title cards. It also holds render.sh, a bash pipeline of VHS, Playwright and ffmpeg that writes the MP4, the GIF, the poster and the text record. assets/demo/ receives the committed GIF and text record, docs/demo/ the site page with its poster and captions track, listed in mkdocs.yml, and .github/workflows/demo.yml runs the Linux render job with every tool pinned by version. The checks live in tests/layout/documentation/demo/, the way the benchmark's do: Storyboard, RecordingTape, CaptionTrack, ColourContrast, TextRecord (built on the manual's ManualSandbox and OutputMask), RecordScan, TitleCard, DemoPage, CutProbe and DemoCheck, which reports 15 prefixed rules. Each broken fixture fails its rule exactly once. Wave 1 is eight test-writer tasks. The implementers follow, then the sources, the page, the workflow, the render itself, and the READMEs.

## 🧐 Assumptions

- REQ-T11-09 is proposed, waiting for the owner's confirmation; its Proposed values (paths, VHS as the recorder, JetBrains Mono, sizes, pacing, no audio track, scenes) are kept as written.
- The optional documentation-site scene of criterion 17 is optional: the storyboard may leave it out.
- REQ-T11-09 criterion 20 also says the site's home page links the demo page, and the roadmap areas of this ticket do not name `docs/index.md`, which is in the area of T9.69: the home page link is taken to be left to T9.69.
- REQ-T11-09 criterion 21 says the README shows the GIF, and `README.md` is in the area of T9.69: this ticket commits the GIF and its text record only.
- The ticket graph makes T9.68 wait for the tickets that add or change a command the manual shows: it is run only once they are merged.
- The text record `assets/demo/hscaffold-demo.txt` is written by `TextRecord` in Python, not by VHS's own text output. TextRecord runs the terminal commands in the manual's own `ManualSandbox` and masks them with its `OutputMask`, so the record uses the same project, commit identity, environment and masks as the manual's tests (REQ-T11-09 criteria 3, 6 and 7). VHS only renders the picture, typing the same commands in the same environment through `sample.env`.
- The check and generator code lives in `tests/layout/documentation/demo/` as test helpers, as the benchmark's does in `tests/layout/documentation/benchmark/`. The render pipeline `packaging/demo/render.sh` is bash, so that no Python of `packaging/` starts a process outside an AsyncRunnable (REQ-T01-10). No model is added to `src/hscaffold/`.
- The storyboard `packaging/demo/storyboard.yaml` is the single source. The VHS tape and the WebVTT captions are generated from it and committed, and a check fails when they are out of date.
- The title cards are SVG files in `packaging/demo/card/`, rasterised to 1920 by 1080 PNG with Playwright's screenshot command, which the dev group already holds. The render's poster is the first card as PNG. The site's poster is `docs/demo/poster.svg`, a committed copy of the opening card, so that a build with no rendered video still shows it (criterion 20). The captions track is a committed copy of `packaging/demo/hscaffold-demo.vtt` in `docs/demo/`.
- Cards sit at the opening and the closing only. What cannot run live (criterion 8) is named in a caption or on the closing card. The optional documentation-site scene of criterion 17 is left out.
- The proposed scenes of criterion 16 are enforced as nine terminal topics: version, health, specification, impact, rule, workflow, ticket, upgrade and adoption. Each uses a command taken from a console block of the scene's manual chapter.
- The weights 25 MB and 5 MB are read as 25,000,000 and 5,000,000 bytes, the stricter reading.
- The recorder, ttyd, ffmpeg and the font are pinned by exact version in `demo.yml`, on an `ubuntu-24.04` runner. No checksum is pinned, since the specifications ask for a version pin only and a worker cannot check a checksum offline.
- The storyboard's `version`, the version the closing card shows, must equal `pyproject.toml`'s project version. A version change therefore calls for a new render.
- The final render (K19) needs VHS, ttyd, ffmpeg, the font and Playwright's chromium on the worker's machine. If they cannot be installed, K19 reports it in `blocked_by`, and the GIF is rendered by the person or taken from the `demo.yml` artefact. It is never drawn by hand.
- `tests/layout/documentation/test_site.py`, outside the ticket's areas and held by no open ticket, is changed, because its navigation test pins the list of sections. `docs/README.md`, `.github/workflows/README.md`, `assets/README.md` and `tests/layout/README.md` are updated for the folders this ticket changes.
- The home page link to the demo page and the README's GIF are left to T9.69, as TICKET.md states. No task changes `docs/index.md` or `README.md`.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K14](#k14) | 2 of 2 |
| 3 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 4 of 4 |
| 4 | [K15](#k15), [K16](#k16), [K18](#k18) | 3 of 3 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K19](#k19), [K20](#k20) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the storyboard reader | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the recording tape | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the caption track and the colour contrast | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the text record and its scan | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the title cards and the demo page | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the cut probe, the render job and the render script | 🧪 test-writer | none | [K14](#k14), [K18](#k18) |
| 1 | [K07](#k07) Tests of the demo check and its broken fixtures | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the Demo section of the site | 🧪 test-writer | none | [K17](#k17) |
| 2 | [K09](#k09) The storyboard reader | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15) |
| 2 | [K14](#k14) The cut probe | 🐍 implementer | [K06](#k06) | [K18](#k18) |
| 3 | [K10](#k10) The recording tape generator and reader | 🐍 implementer | [K02](#k02), [K09](#k09) | [K15](#k15), [K16](#k16) |
| 3 | [K11](#k11) The caption track and the colour contrast | 🐍 implementer | [K03](#k03), [K09](#k09) | [K15](#k15), [K16](#k16) |
| 3 | [K12](#k12) The text record and its scan | 🐍 implementer | [K04](#k04), [K09](#k09) | [K15](#k15), [K16](#k16), [K18](#k18) |
| 3 | [K13](#k13) The title card and demo page checks | 🐍 implementer | [K05](#k05), [K09](#k09) | [K15](#k15), [K16](#k16), [K17](#k17) |
| 4 | [K15](#k15) The demo check | 🐍 implementer | [K07](#k07), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K19](#k19), [K20](#k20) |
| 4 | [K16](#k16) The screencast's sources and its text record | 🐍 implementer | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K17](#k17), [K19](#k19) |
| 4 | [K18](#k18) The render script and the render job | 🐍 implementer | [K06](#k06), [K12](#k12), [K14](#k14) | [K19](#k19), [K20](#k20) |
| 5 | [K17](#k17) The demo page of the site and its navigation | 📝 doc-writer | [K08](#k08), [K13](#k13), [K16](#k16) | [K19](#k19), [K20](#k20) |
| 6 | [K19](#k19) Render the video and commit its GIF | 🐍 implementer | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | none |
| 6 | [K20](#k20) READMEs of the demo, packaging, assets and the layout tests | 📝 doc-writer | [K15](#k15), [K17](#k17), [K18](#k18) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the storyboard reader"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the recording tape"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the caption track and the colour contrast"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the text record and its scan"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the title cards and the demo page"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the cut probe, the render job and the render script"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the demo check and its broken fixtures"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the Demo section of the site"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The storyboard reader"]:::implementer
    K14["K14 · 🐍 implementer<br/>The cut probe"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The recording tape generator and reader"]:::implementer
    K11["K11 · 🐍 implementer<br/>The caption track and the colour contrast"]:::implementer
    K12["K12 · 🐍 implementer<br/>The text record and its scan"]:::implementer
    K13["K13 · 🐍 implementer<br/>The title card and demo page checks"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The demo check"]:::implementer
    K16["K16 · 🐍 implementer<br/>The screencast's sources and its text record"]:::implementer
    K18["K18 · 🐍 implementer<br/>The render script and the render job"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>The demo page of the site and its navigation"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K19["K19 · 🐍 implementer<br/>Render the video and commit its GIF"]:::implementer
    K20["K20 · 📝 doc-writer<br/>READMEs of the demo, packaging, assets and the layout tests"]:::doc_writer
  end
  K01 --> K09
  K06 --> K14
  K02 --> K10
  K09 --> K10
  K03 --> K11
  K09 --> K11
  K04 --> K12
  K09 --> K12
  K05 --> K13
  K09 --> K13
  K07 --> K15
  K09 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K10 --> K16
  K11 --> K16
  K12 --> K16
  K13 --> K16
  K06 --> K18
  K12 --> K18
  K14 --> K18
  K08 --> K17
  K13 --> K17
  K16 --> K17
  K15 --> K19
  K16 --> K19
  K17 --> K19
  K18 --> K19
  K15 --> K20
  K17 --> K20
  K18 --> K20
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the storyboard reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/storyboard/test_storyboard.py`

**Done when:** `uv run ruff check tests/layout/documentation/demo/storyboard` passes, and `uv run pytest tests/layout/documentation/demo/storyboard -n 2` fails only because `tests.layout.documentation.demo.storyboard.storyboard` does not exist yet.

**Brief:**

Write `TestStoryboard` in `tests/layout/documentation/demo/storyboard/test_storyboard.py`. It tests how `Storyboard.read` reads `packaging/demo/storyboard.yaml`, the single source of the screencast: its scenes in order, each with its kind, duration, caption, command and manual chapter, as REQ-T11-09 criterion 1 states (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md). The pacing of REQ-T11-09 criterion 13 is read from it too. Write small YAML files in `tmp_path` and do not use the real storyboard.

Tests to write, named as sentences, with `pytest.mark.parametrize` for cases of one behaviour and no mock:
- A full file is read into the `Storyboard`, `Style` and `Scene` fields, with the kebab-case keys mapped to the snake_case fields and the optional keys left as `None`.
- `total_s()`, `start_s(index)`, `terminal_scenes()` and `card_scenes()` give the sums and the scenes in storyboard order.
- Each refusal raises `ValueError`, and its message names the key: the file is not a mapping, a required key is missing, a key is unknown, a value has the wrong type (a bool where a number is expected), the kind is neither `card` nor `terminal`, a terminal scene has no command, a card scene has no card, a caption is not a list of strings, or two scenes share an id.
- A value out of its bounds but of the right type (a font size of 10, for example) is still read: bounds belong to DemoCheck.

Follow AGENT.md's Tests section: one `Test<Subject>` class, no `__init__.py`, and `from __future__ import annotations` first.

Interface (the tests and the code meet on it): Data holders in tests/layout/documentation/demo/storyboard/ (typing.NamedTuple, with no ClassVar inside a NamedTuple):
- style.py: class Style(NamedTuple): font: str; font_version: str; font_licence: str; font_size_px: int; columns: int; width_px: int; height_px: int; frame_rate: int; background: str; foreground: str; accent: str; caption_foreground: str; caption_background: str; prompt: str.
- scene.py: class Scene(NamedTuple): id: str; kind: str ("card" or "terminal"); duration_s: float; caption: List[str]; chapter: str (a page name of docs/manual/, such as "f04-specifications.md"); command: Optional[str]; card: Optional[str] (a file name of packaging/demo/card/); topic: Optional[str]; not_live: Optional[str].
- storyboard.py: class Storyboard(NamedTuple): version: str; typing_ms: int; short_start_s: float; short_end_s: float; style: Style; scenes: List[Scene].
  - @staticmethod def read(path: Path) -> Storyboard: reads the YAML file with yaml.safe_load and encoding="utf-8". Keys are kebab-case. At the top level: version (str), typing-ms (int), short-cut (a mapping with start-s and end-s, numbers), style (a mapping with font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt) and scenes (a list of mappings with id, kind, duration-s, caption (a list of strings) and chapter, and the optional command, card, topic and not-live). It raises ValueError, naming the key, when the file is not a mapping, a required key is missing, a key is unknown, a value has the wrong type (a bool is no number, an int is a valid float), kind is neither card nor terminal, a terminal scene has no command, a card scene has no card, a caption is not a list of strings, or two scenes share an id. It judges no value beyond its type: the bounds are DemoCheck's.
  - def total_s(self) -> float: the sum of the scene durations.
  - def start_s(self, index: int) -> float: the sum of the durations of the scenes before scenes[index].
  - def terminal_scenes(self) -> List[Scene]: the terminal scenes, in storyboard order.
  - def card_scenes(self) -> List[Scene]: the card scenes, in storyboard order.

### <a id="k02"></a>K02: Tests of the recording tape

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/tape/test_tape.py`

**Done when:** `uv run ruff check tests/layout/documentation/demo/tape` passes, and `uv run pytest tests/layout/documentation/demo/tape -n 2` fails only because `tests.layout.documentation.demo.tape.tape` does not exist yet.

**Brief:**

Write `TestRecordingTape` in `tests/layout/documentation/demo/tape/test_tape.py`. It tests the generator and the reader of the VHS recording script `packaging/demo/hscaffold-demo.tape`. The tape types the commands of the storyboard and nothing else while shown, and its hidden part only sets the prompt and clears the screen. This serves REQ-T11-09 criteria 2, 5 and 13 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and D64 (docs/specs/06-decisions/distribution/d64-promotion.md): every command shown is a command of the manual. Build the `Storyboard`, `Style` and `Scene` NamedTuples directly in the test.

Tests to write, named as sentences, with no mock:
- `render()` gives the settings in the pinned order and values.
- The hidden part types exactly `PREPARATION`.
- Each terminal scene types its command, then `Enter`, then `Sleep` with duration minus typing time at one decimal, then a hidden `clear`.
- A command that holds a double quote is written between backticks.
- The text ends with a newline and starts with `HEADER`.
- `typed`, `shown_commands` and `hidden_commands` read a hand-written tape: comments and blank lines are ignored, and `Hide` and `Show` toggle the shown flag.
- An unquoted `Type` line raises `ValueError`.
- `settings` strips the double quotes of a value.
- `shown_commands(render())` equals the storyboard's terminal commands in order.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/tape/tape.py, class RecordingTape (a plain class, no base):
- PREPARATION: ClassVar[Tuple[str, ...]] = ("export PS1='$ '", "clear"): the only commands typed while hidden.
- SHELL: ClassVar[str] = "bash".
- HEADER: ClassVar[str] = "# Written from packaging/demo/storyboard.yaml by RecordingTape: do not edit it by hand."
- def __init__(self, storyboard: Storyboard) -> None
- def render(self) -> str: the VHS tape, lines joined by "\n" and ending with "\n", in this order:
  - HEADER;
  - Set Shell "bash"; Set FontFamily "&lt;style.font>"; Set FontSize &lt;style.font_size_px>; Set Width &lt;style.width_px>; Set Height &lt;style.height_px>; Set Framerate &lt;style.frame_rate>; Set TypingSpeed &lt;typing_ms>ms;
  - Set Theme &lt;json.dumps(theme, sort_keys=True)>, where theme holds at least "background": style.background and "foreground": style.foreground;
  - Hide; for each PREPARATION command, Type "&lt;command>" then Enter; Show;
  - then, for each terminal scene in order: Type "&lt;command>" (written Type `<command>` with backticks when the command holds a double quote), Enter, Sleep &lt;s>s where s = duration_s - len(command) * typing_ms / 1000 formatted with one decimal, then Hide, Type "clear", Enter, Show.
  - There is no Output line: render.sh gives the output file.
- @staticmethod def typed(text: str) -> List[Tuple[bool, str]]: every Type line in order, as (shown, typed text). shown is False between a Hide line and the next Show line. The quotes ("..." or `...`) are removed, and blank lines and lines starting with # are ignored. It raises ValueError for a Type line whose text is not quoted.
- @staticmethod def shown_commands(text: str) -> List[str]: the typed texts of the shown Type lines, in order.
- @staticmethod def hidden_commands(text: str) -> List[str]: the typed texts of the hidden Type lines, in order.
- @staticmethod def settings(text: str) -> Dict[str, str]: each line Set &lt;Name> &lt;value> as Name -> value, the surrounding double quotes removed.
Built on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene], total_s() -> float and start_s(index: int) -> float. Style (style.py) has the fields font: str, font_version: str, font_licence: str, font_size_px: int, columns: int, width_px: int, height_px: int, frame_rate: int, background: str, foreground: str, accent: str, caption_foreground: str, caption_background: str and prompt: str. Scene (scene.py) has the fields id: str, kind: str ("card" or "terminal"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].

### <a id="k03"></a>K03: Tests of the caption track and the colour contrast

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/caption/test_caption.py`
- `tests/layout/documentation/demo/contrast/test_contrast.py`

**Done when:** `uv run ruff check tests/layout/documentation/demo/caption tests/layout/documentation/demo/contrast` passes, and `uv run pytest tests/layout/documentation/demo/caption tests/layout/documentation/demo/contrast -n 2` fails only because the modules they import do not exist yet.

**Brief:**

Write two test files.

`TestCaptionTrack`, in `tests/layout/documentation/demo/caption/test_caption.py`, tests the WebVTT captions generated from the storyboard and their text rules. This serves REQ-T11-09 criterion 14 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md): at most two lines of at most 42 characters, plain British English, no em dash.
- `render()` gives the exact WebVTT text for a storyboard of three scenes, with the cue times from `start_s`.
- `cues(render())` gives back the times and the lines.
- `cues` raises `ValueError` for a text whose first line is not `WEBVTT`, and for a malformed timing line.
- `problems()` reports, as `<scene id>: ...`, an empty caption, three lines, a line of 43 characters, an em dash and an American spelling. A clean storyboard gives `[]`, and `colour` is not reported.

`TestColourContrast`, in `tests/layout/documentation/demo/contrast/test_contrast.py`, tests the contrast of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md), at least 4.5 to 1.
- Black on white is 21.0, and the ratio is symmetric.
- `#FFF` equals `#ffffff`.
- A colour that is not hexadecimal raises `ValueError`.
- `too_low` lists only the pairs under 4.5, in the pinned text form.

Build the NamedTuples directly in the tests. Use no mock, and name the tests as sentences.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/caption/cue.py: class Cue(NamedTuple): start_s: float; end_s: float; lines: List[str].
Module tests/layout/documentation/demo/caption/caption.py: class CaptionTrack (a plain class):
- CUE_LINES_MAX: ClassVar[int] = 2
- LINE_CHARS_MAX: ClassVar[int] = 42
- AMERICAN: ClassVar[Tuple[str, ...]] = ("color", "behavior", "center", "initialize", "organize", "analyze", "favorite", "catalog", "canceled", "gray")
- def __init__(self, storyboard: Storyboard) -> None
- def render(self) -> str: "WEBVTT", an empty line, then one cue per scene with a non-empty caption, numbered from 1. A cue is its number line, the line "HH:MM:SS.mmm --> HH:MM:SS.mmm" (from storyboard.start_s(i) to start_s(i) + duration_s) and its caption lines. The cues are joined by one empty line, and the text ends with "\n". Example: "WEBVTT\n\n1\n00:00:00.000 --> 00:00:05.000\nFirst line\n\n2\n00:00:05.000 --> 00:00:09.500\nSecond\n".
- @staticmethod def cues(text: str) -> List[Cue]: parses a WebVTT text. It raises ValueError when the first line is not WEBVTT or a timing line is malformed.
- def problems(self) -> List[str]: "&lt;scene id>: &lt;problem>" for each scene whose caption is empty, holds more than CUE_LINES_MAX lines, holds a line longer than LINE_CHARS_MAX characters, holds an em dash (U+2014), or holds a word of AMERICAN (a whole word, case-insensitive). It judges the text only: the reading time is DemoCheck's pacing rule.
Module tests/layout/documentation/demo/contrast/contrast.py: class ColourContrast (a plain class):
- RATIO_MIN: ClassVar[float] = 4.5
- def ratio(self, first: str, second: str) -> float: the WCAG 2.2 contrast ratio of two colours written "#RRGGBB" or "#RGB", case-insensitive, from their relative luminance: (L1 + 0.05) / (L2 + 0.05), the lighter first. It is symmetric, and black on white gives 21.0. It raises ValueError for any other spelling.
- def too_low(self, pairs: Sequence[Tuple[str, str]]) -> List[str]: "&lt;first> on &lt;second>: &lt;ratio formatted .2f>" for each pair whose ratio is under RATIO_MIN, in order.
Built on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and total_s() -> float, start_s(index: int) -> float, terminal_scenes() -> List[Scene] and card_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str ("card" or "terminal"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].

### <a id="k04"></a>K04: Tests of the text record and its scan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/record/test_record.py`
- `tests/layout/documentation/demo/scan/test_scan.py`

**Done when:** `uv run ruff check tests/layout/documentation/demo/record tests/layout/documentation/demo/scan` passes, and `uv run pytest tests/layout/documentation/demo/record tests/layout/documentation/demo/scan -n 2` fails only because the modules they import do not exist yet.

**Brief:**

Write two test files.

`TestTextRecord`, in `tests/layout/documentation/demo/record/test_record.py`, tests the text record of every screen shown. REQ-T11-09 criteria 3, 6 and 9 apply (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), with REQ-T11-03 (docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md): the same sample project, environment, commit identity and masks as the manual's tests.
- `text()` gives the exact pinned format for a storyboard of one card and two terminal scenes, with an output that holds an empty line.
- `parse(text(...))` gives back the entries.
- `parse` raises `ValueError` on a malformed header.
- `record(tmp_path)` on a one-scene storyboard running `hscaffold --version` gives the same text twice, from two folders (criterion 3), with the version masked as `<version>`.
- `environment_file` writes sorted `export NAME=...` lines. The first entry of PATH is the console script's folder, and the lines hold `GIT_AUTHOR_EMAIL=manual@example.invalid` and `NO_COLOR=1`.
- Add `test_the_committed_record_is_the_one_the_sample_gives`. It reads `packaging/demo/storyboard.yaml` with `Storyboard.read` and records it. When the environment variable `TextRecord.RENDER_VARIABLE` names a folder, it records into `<folder>/sample`, writes `<folder>/hscaffold-demo.txt` and `<folder>/sample.env` first, then compares. It compares the text with `assets/demo/hscaffold-demo.txt`, and fails with `TextRecord.AGAIN` as its message.

The tests that run `hscaffold` skip the way `ManualSandbox` does when git or the console script is missing.

`TestRecordScan`, in `tests/layout/documentation/demo/scan/test_scan.py`, tests REQ-T11-09 criterion 18 and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md). Each token kind, a machine path, a placeholder, the user and host names passed to the constructor, and an e-mail address outside `example.invalid` are found, each as `<name>:<line>: <kind>`, never with the text found. Build each planted token at run time from pieces, so that no source line holds a whole token, as `tests/packaging/checksum/scan/conftest.py` does. `manual@example.invalid` is allowed, a name shorter than 4 characters is not searched, and clean text gives `[]`.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/record/entry.py: class RecordEntry(NamedTuple): scene_id: str; kind: str; caption: List[str]; command: Optional[str]; card: Optional[str]; output: str.
Module tests/layout/documentation/demo/record/record.py: class TextRecord (a plain class):
- RECORD: ClassVar[str] = "assets/demo/hscaffold-demo.txt"
- RENDER_VARIABLE: ClassVar[str] = "HSCAFFOLD_DEMO_RENDER"
- ENVIRONMENT_FILE: ClassVar[str] = "sample.env"
- SAMPLE_FOLDER: ClassVar[str] = "sample"
- AGAIN: ClassVar[str] = "The text record differs from assets/demo/hscaffold-demo.txt: render the video again with bash packaging/demo/render.sh --update."
- def __init__(self, storyboard: Storyboard) -> None
- def text(self, outputs: Mapping[str, str]) -> str: the record, where outputs maps a terminal scene id to its masked output. For each scene in order, an entry of these lines:
  - the header "== &lt;NN> &lt;scene id> &lt;kind> ==", NN counted from 01 on two digits;
  - one "caption: &lt;line>" per caption line;
  - for a card scene, "card: &lt;card file>";
  - for a terminal scene, "$ &lt;command>", then the lines of its output (none when it is empty).
  The entries are joined by one empty line, and the text ends with "\n". It holds no duration and no manual line number, so a change of the manual's prose changes nothing.
- def record(self, base: Path) -> str: creates ManualSandbox(base).create() (tests/layout/documentation/manual/sandbox/sandbox.py), runs each terminal scene's command in storyboard order in that one sandbox with sandbox.run(shlex.split(command)[1:]).output(), masks each output with OutputMask(sandbox.root, sandbox.home, importlib.metadata.version("harness-scaffold")).mask (tests/layout/documentation/manual/mask/mask.py), and returns self.text(outputs).
- def environment_file(self, sandbox: ManualSandbox) -> str: one line "export NAME=&lt;shlex.quote(value)>" per variable of sandbox.environment(), sorted by name. PATH is the folder of sandbox.script(), then os.pathsep, then sandbox.environment()["PATH"]. The text ends with "\n".
- @staticmethod def parse(text: str) -> List[RecordEntry]: reads a record back. An output is the lines after the "$ " line up to the next header, the one empty separating line removed. It raises ValueError for a header that is not "== &lt;NN> &lt;id> &lt;card|terminal> ==".
Module tests/layout/documentation/demo/scan/scan.py: class RecordScan (a plain class):
- TOKENS: ClassVar[Tuple[Tuple[str, str], ...]]: (kind, regular expression) pairs: private-key "-----BEGIN [A-Z ]*PRIVATE KEY-----"; github-token "gh[pousr]_[A-Za-z0-9]{20,}" and "github_pat_[A-Za-z0-9_]{20,}"; gitlab-token "glpat-[A-Za-z0-9_-]{20,}"; pypi-token "pypi-[A-Za-z0-9_-]{50,}"; aws-key "AKIA[0-9A-Z]{16}"; api-key "sk-[A-Za-z0-9]{20,}"; slack-token "xox[abp]-[A-Za-z0-9-]{10,}".
- MACHINE_PATHS: ClassVar[Tuple[str, ...]] = ("/home/", "/Users/", "/root/", "/tmp/", "/var/folders/", "/runner/", "C:\\Users\\", "C:/Users/")
- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("&lt;project>", "&lt;home>")
- ALLOWED_DOMAIN: ClassVar[str] = "example.invalid"
- NAME_CHARS_MIN: ClassVar[int] = 4
- def __init__(self, user: Optional[str] = None, host: Optional[str] = None) -> None: None stands for getpass.getuser() and socket.gethostname().
- def findings(self, name: str, text: str) -> List[str]: "&lt;name>:&lt;line>: &lt;kind>" for each finding, line counted from 1, never the text found. The kinds are the TOKENS kinds, "machine-path", "placeholder" (a masked project or home folder, which the video would show as a machine path), "user-name", "host-name" (a whole word, case-insensitive, searched only when at least NAME_CHARS_MIN characters long) and "e-mail" (an address whose domain is not ALLOWED_DOMAIN).
Built on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene]. Scene (scene.py) has the fields id: str, kind: str ("card" or "terminal"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str).

### <a id="k05"></a>K05: Tests of the title cards and the demo page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/card/test_card.py`
- `tests/layout/documentation/demo/page/test_page.py`

**Done when:** `uv run ruff check tests/layout/documentation/demo/card tests/layout/documentation/demo/page` passes, and `uv run pytest tests/layout/documentation/demo/card tests/layout/documentation/demo/page -n 2` fails only because the modules they import do not exist yet.

**Brief:**

Write two test files.

`TestTitleCard`, in `tests/layout/documentation/demo/card/test_card.py`, tests the SVG title cards. REQ-T11-09 criteria 1 and 15 apply (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), with D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md): the opening card shows the logo and its tagline; the closing card shows the install command of the manual's install page, the site and repository addresses, and the version. Write a small root in `tmp_path`: `assets/logo.svg`, `assets/logo-mark.svg`, `docs/manual/install.md` with a `shell` block, `mkdocs.yml` with `site_url` and `repo_url`, and `packaging/demo/card/*.svg`.
- `texts` joins `tspan`s, collapses spaces and decodes entities.
- `text_fills` and `background` read their attributes.
- `install_commands` and `addresses` read what they are pinned to read.
- `problems` is `[]` for good cards. It reports each pinned problem once, as `<card file>: ...`: a missing card file, a wrong viewBox, a background other than `style.background`, a missing path of the mark, a missing logo text, a missing install command, a missing address and a missing version.

`TestDemoPage`, in `tests/layout/documentation/demo/page/test_page.py`, tests the page `docs/demo/index.md` of REQ-T11-09 criterion 20: it plays the MP4 with its captions track and poster, and lists the scenes as text with the manual chapter of each. REQ-T11-02 applies too (docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md), with the text alternative of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md). A good page text gives `[]`. Each missing part gives its one problem: the title, the `video` with `controls` and the poster, the `source`, the `track`, the fallback `img` with a non-empty `alt`, an item missing, an item out of order, a caption missing from an item and a chapter link missing.

Name the tests as sentences, use parametrize and no mock.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/card/card.py: class TitleCard (a plain class):
- FOLDER: ClassVar[str] = "packaging/demo/card"; LOGO: ClassVar[str] = "assets/logo.svg"; MARK: ClassVar[str] = "assets/logo-mark.svg"; INSTALL: ClassVar[str] = "docs/manual/install.md"; SITE: ClassVar[str] = "mkdocs.yml"
- def __init__(self, root: Path) -> None
- @staticmethod def texts(svg: str) -> List[str]: the text of each &lt;text> element in document order, its &lt;tspan>s joined by one space, whitespace collapsed and XML entities decoded (parsed with xml.etree.ElementTree, namespaces ignored).
- @staticmethod def text_fills(svg: str) -> List[str]: the fill of each &lt;text> element, or of its nearest ancestor that has one, in order.
- @staticmethod def background(svg: str) -> Optional[str]: the fill of the first &lt;rect> that covers the whole viewBox, None when there is none.
- def install_commands(self) -> List[str]: the non-empty lines, stripped, of the &#96;&#96;&#96;shell blocks of docs/manual/install.md.
- def addresses(self) -> List[str]: site_url then repo_url of mkdocs.yml, read line by line with the regular expression ^(site_url|repo_url):\s*(\S+)$, the scheme (https://) and a trailing slash removed.
- def problems(self, storyboard: Storyboard) -> List[str]: "&lt;card file>: &lt;problem>" for:
  - a card scene whose card file is missing from FOLDER;
  - a card whose viewBox is not "0 0 &lt;style.width_px> &lt;style.height_px>", or whose background() is not style.background (case-insensitive);
  - for the first card scene's card, each d attribute of a &lt;path> of assets/logo-mark.svg that the card does not hold, and each text of assets/logo.svg (its wordmark and tagline) missing from texts(card);
  - for the last card scene's card, no install_commands() entry inside any of its texts, either address missing from its texts, or storyboard.version missing from its texts.
Module tests/layout/documentation/demo/page/page.py: class DemoPage (a plain class):
- PAGE: ClassVar[str] = "docs/demo/index.md"; VIDEO: ClassVar[str] = "hscaffold-demo.mp4"; CAPTIONS: ClassVar[str] = "hscaffold-demo.vtt"; POSTER: ClassVar[str] = "poster.svg"
- def problems(self, text: str, storyboard: Storyboard) -> List[str]: one problem sentence for each of:
  - the first line does not start with "# ";
  - no &lt;video> element with the controls attribute and poster="poster.svg";
  - no &lt;source src="hscaffold-demo.mp4" type="video/mp4"> inside it;
  - no &lt;track kind="captions" src="hscaffold-demo.vtt" srclang="en" label="..."> inside it;
  - no &lt;img src="poster.svg"> with a non-empty alt inside it;
  - the ordered list of the scenes (lines starting "&lt;n>. ") does not hold one item per scene, in order, each holding " ".join(scene.caption) and the link "](../manual/&lt;scene.chapter>)". Each missing or misplaced item is one problem.
Built on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and card_scenes() -> List[Scene] and terminal_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str ("card" or "terminal"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].

### <a id="k06"></a>K06: Tests of the cut probe, the render job and the render script

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/probe/test_probe.py`
- `tests/layout/documentation/demo/probe/test_render.py`
- `tests/layout/documentation/demo/workflow/test_workflow.py`

**Done when:** `uv run ruff check tests/layout/documentation/demo/probe tests/layout/documentation/demo/workflow` passes, and `uv run pytest tests/layout/documentation/demo/probe tests/layout/documentation/demo/workflow -n 2` fails only because `probe.py`, `demo.yml`, `render.sh` and the GIF do not exist yet.

**Brief:**

Write three test files for REQ-T11-09 criteria 2, 4, 10, 11 and 21 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).

`TestCutProbe`, in `tests/layout/documentation/demo/probe/test_probe.py`:
- `main_problems` is `[]` for a hand-written ffprobe dictionary of a good main cut. It reports each breach once: duration 59 and 121 s, width, height, frame rate `25/1`, codec `hevc`, an audio stream, 25,000,001 bytes, and no fast start.
- `short_problems` gives the same for the GIF: duration 9 and 31 s, width 1201, 5,000,001 bytes, and no loop.
- `faststart`: built MP4 boxes with `moov` before `mdat` give True, and the other order gives False.
- `loops`: GIF bytes with a NETSCAPE2.0 extension of loop count 0 give True, and without it False.
- `gif_width_px` reads bytes 6 and 7, and raises `ValueError` for non-GIF bytes.
- `test_the_committed_gif_loops_is_at_most_1200_pixels_wide_and_5_mb`: checks `assets/demo/hscaffold-demo.gif` with these methods.

`TestCutRender`, in `probe/test_render.py`, skips unless `HSCAFFOLD_DEMO_RENDER` names a folder and `ffprobe` is on the PATH. It then runs `ffprobe -v error -print_format json -show_format -show_streams` on `hscaffold-demo.mp4` and `hscaffold-demo.gif` of that folder and asserts both problem lists are empty. It also asserts that `poster.png` is a 1920 by 1080 PNG, read from its IHDR.

`TestDemoWorkflow`, in `workflow/test_workflow.py`, reads `.github/workflows/demo.yml` with `yaml.safe_load`, which reads the `on` key as True, and `packaging/demo/render.sh`, and asserts every clause of the workflow contract below.

Name the tests as sentences, use no mock, and no `__init__.py`.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):
- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = "h264"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000
- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000
- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:
  - "duration": format.duration outside 60 to 120 s;
  - "width" and "height": the first video stream is not exactly 1920 by 1080;
  - "frame rate": its r_frame_rate (such as "30/1") is not 30;
  - "codec": its codec_name is not h264;
  - "audio": a stream has codec_type audio;
  - "weight": size_bytes is over 25,000,000;
  - "index": faststart is False.
- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: "duration" outside 10 to 30 s, "width" over 1200, "weight" over 5,000,000, "loop" when loops is False.
- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.
- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.
- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.
(JsonValue is pydantic.JsonValue.)
Workflow contract of .github/workflows/demo.yml:
- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither "latest" nor "*".
- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including "packaging/demo/**", "docs/manual/**", "docs/demo/**", "assets/logo.svg", "assets/demo/**", "src/hscaffold/command/**", "tests/layout/documentation/demo/**" and ".github/workflows/demo.yml", and also workflow_call and workflow_dispatch.
- The top-level permissions are contents: read, and the text holds no "secrets.".
- One job render, with runs-on "ubuntu-24.04" and a timeout-minutes.
- A step whose run holds "bash packaging/demo/render.sh", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.
- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.
Contract of packaging/demo/render.sh: its first line is "#!/usr/bin/env bash", and it holds "set -euo pipefail". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.

### <a id="k07"></a>K07: Tests of the demo check and its broken fixtures

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/test_check.py`
- `tests/layout/documentation/demo/test_demo.py`
- `tests/layout/documentation/demo/fixture/clean/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/clean/packaging/demo/card/opening.svg.txt`
- `tests/layout/documentation/demo/fixture/clean/packaging/demo/card/closing.svg.txt`
- `tests/layout/documentation/demo/fixture/clean/assets/logo.svg.txt`
- `tests/layout/documentation/demo/fixture/clean/assets/logo-mark.svg.txt`
- `tests/layout/documentation/demo/fixture/clean/assets/demo/hscaffold-demo.txt.txt`
- `tests/layout/documentation/demo/fixture/clean/docs/manual/f00-demo.md.txt`
- `tests/layout/documentation/demo/fixture/clean/docs/manual/install.md.txt`
- `tests/layout/documentation/demo/fixture/clean/docs/demo/index.md.txt`
- `tests/layout/documentation/demo/fixture/clean/mkdocs.yml.txt`
- `tests/layout/documentation/demo/fixture/schema/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/style/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/pacing/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/topic/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/command/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/command/assets/demo/hscaffold-demo.txt.txt`
- `tests/layout/documentation/demo/fixture/hidden/tape-line.txt`
- `tests/layout/documentation/demo/fixture/output/assets/demo/hscaffold-demo.txt.txt`
- `tests/layout/documentation/demo/fixture/live/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/caption/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/caption/docs/demo/index.md.txt`
- `tests/layout/documentation/demo/fixture/contrast/packaging/demo/storyboard.yaml.txt`
- `tests/layout/documentation/demo/fixture/card/packaging/demo/card/closing.svg.txt`
- `tests/layout/documentation/demo/fixture/scan/assets/demo/hscaffold-demo.txt.txt`
- `tests/layout/documentation/demo/fixture/scan/docs/manual/f00-demo.md.txt`
- `tests/layout/documentation/demo/fixture/stale/packaging/demo/hscaffold-demo.vtt.txt`
- `tests/layout/documentation/demo/fixture/page/docs/demo/index.md.txt`
- `tests/layout/documentation/demo/fixture/record/assets/demo/hscaffold-demo.txt.txt`

**Done when:** `uv run ruff check tests/layout/documentation/demo/test_check.py tests/layout/documentation/demo/test_demo.py` passes, and `uv run pytest tests/layout/documentation/demo/test_check.py tests/layout/documentation/demo/test_demo.py -n 2` fails only because `check.py` and the modules it builds on do not exist yet.

**Brief:**

Write the fixtures and the two tests of the whole check of the screencast, REQ-T11-09 criteria 1 and 5 to 21 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), D64 (docs/specs/06-decisions/distribution/d64-promotion.md), and the ticket's done-when: each broken fixture fails exactly once. Model the test on `tests/layout/documentation/benchmark/test_benchmark.py`.

Fixtures: `fixture/clean/` mirrors repository paths, each file with `.txt` added. The clean set holds:
- a storyboard of at least the nine TOPICS, a total of 60 to 120 s, typing of 50 ms and a short cut of 10 to 30 s;
- an opening card first and a closing card last, viewBox `0 0 1920 1080` and a background rect of `style.background`;
- a scene with `not-live` named in its caption;
- a small manual page `f00-demo.md` with one `console` block per terminal command, whose outputs hold no date, version or path;
- `install.md`, with a `shell` block holding `uv tool install harness-scaffold`;
- a `mkdocs.yml` with `site_url` and `repo_url` lines;
- small logos;
- a record written in the pinned format, whose outputs equal the manual's;
- a page listing every scene.

`test_check.py` (`TestDemoCheck`):
- `_apply(root, case)` copies the clean set into `tmp_path`, without the `.txt`, and overlays the case's files, except for `hidden` and `stale`.
- Unless the case is `schema`, it then generates `packaging/demo/hscaffold-demo.tape` with `RecordingTape(Storyboard.read(...)).render()` and `packaging/demo/hscaffold-demo.vtt` with `CaptionTrack(...).render()`, copies that VTT to `docs/demo/hscaffold-demo.vtt`, and copies the first card to `docs/demo/poster.svg`.
- Last, `hidden` inserts the lines of `fixture/hidden/tape-line.txt` right after the first `Hide` line of the tape, and `stale` writes its VTT over `packaging/demo/hscaffold-demo.vtt`.
- Tests: the clean set gives `[]`, and each broken case gives exactly one problem starting with its rule prefix. The cases are schema, style, pacing, topic, command, hidden, output, live, caption, contrast, card, scan, stale, page and record.
- Each broken fixture changes only what its rule needs. For `command`, the storyboard and the record share the foreign command. For `scan`, the record and the manual page share a `/home/` path. For `caption`, the storyboard and the page share a caption with an em dash. For `topic`, one topic duplicates another.

`test_demo.py` (`TestDemoSources`):
- `DemoCheck(ROOT).problems() == []`;
- the storyboard's version equals `pyproject.toml`'s `project.version`;
- `assets/demo/hscaffold-demo.gif` and `assets/demo/hscaffold-demo.txt` exist;
- no `.mp4` file is in `assets/`, `docs/` or `packaging/demo/` (criterion 20).

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/check.py: class DemoCheck (a plain class):
- Paths: STORYBOARD = "packaging/demo/storyboard.yaml"; TAPE = "packaging/demo/hscaffold-demo.tape"; CAPTIONS = "packaging/demo/hscaffold-demo.vtt"; SITE_CAPTIONS = "docs/demo/hscaffold-demo.vtt"; SITE_POSTER = "docs/demo/poster.svg"; RECORD = "assets/demo/hscaffold-demo.txt"; MANUAL = "docs/manual"; CARDS = "packaging/demo/card" (ClassVar[str]).
- TOPICS: ClassVar[Tuple[str, ...]] = ("version", "health", "specification", "impact", "rule", "workflow", "ticket", "upgrade", "adoption")
- Style bounds: FONT_LICENCE = "OFL-1.1"; FONT_SIZE_PX_MIN = 22; COLUMNS_MAX = 100; WIDTH_PX = 1920; HEIGHT_PX = 1080; FRAME_RATE = 30; PROMPT = "$ ".
- Pacing bounds: TYPING_MS_MIN = 40; TYPING_MS_MAX = 60; SCENE_S_MIN = 3.0; OUTPUT_S_MIN = 2.5; WORDS_PER_S = 3.0; MAIN_S_MIN = 60.0; MAIN_S_MAX = 120.0; SHORT_S_MIN = 10.0; SHORT_S_MAX = 30.0.
- def __init__(self, root: Path) -> None
- def problems(self) -> List[str]: every problem, each starting "&lt;rule>: ", the rules in this order:
  - schema: Storyboard.read(root/STORYBOARD) raises ValueError. It is then the only problem returned.
  - style: one per breach of the style: font_licence not OFL-1.1, font_size_px under 22, columns over 100, width_px, height_px or frame_rate not 1920, 1080 or 30, prompt not "$ ".
  - pacing: at most one per scene:
    - a card scene shorter than max(3.0, words of its caption / 3.0);
    - a terminal scene shorter than 3.0, or whose duration_s - len(command) * typing_ms / 1000 is under max(2.5, words / 3.0).
    Then one each for: typing_ms outside 40 to 60; total_s() outside 60 to 120; a short cut not within 0 to total_s(), or whose length is outside 10 to 30.
  - topic: "topic: &lt;topic>" for each TOPICS value that no terminal scene has as its topic.
  - command: each shown command of the committed tape (RecordingTape.shown_commands) that is not, character for character, the text of a TranscriptCommand of its scene's chapter page root/MANUAL/&lt;chapter>, read with ManualTranscript(path).commands() (a missing page counts as not found). Also one problem when the shown commands differ from the storyboard's terminal commands in order.
  - hidden: each hidden command of the committed tape that is not in RecordingTape.PREPARATION.
  - output: each terminal entry of the committed record whose command was found in its chapter, and whose output differs from OutputMask(Path("/demo/project"), Path("/demo/home"), importlib.metadata.version("harness-scaffold")).mask() of the expected output of the first command of that text in the chapter. The record's output is masked the same way before the comparison.
  - live: no scene has not_live; a not_live text is a storyboard command or is inside a shown command of the tape; a not_live text appears neither in its scene's caption (joined by spaces) nor in TitleCard.texts of its scene's card.
  - caption: each CaptionTrack(storyboard).problems() entry.
  - contrast: each ColourContrast().too_low() entry for the pairs (foreground, background), (caption_foreground, caption_background), (accent, background) of the style, and (fill, style.background) for each TitleCard.text_fills of each card.
  - card: each TitleCard(root).problems(storyboard) entry.
  - scan: RecordScan().findings(RECORD, record text) and RecordScan().findings(TAPE, tape text).
  - stale: the committed tape differs from RecordingTape(storyboard).render(), reported only when the tape gave no command or hidden problem; the packaging VTT differs from CaptionTrack(storyboard).render(); SITE_CAPTIONS differs from the packaging VTT; SITE_POSTER differs from the first card scene's card file. A missing file is stale.
  - page: each DemoPage().problems(text, storyboard) entry for docs/demo/index.md, or one problem when the page is missing.
  - record: one problem when the committed record is missing, TextRecord.parse raises ValueError, or its entries' (scene_id, kind, command, card) differ from the storyboard's scenes in order.
Built on these modules of tests/layout/documentation/demo/:
- storyboard/storyboard.py, Storyboard(NamedTuple): version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style, scenes: List[Scene]; the static read(path: Path) -> Storyboard, which raises ValueError; total_s() -> float; start_s(index: int) -> float; terminal_scenes() and card_scenes() -> List[Scene].
- Style, in storyboard/style.py: the fields font, font_version, font_licence, font_size_px, columns, width_px, height_px, frame_rate, background, foreground, accent, caption_foreground, caption_background, prompt.
- Scene, in storyboard/scene.py: the fields id, kind ("card" or "terminal"), duration_s, caption: List[str], chapter, command, card, topic, not_live.
- The storyboard YAML keys are kebab-case: version, typing-ms, short-cut {start-s, end-s}, style {font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt}, scenes [{id, kind, duration-s, caption, chapter, command, card, topic, not-live}].
- tape/tape.py, RecordingTape(storyboard): render() -> str, PREPARATION, and the static typed, shown_commands and hidden_commands(text). The tape's shown part is what sits between Show and Hide lines, and a typed line is Type "..." or Type `...`.
- caption/caption.py, CaptionTrack(storyboard): render() -> str (WebVTT) and problems() -> List[str].
- contrast/contrast.py, ColourContrast: too_low(pairs) -> List[str].
- card/card.py, TitleCard(root): the static texts(svg) and text_fills(svg), and problems(storyboard) -> List[str].
- page/page.py, DemoPage: problems(text, storyboard) -> List[str].
- scan/scan.py, RecordScan(user=None, host=None): findings(name, text) -> List[str].
- record/record.py, TextRecord: the static parse(text) -> List[RecordEntry], with RecordEntry(scene_id, kind, caption, command, card, output). Its format, per scene in order: "== &lt;NN> &lt;scene id> &lt;kind> ==", one "caption: &lt;line>" per caption line, then "card: &lt;file>" for a card scene, or "$ &lt;command>" and the masked output lines for a terminal scene. Entries are joined by one empty line, and the text ends with "\n".
- From the manual's tests: ManualTranscript (tests/layout/documentation/manual/transcript/transcript.py) and OutputMask (tests/layout/documentation/manual/mask/mask.py).

### <a id="k08"></a>K08: Tests of the Demo section of the site

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/test_site.py`

**Done when:** `uv run ruff check tests/layout/documentation/test_site.py` passes, and `uv run pytest tests/layout/documentation/test_site.py -n 2` fails only on the demo page and the navigation, which do not exist yet.

**Brief:**

Change `TestDocumentationSite` in `tests/layout/documentation/test_site.py` for the demo page of REQ-T11-09 criterion 20 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and the navigation of REQ-T11-02 (docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md): the site has a navigation with "the demo of REQ-T11-09".
- Add `DEMO_PAGES = ["demo/index.md"]`, append `"Demo"` to `SECTIONS`, and extend `test_the_navigation_is_exactly_the_planned_one` with `self._paths(nav[5]) == self.DEMO_PAGES`.
- Add `test_the_demo_page_is_not_excluded`, in the way of the benchmark one.
- Add `test_the_demo_page_its_poster_and_its_captions_are_built`, on `built_site`: `site/demo/index.html`, `site/demo/poster.svg` and `site/demo/hscaffold-demo.vtt` exist, and the page holds a `<video` with `poster="poster.svg"`.
- Add `test_every_image_of_the_demo_page_has_a_text_alternative`, as the benchmark one does (NFR-ACC-07, docs/specs/05-non-functional/accessibility.md).
- Add `test_the_demo_page_is_built_without_a_rendered_video`: no `site/demo/hscaffold-demo.mp4` is needed, and the strict build still exits 0 (criterion 20).

Keep every other test as it is. The home page link to the demo is left to T9.69, as TICKET.md says.

Interface (the tests and the code meet on it): Navigation contract of mkdocs.yml, read by TestDocumentationSite:
- The nav sections are, in order, ["Home", "User manual", "Technical documentation", "Head-to-head", "Benchmark", "Demo"]. The sixth is "- Demo:" listing only "- demo/index.md".
- exclude_docs excludes nothing of demo/index.md.
- docs/demo/ holds index.md (first line "# ..."), poster.svg (a copy of packaging/demo/card/opening.svg) and hscaffold-demo.vtt (a copy of packaging/demo/hscaffold-demo.vtt). No MP4 is committed.
- After mkdocs build --strict: site/demo/index.html, site/demo/poster.svg and site/demo/hscaffold-demo.vtt exist.
- The page holds &lt;video controls poster="poster.svg" ...> with &lt;source src="hscaffold-demo.mp4" type="video/mp4">, &lt;track kind="captions" src="hscaffold-demo.vtt" srclang="en" label="English" default>, and a fallback &lt;img src="poster.svg" alt="..."> with a non-empty alt.
- Every &lt;img> of site/demo/index.html has a non-empty alt.

### <a id="k09"></a>K09: The storyboard reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/storyboard/storyboard.py`
- `tests/layout/documentation/demo/storyboard/scene.py`
- `tests/layout/documentation/demo/storyboard/style.py`

**Done when:** `uv run pytest tests/layout/documentation/demo/storyboard -n 2` passes, and `uv run ruff check tests/layout/documentation/demo/storyboard` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the three data holders of the storyboard and its reader, as the interface pins them, for REQ-T11-09 criteria 1 and 13 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md). They are test helpers, written like those of `tests/layout/documentation/benchmark/data/`:
- one NamedTuple per file, with a Google docstring that lists every field under `Attributes:`;
- `from __future__ import annotations` first, then the import group comments;
- `List` and `Optional` from `typing`, and no `Any` or `object`.

`Storyboard.read` loads the YAML with `yaml.safe_load` and `encoding="utf-8"`, maps the kebab-case keys to the fields, and raises `ValueError` with the key named for each refusal the interface lists. Keep each file in the line of the convention tests (`uv run pytest tests/convention -n 2`): no module-level code but the classes. Do not change the tests of K01. If one is wrong, report it in `blocked_by`.

Interface (the tests and the code meet on it): Data holders in tests/layout/documentation/demo/storyboard/ (typing.NamedTuple, with no ClassVar inside a NamedTuple):
- style.py: class Style(NamedTuple): font: str; font_version: str; font_licence: str; font_size_px: int; columns: int; width_px: int; height_px: int; frame_rate: int; background: str; foreground: str; accent: str; caption_foreground: str; caption_background: str; prompt: str.
- scene.py: class Scene(NamedTuple): id: str; kind: str ("card" or "terminal"); duration_s: float; caption: List[str]; chapter: str (a page name of docs/manual/, such as "f04-specifications.md"); command: Optional[str]; card: Optional[str] (a file name of packaging/demo/card/); topic: Optional[str]; not_live: Optional[str].
- storyboard.py: class Storyboard(NamedTuple): version: str; typing_ms: int; short_start_s: float; short_end_s: float; style: Style; scenes: List[Scene].
  - @staticmethod def read(path: Path) -> Storyboard: reads the YAML file with yaml.safe_load and encoding="utf-8". Keys are kebab-case. At the top level: version (str), typing-ms (int), short-cut (a mapping with start-s and end-s, numbers), style (a mapping with font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt) and scenes (a list of mappings with id, kind, duration-s, caption (a list of strings) and chapter, and the optional command, card, topic and not-live). It raises ValueError, naming the key, when the file is not a mapping, a required key is missing, a key is unknown, a value has the wrong type (a bool is no number, an int is a valid float), kind is neither card nor terminal, a terminal scene has no command, a card scene has no card, a caption is not a list of strings, or two scenes share an id. It judges no value beyond its type: the bounds are DemoCheck's.
  - def total_s(self) -> float: the sum of the scene durations.
  - def start_s(self, index: int) -> float: the sum of the durations of the scenes before scenes[index].
  - def terminal_scenes(self) -> List[Scene]: the terminal scenes, in storyboard order.
  - def card_scenes(self) -> List[Scene]: the card scenes, in storyboard order.

### <a id="k14"></a>K14: The cut probe

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/probe/probe.py`

**Done when:** The `TestCutProbe` tests of `uv run pytest tests/layout/documentation/demo/probe/test_probe.py -n 2` pass, but for the committed-GIF test, which waits for K19. `uv run ruff check tests/layout/documentation/demo/probe` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `CutProbe` in `tests/layout/documentation/demo/probe/probe.py`, exactly as the interface pins it. It judges the ffprobe JSON and the bytes of the two cuts: the main cut of REQ-T11-09 criterion 10 and the GIF of criterion 11 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).
- `faststart` walks the top-level MP4 boxes (a 32-bit size and a 4-character type, a size of 1 meaning a 64-bit size follows).
- `loops` finds the NETSCAPE2.0 application extension and reads its loop count.
- `gif_width_px` reads the logical screen width.

The workflow and the render script of the same tests are K18's. This task writes only the probe. Write it as a test helper: Google docstrings, the two banners, `typing` generics, `pydantic.JsonValue` for the probe dictionary, and no module-level code. Do not change K06's tests. Report a wrong test in `blocked_by`.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):
- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = "h264"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000
- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000
- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:
  - "duration": format.duration outside 60 to 120 s;
  - "width" and "height": the first video stream is not exactly 1920 by 1080;
  - "frame rate": its r_frame_rate (such as "30/1") is not 30;
  - "codec": its codec_name is not h264;
  - "audio": a stream has codec_type audio;
  - "weight": size_bytes is over 25,000,000;
  - "index": faststart is False.
- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: "duration" outside 10 to 30 s, "width" over 1200, "weight" over 5,000,000, "loop" when loops is False.
- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.
- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.
- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.
(JsonValue is pydantic.JsonValue.)
Workflow contract of .github/workflows/demo.yml:
- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither "latest" nor "*".
- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including "packaging/demo/**", "docs/manual/**", "docs/demo/**", "assets/logo.svg", "assets/demo/**", "src/hscaffold/command/**", "tests/layout/documentation/demo/**" and ".github/workflows/demo.yml", and also workflow_call and workflow_dispatch.
- The top-level permissions are contents: read, and the text holds no "secrets.".
- One job render, with runs-on "ubuntu-24.04" and a timeout-minutes.
- A step whose run holds "bash packaging/demo/render.sh", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.
- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.
Contract of packaging/demo/render.sh: its first line is "#!/usr/bin/env bash", and it holds "set -euo pipefail". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.

### <a id="k10"></a>K10: The recording tape generator and reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/tape/tape.py`

**Done when:** `uv run pytest tests/layout/documentation/demo/tape -n 2` passes, and `uv run ruff check tests/layout/documentation/demo/tape` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RecordingTape` in `tests/layout/documentation/demo/tape/tape.py`, exactly as the interface pins it. It writes the VHS tape from the storyboard and reads back what a tape types, shown or hidden. This serves REQ-T11-09 criteria 2, 5 and 13 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and D64 (docs/specs/06-decisions/distribution/d64-promotion.md).
- VHS is &lt;https://github.com/charmbracelet/vhs>: `Set`, `Type`, `Enter`, `Sleep`, `Hide` and `Show` are its commands.
- `typed` raises `ValueError` for an unquoted `Type` line.

Write it as a test helper with Google docstrings, the two method banners, the import group comments, `typing` generics, and no module-level code. Do not change K02's tests. Report a wrong test in `blocked_by`.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/tape/tape.py, class RecordingTape (a plain class, no base):
- PREPARATION: ClassVar[Tuple[str, ...]] = ("export PS1='$ '", "clear"): the only commands typed while hidden.
- SHELL: ClassVar[str] = "bash".
- HEADER: ClassVar[str] = "# Written from packaging/demo/storyboard.yaml by RecordingTape: do not edit it by hand."
- def __init__(self, storyboard: Storyboard) -> None
- def render(self) -> str: the VHS tape, lines joined by "\n" and ending with "\n", in this order:
  - HEADER;
  - Set Shell "bash"; Set FontFamily "&lt;style.font>"; Set FontSize &lt;style.font_size_px>; Set Width &lt;style.width_px>; Set Height &lt;style.height_px>; Set Framerate &lt;style.frame_rate>; Set TypingSpeed &lt;typing_ms>ms;
  - Set Theme &lt;json.dumps(theme, sort_keys=True)>, where theme holds at least "background": style.background and "foreground": style.foreground;
  - Hide; for each PREPARATION command, Type "&lt;command>" then Enter; Show;
  - then, for each terminal scene in order: Type "&lt;command>" (written Type `<command>` with backticks when the command holds a double quote), Enter, Sleep &lt;s>s where s = duration_s - len(command) * typing_ms / 1000 formatted with one decimal, then Hide, Type "clear", Enter, Show.
  - There is no Output line: render.sh gives the output file.
- @staticmethod def typed(text: str) -> List[Tuple[bool, str]]: every Type line in order, as (shown, typed text). shown is False between a Hide line and the next Show line. The quotes ("..." or `...`) are removed, and blank lines and lines starting with # are ignored. It raises ValueError for a Type line whose text is not quoted.
- @staticmethod def shown_commands(text: str) -> List[str]: the typed texts of the shown Type lines, in order.
- @staticmethod def hidden_commands(text: str) -> List[str]: the typed texts of the hidden Type lines, in order.
- @staticmethod def settings(text: str) -> Dict[str, str]: each line Set &lt;Name> &lt;value> as Name -> value, the surrounding double quotes removed.
Built on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene], total_s() -> float and start_s(index: int) -> float. Style (style.py) has the fields font: str, font_version: str, font_licence: str, font_size_px: int, columns: int, width_px: int, height_px: int, frame_rate: int, background: str, foreground: str, accent: str, caption_foreground: str, caption_background: str and prompt: str. Scene (scene.py) has the fields id: str, kind: str ("card" or "terminal"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].

### <a id="k11"></a>K11: The caption track and the colour contrast

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/caption/caption.py`
- `tests/layout/documentation/demo/caption/cue.py`
- `tests/layout/documentation/demo/contrast/contrast.py`

**Done when:** `uv run pytest tests/layout/documentation/demo/caption tests/layout/documentation/demo/contrast -n 2` passes, and `uv run ruff check tests/layout/documentation/demo/caption tests/layout/documentation/demo/contrast` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `Cue`, `CaptionTrack` and `ColourContrast`, exactly as the interface pins them.
- The captions are generated as WebVTT from the storyboard, and their text rules are checked: REQ-T11-09 criterion 14 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).
- The contrast is the WCAG 2.2 ratio of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md): relative luminance from sRGB with the 0.03928 threshold, at least 4.5 to 1.

Write them as test helpers: one class per file, Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`, the two method banners, `typing` generics, and no module-level code. Do not change K03's tests. Report a wrong test in `blocked_by`.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/caption/cue.py: class Cue(NamedTuple): start_s: float; end_s: float; lines: List[str].
Module tests/layout/documentation/demo/caption/caption.py: class CaptionTrack (a plain class):
- CUE_LINES_MAX: ClassVar[int] = 2
- LINE_CHARS_MAX: ClassVar[int] = 42
- AMERICAN: ClassVar[Tuple[str, ...]] = ("color", "behavior", "center", "initialize", "organize", "analyze", "favorite", "catalog", "canceled", "gray")
- def __init__(self, storyboard: Storyboard) -> None
- def render(self) -> str: "WEBVTT", an empty line, then one cue per scene with a non-empty caption, numbered from 1. A cue is its number line, the line "HH:MM:SS.mmm --> HH:MM:SS.mmm" (from storyboard.start_s(i) to start_s(i) + duration_s) and its caption lines. The cues are joined by one empty line, and the text ends with "\n". Example: "WEBVTT\n\n1\n00:00:00.000 --> 00:00:05.000\nFirst line\n\n2\n00:00:05.000 --> 00:00:09.500\nSecond\n".
- @staticmethod def cues(text: str) -> List[Cue]: parses a WebVTT text. It raises ValueError when the first line is not WEBVTT or a timing line is malformed.
- def problems(self) -> List[str]: "&lt;scene id>: &lt;problem>" for each scene whose caption is empty, holds more than CUE_LINES_MAX lines, holds a line longer than LINE_CHARS_MAX characters, holds an em dash (U+2014), or holds a word of AMERICAN (a whole word, case-insensitive). It judges the text only: the reading time is DemoCheck's pacing rule.
Module tests/layout/documentation/demo/contrast/contrast.py: class ColourContrast (a plain class):
- RATIO_MIN: ClassVar[float] = 4.5
- def ratio(self, first: str, second: str) -> float: the WCAG 2.2 contrast ratio of two colours written "#RRGGBB" or "#RGB", case-insensitive, from their relative luminance: (L1 + 0.05) / (L2 + 0.05), the lighter first. It is symmetric, and black on white gives 21.0. It raises ValueError for any other spelling.
- def too_low(self, pairs: Sequence[Tuple[str, str]]) -> List[str]: "&lt;first> on &lt;second>: &lt;ratio formatted .2f>" for each pair whose ratio is under RATIO_MIN, in order.
Built on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and total_s() -> float, start_s(index: int) -> float, terminal_scenes() -> List[Scene] and card_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str ("card" or "terminal"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].

### <a id="k12"></a>K12: The text record and its scan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K15](#k15), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/record/record.py`
- `tests/layout/documentation/demo/record/entry.py`
- `tests/layout/documentation/demo/scan/scan.py`

**Done when:** `uv run pytest tests/layout/documentation/demo/scan -n 2` passes. `uv run pytest tests/layout/documentation/demo/record -n 2` passes, but for `test_the_committed_record_is_the_one_the_sample_gives`, which waits for the storyboard and the record of K16. `uv run ruff check tests/layout/documentation/demo/record tests/layout/documentation/demo/scan` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RecordEntry`, `TextRecord` and `RecordScan`, exactly as the interface pins them.
- `TextRecord` runs the storyboard's terminal commands, in order, in one sample project, with the manual's own `ManualSandbox` (`tests/layout/documentation/manual/sandbox/sandbox.py`). It masks each output with the manual's `OutputMask` (`tests/layout/documentation/manual/mask/mask.py`), and writes the record in the pinned format. This gives the same project, commit identity, PATH without an AI coding tool, stand-in token and closed proxy as the manual's tests: REQ-T11-09 criteria 3, 6, 7 and 9 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), REQ-T11-03 (docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md).
- `environment_file` gives render.sh the same environment for VHS. Put the console script's folder first on PATH, and do not add another folder.
- `RecordScan` follows REQ-T11-09 criterion 18 and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md). A finding never quotes the text found.

Do not change the manual's helpers or K04's tests. Report a problem in one of them in `blocked_by`. Write them as test helpers: Google docstrings, the two banners, `typing` generics, and no module-level code.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/record/entry.py: class RecordEntry(NamedTuple): scene_id: str; kind: str; caption: List[str]; command: Optional[str]; card: Optional[str]; output: str.
Module tests/layout/documentation/demo/record/record.py: class TextRecord (a plain class):
- RECORD: ClassVar[str] = "assets/demo/hscaffold-demo.txt"
- RENDER_VARIABLE: ClassVar[str] = "HSCAFFOLD_DEMO_RENDER"
- ENVIRONMENT_FILE: ClassVar[str] = "sample.env"
- SAMPLE_FOLDER: ClassVar[str] = "sample"
- AGAIN: ClassVar[str] = "The text record differs from assets/demo/hscaffold-demo.txt: render the video again with bash packaging/demo/render.sh --update."
- def __init__(self, storyboard: Storyboard) -> None
- def text(self, outputs: Mapping[str, str]) -> str: the record, where outputs maps a terminal scene id to its masked output. For each scene in order, an entry of these lines:
  - the header "== &lt;NN> &lt;scene id> &lt;kind> ==", NN counted from 01 on two digits;
  - one "caption: &lt;line>" per caption line;
  - for a card scene, "card: &lt;card file>";
  - for a terminal scene, "$ &lt;command>", then the lines of its output (none when it is empty).
  The entries are joined by one empty line, and the text ends with "\n". It holds no duration and no manual line number, so a change of the manual's prose changes nothing.
- def record(self, base: Path) -> str: creates ManualSandbox(base).create() (tests/layout/documentation/manual/sandbox/sandbox.py), runs each terminal scene's command in storyboard order in that one sandbox with sandbox.run(shlex.split(command)[1:]).output(), masks each output with OutputMask(sandbox.root, sandbox.home, importlib.metadata.version("harness-scaffold")).mask (tests/layout/documentation/manual/mask/mask.py), and returns self.text(outputs).
- def environment_file(self, sandbox: ManualSandbox) -> str: one line "export NAME=&lt;shlex.quote(value)>" per variable of sandbox.environment(), sorted by name. PATH is the folder of sandbox.script(), then os.pathsep, then sandbox.environment()["PATH"]. The text ends with "\n".
- @staticmethod def parse(text: str) -> List[RecordEntry]: reads a record back. An output is the lines after the "$ " line up to the next header, the one empty separating line removed. It raises ValueError for a header that is not "== &lt;NN> &lt;id> &lt;card|terminal> ==".
Module tests/layout/documentation/demo/scan/scan.py: class RecordScan (a plain class):
- TOKENS: ClassVar[Tuple[Tuple[str, str], ...]]: (kind, regular expression) pairs: private-key "-----BEGIN [A-Z ]*PRIVATE KEY-----"; github-token "gh[pousr]_[A-Za-z0-9]{20,}" and "github_pat_[A-Za-z0-9_]{20,}"; gitlab-token "glpat-[A-Za-z0-9_-]{20,}"; pypi-token "pypi-[A-Za-z0-9_-]{50,}"; aws-key "AKIA[0-9A-Z]{16}"; api-key "sk-[A-Za-z0-9]{20,}"; slack-token "xox[abp]-[A-Za-z0-9-]{10,}".
- MACHINE_PATHS: ClassVar[Tuple[str, ...]] = ("/home/", "/Users/", "/root/", "/tmp/", "/var/folders/", "/runner/", "C:\\Users\\", "C:/Users/")
- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("&lt;project>", "&lt;home>")
- ALLOWED_DOMAIN: ClassVar[str] = "example.invalid"
- NAME_CHARS_MIN: ClassVar[int] = 4
- def __init__(self, user: Optional[str] = None, host: Optional[str] = None) -> None: None stands for getpass.getuser() and socket.gethostname().
- def findings(self, name: str, text: str) -> List[str]: "&lt;name>:&lt;line>: &lt;kind>" for each finding, line counted from 1, never the text found. The kinds are the TOKENS kinds, "machine-path", "placeholder" (a masked project or home folder, which the video would show as a machine path), "user-name", "host-name" (a whole word, case-insensitive, searched only when at least NAME_CHARS_MIN characters long) and "e-mail" (an address whose domain is not ALLOWED_DOMAIN).
Built on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene]. Scene (scene.py) has the fields id: str, kind: str ("card" or "terminal"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str).

### <a id="k13"></a>K13: The title card and demo page checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K09](#k09) | [K15](#k15), [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/card/card.py`
- `tests/layout/documentation/demo/page/page.py`

**Done when:** `uv run pytest tests/layout/documentation/demo/card tests/layout/documentation/demo/page -n 2` passes, and `uv run ruff check tests/layout/documentation/demo/card tests/layout/documentation/demo/page` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `TitleCard` and `DemoPage`, exactly as the interface pins them.
- `TitleCard` checks the SVG cards. Its rules are REQ-T11-09 criteria 1 and 15 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md): the logo and its tagline on the opening card; the install command of the manual's install page, the site and repository addresses of `mkdocs.yml`, and the version on the closing card. Parse the SVG with `xml.etree.ElementTree` and ignore namespaces. Read `mkdocs.yml` line by line with the pinned regular expression, not as YAML, because of its `!ENV` tag.
- `DemoPage` checks `docs/demo/index.md` for REQ-T11-09 criterion 20 and the text alternative of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md).

Write them as test helpers: Google docstrings, the two banners, `typing` generics, and no module-level code. Do not change K05's tests. Report a wrong test in `blocked_by`.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/card/card.py: class TitleCard (a plain class):
- FOLDER: ClassVar[str] = "packaging/demo/card"; LOGO: ClassVar[str] = "assets/logo.svg"; MARK: ClassVar[str] = "assets/logo-mark.svg"; INSTALL: ClassVar[str] = "docs/manual/install.md"; SITE: ClassVar[str] = "mkdocs.yml"
- def __init__(self, root: Path) -> None
- @staticmethod def texts(svg: str) -> List[str]: the text of each &lt;text> element in document order, its &lt;tspan>s joined by one space, whitespace collapsed and XML entities decoded (parsed with xml.etree.ElementTree, namespaces ignored).
- @staticmethod def text_fills(svg: str) -> List[str]: the fill of each &lt;text> element, or of its nearest ancestor that has one, in order.
- @staticmethod def background(svg: str) -> Optional[str]: the fill of the first &lt;rect> that covers the whole viewBox, None when there is none.
- def install_commands(self) -> List[str]: the non-empty lines, stripped, of the &#96;&#96;&#96;shell blocks of docs/manual/install.md.
- def addresses(self) -> List[str]: site_url then repo_url of mkdocs.yml, read line by line with the regular expression ^(site_url|repo_url):\s*(\S+)$, the scheme (https://) and a trailing slash removed.
- def problems(self, storyboard: Storyboard) -> List[str]: "&lt;card file>: &lt;problem>" for:
  - a card scene whose card file is missing from FOLDER;
  - a card whose viewBox is not "0 0 &lt;style.width_px> &lt;style.height_px>", or whose background() is not style.background (case-insensitive);
  - for the first card scene's card, each d attribute of a &lt;path> of assets/logo-mark.svg that the card does not hold, and each text of assets/logo.svg (its wordmark and tagline) missing from texts(card);
  - for the last card scene's card, no install_commands() entry inside any of its texts, either address missing from its texts, or storyboard.version missing from its texts.
Module tests/layout/documentation/demo/page/page.py: class DemoPage (a plain class):
- PAGE: ClassVar[str] = "docs/demo/index.md"; VIDEO: ClassVar[str] = "hscaffold-demo.mp4"; CAPTIONS: ClassVar[str] = "hscaffold-demo.vtt"; POSTER: ClassVar[str] = "poster.svg"
- def problems(self, text: str, storyboard: Storyboard) -> List[str]: one problem sentence for each of:
  - the first line does not start with "# ";
  - no &lt;video> element with the controls attribute and poster="poster.svg";
  - no &lt;source src="hscaffold-demo.mp4" type="video/mp4"> inside it;
  - no &lt;track kind="captions" src="hscaffold-demo.vtt" srclang="en" label="..."> inside it;
  - no &lt;img src="poster.svg"> with a non-empty alt inside it;
  - the ordered list of the scenes (lines starting "&lt;n>. ") does not hold one item per scene, in order, each holding " ".join(scene.caption) and the link "](../manual/&lt;scene.chapter>)". Each missing or misplaced item is one problem.
Built on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and card_scenes() -> List[Scene] and terminal_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str ("card" or "terminal"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].

### <a id="k15"></a>K15: The demo check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/demo/check.py`

**Done when:** `uv run pytest tests/layout/documentation/demo/test_check.py -n 2` passes: the clean set gives no problem, and each of the 15 broken fixtures gives exactly one. `uv run ruff check tests/layout/documentation/demo/check.py` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `DemoCheck` in `tests/layout/documentation/demo/check.py`, exactly as the interface pins it, in the way of `tests/layout/documentation/benchmark/check.py`. It runs every rule of the screencast in the pinned order, each problem prefixed by its rule, with the schema problem alone when the storyboard cannot be read.

The rules are REQ-T11-09 criteria 1 and 5 to 21 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md):
- every command shown is a `$ hscaffold` command of a `console` block of `docs/manual/`, character for character, and its output is the manual's under the same masks: D64 (docs/specs/06-decisions/distribution/d64-promotion.md), REQ-T11-03 (docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md);
- the hidden part only prepares;
- what cannot run live is only named;
- the captions, the pacing and the style;
- the contrast of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md);
- the cards of D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md);
- the scan of REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md);
- the committed generated files, the page and the record.

Reuse the helpers of the demo folder and of the manual. Define no rule a second time. Each broken fixture of K07 must give exactly one problem. If one gives two because a fixture is wrong, report it in `blocked_by` rather than bending a rule. Write it as a test helper: Google docstrings, the two banners, `typing` generics, and no module-level code.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/check.py: class DemoCheck (a plain class):
- Paths: STORYBOARD = "packaging/demo/storyboard.yaml"; TAPE = "packaging/demo/hscaffold-demo.tape"; CAPTIONS = "packaging/demo/hscaffold-demo.vtt"; SITE_CAPTIONS = "docs/demo/hscaffold-demo.vtt"; SITE_POSTER = "docs/demo/poster.svg"; RECORD = "assets/demo/hscaffold-demo.txt"; MANUAL = "docs/manual"; CARDS = "packaging/demo/card" (ClassVar[str]).
- TOPICS: ClassVar[Tuple[str, ...]] = ("version", "health", "specification", "impact", "rule", "workflow", "ticket", "upgrade", "adoption")
- Style bounds: FONT_LICENCE = "OFL-1.1"; FONT_SIZE_PX_MIN = 22; COLUMNS_MAX = 100; WIDTH_PX = 1920; HEIGHT_PX = 1080; FRAME_RATE = 30; PROMPT = "$ ".
- Pacing bounds: TYPING_MS_MIN = 40; TYPING_MS_MAX = 60; SCENE_S_MIN = 3.0; OUTPUT_S_MIN = 2.5; WORDS_PER_S = 3.0; MAIN_S_MIN = 60.0; MAIN_S_MAX = 120.0; SHORT_S_MIN = 10.0; SHORT_S_MAX = 30.0.
- def __init__(self, root: Path) -> None
- def problems(self) -> List[str]: every problem, each starting "&lt;rule>: ", the rules in this order:
  - schema: Storyboard.read(root/STORYBOARD) raises ValueError. It is then the only problem returned.
  - style: one per breach of the style: font_licence not OFL-1.1, font_size_px under 22, columns over 100, width_px, height_px or frame_rate not 1920, 1080 or 30, prompt not "$ ".
  - pacing: at most one per scene:
    - a card scene shorter than max(3.0, words of its caption / 3.0);
    - a terminal scene shorter than 3.0, or whose duration_s - len(command) * typing_ms / 1000 is under max(2.5, words / 3.0).
    Then one each for: typing_ms outside 40 to 60; total_s() outside 60 to 120; a short cut not within 0 to total_s(), or whose length is outside 10 to 30.
  - topic: "topic: &lt;topic>" for each TOPICS value that no terminal scene has as its topic.
  - command: each shown command of the committed tape (RecordingTape.shown_commands) that is not, character for character, the text of a TranscriptCommand of its scene's chapter page root/MANUAL/&lt;chapter>, read with ManualTranscript(path).commands() (a missing page counts as not found). Also one problem when the shown commands differ from the storyboard's terminal commands in order.
  - hidden: each hidden command of the committed tape that is not in RecordingTape.PREPARATION.
  - output: each terminal entry of the committed record whose command was found in its chapter, and whose output differs from OutputMask(Path("/demo/project"), Path("/demo/home"), importlib.metadata.version("harness-scaffold")).mask() of the expected output of the first command of that text in the chapter. The record's output is masked the same way before the comparison.
  - live: no scene has not_live; a not_live text is a storyboard command or is inside a shown command of the tape; a not_live text appears neither in its scene's caption (joined by spaces) nor in TitleCard.texts of its scene's card.
  - caption: each CaptionTrack(storyboard).problems() entry.
  - contrast: each ColourContrast().too_low() entry for the pairs (foreground, background), (caption_foreground, caption_background), (accent, background) of the style, and (fill, style.background) for each TitleCard.text_fills of each card.
  - card: each TitleCard(root).problems(storyboard) entry.
  - scan: RecordScan().findings(RECORD, record text) and RecordScan().findings(TAPE, tape text).
  - stale: the committed tape differs from RecordingTape(storyboard).render(), reported only when the tape gave no command or hidden problem; the packaging VTT differs from CaptionTrack(storyboard).render(); SITE_CAPTIONS differs from the packaging VTT; SITE_POSTER differs from the first card scene's card file. A missing file is stale.
  - page: each DemoPage().problems(text, storyboard) entry for docs/demo/index.md, or one problem when the page is missing.
  - record: one problem when the committed record is missing, TextRecord.parse raises ValueError, or its entries' (scene_id, kind, command, card) differ from the storyboard's scenes in order.
Built on these modules of tests/layout/documentation/demo/:
- storyboard/storyboard.py, Storyboard(NamedTuple): version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style, scenes: List[Scene]; the static read(path: Path) -> Storyboard, which raises ValueError; total_s() -> float; start_s(index: int) -> float; terminal_scenes() and card_scenes() -> List[Scene].
- Style, in storyboard/style.py: the fields font, font_version, font_licence, font_size_px, columns, width_px, height_px, frame_rate, background, foreground, accent, caption_foreground, caption_background, prompt.
- Scene, in storyboard/scene.py: the fields id, kind ("card" or "terminal"), duration_s, caption: List[str], chapter, command, card, topic, not_live.
- The storyboard YAML keys are kebab-case: version, typing-ms, short-cut {start-s, end-s}, style {font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt}, scenes [{id, kind, duration-s, caption, chapter, command, card, topic, not-live}].
- tape/tape.py, RecordingTape(storyboard): render() -> str, PREPARATION, and the static typed, shown_commands and hidden_commands(text). The tape's shown part is what sits between Show and Hide lines, and a typed line is Type "..." or Type `...`.
- caption/caption.py, CaptionTrack(storyboard): render() -> str (WebVTT) and problems() -> List[str].
- contrast/contrast.py, ColourContrast: too_low(pairs) -> List[str].
- card/card.py, TitleCard(root): the static texts(svg) and text_fills(svg), and problems(storyboard) -> List[str].
- page/page.py, DemoPage: problems(text, storyboard) -> List[str].
- scan/scan.py, RecordScan(user=None, host=None): findings(name, text) -> List[str].
- record/record.py, TextRecord: the static parse(text) -> List[RecordEntry], with RecordEntry(scene_id, kind, caption, command, card, output). Its format, per scene in order: "== &lt;NN> &lt;scene id> &lt;kind> ==", one "caption: &lt;line>" per caption line, then "card: &lt;file>" for a card scene, or "$ &lt;command>" and the masked output lines for a terminal scene. Entries are joined by one empty line, and the text ends with "\n".
- From the manual's tests: ManualTranscript (tests/layout/documentation/manual/transcript/transcript.py) and OutputMask (tests/layout/documentation/manual/mask/mask.py).

### <a id="k16"></a>K16: The screencast's sources and its text record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `packaging/demo/storyboard.yaml`
- `packaging/demo/hscaffold-demo.tape`
- `packaging/demo/hscaffold-demo.vtt`
- `packaging/demo/card/opening.svg`
- `packaging/demo/card/closing.svg`
- `assets/demo/hscaffold-demo.txt`

**Done when:** `uv run pytest tests/layout/documentation/demo/storyboard tests/layout/documentation/demo/tape tests/layout/documentation/demo/caption tests/layout/documentation/demo/card tests/layout/documentation/demo/record tests/layout/documentation/demo/scan -n 2` passes, `test_the_committed_record_is_the_one_the_sample_gives` included. The committed tape and VTT equal what `RecordingTape` and `CaptionTrack` render from the storyboard.

**Brief:**

Write the sources of the video in `packaging/demo/` and its committed text record, as REQ-T11-09 criteria 1, 3, 5 to 8 and 12 to 16 state (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), with D64 (docs/specs/06-decisions/distribution/d64-promotion.md), D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) and the repository layout (docs/specs/03-technical/repository-layout.md).

`storyboard.yaml`, with the kebab-case keys of `Storyboard.read`:
- `version` is `pyproject.toml`'s `project.version`, and `typing-ms` is 50.
- The style: JetBrains Mono, `font-licence: OFL-1.1`, `font-size-px` of 22 or more, `columns: 100`, 1920 by 1080 at 30 frames a second, the logo's colours (read them from `assets/logo.svg`) on a dark background, every text pair at a contrast of at least 4.5 to 1, and `prompt: "$ "`.
- The scenes: an opening card first (`opening.svg`, chapter `index.md`) and a closing card last (`closing.svg`, chapter `install.md`). Between them, one terminal scene for each topic of criterion 16: version, health, specification, impact, rule, workflow, ticket, upgrade and adoption.
- Each command is taken character for character from a `$ hscaffold` line of a `console` block of the scene's chapter in `docs/manual/`. Read the chapters, and pick commands whose outputs hold no project or home path, so that the video shows no machine path.
- At least one `not-live` entry, such as tickets run by parallel agents, named only in a caption or on the closing card, with its chapter.
- Captions of one or two lines of at most 42 characters, in plain British English with no em dash.
- Durations that keep each scene at 3 s or more, each output at 2.5 s or more and at least one second for every three words of its caption, a total of 60 to 120 s, and a `short-cut` of 10 to 30 s.

The cards are SVG with `viewBox="0 0 1920 1080"` and a full-size background rect of `style.background`.
- `opening.svg` holds the paths of `assets/logo-mark.svg` inline, and the wordmark and tagline texts of `assets/logo.svg`.
- `closing.svg` holds the install command of a `shell` block of `docs/manual/install.md`, the addresses `gpbcom.github.io/harness-scaffold` and `github.com/gpbcom/harness-scaffold`, and the version.

Generate `hscaffold-demo.tape` with `RecordingTape(storyboard).render()` and `hscaffold-demo.vtt` with `CaptionTrack(storyboard).render()`. For example, run `uv run python -c` from the repository root, importing `tests.layout.documentation.demo...`. Never edit them by hand.

Write the record with `HSCAFFOLD_DEMO_RENDER=build/demo uv run pytest tests/layout/documentation/demo/record -n 0`, then copy `build/demo/hscaffold-demo.txt` to `assets/demo/hscaffold-demo.txt`. If a command's recorded output differs from its manual block because of the order the scenes run in, change the order or the command, never the manual. The optional site scene of criterion 17 is left out.

### <a id="k18"></a>K18: The render script and the render job

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K12](#k12), [K14](#k14) | [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `packaging/demo/render.sh`
- `.github/workflows/demo.yml`
- `.github/workflows/automerge.yml`
- `tests/ci/workflows/test_gitflow_workflows.py`

**Done when:** `uv run pytest tests/layout/documentation/demo/workflow -n 2` passes. `bash -n packaging/demo/render.sh` and `uv run python -c "import yaml; yaml.safe_load(open('.github/workflows/demo.yml'))"` succeed.

**Brief:**

Write the render pipeline of REQ-T11-09 criteria 2, 3, 4, 10 to 12 and 14 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), to the pinned contract.

`packaging/demo/render.sh` is bash, so that no Python of `packaging/` starts a process outside an AsyncRunnable (REQ-T01-10). Its steps:
1. Write the text record, the sample project and its environment with `HSCAFFOLD_DEMO_RENDER=<folder> uv run pytest tests/layout/documentation/demo/record -n 0`. The test fails with `TextRecord.AGAIN` when the record differs; with `--update`, go on and copy.
2. Rasterise each card of the storyboard with Playwright's screenshot command (`uv run playwright screenshot --viewport-size "1920, 1080" file://...`) into `<folder>/card/<name>.png`, and copy the first one to `<folder>/poster.png`.
3. Run `vhs` on `packaging/demo/hscaffold-demo.tape` from the sample project, with `sample.env` sourced, to `<folder>/terminal.mp4`.
4. Build the main cut with `ffmpeg`:
   - the card clips for their storyboard durations and the terminal clip, concatenated;
   - the captions of `packaging/demo/hscaffold-demo.vtt` burnt in with the subtitles filter, in the storyboard's font and caption colours;
   - `libx264`, `yuv420p`, 30 frames a second, `-movflags +faststart`, `-an`;
   - written to `<folder>/hscaffold-demo.mp4`.
5. Cut the GIF from `short-cut` of the main cut, scaled to at most 1200 pixels wide, with palettegen and paletteuse and `-loop 0`, to `<folder>/hscaffold-demo.gif`.
6. Probe the cuts with `HSCAFFOLD_DEMO_RENDER=<folder> uv run pytest tests/layout/documentation/demo/probe -n 0`.
7. With `--update`, copy the GIF and the record into `assets/demo/`.

Read the storyboard values with `uv run python -c` and `Storyboard.read`. No path of the machine goes into a committed file (criterion 18).

`.github/workflows/demo.yml`, on `ubuntu-24.04`:
- Pin VHS, ttyd, ffmpeg and JetBrains Mono by exact version in the top-level `env`, and install them by those versions: GitHub release assets for VHS, ttyd and the font, and apt or a versioned static build for ffmpeg.
- Then `uv sync --locked`, `uv run playwright install --with-deps chromium`, `bash packaging/demo/render.sh` with `HSCAFFOLD_DEMO_RENDER: build/demo`, and `uv run pytest tests/layout/documentation/demo -n 2`.
- Upload the MP4, the GIF, the poster and the record with `actions/upload-artifact@v4`, `if-no-files-found: error` and a short retention.
- Use no secret, and set `permissions: contents: read`.
- Keep the header comment style of `docs-site.yml`.

The same tests check the cut probe, which is K14's.

Interface (the tests and the code meet on it): Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):
- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = "h264"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000
- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000
- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:
  - "duration": format.duration outside 60 to 120 s;
  - "width" and "height": the first video stream is not exactly 1920 by 1080;
  - "frame rate": its r_frame_rate (such as "30/1") is not 30;
  - "codec": its codec_name is not h264;
  - "audio": a stream has codec_type audio;
  - "weight": size_bytes is over 25,000,000;
  - "index": faststart is False.
- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: "duration" outside 10 to 30 s, "width" over 1200, "weight" over 5,000,000, "loop" when loops is False.
- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.
- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.
- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.
(JsonValue is pydantic.JsonValue.)
Workflow contract of .github/workflows/demo.yml:
- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither "latest" nor "*".
- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including "packaging/demo/**", "docs/manual/**", "docs/demo/**", "assets/logo.svg", "assets/demo/**", "src/hscaffold/command/**", "tests/layout/documentation/demo/**" and ".github/workflows/demo.yml", and also workflow_call and workflow_dispatch.
- The top-level permissions are contents: read, and the text holds no "secrets.".
- One job render, with runs-on "ubuntu-24.04" and a timeout-minutes.
- A step whose run holds "bash packaging/demo/render.sh", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.
- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.
Contract of packaging/demo/render.sh: its first line is "#!/usr/bin/env bash", and it holds "set -euo pipefail". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.

Plan change (person's standing approval): K18 also owns .github/workflows/automerge.yml. The new demo.yml (name: Screencast) runs on pull_request, so automerge.yml must wait for it (L-136): its `on.workflow_run.workflows` becomes exactly `[CI, gitflow, "Package binaries", "Package Homebrew", "Documentation site", Screencast]`, Screencast last, to match WAITED_FOR in tests/ci/workflows/test_gitflow_workflows.py. The change is under .github/workflows/, so the ticket's pull request gets the needs-person label.

### <a id="k17"></a>K17: The demo page of the site and its navigation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K08](#k08), [K13](#k13), [K16](#k16) | [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `docs/demo/index.md`
- `docs/demo/poster.svg`
- `docs/demo/hscaffold-demo.vtt`
- `mkdocs.yml`

**Done when:** `uv run pytest tests/layout/documentation/test_site.py tests/layout/documentation/demo/page -n 2` passes, and `DemoPage().problems(...)` of the committed page is `[]`. `uv run mkdocs build --strict --site-dir build/site` exits 0 with no warning and no rendered MP4.

**Brief:**

Write the site page of the demo and list it, as REQ-T11-09 criterion 20 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and REQ-T11-02 (docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) state, with the text alternative of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md).

`docs/demo/index.md`:
- A `# ` title and a short introduction in plain British English that claims nothing the video does not show (D64, docs/specs/06-decisions/distribution/d64-promotion.md).
- A raw HTML `<video controls preload="metadata" poster="poster.svg">` holding `<source src="hscaffold-demo.mp4" type="video/mp4">`, `<track kind="captions" src="hscaffold-demo.vtt" srclang="en" label="English" default>` and a fallback `<img src="poster.svg" alt="...">` with a real description.
- Then an ordered list with one item per scene of `packaging/demo/storyboard.yaml`, in order, each holding its caption lines joined by a space and a link `](../manual/<chapter>)`.

`docs/demo/poster.svg` is a byte copy of `packaging/demo/card/opening.svg`, and `docs/demo/hscaffold-demo.vtt` a byte copy of `packaging/demo/hscaffold-demo.vtt`. The MP4 is not committed: the release pipeline of T9.69 puts it there before it builds the site.

In `mkdocs.yml`, add a sixth section `- Demo:` listing `- demo/index.md`, right after `Benchmark`, and change nothing else. The home page link is T9.69's. If `mkdocs build --strict` warns, report it in `blocked_by`.

Interface (the tests and the code meet on it): Navigation contract of mkdocs.yml, read by TestDocumentationSite:
- The nav sections are, in order, ["Home", "User manual", "Technical documentation", "Head-to-head", "Benchmark", "Demo"]. The sixth is "- Demo:" listing only "- demo/index.md".
- exclude_docs excludes nothing of demo/index.md.
- docs/demo/ holds index.md (first line "# ..."), poster.svg (a copy of packaging/demo/card/opening.svg) and hscaffold-demo.vtt (a copy of packaging/demo/hscaffold-demo.vtt). No MP4 is committed.
- After mkdocs build --strict: site/demo/index.html, site/demo/poster.svg and site/demo/hscaffold-demo.vtt exist.
- The page holds &lt;video controls poster="poster.svg" ...> with &lt;source src="hscaffold-demo.mp4" type="video/mp4">, &lt;track kind="captions" src="hscaffold-demo.vtt" srclang="en" label="English" default>, and a fallback &lt;img src="poster.svg" alt="..."> with a non-empty alt.
- Every &lt;img> of site/demo/index.html has a non-empty alt.

### <a id="k19"></a>K19: Render the video and commit its GIF

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `assets/demo/hscaffold-demo.gif`

**Done when:** `bash packaging/demo/render.sh` ends 0 with the committed record unchanged, `HSCAFFOLD_DEMO_RENDER=build/demo uv run pytest tests/layout/documentation/demo/probe -n 0` passes, and `uv run pytest tests/layout/documentation -n 2` passes (`test_demo.py`, `test_check.py` and `test_site.py` included).

**Brief:**

Render the screencast once with the pinned tools, and commit its short cut, as REQ-T11-09 criteria 3, 10, 11 and 21 state (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).
- Install or use VHS, ttyd, ffmpeg and JetBrains Mono at the versions that `.github/workflows/demo.yml` pins, with Playwright's chromium.
- Run `bash packaging/demo/render.sh --update` from the repository root.
- Keep `assets/demo/hscaffold-demo.gif`. The MP4, the poster PNG and `build/demo/` are not committed (criterion 21).
- The text record must come out unchanged. If it changes, or the probe fails because a duration of the storyboard is wrong, report it in `blocked_by`, naming the file, which is K16's or K18's (TKT-19). Do not change another task's file.
- If a pinned tool cannot be installed on this machine, report it in `blocked_by`, and do not hand-make a GIF: the person renders it, or takes it from the artefact of the `demo.yml` job.

Remove `build/demo/` once done (TKT-27).

### <a id="k20"></a>K20: READMEs of the demo, packaging, assets and the layout tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K15](#k15), [K17](#k17), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `packaging/demo/README.md`
- `packaging/README.md`
- `assets/README.md`
- `tests/layout/README.md`
- `docs/README.md`
- `.github/workflows/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging/demo`, `python3 .claude/scripts/docs/readmes.py check --folder packaging`, `python3 .claude/scripts/docs/readmes.py check --folder assets` and `python3 .claude/scripts/docs/readmes.py check --folder tests/layout` each print nothing.

**Brief:**

Document the screencast in the READMEs of the folders it changes (TKT-29), following the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works and a Mermaid diagram. Draw no graph and touch no `.graphify/` folder. A new README with no graph says `> No code graph: <why>`.

The READMEs:
- New `packaging/demo/README.md`. It covers:
  - the sources (storyboard, tape and captions generated from it, cards);
  - the render pipeline of `render.sh`, as a Mermaid flowchart: record, cards, VHS, ffmpeg, GIF, probe;
  - the outputs and which are committed (GIF and text record) or not (MP4);
  - how to render again, the tools and their pinned versions in `demo.yml`;
  - the checks of `tests/layout/documentation/demo/`.
- `packaging/README.md`: a row, a Structure entry and a How it works subsection for `demo/`.
- `assets/README.md`: `demo/`, the committed GIF and text record, and that MkDocs copies them through `custom_dir`.
- `tests/layout/README.md`: the demo checks and their broken fixtures.
- `docs/README.md`: `demo/`, the site page.
- `.github/workflows/README.md`: `demo.yml`.

Link REQ-T11-09 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), D64 (docs/specs/06-decisions/distribution/d64-promotion.md), D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md), REQ-T11-03 (docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) and the repository layout (docs/specs/03-technical/repository-layout.md) where they apply. Write in plain British English, with no em dash and nothing the code does not do.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the storyboard reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/demo/storyboard/test_storyboard.py"
    ],
    "brief": "Write `TestStoryboard` in `tests/layout/documentation/demo/storyboard/test_storyboard.py`. It tests how `Storyboard.read` reads `packaging/demo/storyboard.yaml`, the single source of the screencast: its scenes in order, each with its kind, duration, caption, command and manual chapter, as REQ-T11-09 criterion 1 states (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md). The pacing of REQ-T11-09 criterion 13 is read from it too. Write small YAML files in `tmp_path` and do not use the real storyboard.\n\nTests to write, named as sentences, with `pytest.mark.parametrize` for cases of one behaviour and no mock:\n- A full file is read into the `Storyboard`, `Style` and `Scene` fields, with the kebab-case keys mapped to the snake_case fields and the optional keys left as `None`.\n- `total_s()`, `start_s(index)`, `terminal_scenes()` and `card_scenes()` give the sums and the scenes in storyboard order.\n- Each refusal raises `ValueError`, and its message names the key: the file is not a mapping, a required key is missing, a key is unknown, a value has the wrong type (a bool where a number is expected), the kind is neither `card` nor `terminal`, a terminal scene has no command, a card scene has no card, a caption is not a list of strings, or two scenes share an id.\n- A value out of its bounds but of the right type (a font size of 10, for example) is still read: bounds belong to DemoCheck.\n\nFollow AGENT.md's Tests section: one `Test<Subject>` class, no `__init__.py`, and `from __future__ import annotations` first.\n\nInterface (the tests and the code meet on it): Data holders in tests/layout/documentation/demo/storyboard/ (typing.NamedTuple, with no ClassVar inside a NamedTuple):\n- style.py: class Style(NamedTuple): font: str; font_version: str; font_licence: str; font_size_px: int; columns: int; width_px: int; height_px: int; frame_rate: int; background: str; foreground: str; accent: str; caption_foreground: str; caption_background: str; prompt: str.\n- scene.py: class Scene(NamedTuple): id: str; kind: str (\"card\" or \"terminal\"); duration_s: float; caption: List[str]; chapter: str (a page name of docs/manual/, such as \"f04-specifications.md\"); command: Optional[str]; card: Optional[str] (a file name of packaging/demo/card/); topic: Optional[str]; not_live: Optional[str].\n- storyboard.py: class Storyboard(NamedTuple): version: str; typing_ms: int; short_start_s: float; short_end_s: float; style: Style; scenes: List[Scene].\n  - @staticmethod def read(path: Path) -> Storyboard: reads the YAML file with yaml.safe_load and encoding=\"utf-8\". Keys are kebab-case. At the top level: version (str), typing-ms (int), short-cut (a mapping with start-s and end-s, numbers), style (a mapping with font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt) and scenes (a list of mappings with id, kind, duration-s, caption (a list of strings) and chapter, and the optional command, card, topic and not-live). It raises ValueError, naming the key, when the file is not a mapping, a required key is missing, a key is unknown, a value has the wrong type (a bool is no number, an int is a valid float), kind is neither card nor terminal, a terminal scene has no command, a card scene has no card, a caption is not a list of strings, or two scenes share an id. It judges no value beyond its type: the bounds are DemoCheck's.\n  - def total_s(self) -> float: the sum of the scene durations.\n  - def start_s(self, index: int) -> float: the sum of the durations of the scenes before scenes[index].\n  - def terminal_scenes(self) -> List[Scene]: the terminal scenes, in storyboard order.\n  - def card_scenes(self) -> List[Scene]: the card scenes, in storyboard order.",
    "done_when": "`uv run ruff check tests/layout/documentation/demo/storyboard` passes, and `uv run pytest tests/layout/documentation/demo/storyboard -n 2` fails only because `tests.layout.documentation.demo.storyboard.storyboard` does not exist yet.",
    "interface": "Data holders in tests/layout/documentation/demo/storyboard/ (typing.NamedTuple, with no ClassVar inside a NamedTuple):\n- style.py: class Style(NamedTuple): font: str; font_version: str; font_licence: str; font_size_px: int; columns: int; width_px: int; height_px: int; frame_rate: int; background: str; foreground: str; accent: str; caption_foreground: str; caption_background: str; prompt: str.\n- scene.py: class Scene(NamedTuple): id: str; kind: str (\"card\" or \"terminal\"); duration_s: float; caption: List[str]; chapter: str (a page name of docs/manual/, such as \"f04-specifications.md\"); command: Optional[str]; card: Optional[str] (a file name of packaging/demo/card/); topic: Optional[str]; not_live: Optional[str].\n- storyboard.py: class Storyboard(NamedTuple): version: str; typing_ms: int; short_start_s: float; short_end_s: float; style: Style; scenes: List[Scene].\n  - @staticmethod def read(path: Path) -> Storyboard: reads the YAML file with yaml.safe_load and encoding=\"utf-8\". Keys are kebab-case. At the top level: version (str), typing-ms (int), short-cut (a mapping with start-s and end-s, numbers), style (a mapping with font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt) and scenes (a list of mappings with id, kind, duration-s, caption (a list of strings) and chapter, and the optional command, card, topic and not-live). It raises ValueError, naming the key, when the file is not a mapping, a required key is missing, a key is unknown, a value has the wrong type (a bool is no number, an int is a valid float), kind is neither card nor terminal, a terminal scene has no command, a card scene has no card, a caption is not a list of strings, or two scenes share an id. It judges no value beyond its type: the bounds are DemoCheck's.\n  - def total_s(self) -> float: the sum of the scene durations.\n  - def start_s(self, index: int) -> float: the sum of the durations of the scenes before scenes[index].\n  - def terminal_scenes(self) -> List[Scene]: the terminal scenes, in storyboard order.\n  - def card_scenes(self) -> List[Scene]: the card scenes, in storyboard order.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the recording tape",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/demo/tape/test_tape.py"
    ],
    "brief": "Write `TestRecordingTape` in `tests/layout/documentation/demo/tape/test_tape.py`. It tests the generator and the reader of the VHS recording script `packaging/demo/hscaffold-demo.tape`. The tape types the commands of the storyboard and nothing else while shown, and its hidden part only sets the prompt and clears the screen. This serves REQ-T11-09 criteria 2, 5 and 13 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and D64 (docs/specs/06-decisions/distribution/d64-promotion.md): every command shown is a command of the manual. Build the `Storyboard`, `Style` and `Scene` NamedTuples directly in the test.\n\nTests to write, named as sentences, with no mock:\n- `render()` gives the settings in the pinned order and values.\n- The hidden part types exactly `PREPARATION`.\n- Each terminal scene types its command, then `Enter`, then `Sleep` with duration minus typing time at one decimal, then a hidden `clear`.\n- A command that holds a double quote is written between backticks.\n- The text ends with a newline and starts with `HEADER`.\n- `typed`, `shown_commands` and `hidden_commands` read a hand-written tape: comments and blank lines are ignored, and `Hide` and `Show` toggle the shown flag.\n- An unquoted `Type` line raises `ValueError`.\n- `settings` strips the double quotes of a value.\n- `shown_commands(render())` equals the storyboard's terminal commands in order.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/tape/tape.py, class RecordingTape (a plain class, no base):\n- PREPARATION: ClassVar[Tuple[str, ...]] = (\"export PS1='$ '\", \"clear\"): the only commands typed while hidden.\n- SHELL: ClassVar[str] = \"bash\".\n- HEADER: ClassVar[str] = \"# Written from packaging/demo/storyboard.yaml by RecordingTape: do not edit it by hand.\"\n- def __init__(self, storyboard: Storyboard) -> None\n- def render(self) -> str: the VHS tape, lines joined by \"\\n\" and ending with \"\\n\", in this order:\n  - HEADER;\n  - Set Shell \"bash\"; Set FontFamily \"<style.font>\"; Set FontSize <style.font_size_px>; Set Width <style.width_px>; Set Height <style.height_px>; Set Framerate <style.frame_rate>; Set TypingSpeed <typing_ms>ms;\n  - Set Theme <json.dumps(theme, sort_keys=True)>, where theme holds at least \"background\": style.background and \"foreground\": style.foreground;\n  - Hide; for each PREPARATION command, Type \"<command>\" then Enter; Show;\n  - then, for each terminal scene in order: Type \"<command>\" (written Type `<command>` with backticks when the command holds a double quote), Enter, Sleep <s>s where s = duration_s - len(command) * typing_ms / 1000 formatted with one decimal, then Hide, Type \"clear\", Enter, Show.\n  - There is no Output line: render.sh gives the output file.\n- @staticmethod def typed(text: str) -> List[Tuple[bool, str]]: every Type line in order, as (shown, typed text). shown is False between a Hide line and the next Show line. The quotes (\"...\" or `...`) are removed, and blank lines and lines starting with # are ignored. It raises ValueError for a Type line whose text is not quoted.\n- @staticmethod def shown_commands(text: str) -> List[str]: the typed texts of the shown Type lines, in order.\n- @staticmethod def hidden_commands(text: str) -> List[str]: the typed texts of the hidden Type lines, in order.\n- @staticmethod def settings(text: str) -> Dict[str, str]: each line Set <Name> <value> as Name -> value, the surrounding double quotes removed.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene], total_s() -> float and start_s(index: int) -> float. Style (style.py) has the fields font: str, font_version: str, font_licence: str, font_size_px: int, columns: int, width_px: int, height_px: int, frame_rate: int, background: str, foreground: str, accent: str, caption_foreground: str, caption_background: str and prompt: str. Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "done_when": "`uv run ruff check tests/layout/documentation/demo/tape` passes, and `uv run pytest tests/layout/documentation/demo/tape -n 2` fails only because `tests.layout.documentation.demo.tape.tape` does not exist yet.",
    "interface": "Module tests/layout/documentation/demo/tape/tape.py, class RecordingTape (a plain class, no base):\n- PREPARATION: ClassVar[Tuple[str, ...]] = (\"export PS1='$ '\", \"clear\"): the only commands typed while hidden.\n- SHELL: ClassVar[str] = \"bash\".\n- HEADER: ClassVar[str] = \"# Written from packaging/demo/storyboard.yaml by RecordingTape: do not edit it by hand.\"\n- def __init__(self, storyboard: Storyboard) -> None\n- def render(self) -> str: the VHS tape, lines joined by \"\\n\" and ending with \"\\n\", in this order:\n  - HEADER;\n  - Set Shell \"bash\"; Set FontFamily \"<style.font>\"; Set FontSize <style.font_size_px>; Set Width <style.width_px>; Set Height <style.height_px>; Set Framerate <style.frame_rate>; Set TypingSpeed <typing_ms>ms;\n  - Set Theme <json.dumps(theme, sort_keys=True)>, where theme holds at least \"background\": style.background and \"foreground\": style.foreground;\n  - Hide; for each PREPARATION command, Type \"<command>\" then Enter; Show;\n  - then, for each terminal scene in order: Type \"<command>\" (written Type `<command>` with backticks when the command holds a double quote), Enter, Sleep <s>s where s = duration_s - len(command) * typing_ms / 1000 formatted with one decimal, then Hide, Type \"clear\", Enter, Show.\n  - There is no Output line: render.sh gives the output file.\n- @staticmethod def typed(text: str) -> List[Tuple[bool, str]]: every Type line in order, as (shown, typed text). shown is False between a Hide line and the next Show line. The quotes (\"...\" or `...`) are removed, and blank lines and lines starting with # are ignored. It raises ValueError for a Type line whose text is not quoted.\n- @staticmethod def shown_commands(text: str) -> List[str]: the typed texts of the shown Type lines, in order.\n- @staticmethod def hidden_commands(text: str) -> List[str]: the typed texts of the hidden Type lines, in order.\n- @staticmethod def settings(text: str) -> Dict[str, str]: each line Set <Name> <value> as Name -> value, the surrounding double quotes removed.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene], total_s() -> float and start_s(index: int) -> float. Style (style.py) has the fields font: str, font_version: str, font_licence: str, font_size_px: int, columns: int, width_px: int, height_px: int, frame_rate: int, background: str, foreground: str, accent: str, caption_foreground: str, caption_background: str and prompt: str. Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the caption track and the colour contrast",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/demo/caption/test_caption.py",
      "tests/layout/documentation/demo/contrast/test_contrast.py"
    ],
    "brief": "Write two test files.\n\n`TestCaptionTrack`, in `tests/layout/documentation/demo/caption/test_caption.py`, tests the WebVTT captions generated from the storyboard and their text rules. This serves REQ-T11-09 criterion 14 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md): at most two lines of at most 42 characters, plain British English, no em dash.\n- `render()` gives the exact WebVTT text for a storyboard of three scenes, with the cue times from `start_s`.\n- `cues(render())` gives back the times and the lines.\n- `cues` raises `ValueError` for a text whose first line is not `WEBVTT`, and for a malformed timing line.\n- `problems()` reports, as `<scene id>: ...`, an empty caption, three lines, a line of 43 characters, an em dash and an American spelling. A clean storyboard gives `[]`, and `colour` is not reported.\n\n`TestColourContrast`, in `tests/layout/documentation/demo/contrast/test_contrast.py`, tests the contrast of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md), at least 4.5 to 1.\n- Black on white is 21.0, and the ratio is symmetric.\n- `#FFF` equals `#ffffff`.\n- A colour that is not hexadecimal raises `ValueError`.\n- `too_low` lists only the pairs under 4.5, in the pinned text form.\n\nBuild the NamedTuples directly in the tests. Use no mock, and name the tests as sentences.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/caption/cue.py: class Cue(NamedTuple): start_s: float; end_s: float; lines: List[str].\nModule tests/layout/documentation/demo/caption/caption.py: class CaptionTrack (a plain class):\n- CUE_LINES_MAX: ClassVar[int] = 2\n- LINE_CHARS_MAX: ClassVar[int] = 42\n- AMERICAN: ClassVar[Tuple[str, ...]] = (\"color\", \"behavior\", \"center\", \"initialize\", \"organize\", \"analyze\", \"favorite\", \"catalog\", \"canceled\", \"gray\")\n- def __init__(self, storyboard: Storyboard) -> None\n- def render(self) -> str: \"WEBVTT\", an empty line, then one cue per scene with a non-empty caption, numbered from 1. A cue is its number line, the line \"HH:MM:SS.mmm --> HH:MM:SS.mmm\" (from storyboard.start_s(i) to start_s(i) + duration_s) and its caption lines. The cues are joined by one empty line, and the text ends with \"\\n\". Example: \"WEBVTT\\n\\n1\\n00:00:00.000 --> 00:00:05.000\\nFirst line\\n\\n2\\n00:00:05.000 --> 00:00:09.500\\nSecond\\n\".\n- @staticmethod def cues(text: str) -> List[Cue]: parses a WebVTT text. It raises ValueError when the first line is not WEBVTT or a timing line is malformed.\n- def problems(self) -> List[str]: \"<scene id>: <problem>\" for each scene whose caption is empty, holds more than CUE_LINES_MAX lines, holds a line longer than LINE_CHARS_MAX characters, holds an em dash (U+2014), or holds a word of AMERICAN (a whole word, case-insensitive). It judges the text only: the reading time is DemoCheck's pacing rule.\nModule tests/layout/documentation/demo/contrast/contrast.py: class ColourContrast (a plain class):\n- RATIO_MIN: ClassVar[float] = 4.5\n- def ratio(self, first: str, second: str) -> float: the WCAG 2.2 contrast ratio of two colours written \"#RRGGBB\" or \"#RGB\", case-insensitive, from their relative luminance: (L1 + 0.05) / (L2 + 0.05), the lighter first. It is symmetric, and black on white gives 21.0. It raises ValueError for any other spelling.\n- def too_low(self, pairs: Sequence[Tuple[str, str]]) -> List[str]: \"<first> on <second>: <ratio formatted .2f>\" for each pair whose ratio is under RATIO_MIN, in order.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and total_s() -> float, start_s(index: int) -> float, terminal_scenes() -> List[Scene] and card_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "done_when": "`uv run ruff check tests/layout/documentation/demo/caption tests/layout/documentation/demo/contrast` passes, and `uv run pytest tests/layout/documentation/demo/caption tests/layout/documentation/demo/contrast -n 2` fails only because the modules they import do not exist yet.",
    "interface": "Module tests/layout/documentation/demo/caption/cue.py: class Cue(NamedTuple): start_s: float; end_s: float; lines: List[str].\nModule tests/layout/documentation/demo/caption/caption.py: class CaptionTrack (a plain class):\n- CUE_LINES_MAX: ClassVar[int] = 2\n- LINE_CHARS_MAX: ClassVar[int] = 42\n- AMERICAN: ClassVar[Tuple[str, ...]] = (\"color\", \"behavior\", \"center\", \"initialize\", \"organize\", \"analyze\", \"favorite\", \"catalog\", \"canceled\", \"gray\")\n- def __init__(self, storyboard: Storyboard) -> None\n- def render(self) -> str: \"WEBVTT\", an empty line, then one cue per scene with a non-empty caption, numbered from 1. A cue is its number line, the line \"HH:MM:SS.mmm --> HH:MM:SS.mmm\" (from storyboard.start_s(i) to start_s(i) + duration_s) and its caption lines. The cues are joined by one empty line, and the text ends with \"\\n\". Example: \"WEBVTT\\n\\n1\\n00:00:00.000 --> 00:00:05.000\\nFirst line\\n\\n2\\n00:00:05.000 --> 00:00:09.500\\nSecond\\n\".\n- @staticmethod def cues(text: str) -> List[Cue]: parses a WebVTT text. It raises ValueError when the first line is not WEBVTT or a timing line is malformed.\n- def problems(self) -> List[str]: \"<scene id>: <problem>\" for each scene whose caption is empty, holds more than CUE_LINES_MAX lines, holds a line longer than LINE_CHARS_MAX characters, holds an em dash (U+2014), or holds a word of AMERICAN (a whole word, case-insensitive). It judges the text only: the reading time is DemoCheck's pacing rule.\nModule tests/layout/documentation/demo/contrast/contrast.py: class ColourContrast (a plain class):\n- RATIO_MIN: ClassVar[float] = 4.5\n- def ratio(self, first: str, second: str) -> float: the WCAG 2.2 contrast ratio of two colours written \"#RRGGBB\" or \"#RGB\", case-insensitive, from their relative luminance: (L1 + 0.05) / (L2 + 0.05), the lighter first. It is symmetric, and black on white gives 21.0. It raises ValueError for any other spelling.\n- def too_low(self, pairs: Sequence[Tuple[str, str]]) -> List[str]: \"<first> on <second>: <ratio formatted .2f>\" for each pair whose ratio is under RATIO_MIN, in order.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and total_s() -> float, start_s(index: int) -> float, terminal_scenes() -> List[Scene] and card_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the text record and its scan",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/demo/record/test_record.py",
      "tests/layout/documentation/demo/scan/test_scan.py"
    ],
    "brief": "Write two test files.\n\n`TestTextRecord`, in `tests/layout/documentation/demo/record/test_record.py`, tests the text record of every screen shown. REQ-T11-09 criteria 3, 6 and 9 apply (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), with REQ-T11-03 (docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md): the same sample project, environment, commit identity and masks as the manual's tests.\n- `text()` gives the exact pinned format for a storyboard of one card and two terminal scenes, with an output that holds an empty line.\n- `parse(text(...))` gives back the entries.\n- `parse` raises `ValueError` on a malformed header.\n- `record(tmp_path)` on a one-scene storyboard running `hscaffold --version` gives the same text twice, from two folders (criterion 3), with the version masked as `<version>`.\n- `environment_file` writes sorted `export NAME=...` lines. The first entry of PATH is the console script's folder, and the lines hold `GIT_AUTHOR_EMAIL=manual@example.invalid` and `NO_COLOR=1`.\n- Add `test_the_committed_record_is_the_one_the_sample_gives`. It reads `packaging/demo/storyboard.yaml` with `Storyboard.read` and records it. When the environment variable `TextRecord.RENDER_VARIABLE` names a folder, it records into `<folder>/sample`, writes `<folder>/hscaffold-demo.txt` and `<folder>/sample.env` first, then compares. It compares the text with `assets/demo/hscaffold-demo.txt`, and fails with `TextRecord.AGAIN` as its message.\n\nThe tests that run `hscaffold` skip the way `ManualSandbox` does when git or the console script is missing.\n\n`TestRecordScan`, in `tests/layout/documentation/demo/scan/test_scan.py`, tests REQ-T11-09 criterion 18 and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md). Each token kind, a machine path, a placeholder, the user and host names passed to the constructor, and an e-mail address outside `example.invalid` are found, each as `<name>:<line>: <kind>`, never with the text found. Build each planted token at run time from pieces, so that no source line holds a whole token, as `tests/packaging/checksum/scan/conftest.py` does. `manual@example.invalid` is allowed, a name shorter than 4 characters is not searched, and clean text gives `[]`.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/record/entry.py: class RecordEntry(NamedTuple): scene_id: str; kind: str; caption: List[str]; command: Optional[str]; card: Optional[str]; output: str.\nModule tests/layout/documentation/demo/record/record.py: class TextRecord (a plain class):\n- RECORD: ClassVar[str] = \"assets/demo/hscaffold-demo.txt\"\n- RENDER_VARIABLE: ClassVar[str] = \"HSCAFFOLD_DEMO_RENDER\"\n- ENVIRONMENT_FILE: ClassVar[str] = \"sample.env\"\n- SAMPLE_FOLDER: ClassVar[str] = \"sample\"\n- AGAIN: ClassVar[str] = \"The text record differs from assets/demo/hscaffold-demo.txt: render the video again with bash packaging/demo/render.sh --update.\"\n- def __init__(self, storyboard: Storyboard) -> None\n- def text(self, outputs: Mapping[str, str]) -> str: the record, where outputs maps a terminal scene id to its masked output. For each scene in order, an entry of these lines:\n  - the header \"== <NN> <scene id> <kind> ==\", NN counted from 01 on two digits;\n  - one \"caption: <line>\" per caption line;\n  - for a card scene, \"card: <card file>\";\n  - for a terminal scene, \"$ <command>\", then the lines of its output (none when it is empty).\n  The entries are joined by one empty line, and the text ends with \"\\n\". It holds no duration and no manual line number, so a change of the manual's prose changes nothing.\n- def record(self, base: Path) -> str: creates ManualSandbox(base).create() (tests/layout/documentation/manual/sandbox/sandbox.py), runs each terminal scene's command in storyboard order in that one sandbox with sandbox.run(shlex.split(command)[1:]).output(), masks each output with OutputMask(sandbox.root, sandbox.home, importlib.metadata.version(\"harness-scaffold\")).mask (tests/layout/documentation/manual/mask/mask.py), and returns self.text(outputs).\n- def environment_file(self, sandbox: ManualSandbox) -> str: one line \"export NAME=<shlex.quote(value)>\" per variable of sandbox.environment(), sorted by name. PATH is the folder of sandbox.script(), then os.pathsep, then sandbox.environment()[\"PATH\"]. The text ends with \"\\n\".\n- @staticmethod def parse(text: str) -> List[RecordEntry]: reads a record back. An output is the lines after the \"$ \" line up to the next header, the one empty separating line removed. It raises ValueError for a header that is not \"== <NN> <id> <card|terminal> ==\".\nModule tests/layout/documentation/demo/scan/scan.py: class RecordScan (a plain class):\n- TOKENS: ClassVar[Tuple[Tuple[str, str], ...]]: (kind, regular expression) pairs: private-key \"-----BEGIN [A-Z ]*PRIVATE KEY-----\"; github-token \"gh[pousr]_[A-Za-z0-9]{20,}\" and \"github_pat_[A-Za-z0-9_]{20,}\"; gitlab-token \"glpat-[A-Za-z0-9_-]{20,}\"; pypi-token \"pypi-[A-Za-z0-9_-]{50,}\"; aws-key \"AKIA[0-9A-Z]{16}\"; api-key \"sk-[A-Za-z0-9]{20,}\"; slack-token \"xox[abp]-[A-Za-z0-9-]{10,}\".\n- MACHINE_PATHS: ClassVar[Tuple[str, ...]] = (\"/home/\", \"/Users/\", \"/root/\", \"/tmp/\", \"/var/folders/\", \"/runner/\", \"C:\\\\Users\\\\\", \"C:/Users/\")\n- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"<project>\", \"<home>\")\n- ALLOWED_DOMAIN: ClassVar[str] = \"example.invalid\"\n- NAME_CHARS_MIN: ClassVar[int] = 4\n- def __init__(self, user: Optional[str] = None, host: Optional[str] = None) -> None: None stands for getpass.getuser() and socket.gethostname().\n- def findings(self, name: str, text: str) -> List[str]: \"<name>:<line>: <kind>\" for each finding, line counted from 1, never the text found. The kinds are the TOKENS kinds, \"machine-path\", \"placeholder\" (a masked project or home folder, which the video would show as a machine path), \"user-name\", \"host-name\" (a whole word, case-insensitive, searched only when at least NAME_CHARS_MIN characters long) and \"e-mail\" (an address whose domain is not ALLOWED_DOMAIN).\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene]. Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str).",
    "done_when": "`uv run ruff check tests/layout/documentation/demo/record tests/layout/documentation/demo/scan` passes, and `uv run pytest tests/layout/documentation/demo/record tests/layout/documentation/demo/scan -n 2` fails only because the modules they import do not exist yet.",
    "interface": "Module tests/layout/documentation/demo/record/entry.py: class RecordEntry(NamedTuple): scene_id: str; kind: str; caption: List[str]; command: Optional[str]; card: Optional[str]; output: str.\nModule tests/layout/documentation/demo/record/record.py: class TextRecord (a plain class):\n- RECORD: ClassVar[str] = \"assets/demo/hscaffold-demo.txt\"\n- RENDER_VARIABLE: ClassVar[str] = \"HSCAFFOLD_DEMO_RENDER\"\n- ENVIRONMENT_FILE: ClassVar[str] = \"sample.env\"\n- SAMPLE_FOLDER: ClassVar[str] = \"sample\"\n- AGAIN: ClassVar[str] = \"The text record differs from assets/demo/hscaffold-demo.txt: render the video again with bash packaging/demo/render.sh --update.\"\n- def __init__(self, storyboard: Storyboard) -> None\n- def text(self, outputs: Mapping[str, str]) -> str: the record, where outputs maps a terminal scene id to its masked output. For each scene in order, an entry of these lines:\n  - the header \"== <NN> <scene id> <kind> ==\", NN counted from 01 on two digits;\n  - one \"caption: <line>\" per caption line;\n  - for a card scene, \"card: <card file>\";\n  - for a terminal scene, \"$ <command>\", then the lines of its output (none when it is empty).\n  The entries are joined by one empty line, and the text ends with \"\\n\". It holds no duration and no manual line number, so a change of the manual's prose changes nothing.\n- def record(self, base: Path) -> str: creates ManualSandbox(base).create() (tests/layout/documentation/manual/sandbox/sandbox.py), runs each terminal scene's command in storyboard order in that one sandbox with sandbox.run(shlex.split(command)[1:]).output(), masks each output with OutputMask(sandbox.root, sandbox.home, importlib.metadata.version(\"harness-scaffold\")).mask (tests/layout/documentation/manual/mask/mask.py), and returns self.text(outputs).\n- def environment_file(self, sandbox: ManualSandbox) -> str: one line \"export NAME=<shlex.quote(value)>\" per variable of sandbox.environment(), sorted by name. PATH is the folder of sandbox.script(), then os.pathsep, then sandbox.environment()[\"PATH\"]. The text ends with \"\\n\".\n- @staticmethod def parse(text: str) -> List[RecordEntry]: reads a record back. An output is the lines after the \"$ \" line up to the next header, the one empty separating line removed. It raises ValueError for a header that is not \"== <NN> <id> <card|terminal> ==\".\nModule tests/layout/documentation/demo/scan/scan.py: class RecordScan (a plain class):\n- TOKENS: ClassVar[Tuple[Tuple[str, str], ...]]: (kind, regular expression) pairs: private-key \"-----BEGIN [A-Z ]*PRIVATE KEY-----\"; github-token \"gh[pousr]_[A-Za-z0-9]{20,}\" and \"github_pat_[A-Za-z0-9_]{20,}\"; gitlab-token \"glpat-[A-Za-z0-9_-]{20,}\"; pypi-token \"pypi-[A-Za-z0-9_-]{50,}\"; aws-key \"AKIA[0-9A-Z]{16}\"; api-key \"sk-[A-Za-z0-9]{20,}\"; slack-token \"xox[abp]-[A-Za-z0-9-]{10,}\".\n- MACHINE_PATHS: ClassVar[Tuple[str, ...]] = (\"/home/\", \"/Users/\", \"/root/\", \"/tmp/\", \"/var/folders/\", \"/runner/\", \"C:\\\\Users\\\\\", \"C:/Users/\")\n- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"<project>\", \"<home>\")\n- ALLOWED_DOMAIN: ClassVar[str] = \"example.invalid\"\n- NAME_CHARS_MIN: ClassVar[int] = 4\n- def __init__(self, user: Optional[str] = None, host: Optional[str] = None) -> None: None stands for getpass.getuser() and socket.gethostname().\n- def findings(self, name: str, text: str) -> List[str]: \"<name>:<line>: <kind>\" for each finding, line counted from 1, never the text found. The kinds are the TOKENS kinds, \"machine-path\", \"placeholder\" (a masked project or home folder, which the video would show as a machine path), \"user-name\", \"host-name\" (a whole word, case-insensitive, searched only when at least NAME_CHARS_MIN characters long) and \"e-mail\" (an address whose domain is not ALLOWED_DOMAIN).\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene]. Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the title cards and the demo page",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/demo/card/test_card.py",
      "tests/layout/documentation/demo/page/test_page.py"
    ],
    "brief": "Write two test files.\n\n`TestTitleCard`, in `tests/layout/documentation/demo/card/test_card.py`, tests the SVG title cards. REQ-T11-09 criteria 1 and 15 apply (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), with D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md): the opening card shows the logo and its tagline; the closing card shows the install command of the manual's install page, the site and repository addresses, and the version. Write a small root in `tmp_path`: `assets/logo.svg`, `assets/logo-mark.svg`, `docs/manual/install.md` with a `shell` block, `mkdocs.yml` with `site_url` and `repo_url`, and `packaging/demo/card/*.svg`.\n- `texts` joins `tspan`s, collapses spaces and decodes entities.\n- `text_fills` and `background` read their attributes.\n- `install_commands` and `addresses` read what they are pinned to read.\n- `problems` is `[]` for good cards. It reports each pinned problem once, as `<card file>: ...`: a missing card file, a wrong viewBox, a background other than `style.background`, a missing path of the mark, a missing logo text, a missing install command, a missing address and a missing version.\n\n`TestDemoPage`, in `tests/layout/documentation/demo/page/test_page.py`, tests the page `docs/demo/index.md` of REQ-T11-09 criterion 20: it plays the MP4 with its captions track and poster, and lists the scenes as text with the manual chapter of each. REQ-T11-02 applies too (docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md), with the text alternative of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md). A good page text gives `[]`. Each missing part gives its one problem: the title, the `video` with `controls` and the poster, the `source`, the `track`, the fallback `img` with a non-empty `alt`, an item missing, an item out of order, a caption missing from an item and a chapter link missing.\n\nName the tests as sentences, use parametrize and no mock.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/card/card.py: class TitleCard (a plain class):\n- FOLDER: ClassVar[str] = \"packaging/demo/card\"; LOGO: ClassVar[str] = \"assets/logo.svg\"; MARK: ClassVar[str] = \"assets/logo-mark.svg\"; INSTALL: ClassVar[str] = \"docs/manual/install.md\"; SITE: ClassVar[str] = \"mkdocs.yml\"\n- def __init__(self, root: Path) -> None\n- @staticmethod def texts(svg: str) -> List[str]: the text of each <text> element in document order, its <tspan>s joined by one space, whitespace collapsed and XML entities decoded (parsed with xml.etree.ElementTree, namespaces ignored).\n- @staticmethod def text_fills(svg: str) -> List[str]: the fill of each <text> element, or of its nearest ancestor that has one, in order.\n- @staticmethod def background(svg: str) -> Optional[str]: the fill of the first <rect> that covers the whole viewBox, None when there is none.\n- def install_commands(self) -> List[str]: the non-empty lines, stripped, of the ```shell blocks of docs/manual/install.md.\n- def addresses(self) -> List[str]: site_url then repo_url of mkdocs.yml, read line by line with the regular expression ^(site_url|repo_url):\\s*(\\S+)$, the scheme (https://) and a trailing slash removed.\n- def problems(self, storyboard: Storyboard) -> List[str]: \"<card file>: <problem>\" for:\n  - a card scene whose card file is missing from FOLDER;\n  - a card whose viewBox is not \"0 0 <style.width_px> <style.height_px>\", or whose background() is not style.background (case-insensitive);\n  - for the first card scene's card, each d attribute of a <path> of assets/logo-mark.svg that the card does not hold, and each text of assets/logo.svg (its wordmark and tagline) missing from texts(card);\n  - for the last card scene's card, no install_commands() entry inside any of its texts, either address missing from its texts, or storyboard.version missing from its texts.\nModule tests/layout/documentation/demo/page/page.py: class DemoPage (a plain class):\n- PAGE: ClassVar[str] = \"docs/demo/index.md\"; VIDEO: ClassVar[str] = \"hscaffold-demo.mp4\"; CAPTIONS: ClassVar[str] = \"hscaffold-demo.vtt\"; POSTER: ClassVar[str] = \"poster.svg\"\n- def problems(self, text: str, storyboard: Storyboard) -> List[str]: one problem sentence for each of:\n  - the first line does not start with \"# \";\n  - no <video> element with the controls attribute and poster=\"poster.svg\";\n  - no <source src=\"hscaffold-demo.mp4\" type=\"video/mp4\"> inside it;\n  - no <track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"...\"> inside it;\n  - no <img src=\"poster.svg\"> with a non-empty alt inside it;\n  - the ordered list of the scenes (lines starting \"<n>. \") does not hold one item per scene, in order, each holding \" \".join(scene.caption) and the link \"](../manual/<scene.chapter>)\". Each missing or misplaced item is one problem.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and card_scenes() -> List[Scene] and terminal_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "done_when": "`uv run ruff check tests/layout/documentation/demo/card tests/layout/documentation/demo/page` passes, and `uv run pytest tests/layout/documentation/demo/card tests/layout/documentation/demo/page -n 2` fails only because the modules they import do not exist yet.",
    "interface": "Module tests/layout/documentation/demo/card/card.py: class TitleCard (a plain class):\n- FOLDER: ClassVar[str] = \"packaging/demo/card\"; LOGO: ClassVar[str] = \"assets/logo.svg\"; MARK: ClassVar[str] = \"assets/logo-mark.svg\"; INSTALL: ClassVar[str] = \"docs/manual/install.md\"; SITE: ClassVar[str] = \"mkdocs.yml\"\n- def __init__(self, root: Path) -> None\n- @staticmethod def texts(svg: str) -> List[str]: the text of each <text> element in document order, its <tspan>s joined by one space, whitespace collapsed and XML entities decoded (parsed with xml.etree.ElementTree, namespaces ignored).\n- @staticmethod def text_fills(svg: str) -> List[str]: the fill of each <text> element, or of its nearest ancestor that has one, in order.\n- @staticmethod def background(svg: str) -> Optional[str]: the fill of the first <rect> that covers the whole viewBox, None when there is none.\n- def install_commands(self) -> List[str]: the non-empty lines, stripped, of the ```shell blocks of docs/manual/install.md.\n- def addresses(self) -> List[str]: site_url then repo_url of mkdocs.yml, read line by line with the regular expression ^(site_url|repo_url):\\s*(\\S+)$, the scheme (https://) and a trailing slash removed.\n- def problems(self, storyboard: Storyboard) -> List[str]: \"<card file>: <problem>\" for:\n  - a card scene whose card file is missing from FOLDER;\n  - a card whose viewBox is not \"0 0 <style.width_px> <style.height_px>\", or whose background() is not style.background (case-insensitive);\n  - for the first card scene's card, each d attribute of a <path> of assets/logo-mark.svg that the card does not hold, and each text of assets/logo.svg (its wordmark and tagline) missing from texts(card);\n  - for the last card scene's card, no install_commands() entry inside any of its texts, either address missing from its texts, or storyboard.version missing from its texts.\nModule tests/layout/documentation/demo/page/page.py: class DemoPage (a plain class):\n- PAGE: ClassVar[str] = \"docs/demo/index.md\"; VIDEO: ClassVar[str] = \"hscaffold-demo.mp4\"; CAPTIONS: ClassVar[str] = \"hscaffold-demo.vtt\"; POSTER: ClassVar[str] = \"poster.svg\"\n- def problems(self, text: str, storyboard: Storyboard) -> List[str]: one problem sentence for each of:\n  - the first line does not start with \"# \";\n  - no <video> element with the controls attribute and poster=\"poster.svg\";\n  - no <source src=\"hscaffold-demo.mp4\" type=\"video/mp4\"> inside it;\n  - no <track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"...\"> inside it;\n  - no <img src=\"poster.svg\"> with a non-empty alt inside it;\n  - the ordered list of the scenes (lines starting \"<n>. \") does not hold one item per scene, in order, each holding \" \".join(scene.caption) and the link \"](../manual/<scene.chapter>)\". Each missing or misplaced item is one problem.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and card_scenes() -> List[Scene] and terminal_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the cut probe, the render job and the render script",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/demo/probe/test_probe.py",
      "tests/layout/documentation/demo/probe/test_render.py",
      "tests/layout/documentation/demo/workflow/test_workflow.py"
    ],
    "brief": "Write three test files for REQ-T11-09 criteria 2, 4, 10, 11 and 21 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).\n\n`TestCutProbe`, in `tests/layout/documentation/demo/probe/test_probe.py`:\n- `main_problems` is `[]` for a hand-written ffprobe dictionary of a good main cut. It reports each breach once: duration 59 and 121 s, width, height, frame rate `25/1`, codec `hevc`, an audio stream, 25,000,001 bytes, and no fast start.\n- `short_problems` gives the same for the GIF: duration 9 and 31 s, width 1201, 5,000,001 bytes, and no loop.\n- `faststart`: built MP4 boxes with `moov` before `mdat` give True, and the other order gives False.\n- `loops`: GIF bytes with a NETSCAPE2.0 extension of loop count 0 give True, and without it False.\n- `gif_width_px` reads bytes 6 and 7, and raises `ValueError` for non-GIF bytes.\n- `test_the_committed_gif_loops_is_at_most_1200_pixels_wide_and_5_mb`: checks `assets/demo/hscaffold-demo.gif` with these methods.\n\n`TestCutRender`, in `probe/test_render.py`, skips unless `HSCAFFOLD_DEMO_RENDER` names a folder and `ffprobe` is on the PATH. It then runs `ffprobe -v error -print_format json -show_format -show_streams` on `hscaffold-demo.mp4` and `hscaffold-demo.gif` of that folder and asserts both problem lists are empty. It also asserts that `poster.png` is a 1920 by 1080 PNG, read from its IHDR.\n\n`TestDemoWorkflow`, in `workflow/test_workflow.py`, reads `.github/workflows/demo.yml` with `yaml.safe_load`, which reads the `on` key as True, and `packaging/demo/render.sh`, and asserts every clause of the workflow contract below.\n\nName the tests as sentences, use no mock, and no `__init__.py`.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):\n- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = \"h264\"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000\n- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000\n- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:\n  - \"duration\": format.duration outside 60 to 120 s;\n  - \"width\" and \"height\": the first video stream is not exactly 1920 by 1080;\n  - \"frame rate\": its r_frame_rate (such as \"30/1\") is not 30;\n  - \"codec\": its codec_name is not h264;\n  - \"audio\": a stream has codec_type audio;\n  - \"weight\": size_bytes is over 25,000,000;\n  - \"index\": faststart is False.\n- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: \"duration\" outside 10 to 30 s, \"width\" over 1200, \"weight\" over 5,000,000, \"loop\" when loops is False.\n- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.\n- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.\n- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.\n(JsonValue is pydantic.JsonValue.)\nWorkflow contract of .github/workflows/demo.yml:\n- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither \"latest\" nor \"*\".\n- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including \"packaging/demo/**\", \"docs/manual/**\", \"docs/demo/**\", \"assets/logo.svg\", \"assets/demo/**\", \"src/hscaffold/command/**\", \"tests/layout/documentation/demo/**\" and \".github/workflows/demo.yml\", and also workflow_call and workflow_dispatch.\n- The top-level permissions are contents: read, and the text holds no \"secrets.\".\n- One job render, with runs-on \"ubuntu-24.04\" and a timeout-minutes.\n- A step whose run holds \"bash packaging/demo/render.sh\", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.\n- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.\nContract of packaging/demo/render.sh: its first line is \"#!/usr/bin/env bash\", and it holds \"set -euo pipefail\". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.",
    "done_when": "`uv run ruff check tests/layout/documentation/demo/probe tests/layout/documentation/demo/workflow` passes, and `uv run pytest tests/layout/documentation/demo/probe tests/layout/documentation/demo/workflow -n 2` fails only because `probe.py`, `demo.yml`, `render.sh` and the GIF do not exist yet.",
    "interface": "Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):\n- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = \"h264\"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000\n- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000\n- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:\n  - \"duration\": format.duration outside 60 to 120 s;\n  - \"width\" and \"height\": the first video stream is not exactly 1920 by 1080;\n  - \"frame rate\": its r_frame_rate (such as \"30/1\") is not 30;\n  - \"codec\": its codec_name is not h264;\n  - \"audio\": a stream has codec_type audio;\n  - \"weight\": size_bytes is over 25,000,000;\n  - \"index\": faststart is False.\n- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: \"duration\" outside 10 to 30 s, \"width\" over 1200, \"weight\" over 5,000,000, \"loop\" when loops is False.\n- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.\n- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.\n- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.\n(JsonValue is pydantic.JsonValue.)\nWorkflow contract of .github/workflows/demo.yml:\n- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither \"latest\" nor \"*\".\n- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including \"packaging/demo/**\", \"docs/manual/**\", \"docs/demo/**\", \"assets/logo.svg\", \"assets/demo/**\", \"src/hscaffold/command/**\", \"tests/layout/documentation/demo/**\" and \".github/workflows/demo.yml\", and also workflow_call and workflow_dispatch.\n- The top-level permissions are contents: read, and the text holds no \"secrets.\".\n- One job render, with runs-on \"ubuntu-24.04\" and a timeout-minutes.\n- A step whose run holds \"bash packaging/demo/render.sh\", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.\n- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.\nContract of packaging/demo/render.sh: its first line is \"#!/usr/bin/env bash\", and it holds \"set -euo pipefail\". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the demo check and its broken fixtures",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/demo/test_check.py",
      "tests/layout/documentation/demo/test_demo.py",
      "tests/layout/documentation/demo/fixture/clean/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/clean/packaging/demo/card/opening.svg.txt",
      "tests/layout/documentation/demo/fixture/clean/packaging/demo/card/closing.svg.txt",
      "tests/layout/documentation/demo/fixture/clean/assets/logo.svg.txt",
      "tests/layout/documentation/demo/fixture/clean/assets/logo-mark.svg.txt",
      "tests/layout/documentation/demo/fixture/clean/assets/demo/hscaffold-demo.txt.txt",
      "tests/layout/documentation/demo/fixture/clean/docs/manual/f00-demo.md.txt",
      "tests/layout/documentation/demo/fixture/clean/docs/manual/install.md.txt",
      "tests/layout/documentation/demo/fixture/clean/docs/demo/index.md.txt",
      "tests/layout/documentation/demo/fixture/clean/mkdocs.yml.txt",
      "tests/layout/documentation/demo/fixture/schema/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/style/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/pacing/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/topic/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/command/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/command/assets/demo/hscaffold-demo.txt.txt",
      "tests/layout/documentation/demo/fixture/hidden/tape-line.txt",
      "tests/layout/documentation/demo/fixture/output/assets/demo/hscaffold-demo.txt.txt",
      "tests/layout/documentation/demo/fixture/live/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/caption/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/caption/docs/demo/index.md.txt",
      "tests/layout/documentation/demo/fixture/contrast/packaging/demo/storyboard.yaml.txt",
      "tests/layout/documentation/demo/fixture/card/packaging/demo/card/closing.svg.txt",
      "tests/layout/documentation/demo/fixture/scan/assets/demo/hscaffold-demo.txt.txt",
      "tests/layout/documentation/demo/fixture/scan/docs/manual/f00-demo.md.txt",
      "tests/layout/documentation/demo/fixture/stale/packaging/demo/hscaffold-demo.vtt.txt",
      "tests/layout/documentation/demo/fixture/page/docs/demo/index.md.txt",
      "tests/layout/documentation/demo/fixture/record/assets/demo/hscaffold-demo.txt.txt"
    ],
    "brief": "Write the fixtures and the two tests of the whole check of the screencast, REQ-T11-09 criteria 1 and 5 to 21 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), D64 (docs/specs/06-decisions/distribution/d64-promotion.md), and the ticket's done-when: each broken fixture fails exactly once. Model the test on `tests/layout/documentation/benchmark/test_benchmark.py`.\n\nFixtures: `fixture/clean/` mirrors repository paths, each file with `.txt` added. The clean set holds:\n- a storyboard of at least the nine TOPICS, a total of 60 to 120 s, typing of 50 ms and a short cut of 10 to 30 s;\n- an opening card first and a closing card last, viewBox `0 0 1920 1080` and a background rect of `style.background`;\n- a scene with `not-live` named in its caption;\n- a small manual page `f00-demo.md` with one `console` block per terminal command, whose outputs hold no date, version or path;\n- `install.md`, with a `shell` block holding `uv tool install harness-scaffold`;\n- a `mkdocs.yml` with `site_url` and `repo_url` lines;\n- small logos;\n- a record written in the pinned format, whose outputs equal the manual's;\n- a page listing every scene.\n\n`test_check.py` (`TestDemoCheck`):\n- `_apply(root, case)` copies the clean set into `tmp_path`, without the `.txt`, and overlays the case's files, except for `hidden` and `stale`.\n- Unless the case is `schema`, it then generates `packaging/demo/hscaffold-demo.tape` with `RecordingTape(Storyboard.read(...)).render()` and `packaging/demo/hscaffold-demo.vtt` with `CaptionTrack(...).render()`, copies that VTT to `docs/demo/hscaffold-demo.vtt`, and copies the first card to `docs/demo/poster.svg`.\n- Last, `hidden` inserts the lines of `fixture/hidden/tape-line.txt` right after the first `Hide` line of the tape, and `stale` writes its VTT over `packaging/demo/hscaffold-demo.vtt`.\n- Tests: the clean set gives `[]`, and each broken case gives exactly one problem starting with its rule prefix. The cases are schema, style, pacing, topic, command, hidden, output, live, caption, contrast, card, scan, stale, page and record.\n- Each broken fixture changes only what its rule needs. For `command`, the storyboard and the record share the foreign command. For `scan`, the record and the manual page share a `/home/` path. For `caption`, the storyboard and the page share a caption with an em dash. For `topic`, one topic duplicates another.\n\n`test_demo.py` (`TestDemoSources`):\n- `DemoCheck(ROOT).problems() == []`;\n- the storyboard's version equals `pyproject.toml`'s `project.version`;\n- `assets/demo/hscaffold-demo.gif` and `assets/demo/hscaffold-demo.txt` exist;\n- no `.mp4` file is in `assets/`, `docs/` or `packaging/demo/` (criterion 20).\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/check.py: class DemoCheck (a plain class):\n- Paths: STORYBOARD = \"packaging/demo/storyboard.yaml\"; TAPE = \"packaging/demo/hscaffold-demo.tape\"; CAPTIONS = \"packaging/demo/hscaffold-demo.vtt\"; SITE_CAPTIONS = \"docs/demo/hscaffold-demo.vtt\"; SITE_POSTER = \"docs/demo/poster.svg\"; RECORD = \"assets/demo/hscaffold-demo.txt\"; MANUAL = \"docs/manual\"; CARDS = \"packaging/demo/card\" (ClassVar[str]).\n- TOPICS: ClassVar[Tuple[str, ...]] = (\"version\", \"health\", \"specification\", \"impact\", \"rule\", \"workflow\", \"ticket\", \"upgrade\", \"adoption\")\n- Style bounds: FONT_LICENCE = \"OFL-1.1\"; FONT_SIZE_PX_MIN = 22; COLUMNS_MAX = 100; WIDTH_PX = 1920; HEIGHT_PX = 1080; FRAME_RATE = 30; PROMPT = \"$ \".\n- Pacing bounds: TYPING_MS_MIN = 40; TYPING_MS_MAX = 60; SCENE_S_MIN = 3.0; OUTPUT_S_MIN = 2.5; WORDS_PER_S = 3.0; MAIN_S_MIN = 60.0; MAIN_S_MAX = 120.0; SHORT_S_MIN = 10.0; SHORT_S_MAX = 30.0.\n- def __init__(self, root: Path) -> None\n- def problems(self) -> List[str]: every problem, each starting \"<rule>: \", the rules in this order:\n  - schema: Storyboard.read(root/STORYBOARD) raises ValueError. It is then the only problem returned.\n  - style: one per breach of the style: font_licence not OFL-1.1, font_size_px under 22, columns over 100, width_px, height_px or frame_rate not 1920, 1080 or 30, prompt not \"$ \".\n  - pacing: at most one per scene:\n    - a card scene shorter than max(3.0, words of its caption / 3.0);\n    - a terminal scene shorter than 3.0, or whose duration_s - len(command) * typing_ms / 1000 is under max(2.5, words / 3.0).\n    Then one each for: typing_ms outside 40 to 60; total_s() outside 60 to 120; a short cut not within 0 to total_s(), or whose length is outside 10 to 30.\n  - topic: \"topic: <topic>\" for each TOPICS value that no terminal scene has as its topic.\n  - command: each shown command of the committed tape (RecordingTape.shown_commands) that is not, character for character, the text of a TranscriptCommand of its scene's chapter page root/MANUAL/<chapter>, read with ManualTranscript(path).commands() (a missing page counts as not found). Also one problem when the shown commands differ from the storyboard's terminal commands in order.\n  - hidden: each hidden command of the committed tape that is not in RecordingTape.PREPARATION.\n  - output: each terminal entry of the committed record whose command was found in its chapter, and whose output differs from OutputMask(Path(\"/demo/project\"), Path(\"/demo/home\"), importlib.metadata.version(\"harness-scaffold\")).mask() of the expected output of the first command of that text in the chapter. The record's output is masked the same way before the comparison.\n  - live: no scene has not_live; a not_live text is a storyboard command or is inside a shown command of the tape; a not_live text appears neither in its scene's caption (joined by spaces) nor in TitleCard.texts of its scene's card.\n  - caption: each CaptionTrack(storyboard).problems() entry.\n  - contrast: each ColourContrast().too_low() entry for the pairs (foreground, background), (caption_foreground, caption_background), (accent, background) of the style, and (fill, style.background) for each TitleCard.text_fills of each card.\n  - card: each TitleCard(root).problems(storyboard) entry.\n  - scan: RecordScan().findings(RECORD, record text) and RecordScan().findings(TAPE, tape text).\n  - stale: the committed tape differs from RecordingTape(storyboard).render(), reported only when the tape gave no command or hidden problem; the packaging VTT differs from CaptionTrack(storyboard).render(); SITE_CAPTIONS differs from the packaging VTT; SITE_POSTER differs from the first card scene's card file. A missing file is stale.\n  - page: each DemoPage().problems(text, storyboard) entry for docs/demo/index.md, or one problem when the page is missing.\n  - record: one problem when the committed record is missing, TextRecord.parse raises ValueError, or its entries' (scene_id, kind, command, card) differ from the storyboard's scenes in order.\nBuilt on these modules of tests/layout/documentation/demo/:\n- storyboard/storyboard.py, Storyboard(NamedTuple): version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style, scenes: List[Scene]; the static read(path: Path) -> Storyboard, which raises ValueError; total_s() -> float; start_s(index: int) -> float; terminal_scenes() and card_scenes() -> List[Scene].\n- Style, in storyboard/style.py: the fields font, font_version, font_licence, font_size_px, columns, width_px, height_px, frame_rate, background, foreground, accent, caption_foreground, caption_background, prompt.\n- Scene, in storyboard/scene.py: the fields id, kind (\"card\" or \"terminal\"), duration_s, caption: List[str], chapter, command, card, topic, not_live.\n- The storyboard YAML keys are kebab-case: version, typing-ms, short-cut {start-s, end-s}, style {font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt}, scenes [{id, kind, duration-s, caption, chapter, command, card, topic, not-live}].\n- tape/tape.py, RecordingTape(storyboard): render() -> str, PREPARATION, and the static typed, shown_commands and hidden_commands(text). The tape's shown part is what sits between Show and Hide lines, and a typed line is Type \"...\" or Type `...`.\n- caption/caption.py, CaptionTrack(storyboard): render() -> str (WebVTT) and problems() -> List[str].\n- contrast/contrast.py, ColourContrast: too_low(pairs) -> List[str].\n- card/card.py, TitleCard(root): the static texts(svg) and text_fills(svg), and problems(storyboard) -> List[str].\n- page/page.py, DemoPage: problems(text, storyboard) -> List[str].\n- scan/scan.py, RecordScan(user=None, host=None): findings(name, text) -> List[str].\n- record/record.py, TextRecord: the static parse(text) -> List[RecordEntry], with RecordEntry(scene_id, kind, caption, command, card, output). Its format, per scene in order: \"== <NN> <scene id> <kind> ==\", one \"caption: <line>\" per caption line, then \"card: <file>\" for a card scene, or \"$ <command>\" and the masked output lines for a terminal scene. Entries are joined by one empty line, and the text ends with \"\\n\".\n- From the manual's tests: ManualTranscript (tests/layout/documentation/manual/transcript/transcript.py) and OutputMask (tests/layout/documentation/manual/mask/mask.py).",
    "done_when": "`uv run ruff check tests/layout/documentation/demo/test_check.py tests/layout/documentation/demo/test_demo.py` passes, and `uv run pytest tests/layout/documentation/demo/test_check.py tests/layout/documentation/demo/test_demo.py -n 2` fails only because `check.py` and the modules it builds on do not exist yet.",
    "interface": "Module tests/layout/documentation/demo/check.py: class DemoCheck (a plain class):\n- Paths: STORYBOARD = \"packaging/demo/storyboard.yaml\"; TAPE = \"packaging/demo/hscaffold-demo.tape\"; CAPTIONS = \"packaging/demo/hscaffold-demo.vtt\"; SITE_CAPTIONS = \"docs/demo/hscaffold-demo.vtt\"; SITE_POSTER = \"docs/demo/poster.svg\"; RECORD = \"assets/demo/hscaffold-demo.txt\"; MANUAL = \"docs/manual\"; CARDS = \"packaging/demo/card\" (ClassVar[str]).\n- TOPICS: ClassVar[Tuple[str, ...]] = (\"version\", \"health\", \"specification\", \"impact\", \"rule\", \"workflow\", \"ticket\", \"upgrade\", \"adoption\")\n- Style bounds: FONT_LICENCE = \"OFL-1.1\"; FONT_SIZE_PX_MIN = 22; COLUMNS_MAX = 100; WIDTH_PX = 1920; HEIGHT_PX = 1080; FRAME_RATE = 30; PROMPT = \"$ \".\n- Pacing bounds: TYPING_MS_MIN = 40; TYPING_MS_MAX = 60; SCENE_S_MIN = 3.0; OUTPUT_S_MIN = 2.5; WORDS_PER_S = 3.0; MAIN_S_MIN = 60.0; MAIN_S_MAX = 120.0; SHORT_S_MIN = 10.0; SHORT_S_MAX = 30.0.\n- def __init__(self, root: Path) -> None\n- def problems(self) -> List[str]: every problem, each starting \"<rule>: \", the rules in this order:\n  - schema: Storyboard.read(root/STORYBOARD) raises ValueError. It is then the only problem returned.\n  - style: one per breach of the style: font_licence not OFL-1.1, font_size_px under 22, columns over 100, width_px, height_px or frame_rate not 1920, 1080 or 30, prompt not \"$ \".\n  - pacing: at most one per scene:\n    - a card scene shorter than max(3.0, words of its caption / 3.0);\n    - a terminal scene shorter than 3.0, or whose duration_s - len(command) * typing_ms / 1000 is under max(2.5, words / 3.0).\n    Then one each for: typing_ms outside 40 to 60; total_s() outside 60 to 120; a short cut not within 0 to total_s(), or whose length is outside 10 to 30.\n  - topic: \"topic: <topic>\" for each TOPICS value that no terminal scene has as its topic.\n  - command: each shown command of the committed tape (RecordingTape.shown_commands) that is not, character for character, the text of a TranscriptCommand of its scene's chapter page root/MANUAL/<chapter>, read with ManualTranscript(path).commands() (a missing page counts as not found). Also one problem when the shown commands differ from the storyboard's terminal commands in order.\n  - hidden: each hidden command of the committed tape that is not in RecordingTape.PREPARATION.\n  - output: each terminal entry of the committed record whose command was found in its chapter, and whose output differs from OutputMask(Path(\"/demo/project\"), Path(\"/demo/home\"), importlib.metadata.version(\"harness-scaffold\")).mask() of the expected output of the first command of that text in the chapter. The record's output is masked the same way before the comparison.\n  - live: no scene has not_live; a not_live text is a storyboard command or is inside a shown command of the tape; a not_live text appears neither in its scene's caption (joined by spaces) nor in TitleCard.texts of its scene's card.\n  - caption: each CaptionTrack(storyboard).problems() entry.\n  - contrast: each ColourContrast().too_low() entry for the pairs (foreground, background), (caption_foreground, caption_background), (accent, background) of the style, and (fill, style.background) for each TitleCard.text_fills of each card.\n  - card: each TitleCard(root).problems(storyboard) entry.\n  - scan: RecordScan().findings(RECORD, record text) and RecordScan().findings(TAPE, tape text).\n  - stale: the committed tape differs from RecordingTape(storyboard).render(), reported only when the tape gave no command or hidden problem; the packaging VTT differs from CaptionTrack(storyboard).render(); SITE_CAPTIONS differs from the packaging VTT; SITE_POSTER differs from the first card scene's card file. A missing file is stale.\n  - page: each DemoPage().problems(text, storyboard) entry for docs/demo/index.md, or one problem when the page is missing.\n  - record: one problem when the committed record is missing, TextRecord.parse raises ValueError, or its entries' (scene_id, kind, command, card) differ from the storyboard's scenes in order.\nBuilt on these modules of tests/layout/documentation/demo/:\n- storyboard/storyboard.py, Storyboard(NamedTuple): version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style, scenes: List[Scene]; the static read(path: Path) -> Storyboard, which raises ValueError; total_s() -> float; start_s(index: int) -> float; terminal_scenes() and card_scenes() -> List[Scene].\n- Style, in storyboard/style.py: the fields font, font_version, font_licence, font_size_px, columns, width_px, height_px, frame_rate, background, foreground, accent, caption_foreground, caption_background, prompt.\n- Scene, in storyboard/scene.py: the fields id, kind (\"card\" or \"terminal\"), duration_s, caption: List[str], chapter, command, card, topic, not_live.\n- The storyboard YAML keys are kebab-case: version, typing-ms, short-cut {start-s, end-s}, style {font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt}, scenes [{id, kind, duration-s, caption, chapter, command, card, topic, not-live}].\n- tape/tape.py, RecordingTape(storyboard): render() -> str, PREPARATION, and the static typed, shown_commands and hidden_commands(text). The tape's shown part is what sits between Show and Hide lines, and a typed line is Type \"...\" or Type `...`.\n- caption/caption.py, CaptionTrack(storyboard): render() -> str (WebVTT) and problems() -> List[str].\n- contrast/contrast.py, ColourContrast: too_low(pairs) -> List[str].\n- card/card.py, TitleCard(root): the static texts(svg) and text_fills(svg), and problems(storyboard) -> List[str].\n- page/page.py, DemoPage: problems(text, storyboard) -> List[str].\n- scan/scan.py, RecordScan(user=None, host=None): findings(name, text) -> List[str].\n- record/record.py, TextRecord: the static parse(text) -> List[RecordEntry], with RecordEntry(scene_id, kind, caption, command, card, output). Its format, per scene in order: \"== <NN> <scene id> <kind> ==\", one \"caption: <line>\" per caption line, then \"card: <file>\" for a card scene, or \"$ <command>\" and the masked output lines for a terminal scene. Entries are joined by one empty line, and the text ends with \"\\n\".\n- From the manual's tests: ManualTranscript (tests/layout/documentation/manual/transcript/transcript.py) and OutputMask (tests/layout/documentation/manual/mask/mask.py).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the Demo section of the site",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/test_site.py"
    ],
    "brief": "Change `TestDocumentationSite` in `tests/layout/documentation/test_site.py` for the demo page of REQ-T11-09 criterion 20 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and the navigation of REQ-T11-02 (docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md): the site has a navigation with \"the demo of REQ-T11-09\".\n- Add `DEMO_PAGES = [\"demo/index.md\"]`, append `\"Demo\"` to `SECTIONS`, and extend `test_the_navigation_is_exactly_the_planned_one` with `self._paths(nav[5]) == self.DEMO_PAGES`.\n- Add `test_the_demo_page_is_not_excluded`, in the way of the benchmark one.\n- Add `test_the_demo_page_its_poster_and_its_captions_are_built`, on `built_site`: `site/demo/index.html`, `site/demo/poster.svg` and `site/demo/hscaffold-demo.vtt` exist, and the page holds a `<video` with `poster=\"poster.svg\"`.\n- Add `test_every_image_of_the_demo_page_has_a_text_alternative`, as the benchmark one does (NFR-ACC-07, docs/specs/05-non-functional/accessibility.md).\n- Add `test_the_demo_page_is_built_without_a_rendered_video`: no `site/demo/hscaffold-demo.mp4` is needed, and the strict build still exits 0 (criterion 20).\n\nKeep every other test as it is. The home page link to the demo is left to T9.69, as TICKET.md says.\n\nInterface (the tests and the code meet on it): Navigation contract of mkdocs.yml, read by TestDocumentationSite:\n- The nav sections are, in order, [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\", \"Benchmark\", \"Demo\"]. The sixth is \"- Demo:\" listing only \"- demo/index.md\".\n- exclude_docs excludes nothing of demo/index.md.\n- docs/demo/ holds index.md (first line \"# ...\"), poster.svg (a copy of packaging/demo/card/opening.svg) and hscaffold-demo.vtt (a copy of packaging/demo/hscaffold-demo.vtt). No MP4 is committed.\n- After mkdocs build --strict: site/demo/index.html, site/demo/poster.svg and site/demo/hscaffold-demo.vtt exist.\n- The page holds <video controls poster=\"poster.svg\" ...> with <source src=\"hscaffold-demo.mp4\" type=\"video/mp4\">, <track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"English\" default>, and a fallback <img src=\"poster.svg\" alt=\"...\"> with a non-empty alt.\n- Every <img> of site/demo/index.html has a non-empty alt.",
    "done_when": "`uv run ruff check tests/layout/documentation/test_site.py` passes, and `uv run pytest tests/layout/documentation/test_site.py -n 2` fails only on the demo page and the navigation, which do not exist yet.",
    "interface": "Navigation contract of mkdocs.yml, read by TestDocumentationSite:\n- The nav sections are, in order, [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\", \"Benchmark\", \"Demo\"]. The sixth is \"- Demo:\" listing only \"- demo/index.md\".\n- exclude_docs excludes nothing of demo/index.md.\n- docs/demo/ holds index.md (first line \"# ...\"), poster.svg (a copy of packaging/demo/card/opening.svg) and hscaffold-demo.vtt (a copy of packaging/demo/hscaffold-demo.vtt). No MP4 is committed.\n- After mkdocs build --strict: site/demo/index.html, site/demo/poster.svg and site/demo/hscaffold-demo.vtt exist.\n- The page holds <video controls poster=\"poster.svg\" ...> with <source src=\"hscaffold-demo.mp4\" type=\"video/mp4\">, <track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"English\" default>, and a fallback <img src=\"poster.svg\" alt=\"...\"> with a non-empty alt.\n- Every <img> of site/demo/index.html has a non-empty alt.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The storyboard reader",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "tests/layout/documentation/demo/storyboard/storyboard.py",
      "tests/layout/documentation/demo/storyboard/scene.py",
      "tests/layout/documentation/demo/storyboard/style.py"
    ],
    "brief": "Write the three data holders of the storyboard and its reader, as the interface pins them, for REQ-T11-09 criteria 1 and 13 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md). They are test helpers, written like those of `tests/layout/documentation/benchmark/data/`:\n- one NamedTuple per file, with a Google docstring that lists every field under `Attributes:`;\n- `from __future__ import annotations` first, then the import group comments;\n- `List` and `Optional` from `typing`, and no `Any` or `object`.\n\n`Storyboard.read` loads the YAML with `yaml.safe_load` and `encoding=\"utf-8\"`, maps the kebab-case keys to the fields, and raises `ValueError` with the key named for each refusal the interface lists. Keep each file in the line of the convention tests (`uv run pytest tests/convention -n 2`): no module-level code but the classes. Do not change the tests of K01. If one is wrong, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): Data holders in tests/layout/documentation/demo/storyboard/ (typing.NamedTuple, with no ClassVar inside a NamedTuple):\n- style.py: class Style(NamedTuple): font: str; font_version: str; font_licence: str; font_size_px: int; columns: int; width_px: int; height_px: int; frame_rate: int; background: str; foreground: str; accent: str; caption_foreground: str; caption_background: str; prompt: str.\n- scene.py: class Scene(NamedTuple): id: str; kind: str (\"card\" or \"terminal\"); duration_s: float; caption: List[str]; chapter: str (a page name of docs/manual/, such as \"f04-specifications.md\"); command: Optional[str]; card: Optional[str] (a file name of packaging/demo/card/); topic: Optional[str]; not_live: Optional[str].\n- storyboard.py: class Storyboard(NamedTuple): version: str; typing_ms: int; short_start_s: float; short_end_s: float; style: Style; scenes: List[Scene].\n  - @staticmethod def read(path: Path) -> Storyboard: reads the YAML file with yaml.safe_load and encoding=\"utf-8\". Keys are kebab-case. At the top level: version (str), typing-ms (int), short-cut (a mapping with start-s and end-s, numbers), style (a mapping with font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt) and scenes (a list of mappings with id, kind, duration-s, caption (a list of strings) and chapter, and the optional command, card, topic and not-live). It raises ValueError, naming the key, when the file is not a mapping, a required key is missing, a key is unknown, a value has the wrong type (a bool is no number, an int is a valid float), kind is neither card nor terminal, a terminal scene has no command, a card scene has no card, a caption is not a list of strings, or two scenes share an id. It judges no value beyond its type: the bounds are DemoCheck's.\n  - def total_s(self) -> float: the sum of the scene durations.\n  - def start_s(self, index: int) -> float: the sum of the durations of the scenes before scenes[index].\n  - def terminal_scenes(self) -> List[Scene]: the terminal scenes, in storyboard order.\n  - def card_scenes(self) -> List[Scene]: the card scenes, in storyboard order.",
    "done_when": "`uv run pytest tests/layout/documentation/demo/storyboard -n 2` passes, and `uv run ruff check tests/layout/documentation/demo/storyboard` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Data holders in tests/layout/documentation/demo/storyboard/ (typing.NamedTuple, with no ClassVar inside a NamedTuple):\n- style.py: class Style(NamedTuple): font: str; font_version: str; font_licence: str; font_size_px: int; columns: int; width_px: int; height_px: int; frame_rate: int; background: str; foreground: str; accent: str; caption_foreground: str; caption_background: str; prompt: str.\n- scene.py: class Scene(NamedTuple): id: str; kind: str (\"card\" or \"terminal\"); duration_s: float; caption: List[str]; chapter: str (a page name of docs/manual/, such as \"f04-specifications.md\"); command: Optional[str]; card: Optional[str] (a file name of packaging/demo/card/); topic: Optional[str]; not_live: Optional[str].\n- storyboard.py: class Storyboard(NamedTuple): version: str; typing_ms: int; short_start_s: float; short_end_s: float; style: Style; scenes: List[Scene].\n  - @staticmethod def read(path: Path) -> Storyboard: reads the YAML file with yaml.safe_load and encoding=\"utf-8\". Keys are kebab-case. At the top level: version (str), typing-ms (int), short-cut (a mapping with start-s and end-s, numbers), style (a mapping with font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt) and scenes (a list of mappings with id, kind, duration-s, caption (a list of strings) and chapter, and the optional command, card, topic and not-live). It raises ValueError, naming the key, when the file is not a mapping, a required key is missing, a key is unknown, a value has the wrong type (a bool is no number, an int is a valid float), kind is neither card nor terminal, a terminal scene has no command, a card scene has no card, a caption is not a list of strings, or two scenes share an id. It judges no value beyond its type: the bounds are DemoCheck's.\n  - def total_s(self) -> float: the sum of the scene durations.\n  - def start_s(self, index: int) -> float: the sum of the durations of the scenes before scenes[index].\n  - def terminal_scenes(self) -> List[Scene]: the terminal scenes, in storyboard order.\n  - def card_scenes(self) -> List[Scene]: the card scenes, in storyboard order.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The cut probe",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "tests/layout/documentation/demo/probe/probe.py"
    ],
    "brief": "Write `CutProbe` in `tests/layout/documentation/demo/probe/probe.py`, exactly as the interface pins it. It judges the ffprobe JSON and the bytes of the two cuts: the main cut of REQ-T11-09 criterion 10 and the GIF of criterion 11 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).\n- `faststart` walks the top-level MP4 boxes (a 32-bit size and a 4-character type, a size of 1 meaning a 64-bit size follows).\n- `loops` finds the NETSCAPE2.0 application extension and reads its loop count.\n- `gif_width_px` reads the logical screen width.\n\nThe workflow and the render script of the same tests are K18's. This task writes only the probe. Write it as a test helper: Google docstrings, the two banners, `typing` generics, `pydantic.JsonValue` for the probe dictionary, and no module-level code. Do not change K06's tests. Report a wrong test in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):\n- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = \"h264\"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000\n- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000\n- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:\n  - \"duration\": format.duration outside 60 to 120 s;\n  - \"width\" and \"height\": the first video stream is not exactly 1920 by 1080;\n  - \"frame rate\": its r_frame_rate (such as \"30/1\") is not 30;\n  - \"codec\": its codec_name is not h264;\n  - \"audio\": a stream has codec_type audio;\n  - \"weight\": size_bytes is over 25,000,000;\n  - \"index\": faststart is False.\n- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: \"duration\" outside 10 to 30 s, \"width\" over 1200, \"weight\" over 5,000,000, \"loop\" when loops is False.\n- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.\n- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.\n- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.\n(JsonValue is pydantic.JsonValue.)\nWorkflow contract of .github/workflows/demo.yml:\n- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither \"latest\" nor \"*\".\n- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including \"packaging/demo/**\", \"docs/manual/**\", \"docs/demo/**\", \"assets/logo.svg\", \"assets/demo/**\", \"src/hscaffold/command/**\", \"tests/layout/documentation/demo/**\" and \".github/workflows/demo.yml\", and also workflow_call and workflow_dispatch.\n- The top-level permissions are contents: read, and the text holds no \"secrets.\".\n- One job render, with runs-on \"ubuntu-24.04\" and a timeout-minutes.\n- A step whose run holds \"bash packaging/demo/render.sh\", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.\n- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.\nContract of packaging/demo/render.sh: its first line is \"#!/usr/bin/env bash\", and it holds \"set -euo pipefail\". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.",
    "done_when": "The `TestCutProbe` tests of `uv run pytest tests/layout/documentation/demo/probe/test_probe.py -n 2` pass, but for the committed-GIF test, which waits for K19. `uv run ruff check tests/layout/documentation/demo/probe` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):\n- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = \"h264\"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000\n- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000\n- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:\n  - \"duration\": format.duration outside 60 to 120 s;\n  - \"width\" and \"height\": the first video stream is not exactly 1920 by 1080;\n  - \"frame rate\": its r_frame_rate (such as \"30/1\") is not 30;\n  - \"codec\": its codec_name is not h264;\n  - \"audio\": a stream has codec_type audio;\n  - \"weight\": size_bytes is over 25,000,000;\n  - \"index\": faststart is False.\n- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: \"duration\" outside 10 to 30 s, \"width\" over 1200, \"weight\" over 5,000,000, \"loop\" when loops is False.\n- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.\n- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.\n- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.\n(JsonValue is pydantic.JsonValue.)\nWorkflow contract of .github/workflows/demo.yml:\n- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither \"latest\" nor \"*\".\n- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including \"packaging/demo/**\", \"docs/manual/**\", \"docs/demo/**\", \"assets/logo.svg\", \"assets/demo/**\", \"src/hscaffold/command/**\", \"tests/layout/documentation/demo/**\" and \".github/workflows/demo.yml\", and also workflow_call and workflow_dispatch.\n- The top-level permissions are contents: read, and the text holds no \"secrets.\".\n- One job render, with runs-on \"ubuntu-24.04\" and a timeout-minutes.\n- A step whose run holds \"bash packaging/demo/render.sh\", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.\n- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.\nContract of packaging/demo/render.sh: its first line is \"#!/usr/bin/env bash\", and it holds \"set -euo pipefail\". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The recording tape generator and reader",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "tests/layout/documentation/demo/tape/tape.py"
    ],
    "brief": "Write `RecordingTape` in `tests/layout/documentation/demo/tape/tape.py`, exactly as the interface pins it. It writes the VHS tape from the storyboard and reads back what a tape types, shown or hidden. This serves REQ-T11-09 criteria 2, 5 and 13 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and D64 (docs/specs/06-decisions/distribution/d64-promotion.md).\n- VHS is <https://github.com/charmbracelet/vhs>: `Set`, `Type`, `Enter`, `Sleep`, `Hide` and `Show` are its commands.\n- `typed` raises `ValueError` for an unquoted `Type` line.\n\nWrite it as a test helper with Google docstrings, the two method banners, the import group comments, `typing` generics, and no module-level code. Do not change K02's tests. Report a wrong test in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/tape/tape.py, class RecordingTape (a plain class, no base):\n- PREPARATION: ClassVar[Tuple[str, ...]] = (\"export PS1='$ '\", \"clear\"): the only commands typed while hidden.\n- SHELL: ClassVar[str] = \"bash\".\n- HEADER: ClassVar[str] = \"# Written from packaging/demo/storyboard.yaml by RecordingTape: do not edit it by hand.\"\n- def __init__(self, storyboard: Storyboard) -> None\n- def render(self) -> str: the VHS tape, lines joined by \"\\n\" and ending with \"\\n\", in this order:\n  - HEADER;\n  - Set Shell \"bash\"; Set FontFamily \"<style.font>\"; Set FontSize <style.font_size_px>; Set Width <style.width_px>; Set Height <style.height_px>; Set Framerate <style.frame_rate>; Set TypingSpeed <typing_ms>ms;\n  - Set Theme <json.dumps(theme, sort_keys=True)>, where theme holds at least \"background\": style.background and \"foreground\": style.foreground;\n  - Hide; for each PREPARATION command, Type \"<command>\" then Enter; Show;\n  - then, for each terminal scene in order: Type \"<command>\" (written Type `<command>` with backticks when the command holds a double quote), Enter, Sleep <s>s where s = duration_s - len(command) * typing_ms / 1000 formatted with one decimal, then Hide, Type \"clear\", Enter, Show.\n  - There is no Output line: render.sh gives the output file.\n- @staticmethod def typed(text: str) -> List[Tuple[bool, str]]: every Type line in order, as (shown, typed text). shown is False between a Hide line and the next Show line. The quotes (\"...\" or `...`) are removed, and blank lines and lines starting with # are ignored. It raises ValueError for a Type line whose text is not quoted.\n- @staticmethod def shown_commands(text: str) -> List[str]: the typed texts of the shown Type lines, in order.\n- @staticmethod def hidden_commands(text: str) -> List[str]: the typed texts of the hidden Type lines, in order.\n- @staticmethod def settings(text: str) -> Dict[str, str]: each line Set <Name> <value> as Name -> value, the surrounding double quotes removed.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene], total_s() -> float and start_s(index: int) -> float. Style (style.py) has the fields font: str, font_version: str, font_licence: str, font_size_px: int, columns: int, width_px: int, height_px: int, frame_rate: int, background: str, foreground: str, accent: str, caption_foreground: str, caption_background: str and prompt: str. Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "done_when": "`uv run pytest tests/layout/documentation/demo/tape -n 2` passes, and `uv run ruff check tests/layout/documentation/demo/tape` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module tests/layout/documentation/demo/tape/tape.py, class RecordingTape (a plain class, no base):\n- PREPARATION: ClassVar[Tuple[str, ...]] = (\"export PS1='$ '\", \"clear\"): the only commands typed while hidden.\n- SHELL: ClassVar[str] = \"bash\".\n- HEADER: ClassVar[str] = \"# Written from packaging/demo/storyboard.yaml by RecordingTape: do not edit it by hand.\"\n- def __init__(self, storyboard: Storyboard) -> None\n- def render(self) -> str: the VHS tape, lines joined by \"\\n\" and ending with \"\\n\", in this order:\n  - HEADER;\n  - Set Shell \"bash\"; Set FontFamily \"<style.font>\"; Set FontSize <style.font_size_px>; Set Width <style.width_px>; Set Height <style.height_px>; Set Framerate <style.frame_rate>; Set TypingSpeed <typing_ms>ms;\n  - Set Theme <json.dumps(theme, sort_keys=True)>, where theme holds at least \"background\": style.background and \"foreground\": style.foreground;\n  - Hide; for each PREPARATION command, Type \"<command>\" then Enter; Show;\n  - then, for each terminal scene in order: Type \"<command>\" (written Type `<command>` with backticks when the command holds a double quote), Enter, Sleep <s>s where s = duration_s - len(command) * typing_ms / 1000 formatted with one decimal, then Hide, Type \"clear\", Enter, Show.\n  - There is no Output line: render.sh gives the output file.\n- @staticmethod def typed(text: str) -> List[Tuple[bool, str]]: every Type line in order, as (shown, typed text). shown is False between a Hide line and the next Show line. The quotes (\"...\" or `...`) are removed, and blank lines and lines starting with # are ignored. It raises ValueError for a Type line whose text is not quoted.\n- @staticmethod def shown_commands(text: str) -> List[str]: the typed texts of the shown Type lines, in order.\n- @staticmethod def hidden_commands(text: str) -> List[str]: the typed texts of the hidden Type lines, in order.\n- @staticmethod def settings(text: str) -> Dict[str, str]: each line Set <Name> <value> as Name -> value, the surrounding double quotes removed.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene], total_s() -> float and start_s(index: int) -> float. Style (style.py) has the fields font: str, font_version: str, font_licence: str, font_size_px: int, columns: int, width_px: int, height_px: int, frame_rate: int, background: str, foreground: str, accent: str, caption_foreground: str, caption_background: str and prompt: str. Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The caption track and the colour contrast",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09"
    ],
    "files": [
      "tests/layout/documentation/demo/caption/caption.py",
      "tests/layout/documentation/demo/caption/cue.py",
      "tests/layout/documentation/demo/contrast/contrast.py"
    ],
    "brief": "Write `Cue`, `CaptionTrack` and `ColourContrast`, exactly as the interface pins them.\n- The captions are generated as WebVTT from the storyboard, and their text rules are checked: REQ-T11-09 criterion 14 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).\n- The contrast is the WCAG 2.2 ratio of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md): relative luminance from sRGB with the 0.03928 threshold, at least 4.5 to 1.\n\nWrite them as test helpers: one class per file, Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`, the two method banners, `typing` generics, and no module-level code. Do not change K03's tests. Report a wrong test in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/caption/cue.py: class Cue(NamedTuple): start_s: float; end_s: float; lines: List[str].\nModule tests/layout/documentation/demo/caption/caption.py: class CaptionTrack (a plain class):\n- CUE_LINES_MAX: ClassVar[int] = 2\n- LINE_CHARS_MAX: ClassVar[int] = 42\n- AMERICAN: ClassVar[Tuple[str, ...]] = (\"color\", \"behavior\", \"center\", \"initialize\", \"organize\", \"analyze\", \"favorite\", \"catalog\", \"canceled\", \"gray\")\n- def __init__(self, storyboard: Storyboard) -> None\n- def render(self) -> str: \"WEBVTT\", an empty line, then one cue per scene with a non-empty caption, numbered from 1. A cue is its number line, the line \"HH:MM:SS.mmm --> HH:MM:SS.mmm\" (from storyboard.start_s(i) to start_s(i) + duration_s) and its caption lines. The cues are joined by one empty line, and the text ends with \"\\n\". Example: \"WEBVTT\\n\\n1\\n00:00:00.000 --> 00:00:05.000\\nFirst line\\n\\n2\\n00:00:05.000 --> 00:00:09.500\\nSecond\\n\".\n- @staticmethod def cues(text: str) -> List[Cue]: parses a WebVTT text. It raises ValueError when the first line is not WEBVTT or a timing line is malformed.\n- def problems(self) -> List[str]: \"<scene id>: <problem>\" for each scene whose caption is empty, holds more than CUE_LINES_MAX lines, holds a line longer than LINE_CHARS_MAX characters, holds an em dash (U+2014), or holds a word of AMERICAN (a whole word, case-insensitive). It judges the text only: the reading time is DemoCheck's pacing rule.\nModule tests/layout/documentation/demo/contrast/contrast.py: class ColourContrast (a plain class):\n- RATIO_MIN: ClassVar[float] = 4.5\n- def ratio(self, first: str, second: str) -> float: the WCAG 2.2 contrast ratio of two colours written \"#RRGGBB\" or \"#RGB\", case-insensitive, from their relative luminance: (L1 + 0.05) / (L2 + 0.05), the lighter first. It is symmetric, and black on white gives 21.0. It raises ValueError for any other spelling.\n- def too_low(self, pairs: Sequence[Tuple[str, str]]) -> List[str]: \"<first> on <second>: <ratio formatted .2f>\" for each pair whose ratio is under RATIO_MIN, in order.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and total_s() -> float, start_s(index: int) -> float, terminal_scenes() -> List[Scene] and card_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "done_when": "`uv run pytest tests/layout/documentation/demo/caption tests/layout/documentation/demo/contrast -n 2` passes, and `uv run ruff check tests/layout/documentation/demo/caption tests/layout/documentation/demo/contrast` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module tests/layout/documentation/demo/caption/cue.py: class Cue(NamedTuple): start_s: float; end_s: float; lines: List[str].\nModule tests/layout/documentation/demo/caption/caption.py: class CaptionTrack (a plain class):\n- CUE_LINES_MAX: ClassVar[int] = 2\n- LINE_CHARS_MAX: ClassVar[int] = 42\n- AMERICAN: ClassVar[Tuple[str, ...]] = (\"color\", \"behavior\", \"center\", \"initialize\", \"organize\", \"analyze\", \"favorite\", \"catalog\", \"canceled\", \"gray\")\n- def __init__(self, storyboard: Storyboard) -> None\n- def render(self) -> str: \"WEBVTT\", an empty line, then one cue per scene with a non-empty caption, numbered from 1. A cue is its number line, the line \"HH:MM:SS.mmm --> HH:MM:SS.mmm\" (from storyboard.start_s(i) to start_s(i) + duration_s) and its caption lines. The cues are joined by one empty line, and the text ends with \"\\n\". Example: \"WEBVTT\\n\\n1\\n00:00:00.000 --> 00:00:05.000\\nFirst line\\n\\n2\\n00:00:05.000 --> 00:00:09.500\\nSecond\\n\".\n- @staticmethod def cues(text: str) -> List[Cue]: parses a WebVTT text. It raises ValueError when the first line is not WEBVTT or a timing line is malformed.\n- def problems(self) -> List[str]: \"<scene id>: <problem>\" for each scene whose caption is empty, holds more than CUE_LINES_MAX lines, holds a line longer than LINE_CHARS_MAX characters, holds an em dash (U+2014), or holds a word of AMERICAN (a whole word, case-insensitive). It judges the text only: the reading time is DemoCheck's pacing rule.\nModule tests/layout/documentation/demo/contrast/contrast.py: class ColourContrast (a plain class):\n- RATIO_MIN: ClassVar[float] = 4.5\n- def ratio(self, first: str, second: str) -> float: the WCAG 2.2 contrast ratio of two colours written \"#RRGGBB\" or \"#RGB\", case-insensitive, from their relative luminance: (L1 + 0.05) / (L2 + 0.05), the lighter first. It is symmetric, and black on white gives 21.0. It raises ValueError for any other spelling.\n- def too_low(self, pairs: Sequence[Tuple[str, str]]) -> List[str]: \"<first> on <second>: <ratio formatted .2f>\" for each pair whose ratio is under RATIO_MIN, in order.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and total_s() -> float, start_s(index: int) -> float, terminal_scenes() -> List[Scene] and card_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The text record and its scan",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "tests/layout/documentation/demo/record/record.py",
      "tests/layout/documentation/demo/record/entry.py",
      "tests/layout/documentation/demo/scan/scan.py"
    ],
    "brief": "Write `RecordEntry`, `TextRecord` and `RecordScan`, exactly as the interface pins them.\n- `TextRecord` runs the storyboard's terminal commands, in order, in one sample project, with the manual's own `ManualSandbox` (`tests/layout/documentation/manual/sandbox/sandbox.py`). It masks each output with the manual's `OutputMask` (`tests/layout/documentation/manual/mask/mask.py`), and writes the record in the pinned format. This gives the same project, commit identity, PATH without an AI coding tool, stand-in token and closed proxy as the manual's tests: REQ-T11-09 criteria 3, 6, 7 and 9 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), REQ-T11-03 (docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md).\n- `environment_file` gives render.sh the same environment for VHS. Put the console script's folder first on PATH, and do not add another folder.\n- `RecordScan` follows REQ-T11-09 criterion 18 and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md). A finding never quotes the text found.\n\nDo not change the manual's helpers or K04's tests. Report a problem in one of them in `blocked_by`. Write them as test helpers: Google docstrings, the two banners, `typing` generics, and no module-level code.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/record/entry.py: class RecordEntry(NamedTuple): scene_id: str; kind: str; caption: List[str]; command: Optional[str]; card: Optional[str]; output: str.\nModule tests/layout/documentation/demo/record/record.py: class TextRecord (a plain class):\n- RECORD: ClassVar[str] = \"assets/demo/hscaffold-demo.txt\"\n- RENDER_VARIABLE: ClassVar[str] = \"HSCAFFOLD_DEMO_RENDER\"\n- ENVIRONMENT_FILE: ClassVar[str] = \"sample.env\"\n- SAMPLE_FOLDER: ClassVar[str] = \"sample\"\n- AGAIN: ClassVar[str] = \"The text record differs from assets/demo/hscaffold-demo.txt: render the video again with bash packaging/demo/render.sh --update.\"\n- def __init__(self, storyboard: Storyboard) -> None\n- def text(self, outputs: Mapping[str, str]) -> str: the record, where outputs maps a terminal scene id to its masked output. For each scene in order, an entry of these lines:\n  - the header \"== <NN> <scene id> <kind> ==\", NN counted from 01 on two digits;\n  - one \"caption: <line>\" per caption line;\n  - for a card scene, \"card: <card file>\";\n  - for a terminal scene, \"$ <command>\", then the lines of its output (none when it is empty).\n  The entries are joined by one empty line, and the text ends with \"\\n\". It holds no duration and no manual line number, so a change of the manual's prose changes nothing.\n- def record(self, base: Path) -> str: creates ManualSandbox(base).create() (tests/layout/documentation/manual/sandbox/sandbox.py), runs each terminal scene's command in storyboard order in that one sandbox with sandbox.run(shlex.split(command)[1:]).output(), masks each output with OutputMask(sandbox.root, sandbox.home, importlib.metadata.version(\"harness-scaffold\")).mask (tests/layout/documentation/manual/mask/mask.py), and returns self.text(outputs).\n- def environment_file(self, sandbox: ManualSandbox) -> str: one line \"export NAME=<shlex.quote(value)>\" per variable of sandbox.environment(), sorted by name. PATH is the folder of sandbox.script(), then os.pathsep, then sandbox.environment()[\"PATH\"]. The text ends with \"\\n\".\n- @staticmethod def parse(text: str) -> List[RecordEntry]: reads a record back. An output is the lines after the \"$ \" line up to the next header, the one empty separating line removed. It raises ValueError for a header that is not \"== <NN> <id> <card|terminal> ==\".\nModule tests/layout/documentation/demo/scan/scan.py: class RecordScan (a plain class):\n- TOKENS: ClassVar[Tuple[Tuple[str, str], ...]]: (kind, regular expression) pairs: private-key \"-----BEGIN [A-Z ]*PRIVATE KEY-----\"; github-token \"gh[pousr]_[A-Za-z0-9]{20,}\" and \"github_pat_[A-Za-z0-9_]{20,}\"; gitlab-token \"glpat-[A-Za-z0-9_-]{20,}\"; pypi-token \"pypi-[A-Za-z0-9_-]{50,}\"; aws-key \"AKIA[0-9A-Z]{16}\"; api-key \"sk-[A-Za-z0-9]{20,}\"; slack-token \"xox[abp]-[A-Za-z0-9-]{10,}\".\n- MACHINE_PATHS: ClassVar[Tuple[str, ...]] = (\"/home/\", \"/Users/\", \"/root/\", \"/tmp/\", \"/var/folders/\", \"/runner/\", \"C:\\\\Users\\\\\", \"C:/Users/\")\n- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"<project>\", \"<home>\")\n- ALLOWED_DOMAIN: ClassVar[str] = \"example.invalid\"\n- NAME_CHARS_MIN: ClassVar[int] = 4\n- def __init__(self, user: Optional[str] = None, host: Optional[str] = None) -> None: None stands for getpass.getuser() and socket.gethostname().\n- def findings(self, name: str, text: str) -> List[str]: \"<name>:<line>: <kind>\" for each finding, line counted from 1, never the text found. The kinds are the TOKENS kinds, \"machine-path\", \"placeholder\" (a masked project or home folder, which the video would show as a machine path), \"user-name\", \"host-name\" (a whole word, case-insensitive, searched only when at least NAME_CHARS_MIN characters long) and \"e-mail\" (an address whose domain is not ALLOWED_DOMAIN).\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene]. Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str).",
    "done_when": "`uv run pytest tests/layout/documentation/demo/scan -n 2` passes. `uv run pytest tests/layout/documentation/demo/record -n 2` passes, but for `test_the_committed_record_is_the_one_the_sample_gives`, which waits for the storyboard and the record of K16. `uv run ruff check tests/layout/documentation/demo/record tests/layout/documentation/demo/scan` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module tests/layout/documentation/demo/record/entry.py: class RecordEntry(NamedTuple): scene_id: str; kind: str; caption: List[str]; command: Optional[str]; card: Optional[str]; output: str.\nModule tests/layout/documentation/demo/record/record.py: class TextRecord (a plain class):\n- RECORD: ClassVar[str] = \"assets/demo/hscaffold-demo.txt\"\n- RENDER_VARIABLE: ClassVar[str] = \"HSCAFFOLD_DEMO_RENDER\"\n- ENVIRONMENT_FILE: ClassVar[str] = \"sample.env\"\n- SAMPLE_FOLDER: ClassVar[str] = \"sample\"\n- AGAIN: ClassVar[str] = \"The text record differs from assets/demo/hscaffold-demo.txt: render the video again with bash packaging/demo/render.sh --update.\"\n- def __init__(self, storyboard: Storyboard) -> None\n- def text(self, outputs: Mapping[str, str]) -> str: the record, where outputs maps a terminal scene id to its masked output. For each scene in order, an entry of these lines:\n  - the header \"== <NN> <scene id> <kind> ==\", NN counted from 01 on two digits;\n  - one \"caption: <line>\" per caption line;\n  - for a card scene, \"card: <card file>\";\n  - for a terminal scene, \"$ <command>\", then the lines of its output (none when it is empty).\n  The entries are joined by one empty line, and the text ends with \"\\n\". It holds no duration and no manual line number, so a change of the manual's prose changes nothing.\n- def record(self, base: Path) -> str: creates ManualSandbox(base).create() (tests/layout/documentation/manual/sandbox/sandbox.py), runs each terminal scene's command in storyboard order in that one sandbox with sandbox.run(shlex.split(command)[1:]).output(), masks each output with OutputMask(sandbox.root, sandbox.home, importlib.metadata.version(\"harness-scaffold\")).mask (tests/layout/documentation/manual/mask/mask.py), and returns self.text(outputs).\n- def environment_file(self, sandbox: ManualSandbox) -> str: one line \"export NAME=<shlex.quote(value)>\" per variable of sandbox.environment(), sorted by name. PATH is the folder of sandbox.script(), then os.pathsep, then sandbox.environment()[\"PATH\"]. The text ends with \"\\n\".\n- @staticmethod def parse(text: str) -> List[RecordEntry]: reads a record back. An output is the lines after the \"$ \" line up to the next header, the one empty separating line removed. It raises ValueError for a header that is not \"== <NN> <id> <card|terminal> ==\".\nModule tests/layout/documentation/demo/scan/scan.py: class RecordScan (a plain class):\n- TOKENS: ClassVar[Tuple[Tuple[str, str], ...]]: (kind, regular expression) pairs: private-key \"-----BEGIN [A-Z ]*PRIVATE KEY-----\"; github-token \"gh[pousr]_[A-Za-z0-9]{20,}\" and \"github_pat_[A-Za-z0-9_]{20,}\"; gitlab-token \"glpat-[A-Za-z0-9_-]{20,}\"; pypi-token \"pypi-[A-Za-z0-9_-]{50,}\"; aws-key \"AKIA[0-9A-Z]{16}\"; api-key \"sk-[A-Za-z0-9]{20,}\"; slack-token \"xox[abp]-[A-Za-z0-9-]{10,}\".\n- MACHINE_PATHS: ClassVar[Tuple[str, ...]] = (\"/home/\", \"/Users/\", \"/root/\", \"/tmp/\", \"/var/folders/\", \"/runner/\", \"C:\\\\Users\\\\\", \"C:/Users/\")\n- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"<project>\", \"<home>\")\n- ALLOWED_DOMAIN: ClassVar[str] = \"example.invalid\"\n- NAME_CHARS_MIN: ClassVar[int] = 4\n- def __init__(self, user: Optional[str] = None, host: Optional[str] = None) -> None: None stands for getpass.getuser() and socket.gethostname().\n- def findings(self, name: str, text: str) -> List[str]: \"<name>:<line>: <kind>\" for each finding, line counted from 1, never the text found. The kinds are the TOKENS kinds, \"machine-path\", \"placeholder\" (a masked project or home folder, which the video would show as a machine path), \"user-name\", \"host-name\" (a whole word, case-insensitive, searched only when at least NAME_CHARS_MIN characters long) and \"e-mail\" (an address whose domain is not ALLOWED_DOMAIN).\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and terminal_scenes() -> List[Scene]. Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str).",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The title card and demo page checks",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09"
    ],
    "files": [
      "tests/layout/documentation/demo/card/card.py",
      "tests/layout/documentation/demo/page/page.py"
    ],
    "brief": "Write `TitleCard` and `DemoPage`, exactly as the interface pins them.\n- `TitleCard` checks the SVG cards. Its rules are REQ-T11-09 criteria 1 and 15 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md): the logo and its tagline on the opening card; the install command of the manual's install page, the site and repository addresses of `mkdocs.yml`, and the version on the closing card. Parse the SVG with `xml.etree.ElementTree` and ignore namespaces. Read `mkdocs.yml` line by line with the pinned regular expression, not as YAML, because of its `!ENV` tag.\n- `DemoPage` checks `docs/demo/index.md` for REQ-T11-09 criterion 20 and the text alternative of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md).\n\nWrite them as test helpers: Google docstrings, the two banners, `typing` generics, and no module-level code. Do not change K05's tests. Report a wrong test in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/card/card.py: class TitleCard (a plain class):\n- FOLDER: ClassVar[str] = \"packaging/demo/card\"; LOGO: ClassVar[str] = \"assets/logo.svg\"; MARK: ClassVar[str] = \"assets/logo-mark.svg\"; INSTALL: ClassVar[str] = \"docs/manual/install.md\"; SITE: ClassVar[str] = \"mkdocs.yml\"\n- def __init__(self, root: Path) -> None\n- @staticmethod def texts(svg: str) -> List[str]: the text of each <text> element in document order, its <tspan>s joined by one space, whitespace collapsed and XML entities decoded (parsed with xml.etree.ElementTree, namespaces ignored).\n- @staticmethod def text_fills(svg: str) -> List[str]: the fill of each <text> element, or of its nearest ancestor that has one, in order.\n- @staticmethod def background(svg: str) -> Optional[str]: the fill of the first <rect> that covers the whole viewBox, None when there is none.\n- def install_commands(self) -> List[str]: the non-empty lines, stripped, of the ```shell blocks of docs/manual/install.md.\n- def addresses(self) -> List[str]: site_url then repo_url of mkdocs.yml, read line by line with the regular expression ^(site_url|repo_url):\\s*(\\S+)$, the scheme (https://) and a trailing slash removed.\n- def problems(self, storyboard: Storyboard) -> List[str]: \"<card file>: <problem>\" for:\n  - a card scene whose card file is missing from FOLDER;\n  - a card whose viewBox is not \"0 0 <style.width_px> <style.height_px>\", or whose background() is not style.background (case-insensitive);\n  - for the first card scene's card, each d attribute of a <path> of assets/logo-mark.svg that the card does not hold, and each text of assets/logo.svg (its wordmark and tagline) missing from texts(card);\n  - for the last card scene's card, no install_commands() entry inside any of its texts, either address missing from its texts, or storyboard.version missing from its texts.\nModule tests/layout/documentation/demo/page/page.py: class DemoPage (a plain class):\n- PAGE: ClassVar[str] = \"docs/demo/index.md\"; VIDEO: ClassVar[str] = \"hscaffold-demo.mp4\"; CAPTIONS: ClassVar[str] = \"hscaffold-demo.vtt\"; POSTER: ClassVar[str] = \"poster.svg\"\n- def problems(self, text: str, storyboard: Storyboard) -> List[str]: one problem sentence for each of:\n  - the first line does not start with \"# \";\n  - no <video> element with the controls attribute and poster=\"poster.svg\";\n  - no <source src=\"hscaffold-demo.mp4\" type=\"video/mp4\"> inside it;\n  - no <track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"...\"> inside it;\n  - no <img src=\"poster.svg\"> with a non-empty alt inside it;\n  - the ordered list of the scenes (lines starting \"<n>. \") does not hold one item per scene, in order, each holding \" \".join(scene.caption) and the link \"](../manual/<scene.chapter>)\". Each missing or misplaced item is one problem.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and card_scenes() -> List[Scene] and terminal_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "done_when": "`uv run pytest tests/layout/documentation/demo/card tests/layout/documentation/demo/page -n 2` passes, and `uv run ruff check tests/layout/documentation/demo/card tests/layout/documentation/demo/page` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module tests/layout/documentation/demo/card/card.py: class TitleCard (a plain class):\n- FOLDER: ClassVar[str] = \"packaging/demo/card\"; LOGO: ClassVar[str] = \"assets/logo.svg\"; MARK: ClassVar[str] = \"assets/logo-mark.svg\"; INSTALL: ClassVar[str] = \"docs/manual/install.md\"; SITE: ClassVar[str] = \"mkdocs.yml\"\n- def __init__(self, root: Path) -> None\n- @staticmethod def texts(svg: str) -> List[str]: the text of each <text> element in document order, its <tspan>s joined by one space, whitespace collapsed and XML entities decoded (parsed with xml.etree.ElementTree, namespaces ignored).\n- @staticmethod def text_fills(svg: str) -> List[str]: the fill of each <text> element, or of its nearest ancestor that has one, in order.\n- @staticmethod def background(svg: str) -> Optional[str]: the fill of the first <rect> that covers the whole viewBox, None when there is none.\n- def install_commands(self) -> List[str]: the non-empty lines, stripped, of the ```shell blocks of docs/manual/install.md.\n- def addresses(self) -> List[str]: site_url then repo_url of mkdocs.yml, read line by line with the regular expression ^(site_url|repo_url):\\s*(\\S+)$, the scheme (https://) and a trailing slash removed.\n- def problems(self, storyboard: Storyboard) -> List[str]: \"<card file>: <problem>\" for:\n  - a card scene whose card file is missing from FOLDER;\n  - a card whose viewBox is not \"0 0 <style.width_px> <style.height_px>\", or whose background() is not style.background (case-insensitive);\n  - for the first card scene's card, each d attribute of a <path> of assets/logo-mark.svg that the card does not hold, and each text of assets/logo.svg (its wordmark and tagline) missing from texts(card);\n  - for the last card scene's card, no install_commands() entry inside any of its texts, either address missing from its texts, or storyboard.version missing from its texts.\nModule tests/layout/documentation/demo/page/page.py: class DemoPage (a plain class):\n- PAGE: ClassVar[str] = \"docs/demo/index.md\"; VIDEO: ClassVar[str] = \"hscaffold-demo.mp4\"; CAPTIONS: ClassVar[str] = \"hscaffold-demo.vtt\"; POSTER: ClassVar[str] = \"poster.svg\"\n- def problems(self, text: str, storyboard: Storyboard) -> List[str]: one problem sentence for each of:\n  - the first line does not start with \"# \";\n  - no <video> element with the controls attribute and poster=\"poster.svg\";\n  - no <source src=\"hscaffold-demo.mp4\" type=\"video/mp4\"> inside it;\n  - no <track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"...\"> inside it;\n  - no <img src=\"poster.svg\"> with a non-empty alt inside it;\n  - the ordered list of the scenes (lines starting \"<n>. \") does not hold one item per scene, in order, each holding \" \".join(scene.caption) and the link \"](../manual/<scene.chapter>)\". Each missing or misplaced item is one problem.\nBuilt on Storyboard (tests/layout/documentation/demo/storyboard/storyboard.py): a NamedTuple with version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style and scenes: List[Scene], the static read(path: Path) -> Storyboard, and card_scenes() -> List[Scene] and terminal_scenes() -> List[Scene]. Style (style.py) has the fields font, font_version, font_licence (str), font_size_px, columns, width_px, height_px, frame_rate (int), background, foreground, accent, caption_foreground, caption_background and prompt (str). Scene (scene.py) has the fields id: str, kind: str (\"card\" or \"terminal\"), duration_s: float, caption: List[str], chapter: str, command: Optional[str], card: Optional[str], topic: Optional[str] and not_live: Optional[str].",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K15",
    "title": "The demo check",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "tests/layout/documentation/demo/check.py"
    ],
    "brief": "Write `DemoCheck` in `tests/layout/documentation/demo/check.py`, exactly as the interface pins it, in the way of `tests/layout/documentation/benchmark/check.py`. It runs every rule of the screencast in the pinned order, each problem prefixed by its rule, with the schema problem alone when the storyboard cannot be read.\n\nThe rules are REQ-T11-09 criteria 1 and 5 to 21 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md):\n- every command shown is a `$ hscaffold` command of a `console` block of `docs/manual/`, character for character, and its output is the manual's under the same masks: D64 (docs/specs/06-decisions/distribution/d64-promotion.md), REQ-T11-03 (docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md);\n- the hidden part only prepares;\n- what cannot run live is only named;\n- the captions, the pacing and the style;\n- the contrast of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md);\n- the cards of D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md);\n- the scan of REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md);\n- the committed generated files, the page and the record.\n\nReuse the helpers of the demo folder and of the manual. Define no rule a second time. Each broken fixture of K07 must give exactly one problem. If one gives two because a fixture is wrong, report it in `blocked_by` rather than bending a rule. Write it as a test helper: Google docstrings, the two banners, `typing` generics, and no module-level code.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/check.py: class DemoCheck (a plain class):\n- Paths: STORYBOARD = \"packaging/demo/storyboard.yaml\"; TAPE = \"packaging/demo/hscaffold-demo.tape\"; CAPTIONS = \"packaging/demo/hscaffold-demo.vtt\"; SITE_CAPTIONS = \"docs/demo/hscaffold-demo.vtt\"; SITE_POSTER = \"docs/demo/poster.svg\"; RECORD = \"assets/demo/hscaffold-demo.txt\"; MANUAL = \"docs/manual\"; CARDS = \"packaging/demo/card\" (ClassVar[str]).\n- TOPICS: ClassVar[Tuple[str, ...]] = (\"version\", \"health\", \"specification\", \"impact\", \"rule\", \"workflow\", \"ticket\", \"upgrade\", \"adoption\")\n- Style bounds: FONT_LICENCE = \"OFL-1.1\"; FONT_SIZE_PX_MIN = 22; COLUMNS_MAX = 100; WIDTH_PX = 1920; HEIGHT_PX = 1080; FRAME_RATE = 30; PROMPT = \"$ \".\n- Pacing bounds: TYPING_MS_MIN = 40; TYPING_MS_MAX = 60; SCENE_S_MIN = 3.0; OUTPUT_S_MIN = 2.5; WORDS_PER_S = 3.0; MAIN_S_MIN = 60.0; MAIN_S_MAX = 120.0; SHORT_S_MIN = 10.0; SHORT_S_MAX = 30.0.\n- def __init__(self, root: Path) -> None\n- def problems(self) -> List[str]: every problem, each starting \"<rule>: \", the rules in this order:\n  - schema: Storyboard.read(root/STORYBOARD) raises ValueError. It is then the only problem returned.\n  - style: one per breach of the style: font_licence not OFL-1.1, font_size_px under 22, columns over 100, width_px, height_px or frame_rate not 1920, 1080 or 30, prompt not \"$ \".\n  - pacing: at most one per scene:\n    - a card scene shorter than max(3.0, words of its caption / 3.0);\n    - a terminal scene shorter than 3.0, or whose duration_s - len(command) * typing_ms / 1000 is under max(2.5, words / 3.0).\n    Then one each for: typing_ms outside 40 to 60; total_s() outside 60 to 120; a short cut not within 0 to total_s(), or whose length is outside 10 to 30.\n  - topic: \"topic: <topic>\" for each TOPICS value that no terminal scene has as its topic.\n  - command: each shown command of the committed tape (RecordingTape.shown_commands) that is not, character for character, the text of a TranscriptCommand of its scene's chapter page root/MANUAL/<chapter>, read with ManualTranscript(path).commands() (a missing page counts as not found). Also one problem when the shown commands differ from the storyboard's terminal commands in order.\n  - hidden: each hidden command of the committed tape that is not in RecordingTape.PREPARATION.\n  - output: each terminal entry of the committed record whose command was found in its chapter, and whose output differs from OutputMask(Path(\"/demo/project\"), Path(\"/demo/home\"), importlib.metadata.version(\"harness-scaffold\")).mask() of the expected output of the first command of that text in the chapter. The record's output is masked the same way before the comparison.\n  - live: no scene has not_live; a not_live text is a storyboard command or is inside a shown command of the tape; a not_live text appears neither in its scene's caption (joined by spaces) nor in TitleCard.texts of its scene's card.\n  - caption: each CaptionTrack(storyboard).problems() entry.\n  - contrast: each ColourContrast().too_low() entry for the pairs (foreground, background), (caption_foreground, caption_background), (accent, background) of the style, and (fill, style.background) for each TitleCard.text_fills of each card.\n  - card: each TitleCard(root).problems(storyboard) entry.\n  - scan: RecordScan().findings(RECORD, record text) and RecordScan().findings(TAPE, tape text).\n  - stale: the committed tape differs from RecordingTape(storyboard).render(), reported only when the tape gave no command or hidden problem; the packaging VTT differs from CaptionTrack(storyboard).render(); SITE_CAPTIONS differs from the packaging VTT; SITE_POSTER differs from the first card scene's card file. A missing file is stale.\n  - page: each DemoPage().problems(text, storyboard) entry for docs/demo/index.md, or one problem when the page is missing.\n  - record: one problem when the committed record is missing, TextRecord.parse raises ValueError, or its entries' (scene_id, kind, command, card) differ from the storyboard's scenes in order.\nBuilt on these modules of tests/layout/documentation/demo/:\n- storyboard/storyboard.py, Storyboard(NamedTuple): version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style, scenes: List[Scene]; the static read(path: Path) -> Storyboard, which raises ValueError; total_s() -> float; start_s(index: int) -> float; terminal_scenes() and card_scenes() -> List[Scene].\n- Style, in storyboard/style.py: the fields font, font_version, font_licence, font_size_px, columns, width_px, height_px, frame_rate, background, foreground, accent, caption_foreground, caption_background, prompt.\n- Scene, in storyboard/scene.py: the fields id, kind (\"card\" or \"terminal\"), duration_s, caption: List[str], chapter, command, card, topic, not_live.\n- The storyboard YAML keys are kebab-case: version, typing-ms, short-cut {start-s, end-s}, style {font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt}, scenes [{id, kind, duration-s, caption, chapter, command, card, topic, not-live}].\n- tape/tape.py, RecordingTape(storyboard): render() -> str, PREPARATION, and the static typed, shown_commands and hidden_commands(text). The tape's shown part is what sits between Show and Hide lines, and a typed line is Type \"...\" or Type `...`.\n- caption/caption.py, CaptionTrack(storyboard): render() -> str (WebVTT) and problems() -> List[str].\n- contrast/contrast.py, ColourContrast: too_low(pairs) -> List[str].\n- card/card.py, TitleCard(root): the static texts(svg) and text_fills(svg), and problems(storyboard) -> List[str].\n- page/page.py, DemoPage: problems(text, storyboard) -> List[str].\n- scan/scan.py, RecordScan(user=None, host=None): findings(name, text) -> List[str].\n- record/record.py, TextRecord: the static parse(text) -> List[RecordEntry], with RecordEntry(scene_id, kind, caption, command, card, output). Its format, per scene in order: \"== <NN> <scene id> <kind> ==\", one \"caption: <line>\" per caption line, then \"card: <file>\" for a card scene, or \"$ <command>\" and the masked output lines for a terminal scene. Entries are joined by one empty line, and the text ends with \"\\n\".\n- From the manual's tests: ManualTranscript (tests/layout/documentation/manual/transcript/transcript.py) and OutputMask (tests/layout/documentation/manual/mask/mask.py).",
    "done_when": "`uv run pytest tests/layout/documentation/demo/test_check.py -n 2` passes: the clean set gives no problem, and each of the 15 broken fixtures gives exactly one. `uv run ruff check tests/layout/documentation/demo/check.py` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module tests/layout/documentation/demo/check.py: class DemoCheck (a plain class):\n- Paths: STORYBOARD = \"packaging/demo/storyboard.yaml\"; TAPE = \"packaging/demo/hscaffold-demo.tape\"; CAPTIONS = \"packaging/demo/hscaffold-demo.vtt\"; SITE_CAPTIONS = \"docs/demo/hscaffold-demo.vtt\"; SITE_POSTER = \"docs/demo/poster.svg\"; RECORD = \"assets/demo/hscaffold-demo.txt\"; MANUAL = \"docs/manual\"; CARDS = \"packaging/demo/card\" (ClassVar[str]).\n- TOPICS: ClassVar[Tuple[str, ...]] = (\"version\", \"health\", \"specification\", \"impact\", \"rule\", \"workflow\", \"ticket\", \"upgrade\", \"adoption\")\n- Style bounds: FONT_LICENCE = \"OFL-1.1\"; FONT_SIZE_PX_MIN = 22; COLUMNS_MAX = 100; WIDTH_PX = 1920; HEIGHT_PX = 1080; FRAME_RATE = 30; PROMPT = \"$ \".\n- Pacing bounds: TYPING_MS_MIN = 40; TYPING_MS_MAX = 60; SCENE_S_MIN = 3.0; OUTPUT_S_MIN = 2.5; WORDS_PER_S = 3.0; MAIN_S_MIN = 60.0; MAIN_S_MAX = 120.0; SHORT_S_MIN = 10.0; SHORT_S_MAX = 30.0.\n- def __init__(self, root: Path) -> None\n- def problems(self) -> List[str]: every problem, each starting \"<rule>: \", the rules in this order:\n  - schema: Storyboard.read(root/STORYBOARD) raises ValueError. It is then the only problem returned.\n  - style: one per breach of the style: font_licence not OFL-1.1, font_size_px under 22, columns over 100, width_px, height_px or frame_rate not 1920, 1080 or 30, prompt not \"$ \".\n  - pacing: at most one per scene:\n    - a card scene shorter than max(3.0, words of its caption / 3.0);\n    - a terminal scene shorter than 3.0, or whose duration_s - len(command) * typing_ms / 1000 is under max(2.5, words / 3.0).\n    Then one each for: typing_ms outside 40 to 60; total_s() outside 60 to 120; a short cut not within 0 to total_s(), or whose length is outside 10 to 30.\n  - topic: \"topic: <topic>\" for each TOPICS value that no terminal scene has as its topic.\n  - command: each shown command of the committed tape (RecordingTape.shown_commands) that is not, character for character, the text of a TranscriptCommand of its scene's chapter page root/MANUAL/<chapter>, read with ManualTranscript(path).commands() (a missing page counts as not found). Also one problem when the shown commands differ from the storyboard's terminal commands in order.\n  - hidden: each hidden command of the committed tape that is not in RecordingTape.PREPARATION.\n  - output: each terminal entry of the committed record whose command was found in its chapter, and whose output differs from OutputMask(Path(\"/demo/project\"), Path(\"/demo/home\"), importlib.metadata.version(\"harness-scaffold\")).mask() of the expected output of the first command of that text in the chapter. The record's output is masked the same way before the comparison.\n  - live: no scene has not_live; a not_live text is a storyboard command or is inside a shown command of the tape; a not_live text appears neither in its scene's caption (joined by spaces) nor in TitleCard.texts of its scene's card.\n  - caption: each CaptionTrack(storyboard).problems() entry.\n  - contrast: each ColourContrast().too_low() entry for the pairs (foreground, background), (caption_foreground, caption_background), (accent, background) of the style, and (fill, style.background) for each TitleCard.text_fills of each card.\n  - card: each TitleCard(root).problems(storyboard) entry.\n  - scan: RecordScan().findings(RECORD, record text) and RecordScan().findings(TAPE, tape text).\n  - stale: the committed tape differs from RecordingTape(storyboard).render(), reported only when the tape gave no command or hidden problem; the packaging VTT differs from CaptionTrack(storyboard).render(); SITE_CAPTIONS differs from the packaging VTT; SITE_POSTER differs from the first card scene's card file. A missing file is stale.\n  - page: each DemoPage().problems(text, storyboard) entry for docs/demo/index.md, or one problem when the page is missing.\n  - record: one problem when the committed record is missing, TextRecord.parse raises ValueError, or its entries' (scene_id, kind, command, card) differ from the storyboard's scenes in order.\nBuilt on these modules of tests/layout/documentation/demo/:\n- storyboard/storyboard.py, Storyboard(NamedTuple): version: str, typing_ms: int, short_start_s: float, short_end_s: float, style: Style, scenes: List[Scene]; the static read(path: Path) -> Storyboard, which raises ValueError; total_s() -> float; start_s(index: int) -> float; terminal_scenes() and card_scenes() -> List[Scene].\n- Style, in storyboard/style.py: the fields font, font_version, font_licence, font_size_px, columns, width_px, height_px, frame_rate, background, foreground, accent, caption_foreground, caption_background, prompt.\n- Scene, in storyboard/scene.py: the fields id, kind (\"card\" or \"terminal\"), duration_s, caption: List[str], chapter, command, card, topic, not_live.\n- The storyboard YAML keys are kebab-case: version, typing-ms, short-cut {start-s, end-s}, style {font, font-version, font-licence, font-size-px, columns, width-px, height-px, frame-rate, background, foreground, accent, caption-foreground, caption-background, prompt}, scenes [{id, kind, duration-s, caption, chapter, command, card, topic, not-live}].\n- tape/tape.py, RecordingTape(storyboard): render() -> str, PREPARATION, and the static typed, shown_commands and hidden_commands(text). The tape's shown part is what sits between Show and Hide lines, and a typed line is Type \"...\" or Type `...`.\n- caption/caption.py, CaptionTrack(storyboard): render() -> str (WebVTT) and problems() -> List[str].\n- contrast/contrast.py, ColourContrast: too_low(pairs) -> List[str].\n- card/card.py, TitleCard(root): the static texts(svg) and text_fills(svg), and problems(storyboard) -> List[str].\n- page/page.py, DemoPage: problems(text, storyboard) -> List[str].\n- scan/scan.py, RecordScan(user=None, host=None): findings(name, text) -> List[str].\n- record/record.py, TextRecord: the static parse(text) -> List[RecordEntry], with RecordEntry(scene_id, kind, caption, command, card, output). Its format, per scene in order: \"== <NN> <scene id> <kind> ==\", one \"caption: <line>\" per caption line, then \"card: <file>\" for a card scene, or \"$ <command>\" and the masked output lines for a terminal scene. Entries are joined by one empty line, and the text ends with \"\\n\".\n- From the manual's tests: ManualTranscript (tests/layout/documentation/manual/transcript/transcript.py) and OutputMask (tests/layout/documentation/manual/mask/mask.py).",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The screencast's sources and its text record",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "packaging/demo/storyboard.yaml",
      "packaging/demo/hscaffold-demo.tape",
      "packaging/demo/hscaffold-demo.vtt",
      "packaging/demo/card/opening.svg",
      "packaging/demo/card/closing.svg",
      "assets/demo/hscaffold-demo.txt"
    ],
    "brief": "Write the sources of the video in `packaging/demo/` and its committed text record, as REQ-T11-09 criteria 1, 3, 5 to 8 and 12 to 16 state (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), with D64 (docs/specs/06-decisions/distribution/d64-promotion.md), D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) and the repository layout (docs/specs/03-technical/repository-layout.md).\n\n`storyboard.yaml`, with the kebab-case keys of `Storyboard.read`:\n- `version` is `pyproject.toml`'s `project.version`, and `typing-ms` is 50.\n- The style: JetBrains Mono, `font-licence: OFL-1.1`, `font-size-px` of 22 or more, `columns: 100`, 1920 by 1080 at 30 frames a second, the logo's colours (read them from `assets/logo.svg`) on a dark background, every text pair at a contrast of at least 4.5 to 1, and `prompt: \"$ \"`.\n- The scenes: an opening card first (`opening.svg`, chapter `index.md`) and a closing card last (`closing.svg`, chapter `install.md`). Between them, one terminal scene for each topic of criterion 16: version, health, specification, impact, rule, workflow, ticket, upgrade and adoption.\n- Each command is taken character for character from a `$ hscaffold` line of a `console` block of the scene's chapter in `docs/manual/`. Read the chapters, and pick commands whose outputs hold no project or home path, so that the video shows no machine path.\n- At least one `not-live` entry, such as tickets run by parallel agents, named only in a caption or on the closing card, with its chapter.\n- Captions of one or two lines of at most 42 characters, in plain British English with no em dash.\n- Durations that keep each scene at 3 s or more, each output at 2.5 s or more and at least one second for every three words of its caption, a total of 60 to 120 s, and a `short-cut` of 10 to 30 s.\n\nThe cards are SVG with `viewBox=\"0 0 1920 1080\"` and a full-size background rect of `style.background`.\n- `opening.svg` holds the paths of `assets/logo-mark.svg` inline, and the wordmark and tagline texts of `assets/logo.svg`.\n- `closing.svg` holds the install command of a `shell` block of `docs/manual/install.md`, the addresses `gpbcom.github.io/harness-scaffold` and `github.com/gpbcom/harness-scaffold`, and the version.\n\nGenerate `hscaffold-demo.tape` with `RecordingTape(storyboard).render()` and `hscaffold-demo.vtt` with `CaptionTrack(storyboard).render()`. For example, run `uv run python -c` from the repository root, importing `tests.layout.documentation.demo...`. Never edit them by hand.\n\nWrite the record with `HSCAFFOLD_DEMO_RENDER=build/demo uv run pytest tests/layout/documentation/demo/record -n 0`, then copy `build/demo/hscaffold-demo.txt` to `assets/demo/hscaffold-demo.txt`. If a command's recorded output differs from its manual block because of the order the scenes run in, change the order or the command, never the manual. The optional site scene of criterion 17 is left out.",
    "done_when": "`uv run pytest tests/layout/documentation/demo/storyboard tests/layout/documentation/demo/tape tests/layout/documentation/demo/caption tests/layout/documentation/demo/card tests/layout/documentation/demo/record tests/layout/documentation/demo/scan -n 2` passes, `test_the_committed_record_is_the_one_the_sample_gives` included. The committed tape and VTT equal what `RecordingTape` and `CaptionTrack` render from the storyboard.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K18",
    "title": "The render script and the render job",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12",
      "K14"
    ],
    "files": [
      "packaging/demo/render.sh",
      ".github/workflows/demo.yml",
      ".github/workflows/automerge.yml",
      "tests/ci/workflows/test_gitflow_workflows.py"
    ],
    "brief": "Write the render pipeline of REQ-T11-09 criteria 2, 3, 4, 10 to 12 and 14 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), to the pinned contract.\n\n`packaging/demo/render.sh` is bash, so that no Python of `packaging/` starts a process outside an AsyncRunnable (REQ-T01-10). Its steps:\n1. Write the text record, the sample project and its environment with `HSCAFFOLD_DEMO_RENDER=<folder> uv run pytest tests/layout/documentation/demo/record -n 0`. The test fails with `TextRecord.AGAIN` when the record differs; with `--update`, go on and copy.\n2. Rasterise each card of the storyboard with Playwright's screenshot command (`uv run playwright screenshot --viewport-size \"1920, 1080\" file://...`) into `<folder>/card/<name>.png`, and copy the first one to `<folder>/poster.png`.\n3. Run `vhs` on `packaging/demo/hscaffold-demo.tape` from the sample project, with `sample.env` sourced, to `<folder>/terminal.mp4`.\n4. Build the main cut with `ffmpeg`:\n   - the card clips for their storyboard durations and the terminal clip, concatenated;\n   - the captions of `packaging/demo/hscaffold-demo.vtt` burnt in with the subtitles filter, in the storyboard's font and caption colours;\n   - `libx264`, `yuv420p`, 30 frames a second, `-movflags +faststart`, `-an`;\n   - written to `<folder>/hscaffold-demo.mp4`.\n5. Cut the GIF from `short-cut` of the main cut, scaled to at most 1200 pixels wide, with palettegen and paletteuse and `-loop 0`, to `<folder>/hscaffold-demo.gif`.\n6. Probe the cuts with `HSCAFFOLD_DEMO_RENDER=<folder> uv run pytest tests/layout/documentation/demo/probe -n 0`.\n7. With `--update`, copy the GIF and the record into `assets/demo/`.\n\nRead the storyboard values with `uv run python -c` and `Storyboard.read`. No path of the machine goes into a committed file (criterion 18).\n\n`.github/workflows/demo.yml`, on `ubuntu-24.04`:\n- Pin VHS, ttyd, ffmpeg and JetBrains Mono by exact version in the top-level `env`, and install them by those versions: GitHub release assets for VHS, ttyd and the font, and apt or a versioned static build for ffmpeg.\n- Then `uv sync --locked`, `uv run playwright install --with-deps chromium`, `bash packaging/demo/render.sh` with `HSCAFFOLD_DEMO_RENDER: build/demo`, and `uv run pytest tests/layout/documentation/demo -n 2`.\n- Upload the MP4, the GIF, the poster and the record with `actions/upload-artifact@v4`, `if-no-files-found: error` and a short retention.\n- Use no secret, and set `permissions: contents: read`.\n- Keep the header comment style of `docs-site.yml`.\n\nThe same tests check the cut probe, which is K14's.\n\nInterface (the tests and the code meet on it): Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):\n- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = \"h264\"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000\n- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000\n- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:\n  - \"duration\": format.duration outside 60 to 120 s;\n  - \"width\" and \"height\": the first video stream is not exactly 1920 by 1080;\n  - \"frame rate\": its r_frame_rate (such as \"30/1\") is not 30;\n  - \"codec\": its codec_name is not h264;\n  - \"audio\": a stream has codec_type audio;\n  - \"weight\": size_bytes is over 25,000,000;\n  - \"index\": faststart is False.\n- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: \"duration\" outside 10 to 30 s, \"width\" over 1200, \"weight\" over 5,000,000, \"loop\" when loops is False.\n- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.\n- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.\n- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.\n(JsonValue is pydantic.JsonValue.)\nWorkflow contract of .github/workflows/demo.yml:\n- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither \"latest\" nor \"*\".\n- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including \"packaging/demo/**\", \"docs/manual/**\", \"docs/demo/**\", \"assets/logo.svg\", \"assets/demo/**\", \"src/hscaffold/command/**\", \"tests/layout/documentation/demo/**\" and \".github/workflows/demo.yml\", and also workflow_call and workflow_dispatch.\n- The top-level permissions are contents: read, and the text holds no \"secrets.\".\n- One job render, with runs-on \"ubuntu-24.04\" and a timeout-minutes.\n- A step whose run holds \"bash packaging/demo/render.sh\", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.\n- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.\nContract of packaging/demo/render.sh: its first line is \"#!/usr/bin/env bash\", and it holds \"set -euo pipefail\". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.\n\nPlan change (person's standing approval): K18 also owns .github/workflows/automerge.yml. The new demo.yml (name: Screencast) runs on pull_request, so automerge.yml must wait for it (L-136): its `on.workflow_run.workflows` becomes exactly `[CI, gitflow, \"Package binaries\", \"Package Homebrew\", \"Documentation site\", Screencast]`, Screencast last, to match WAITED_FOR in tests/ci/workflows/test_gitflow_workflows.py. The change is under .github/workflows/, so the ticket's pull request gets the needs-person label.",
    "done_when": "`uv run pytest tests/layout/documentation/demo/workflow -n 2` passes. `bash -n packaging/demo/render.sh` and `uv run python -c \"import yaml; yaml.safe_load(open('.github/workflows/demo.yml'))\"` succeed.",
    "interface": "Module tests/layout/documentation/demo/probe/probe.py: class CutProbe (a plain class):\n- MAIN_DURATION_S_MIN: ClassVar[float] = 60.0; MAIN_DURATION_S_MAX: ClassVar[float] = 120.0; MAIN_WIDTH_PX: ClassVar[int] = 1920; MAIN_HEIGHT_PX: ClassVar[int] = 1080; MAIN_FRAME_RATE: ClassVar[int] = 30; MAIN_CODEC: ClassVar[str] = \"h264\"; MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000\n- SHORT_DURATION_S_MIN: ClassVar[float] = 10.0; SHORT_DURATION_S_MAX: ClassVar[float] = 30.0; SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200; SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000\n- def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]: probe is the ffprobe JSON (-show_format -show_streams). One sentence per breach, each starting with its measure word:\n  - \"duration\": format.duration outside 60 to 120 s;\n  - \"width\" and \"height\": the first video stream is not exactly 1920 by 1080;\n  - \"frame rate\": its r_frame_rate (such as \"30/1\") is not 30;\n  - \"codec\": its codec_name is not h264;\n  - \"audio\": a stream has codec_type audio;\n  - \"weight\": size_bytes is over 25,000,000;\n  - \"index\": faststart is False.\n- def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]: one sentence per breach: \"duration\" outside 10 to 30 s, \"width\" over 1200, \"weight\" over 5,000,000, \"loop\" when loops is False.\n- @staticmethod def faststart(data: bytes) -> bool: True when the top-level moov box comes before the top-level mdat box.\n- @staticmethod def loops(data: bytes) -> bool: True when the GIF holds a NETSCAPE2.0 application extension with a loop count of 0.\n- @staticmethod def gif_width_px(data: bytes) -> int: the logical screen width (bytes 6 and 7, little-endian). It raises ValueError when the data does not start with GIF87a or GIF89a.\n(JsonValue is pydantic.JsonValue.)\nWorkflow contract of .github/workflows/demo.yml:\n- The top-level env holds VHS_VERSION, TTYD_VERSION, FFMPEG_VERSION and FONT_VERSION, each a string that holds a digit and neither \"latest\" nor \"*\".\n- The triggers (the key `on`, read by PyYAML as True) hold pull_request with paths including \"packaging/demo/**\", \"docs/manual/**\", \"docs/demo/**\", \"assets/logo.svg\", \"assets/demo/**\", \"src/hscaffold/command/**\", \"tests/layout/documentation/demo/**\" and \".github/workflows/demo.yml\", and also workflow_call and workflow_dispatch.\n- The top-level permissions are contents: read, and the text holds no \"secrets.\".\n- One job render, with runs-on \"ubuntu-24.04\" and a timeout-minutes.\n- A step whose run holds \"bash packaging/demo/render.sh\", with env HSCAFFOLD_DEMO_RENDER: build/demo at the job or step level.\n- A step that uses actions/upload-artifact@v4, whose with.path names build/demo/hscaffold-demo.mp4 and build/demo/hscaffold-demo.gif, with if-no-files-found: error.\nContract of packaging/demo/render.sh: its first line is \"#!/usr/bin/env bash\", and it holds \"set -euo pipefail\". It is run as `bash packaging/demo/render.sh [--update]`, with the render folder ${HSCAFFOLD_DEMO_RENDER:-build/demo}. It writes there hscaffold-demo.txt, hscaffold-demo.mp4, hscaffold-demo.gif and poster.png (the first title card, 1920 by 1080). Without --update it exits non-zero when the record differs from assets/demo/hscaffold-demo.txt. With --update it copies the GIF and the record into assets/demo/.",
    "changes": [],
    "wave": 4,
    "adopted": [
      "tests/ci/workflows/test_gitflow_workflows.py"
    ]
  },
  {
    "id": "K17",
    "title": "The demo page of the site and its navigation",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K13",
      "K16"
    ],
    "files": [
      "docs/demo/index.md",
      "docs/demo/poster.svg",
      "docs/demo/hscaffold-demo.vtt",
      "mkdocs.yml"
    ],
    "brief": "Write the site page of the demo and list it, as REQ-T11-09 criterion 20 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and REQ-T11-02 (docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) state, with the text alternative of NFR-ACC-07 (docs/specs/05-non-functional/accessibility.md).\n\n`docs/demo/index.md`:\n- A `# ` title and a short introduction in plain British English that claims nothing the video does not show (D64, docs/specs/06-decisions/distribution/d64-promotion.md).\n- A raw HTML `<video controls preload=\"metadata\" poster=\"poster.svg\">` holding `<source src=\"hscaffold-demo.mp4\" type=\"video/mp4\">`, `<track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"English\" default>` and a fallback `<img src=\"poster.svg\" alt=\"...\">` with a real description.\n- Then an ordered list with one item per scene of `packaging/demo/storyboard.yaml`, in order, each holding its caption lines joined by a space and a link `](../manual/<chapter>)`.\n\n`docs/demo/poster.svg` is a byte copy of `packaging/demo/card/opening.svg`, and `docs/demo/hscaffold-demo.vtt` a byte copy of `packaging/demo/hscaffold-demo.vtt`. The MP4 is not committed: the release pipeline of T9.69 puts it there before it builds the site.\n\nIn `mkdocs.yml`, add a sixth section `- Demo:` listing `- demo/index.md`, right after `Benchmark`, and change nothing else. The home page link is T9.69's. If `mkdocs build --strict` warns, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): Navigation contract of mkdocs.yml, read by TestDocumentationSite:\n- The nav sections are, in order, [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\", \"Benchmark\", \"Demo\"]. The sixth is \"- Demo:\" listing only \"- demo/index.md\".\n- exclude_docs excludes nothing of demo/index.md.\n- docs/demo/ holds index.md (first line \"# ...\"), poster.svg (a copy of packaging/demo/card/opening.svg) and hscaffold-demo.vtt (a copy of packaging/demo/hscaffold-demo.vtt). No MP4 is committed.\n- After mkdocs build --strict: site/demo/index.html, site/demo/poster.svg and site/demo/hscaffold-demo.vtt exist.\n- The page holds <video controls poster=\"poster.svg\" ...> with <source src=\"hscaffold-demo.mp4\" type=\"video/mp4\">, <track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"English\" default>, and a fallback <img src=\"poster.svg\" alt=\"...\"> with a non-empty alt.\n- Every <img> of site/demo/index.html has a non-empty alt.",
    "done_when": "`uv run pytest tests/layout/documentation/test_site.py tests/layout/documentation/demo/page -n 2` passes, and `DemoPage().problems(...)` of the committed page is `[]`. `uv run mkdocs build --strict --site-dir build/site` exits 0 with no warning and no rendered MP4.",
    "interface": "Navigation contract of mkdocs.yml, read by TestDocumentationSite:\n- The nav sections are, in order, [\"Home\", \"User manual\", \"Technical documentation\", \"Head-to-head\", \"Benchmark\", \"Demo\"]. The sixth is \"- Demo:\" listing only \"- demo/index.md\".\n- exclude_docs excludes nothing of demo/index.md.\n- docs/demo/ holds index.md (first line \"# ...\"), poster.svg (a copy of packaging/demo/card/opening.svg) and hscaffold-demo.vtt (a copy of packaging/demo/hscaffold-demo.vtt). No MP4 is committed.\n- After mkdocs build --strict: site/demo/index.html, site/demo/poster.svg and site/demo/hscaffold-demo.vtt exist.\n- The page holds <video controls poster=\"poster.svg\" ...> with <source src=\"hscaffold-demo.mp4\" type=\"video/mp4\">, <track kind=\"captions\" src=\"hscaffold-demo.vtt\" srclang=\"en\" label=\"English\" default>, and a fallback <img src=\"poster.svg\" alt=\"...\"> with a non-empty alt.\n- Every <img> of site/demo/index.html has a non-empty alt.",
    "changes": [],
    "wave": 5
  },
  {
    "id": "K19",
    "title": "Render the video and commit its GIF",
    "agent": "implementer",
    "depends_on": [
      "K15",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "assets/demo/hscaffold-demo.gif"
    ],
    "brief": "Render the screencast once with the pinned tools, and commit its short cut, as REQ-T11-09 criteria 3, 10, 11 and 21 state (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md).\n- Install or use VHS, ttyd, ffmpeg and JetBrains Mono at the versions that `.github/workflows/demo.yml` pins, with Playwright's chromium.\n- Run `bash packaging/demo/render.sh --update` from the repository root.\n- Keep `assets/demo/hscaffold-demo.gif`. The MP4, the poster PNG and `build/demo/` are not committed (criterion 21).\n- The text record must come out unchanged. If it changes, or the probe fails because a duration of the storyboard is wrong, report it in `blocked_by`, naming the file, which is K16's or K18's (TKT-19). Do not change another task's file.\n- If a pinned tool cannot be installed on this machine, report it in `blocked_by`, and do not hand-make a GIF: the person renders it, or takes it from the artefact of the `demo.yml` job.\n\nRemove `build/demo/` once done (TKT-27).",
    "done_when": "`bash packaging/demo/render.sh` ends 0 with the committed record unchanged, `HSCAFFOLD_DEMO_RENDER=build/demo uv run pytest tests/layout/documentation/demo/probe -n 0` passes, and `uv run pytest tests/layout/documentation -n 2` passes (`test_demo.py`, `test_check.py` and `test_site.py` included).",
    "interface": "",
    "changes": [],
    "wave": 6
  },
  {
    "id": "K20",
    "title": "READMEs of the demo, packaging, assets and the layout tests",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K17",
      "K18"
    ],
    "files": [
      "packaging/demo/README.md",
      "packaging/README.md",
      "assets/README.md",
      "tests/layout/README.md",
      "docs/README.md",
      ".github/workflows/README.md"
    ],
    "brief": "Document the screencast in the READMEs of the folders it changes (TKT-29), following the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works and a Mermaid diagram. Draw no graph and touch no `.graphify/` folder. A new README with no graph says `> No code graph: <why>`.\n\nThe READMEs:\n- New `packaging/demo/README.md`. It covers:\n  - the sources (storyboard, tape and captions generated from it, cards);\n  - the render pipeline of `render.sh`, as a Mermaid flowchart: record, cards, VHS, ffmpeg, GIF, probe;\n  - the outputs and which are committed (GIF and text record) or not (MP4);\n  - how to render again, the tools and their pinned versions in `demo.yml`;\n  - the checks of `tests/layout/documentation/demo/`.\n- `packaging/README.md`: a row, a Structure entry and a How it works subsection for `demo/`.\n- `assets/README.md`: `demo/`, the committed GIF and text record, and that MkDocs copies them through `custom_dir`.\n- `tests/layout/README.md`: the demo checks and their broken fixtures.\n- `docs/README.md`: `demo/`, the site page.\n- `.github/workflows/README.md`: `demo.yml`.\n\nLink REQ-T11-09 (docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md), D64 (docs/specs/06-decisions/distribution/d64-promotion.md), D23 (docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md), REQ-T11-03 (docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) and the repository layout (docs/specs/03-technical/repository-layout.md) where they apply. Write in plain British English, with no em dash and nothing the code does not do.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging/demo`, `python3 .claude/scripts/docs/readmes.py check --folder packaging`, `python3 .claude/scripts/docs/readmes.py check --folder assets` and `python3 .claude/scripts/docs/readmes.py check --folder tests/layout` each print nothing.",
    "interface": "",
    "changes": [],
    "wave": 6
  }
]
```

</details>
