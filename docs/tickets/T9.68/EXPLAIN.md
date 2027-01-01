# 🎫 T9.68: The promotional screencast and its render

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A promotional screencast of the engine is rendered from a script, never filmed: a main cut in MP4, a short cut in GIF, a poster and a text record of what every screen shows.
- The GIF and the text record are committed; the MP4 and the poster of a render are kept as artefacts of a CI run.
- The documentation site gains a Demo page that lists the scenes, each linked to its chapter of the manual, with a video player, a captions track and a poster.
- A pull request that changes the film, the manual or the command line renders it again, and fails when the text record no longer matches the committed one.
- A developer who changes a scene edits one storyboard; checks report each broken rule of the requirement with its own prefix.

## 🏗️ How it works

1. **The script:** one storyboard holds the version shown, the typing delay, the span of the short cut, the style and every scene with its caption, command and manual chapter, in [`packaging/demo/storyboard.yaml:1-20`](../../../packaging/demo/storyboard.yaml#L1-L20) and [`packaging/demo/storyboard.yaml:21-132`](../../../packaging/demo/storyboard.yaml#L21-L132). It is read and its types checked by `Storyboard.read`, in [`tests/layout/documentation/demo/storyboard/storyboard.py:216`](../../../tests/layout/documentation/demo/storyboard/storyboard.py#L216); bounds are left to the check.
2. **The generated files:** the VHS tape is written from the storyboard by `RecordingTape.render` ([`tests/layout/documentation/demo/tape/tape.py:87`](../../../tests/layout/documentation/demo/tape/tape.py#L87)) and committed as [`packaging/demo/hscaffold-demo.tape`](../../../packaging/demo/hscaffold-demo.tape); the captions are written by `CaptionTrack.render` ([`tests/layout/documentation/demo/caption/caption.py:134`](../../../tests/layout/documentation/demo/caption/caption.py#L134)) and committed as [`packaging/demo/hscaffold-demo.vtt`](../../../packaging/demo/hscaffold-demo.vtt).
3. **The checks:** `DemoCheck.problems` ([`tests/layout/documentation/demo/check.py:404`](../../../tests/layout/documentation/demo/check.py#L404)) reads the storyboard and returns every breach, prefixed by its rule: style, pacing, topics, manual commands, hidden commands, outputs, what is not shown live, captions, contrast, cards, secrets, stale generated files, the page and the record ([`tests/layout/documentation/demo/check.py:422-437`](../../../tests/layout/documentation/demo/check.py#L422-L437)).
4. **The render starts:** [`packaging/demo/render.sh:19-45`](../../../packaging/demo/render.sh#L19-L45) finds the root, refuses to run without `uv`, `vhs`, `ttyd`, `ffmpeg` and `ffprobe`, and removes earlier outputs. A trap removes the sample, its environment file and the tool links when the script ends ([`packaging/demo/render.sh:37-41`](../../../packaging/demo/render.sh#L37-L41)).
5. **The text record:** the script runs the record tests ([`packaging/demo/render.sh:46-56`](../../../packaging/demo/render.sh#L46-L56)). `TextRecord.record` creates the manual's sandbox, runs each terminal command there and masks the volatile parts ([`tests/layout/documentation/demo/record/record.py:86-101`](../../../tests/layout/documentation/demo/record/record.py#L86-L101)). With a render folder set, the test writes the record and the sandbox's environment as `export` lines ([`tests/layout/documentation/demo/record/test_record.py:158-168`](../../../tests/layout/documentation/demo/record/test_record.py#L158-L168), [`tests/layout/documentation/demo/record/record.py:103-114`](../../../tests/layout/documentation/demo/record/record.py#L103-L114)). A record that differs from the committed one fails the test, and so the render, unless `--update` is given.
6. **The values and the cards:** a short Python command prints the sizes, the durations, one line per scene and the caption style ([`packaging/demo/render.sh:58-88`](../../../packaging/demo/render.sh#L58-L88)). Playwright screenshots each SVG card at the frame size, and the first becomes the poster ([`packaging/demo/render.sh:90-102`](../../../packaging/demo/render.sh#L90-L102)).
7. **The terminal:** the sample is created again, the four tools are linked alone into a folder added to `PATH`, and VHS runs the tape under `env -i` with the sample's environment ([`packaging/demo/render.sh:104-127`](../../../packaging/demo/render.sh#L104-L127)). The tape hides the setting of the prompt and each `clear` ([`packaging/demo/hscaffold-demo.tape:10-22`](../../../packaging/demo/hscaffold-demo.tape#L10-L22)).
8. **The main cut:** ffmpeg gives each card its duration, cuts each run of terminal scenes from the recording (holding the last frame if it is short), joins them and burns in the captions, writing H.264 with its index first and no audio ([`packaging/demo/render.sh:129-163`](../../../packaging/demo/render.sh#L129-L163)).
9. **The short cut and the probe:** ffmpeg takes the short cut's span at 10 frames a second with a palette, looping ([`packaging/demo/render.sh:165-168`](../../../packaging/demo/render.sh#L165-L168)). The render test then probes both cuts and the poster ([`packaging/demo/render.sh:170-172`](../../../packaging/demo/render.sh#L170-L172), [`tests/layout/documentation/demo/probe/test_render.py:38-57`](../../../tests/layout/documentation/demo/probe/test_render.py#L38-L57)) with `CutProbe` ([`tests/layout/documentation/demo/probe/probe.py`](../../../tests/layout/documentation/demo/probe/probe.py)).
10. **The committed files:** with `--update` only, the GIF and the text record are copied into [`assets/demo/hscaffold-demo.gif`](../../../assets/demo/hscaffold-demo.gif) and [`assets/demo/hscaffold-demo.txt`](../../../assets/demo/hscaffold-demo.txt) ([`packaging/demo/render.sh:174-178`](../../../packaging/demo/render.sh#L174-L178)).
11. **In CI:** the `Screencast` workflow runs on pull requests that touch the film's sources ([`.github/workflows/demo.yml:7-20`](../../../.github/workflows/demo.yml#L7-L20)), installs each pinned tool after checking its digest ([`.github/workflows/demo.yml:25-36`](../../../.github/workflows/demo.yml#L25-L36), [`.github/workflows/demo.yml:51-73`](../../../.github/workflows/demo.yml#L51-L73)), renders without `--update`, runs the demo tests on the rendered folder and uploads the four outputs ([`.github/workflows/demo.yml:78-96`](../../../.github/workflows/demo.yml#L78-L96)). `automerge.yml` waits for it ([`.github/workflows/automerge.yml:17`](../../../.github/workflows/automerge.yml#L17)).
12. **The site:** [`docs/demo/index.md:5-9`](../../../docs/demo/index.md#L5-L9) plays the MP4 with its captions and poster, with the poster as fallback image, and [`docs/demo/index.md:11-25`](../../../docs/demo/index.md#L11-L25) lists the scenes. The page is in the navigation ([`mkdocs.yml:86-87`](../../../mkdocs.yml#L86-L87)). The MP4 is not committed and this ticket places none in the site: a build shows the poster and the text. The release pipeline that attaches a render is out of scope.

```mermaid
flowchart LR
    board[storyboard] --> tape[tape and captions]
    board --> check[DemoCheck]
    board --> record[TextRecord in the manual sandbox]
    tape --> vhs[VHS]
    record --> vhs
    board --> cards[Playwright cards]
    vhs --> ffmpeg
    cards --> ffmpeg
    ffmpeg --> cuts[MP4, then GIF]
    record --> text[text record]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [586-604](../../../.github/workflows/README.md#L586), [657-658](../../../.github/workflows/README.md#L657) | +21 | −1 |
| [`.github/workflows/automerge.yml`](../../../.github/workflows/automerge.yml) | Modified | [17](../../../.github/workflows/automerge.yml#L17) | +1 | −1 |
| [`.github/workflows/demo.yml`](../../../.github/workflows/demo.yml) | Added | [1-96](../../../.github/workflows/demo.yml#L1) | +96 | −0 |
| [`assets/README.md`](../../../assets/README.md) | Modified | [34](../../../assets/README.md#L34), [40](../../../assets/README.md#L40), [90-93](../../../assets/README.md#L90) | +6 | −2 |
| [`assets/demo/hscaffold-demo.gif`](../../../assets/demo/hscaffold-demo.gif) | Added | binary | +- | −- |
| [`assets/demo/hscaffold-demo.txt`](../../../assets/demo/hscaffold-demo.txt) | Added | [1-161](../../../assets/demo/hscaffold-demo.txt#L1) | +161 | −0 |
| [`docs/README.md`](../../../docs/README.md) | Modified | [104](../../../docs/README.md#L104), [129](../../../docs/README.md#L129) | +2 | −0 |
| [`docs/demo/hscaffold-demo.vtt`](../../../docs/demo/hscaffold-demo.vtt) | Added | [1-61](../../../docs/demo/hscaffold-demo.vtt#L1) | +61 | −0 |
| [`docs/demo/index.md`](../../../docs/demo/index.md) | Added | [1-25](../../../docs/demo/index.md#L1) | +25 | −0 |
| [`docs/demo/poster.svg`](../../../docs/demo/poster.svg) | Added | [1-67](../../../docs/demo/poster.svg#L1) | +67 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [86-87](../../../mkdocs.yml#L86) | +2 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [69](../../../packaging/README.md#L69), [365-384](../../../packaging/README.md#L365), [465-471](../../../packaging/README.md#L465) | +28 | −0 |
| [`packaging/demo/README.md`](../../../packaging/demo/README.md) | Added | [1-179](../../../packaging/demo/README.md#L1) | +179 | −0 |
| [`packaging/demo/card/closing.svg`](../../../packaging/demo/card/closing.svg) | Added | [1-8](../../../packaging/demo/card/closing.svg#L1) | +8 | −0 |
| [`packaging/demo/card/opening.svg`](../../../packaging/demo/card/opening.svg) | Added | [1-67](../../../packaging/demo/card/opening.svg#L1) | +67 | −0 |
| [`packaging/demo/hscaffold-demo.tape`](../../../packaging/demo/hscaffold-demo.tape) | Added | [1-92](../../../packaging/demo/hscaffold-demo.tape#L1) | +92 | −0 |
| [`packaging/demo/hscaffold-demo.vtt`](../../../packaging/demo/hscaffold-demo.vtt) | Added | [1-61](../../../packaging/demo/hscaffold-demo.vtt#L1) | +61 | −0 |
| [`packaging/demo/render.sh`](../../../packaging/demo/render.sh) | Added | [1-178](../../../packaging/demo/render.sh#L1) | +178 | −0 |
| [`packaging/demo/storyboard.yaml`](../../../packaging/demo/storyboard.yaml) | Added | [1-132](../../../packaging/demo/storyboard.yaml#L1) | +132 | −0 |
| [`tests/ci/workflows/test_gitflow_workflows.py`](../../../tests/ci/workflows/test_gitflow_workflows.py) | Modified | [16-23](../../../tests/ci/workflows/test_gitflow_workflows.py#L16) | +8 | −1 |
| [`tests/layout/README.md`](../../../tests/layout/README.md) | Modified | [139](../../../tests/layout/README.md#L139), [170-183](../../../tests/layout/README.md#L170), [464-478](../../../tests/layout/README.md#L464) | +30 | −0 |
| [`tests/layout/documentation/demo/caption/caption.py`](../../../tests/layout/documentation/demo/caption/caption.py) | Added | [1-179](../../../tests/layout/documentation/demo/caption/caption.py#L1) | +179 | −0 |
| [`tests/layout/documentation/demo/caption/cue.py`](../../../tests/layout/documentation/demo/caption/cue.py) | Added | [1-18](../../../tests/layout/documentation/demo/caption/cue.py#L1) | +18 | −0 |
| [`tests/layout/documentation/demo/caption/test_caption.py`](../../../tests/layout/documentation/demo/caption/test_caption.py) | Added | [1-172](../../../tests/layout/documentation/demo/caption/test_caption.py#L1) | +172 | −0 |
| [`tests/layout/documentation/demo/card/card.py`](../../../tests/layout/documentation/demo/card/card.py) | Added | [1-314](../../../tests/layout/documentation/demo/card/card.py#L1) | +314 | −0 |
| [`tests/layout/documentation/demo/card/test_card.py`](../../../tests/layout/documentation/demo/card/test_card.py) | Added | [1-234](../../../tests/layout/documentation/demo/card/test_card.py#L1) | +234 | −0 |
| [`tests/layout/documentation/demo/check.py`](../../../tests/layout/documentation/demo/check.py) | Added | [1-437](../../../tests/layout/documentation/demo/check.py#L1) | +437 | −0 |
| [`tests/layout/documentation/demo/contrast/contrast.py`](../../../tests/layout/documentation/demo/contrast/contrast.py) | Added | [1-81](../../../tests/layout/documentation/demo/contrast/contrast.py#L1) | +81 | −0 |
| [`tests/layout/documentation/demo/contrast/test_contrast.py`](../../../tests/layout/documentation/demo/contrast/test_contrast.py) | Added | [1-62](../../../tests/layout/documentation/demo/contrast/test_contrast.py#L1) | +62 | −0 |
| [`tests/layout/documentation/demo/fixture/caption/docs/demo/index.md.txt`](../../../tests/layout/documentation/demo/fixture/caption/docs/demo/index.md.txt) | Added | [1-21](../../../tests/layout/documentation/demo/fixture/caption/docs/demo/index.md.txt#L1) | +21 | −0 |
| [`tests/layout/documentation/demo/fixture/caption/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/caption/packaging/demo/storyboard.yaml.txt) | Added | [1-109](../../../tests/layout/documentation/demo/fixture/caption/packaging/demo/storyboard.yaml.txt#L1) | +109 | −0 |
| [`tests/layout/documentation/demo/fixture/card/packaging/demo/card/closing.svg.txt`](../../../tests/layout/documentation/demo/fixture/card/packaging/demo/card/closing.svg.txt) | Added | [1-8](../../../tests/layout/documentation/demo/fixture/card/packaging/demo/card/closing.svg.txt#L1) | +8 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/assets/demo/hscaffold-demo.txt.txt`](../../../tests/layout/documentation/demo/fixture/clean/assets/demo/hscaffold-demo.txt.txt) | Added | [1-53](../../../tests/layout/documentation/demo/fixture/clean/assets/demo/hscaffold-demo.txt.txt#L1) | +53 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/assets/logo-mark.svg.txt`](../../../tests/layout/documentation/demo/fixture/clean/assets/logo-mark.svg.txt) | Added | [1-3](../../../tests/layout/documentation/demo/fixture/clean/assets/logo-mark.svg.txt#L1) | +3 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/assets/logo.svg.txt`](../../../tests/layout/documentation/demo/fixture/clean/assets/logo.svg.txt) | Added | [1-4](../../../tests/layout/documentation/demo/fixture/clean/assets/logo.svg.txt#L1) | +4 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/docs/demo/index.md.txt`](../../../tests/layout/documentation/demo/fixture/clean/docs/demo/index.md.txt) | Added | [1-21](../../../tests/layout/documentation/demo/fixture/clean/docs/demo/index.md.txt#L1) | +21 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/docs/manual/f00-demo.md.txt`](../../../tests/layout/documentation/demo/fixture/clean/docs/manual/f00-demo.md.txt) | Added | [1-66](../../../tests/layout/documentation/demo/fixture/clean/docs/manual/f00-demo.md.txt#L1) | +66 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/docs/manual/install.md.txt`](../../../tests/layout/documentation/demo/fixture/clean/docs/manual/install.md.txt) | Added | [1-5](../../../tests/layout/documentation/demo/fixture/clean/docs/manual/install.md.txt#L1) | +5 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/mkdocs.yml.txt`](../../../tests/layout/documentation/demo/fixture/clean/mkdocs.yml.txt) | Added | [1-3](../../../tests/layout/documentation/demo/fixture/clean/mkdocs.yml.txt#L1) | +3 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/packaging/demo/card/closing.svg.txt`](../../../tests/layout/documentation/demo/fixture/clean/packaging/demo/card/closing.svg.txt) | Added | [1-9](../../../tests/layout/documentation/demo/fixture/clean/packaging/demo/card/closing.svg.txt#L1) | +9 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/packaging/demo/card/opening.svg.txt`](../../../tests/layout/documentation/demo/fixture/clean/packaging/demo/card/opening.svg.txt) | Added | [1-8](../../../tests/layout/documentation/demo/fixture/clean/packaging/demo/card/opening.svg.txt#L1) | +8 | −0 |
| [`tests/layout/documentation/demo/fixture/clean/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/clean/packaging/demo/storyboard.yaml.txt) | Added | [1-109](../../../tests/layout/documentation/demo/fixture/clean/packaging/demo/storyboard.yaml.txt#L1) | +109 | −0 |
| [`tests/layout/documentation/demo/fixture/command/assets/demo/hscaffold-demo.txt.txt`](../../../tests/layout/documentation/demo/fixture/command/assets/demo/hscaffold-demo.txt.txt) | Added | [1-53](../../../tests/layout/documentation/demo/fixture/command/assets/demo/hscaffold-demo.txt.txt#L1) | +53 | −0 |
| [`tests/layout/documentation/demo/fixture/command/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/command/packaging/demo/storyboard.yaml.txt) | Added | [1-109](../../../tests/layout/documentation/demo/fixture/command/packaging/demo/storyboard.yaml.txt#L1) | +109 | −0 |
| [`tests/layout/documentation/demo/fixture/contrast/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/contrast/packaging/demo/storyboard.yaml.txt) | Added | [1-109](../../../tests/layout/documentation/demo/fixture/contrast/packaging/demo/storyboard.yaml.txt#L1) | +109 | −0 |
| [`tests/layout/documentation/demo/fixture/hidden/tape-line.txt`](../../../tests/layout/documentation/demo/fixture/hidden/tape-line.txt) | Added | [1-2](../../../tests/layout/documentation/demo/fixture/hidden/tape-line.txt#L1) | +2 | −0 |
| [`tests/layout/documentation/demo/fixture/live/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/live/packaging/demo/storyboard.yaml.txt) | Added | [1-109](../../../tests/layout/documentation/demo/fixture/live/packaging/demo/storyboard.yaml.txt#L1) | +109 | −0 |
| [`tests/layout/documentation/demo/fixture/output/assets/demo/hscaffold-demo.txt.txt`](../../../tests/layout/documentation/demo/fixture/output/assets/demo/hscaffold-demo.txt.txt) | Added | [1-53](../../../tests/layout/documentation/demo/fixture/output/assets/demo/hscaffold-demo.txt.txt#L1) | +53 | −0 |
| [`tests/layout/documentation/demo/fixture/pacing/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/pacing/packaging/demo/storyboard.yaml.txt) | Added | [1-109](../../../tests/layout/documentation/demo/fixture/pacing/packaging/demo/storyboard.yaml.txt#L1) | +109 | −0 |
| [`tests/layout/documentation/demo/fixture/page/docs/demo/index.md.txt`](../../../tests/layout/documentation/demo/fixture/page/docs/demo/index.md.txt) | Added | [1-21](../../../tests/layout/documentation/demo/fixture/page/docs/demo/index.md.txt#L1) | +21 | −0 |
| [`tests/layout/documentation/demo/fixture/record/assets/demo/hscaffold-demo.txt.txt`](../../../tests/layout/documentation/demo/fixture/record/assets/demo/hscaffold-demo.txt.txt) | Added | [1-48](../../../tests/layout/documentation/demo/fixture/record/assets/demo/hscaffold-demo.txt.txt#L1) | +48 | −0 |
| [`tests/layout/documentation/demo/fixture/scan/assets/demo/hscaffold-demo.txt.txt`](../../../tests/layout/documentation/demo/fixture/scan/assets/demo/hscaffold-demo.txt.txt) | Added | [1-53](../../../tests/layout/documentation/demo/fixture/scan/assets/demo/hscaffold-demo.txt.txt#L1) | +53 | −0 |
| [`tests/layout/documentation/demo/fixture/scan/docs/manual/f00-demo.md.txt`](../../../tests/layout/documentation/demo/fixture/scan/docs/manual/f00-demo.md.txt) | Added | [1-66](../../../tests/layout/documentation/demo/fixture/scan/docs/manual/f00-demo.md.txt#L1) | +66 | −0 |
| [`tests/layout/documentation/demo/fixture/schema/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/schema/packaging/demo/storyboard.yaml.txt) | Added | [1-108](../../../tests/layout/documentation/demo/fixture/schema/packaging/demo/storyboard.yaml.txt#L1) | +108 | −0 |
| [`tests/layout/documentation/demo/fixture/stale/packaging/demo/hscaffold-demo.vtt.txt`](../../../tests/layout/documentation/demo/fixture/stale/packaging/demo/hscaffold-demo.vtt.txt) | Added | [1-5](../../../tests/layout/documentation/demo/fixture/stale/packaging/demo/hscaffold-demo.vtt.txt#L1) | +5 | −0 |
| [`tests/layout/documentation/demo/fixture/style/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/style/packaging/demo/storyboard.yaml.txt) | Added | [1-109](../../../tests/layout/documentation/demo/fixture/style/packaging/demo/storyboard.yaml.txt#L1) | +109 | −0 |
| [`tests/layout/documentation/demo/fixture/topic/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/topic/packaging/demo/storyboard.yaml.txt) | Added | [1-109](../../../tests/layout/documentation/demo/fixture/topic/packaging/demo/storyboard.yaml.txt#L1) | +109 | −0 |
| [`tests/layout/documentation/demo/page/page.py`](../../../tests/layout/documentation/demo/page/page.py) | Added | [1-155](../../../tests/layout/documentation/demo/page/page.py#L1) | +155 | −0 |
| [`tests/layout/documentation/demo/page/test_page.py`](../../../tests/layout/documentation/demo/page/test_page.py) | Added | [1-150](../../../tests/layout/documentation/demo/page/test_page.py#L1) | +150 | −0 |
| [`tests/layout/documentation/demo/probe/probe.py`](../../../tests/layout/documentation/demo/probe/probe.py) | Added | [1-214](../../../tests/layout/documentation/demo/probe/probe.py#L1) | +214 | −0 |
| [`tests/layout/documentation/demo/probe/test_probe.py`](../../../tests/layout/documentation/demo/probe/test_probe.py) | Added | [1-183](../../../tests/layout/documentation/demo/probe/test_probe.py#L1) | +183 | −0 |
| [`tests/layout/documentation/demo/probe/test_render.py`](../../../tests/layout/documentation/demo/probe/test_render.py) | Added | [1-57](../../../tests/layout/documentation/demo/probe/test_render.py#L1) | +57 | −0 |
| [`tests/layout/documentation/demo/record/entry.py`](../../../tests/layout/documentation/demo/record/entry.py) | Added | [1-24](../../../tests/layout/documentation/demo/record/entry.py#L1) | +24 | −0 |
| [`tests/layout/documentation/demo/record/record.py`](../../../tests/layout/documentation/demo/record/record.py) | Added | [1-164](../../../tests/layout/documentation/demo/record/record.py#L1) | +164 | −0 |
| [`tests/layout/documentation/demo/record/test_record.py`](../../../tests/layout/documentation/demo/record/test_record.py) | Added | [1-168](../../../tests/layout/documentation/demo/record/test_record.py#L1) | +168 | −0 |
| [`tests/layout/documentation/demo/scan/scan.py`](../../../tests/layout/documentation/demo/scan/scan.py) | Added | [1-112](../../../tests/layout/documentation/demo/scan/scan.py#L1) | +112 | −0 |
| [`tests/layout/documentation/demo/scan/test_scan.py`](../../../tests/layout/documentation/demo/scan/test_scan.py) | Added | [1-85](../../../tests/layout/documentation/demo/scan/test_scan.py#L1) | +85 | −0 |
| [`tests/layout/documentation/demo/storyboard/scene.py`](../../../tests/layout/documentation/demo/storyboard/scene.py) | Added | [1-30](../../../tests/layout/documentation/demo/storyboard/scene.py#L1) | +30 | −0 |
| [`tests/layout/documentation/demo/storyboard/storyboard.py`](../../../tests/layout/documentation/demo/storyboard/storyboard.py) | Added | [1-282](../../../tests/layout/documentation/demo/storyboard/storyboard.py#L1) | +282 | −0 |
| [`tests/layout/documentation/demo/storyboard/style.py`](../../../tests/layout/documentation/demo/storyboard/style.py) | Added | [1-40](../../../tests/layout/documentation/demo/storyboard/style.py#L1) | +40 | −0 |
| [`tests/layout/documentation/demo/storyboard/test_storyboard.py`](../../../tests/layout/documentation/demo/storyboard/test_storyboard.py) | Added | [1-347](../../../tests/layout/documentation/demo/storyboard/test_storyboard.py#L1) | +347 | −0 |
| [`tests/layout/documentation/demo/tape/tape.py`](../../../tests/layout/documentation/demo/tape/tape.py) | Added | [1-180](../../../tests/layout/documentation/demo/tape/tape.py#L1) | +180 | −0 |
| [`tests/layout/documentation/demo/tape/test_tape.py`](../../../tests/layout/documentation/demo/tape/test_tape.py) | Added | [1-199](../../../tests/layout/documentation/demo/tape/test_tape.py#L1) | +199 | −0 |
| [`tests/layout/documentation/demo/test_check.py`](../../../tests/layout/documentation/demo/test_check.py) | Added | [1-86](../../../tests/layout/documentation/demo/test_check.py#L1) | +86 | −0 |
| [`tests/layout/documentation/demo/test_demo.py`](../../../tests/layout/documentation/demo/test_demo.py) | Added | [1-30](../../../tests/layout/documentation/demo/test_demo.py#L1) | +30 | −0 |
| [`tests/layout/documentation/demo/workflow/test_workflow.py`](../../../tests/layout/documentation/demo/workflow/test_workflow.py) | Added | [1-117](../../../tests/layout/documentation/demo/workflow/test_workflow.py#L1) | +117 | −0 |
| [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py) | Modified | [51-59](../../../tests/layout/documentation/test_site.py#L51), [160](../../../tests/layout/documentation/test_site.py#L160), [234-265](../../../tests/layout/documentation/test_site.py#L234) | +42 | −1 |
| **77 files** | | | **+6869** | **−6** |
<!-- /changes -->

- [`.github/workflows/README.md`](../../../.github/workflows/README.md): a section for the new job ([`.github/workflows/README.md:586-604`](../../../.github/workflows/README.md#L586-L604)) and its line in the tree ([`.github/workflows/README.md:657-658`](../../../.github/workflows/README.md#L657-L658)).
- [`.github/workflows/automerge.yml`](../../../.github/workflows/automerge.yml): `Screencast` joins the workflows automerge waits for ([`.github/workflows/automerge.yml:17`](../../../.github/workflows/automerge.yml#L17)).
- [`.github/workflows/demo.yml`](../../../.github/workflows/demo.yml): the new render job, its triggers, pinned tools and artefacts ([`.github/workflows/demo.yml:1-96`](../../../.github/workflows/demo.yml#L1-L96)).
- [`assets/README.md`](../../../assets/README.md), [`assets/demo/hscaffold-demo.gif`](../../../assets/demo/hscaffold-demo.gif) and [`assets/demo/hscaffold-demo.txt`](../../../assets/demo/hscaffold-demo.txt): the committed GIF and text record, and the README that describes them ([`assets/README.md:90-93`](../../../assets/README.md#L90-L93)).
- [`docs/README.md`](../../../docs/README.md), [`docs/demo/index.md`](../../../docs/demo/index.md), [`docs/demo/hscaffold-demo.vtt`](../../../docs/demo/hscaffold-demo.vtt), [`docs/demo/poster.svg`](../../../docs/demo/poster.svg) and [`mkdocs.yml`](../../../mkdocs.yml): the Demo page, a copy of the captions and of the opening card as poster, and the navigation entry.
- [`packaging/README.md`](../../../packaging/README.md) and [`packaging/demo/README.md`](../../../packaging/demo/README.md): the screencast in the packaging documentation ([`packaging/README.md:365-384`](../../../packaging/README.md#L365-L384)) and the folder's own page ([`packaging/demo/README.md:64-108`](../../../packaging/demo/README.md#L64-L108)).
- [`packaging/demo/card/opening.svg`](../../../packaging/demo/card/opening.svg) and [`packaging/demo/card/closing.svg`](../../../packaging/demo/card/closing.svg): the title cards. The opening one draws the logo and its tagline; the closing one shows the install command, the two addresses and the version ([`packaging/demo/card/closing.svg:1-8`](../../../packaging/demo/card/closing.svg#L1-L8)).
- [`packaging/demo/storyboard.yaml`](../../../packaging/demo/storyboard.yaml), [`packaging/demo/hscaffold-demo.tape`](../../../packaging/demo/hscaffold-demo.tape), [`packaging/demo/hscaffold-demo.vtt`](../../../packaging/demo/hscaffold-demo.vtt) and [`packaging/demo/render.sh`](../../../packaging/demo/render.sh): the source, the two generated files and the render script.
- [`tests/ci/workflows/test_gitflow_workflows.py`](../../../tests/ci/workflows/test_gitflow_workflows.py): the expected list of waited workflows gains `Screencast`, one entry per line ([`tests/ci/workflows/test_gitflow_workflows.py:16-23`](../../../tests/ci/workflows/test_gitflow_workflows.py#L16-L23)).
- [`tests/layout/README.md`](../../../tests/layout/README.md): the new checks and their folders ([`tests/layout/README.md:170-183`](../../../tests/layout/README.md#L170-L183)).
- [`tests/layout/documentation/demo/caption/caption.py`](../../../tests/layout/documentation/demo/caption/caption.py), [`tests/layout/documentation/demo/caption/cue.py`](../../../tests/layout/documentation/demo/caption/cue.py), [`tests/layout/documentation/demo/contrast/contrast.py`](../../../tests/layout/documentation/demo/contrast/contrast.py): the WebVTT track with its text rules and the WCAG contrast ratio, with tests in [`tests/layout/documentation/demo/caption/test_caption.py`](../../../tests/layout/documentation/demo/caption/test_caption.py) and [`tests/layout/documentation/demo/contrast/test_contrast.py`](../../../tests/layout/documentation/demo/contrast/test_contrast.py).
- [`tests/layout/documentation/demo/card/card.py`](../../../tests/layout/documentation/demo/card/card.py) and [`tests/layout/documentation/demo/page/page.py`](../../../tests/layout/documentation/demo/page/page.py): the checks of the title cards and of the demo page, with [`tests/layout/documentation/demo/card/test_card.py`](../../../tests/layout/documentation/demo/card/test_card.py) and [`tests/layout/documentation/demo/page/test_page.py`](../../../tests/layout/documentation/demo/page/test_page.py).
- [`tests/layout/documentation/demo/check.py`](../../../tests/layout/documentation/demo/check.py): gathers every rule ([`tests/layout/documentation/demo/check.py:56-90`](../../../tests/layout/documentation/demo/check.py#L56-L90) for the limits, [`tests/layout/documentation/demo/check.py:404-437`](../../../tests/layout/documentation/demo/check.py#L404-L437) for the order).
- [`tests/layout/documentation/demo/fixture/clean/packaging/demo/storyboard.yaml.txt`](../../../tests/layout/documentation/demo/fixture/clean/packaging/demo/storyboard.yaml.txt) and the other `.txt` fixtures of the folder: one clean set, then one broken set per rule, applied over it by [`tests/layout/documentation/demo/test_check.py:46-53`](../../../tests/layout/documentation/demo/test_check.py#L46-L53); each must fail exactly once ([`tests/layout/documentation/demo/test_check.py:80-86`](../../../tests/layout/documentation/demo/test_check.py#L80-L86)).
- [`tests/layout/documentation/demo/probe/probe.py`](../../../tests/layout/documentation/demo/probe/probe.py), [`tests/layout/documentation/demo/probe/test_probe.py`](../../../tests/layout/documentation/demo/probe/test_probe.py), [`tests/layout/documentation/demo/probe/test_render.py`](../../../tests/layout/documentation/demo/probe/test_render.py): the judge of the two cuts, and the render test, skipped without a render folder and `ffprobe`.
- [`tests/layout/documentation/demo/record/record.py`](../../../tests/layout/documentation/demo/record/record.py), [`tests/layout/documentation/demo/record/entry.py`](../../../tests/layout/documentation/demo/record/entry.py), [`tests/layout/documentation/demo/record/test_record.py`](../../../tests/layout/documentation/demo/record/test_record.py): the text record, its parser and the comparison with the committed file.
- [`tests/layout/documentation/demo/scan/scan.py`](../../../tests/layout/documentation/demo/scan/scan.py) and [`tests/layout/documentation/demo/scan/test_scan.py`](../../../tests/layout/documentation/demo/scan/test_scan.py): the search for credentials, machine paths, user and host names and e-mail addresses.
- [`tests/layout/documentation/demo/storyboard/storyboard.py`](../../../tests/layout/documentation/demo/storyboard/storyboard.py), [`tests/layout/documentation/demo/storyboard/scene.py`](../../../tests/layout/documentation/demo/storyboard/scene.py), [`tests/layout/documentation/demo/storyboard/style.py`](../../../tests/layout/documentation/demo/storyboard/style.py), [`tests/layout/documentation/demo/storyboard/test_storyboard.py`](../../../tests/layout/documentation/demo/storyboard/test_storyboard.py): the reader of the storyboard and its data holders.
- [`tests/layout/documentation/demo/tape/tape.py`](../../../tests/layout/documentation/demo/tape/tape.py) and [`tests/layout/documentation/demo/tape/test_tape.py`](../../../tests/layout/documentation/demo/tape/test_tape.py): the tape generator and reader.
- [`tests/layout/documentation/demo/test_check.py`](../../../tests/layout/documentation/demo/test_check.py), [`tests/layout/documentation/demo/test_demo.py`](../../../tests/layout/documentation/demo/test_demo.py) and [`tests/layout/documentation/demo/workflow/test_workflow.py`](../../../tests/layout/documentation/demo/workflow/test_workflow.py): the check on fixtures, on the committed sources, and on the workflow and render script.
- [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py): the site has a sixth section, Demo, and the page builds without a video ([`tests/layout/documentation/test_site.py:234-264`](../../../tests/layout/documentation/test_site.py#L234-L264)).

## 🧪 How to test it

From the repository root, the checks and the fixtures:

```bash
uv run pytest tests/layout/documentation/demo -n 2
uv run pytest tests/layout/documentation/test_site.py tests/ci/workflows/test_gitflow_workflows.py -n 2
```

The first command runs the source checks and broken fixtures; the render tests are skipped without a render folder. The second checks the Demo section of the site and the workflows automerge waits for.

With the tools of the workflow installed, a full render into `build/demo`, which fails if the text record differs from the committed one:

```bash
bash packaging/demo/render.sh
```

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): passed, on a selected run of the README changed after the full run.
- [Tests](tests-evidences/pytest.txt): 60160 passed, 88 skipped, 38 xfailed.
- [Harness tests](tests-evidences/pytest-harness.txt): 4740 passed.
- [Types](tests-evidences/mypy.txt): no issue in 9317 source files.
- [Lint](tests-evidences/ruff-check.txt): all checks passed.
- [Format](tests-evidences/ruff-format.txt): the output of the selected format check, which the verdict marks passed.
- [Onto develop](tests-evidences/onto-develop.txt): the checks ran on a commit that holds `origin/develop`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt): no problem printed.
- [Plan view](tests-evidences/plan-view.txt): no problem printed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`packaging/demo/README.md`](../../../packaging/demo/README.md), [`packaging/README.md`](../../../packaging/README.md) | Two links point to READMEs that do not exist, one for the demo folder of the assets and one for the demo folder of the layout tests: [`packaging/demo/README.md:21`](../../../packaging/demo/README.md#L21), [`packaging/demo/README.md:105`](../../../packaging/demo/README.md#L105), [`packaging/demo/README.md:141-142`](../../../packaging/demo/README.md#L141-L142), [`packaging/README.md:381`](../../../packaging/README.md#L381) for the first; [`packaging/demo/README.md:156`](../../../packaging/demo/README.md#L156) and [`packaging/README.md:383`](../../../packaging/README.md#L383) for the second. Point them at the folders, or at [`assets/README.md`](../../../assets/README.md) and [`tests/layout/README.md`](../../../tests/layout/README.md), which describe those folders. |
| [`packaging/demo/storyboard.yaml`](../../../packaging/demo/storyboard.yaml), [`docs/tickets/T9.68/PROGRESS.md`](../../../docs/tickets/T9.68/PROGRESS.md) | Criterion 16 proposes a scene where a rule is added and checked. The rule scene only shows `hscaffold rule --help` ([`packaging/demo/storyboard.yaml:81-89`](../../../packaging/demo/storyboard.yaml#L81-L89)), with a caption that describes the rule commands. This looks forced: `rule new` prints a `<project>/...` path, which criterion 18 and `RecordScan` forbid, and the manual's `rule check` output needs RULE-1 to be added and enforced first. Record this as an assumption and raise it with the owner on REQ-T11-09's proposed scenes. The same goes for `ticket open --help` ([`packaging/demo/storyboard.yaml:99-108`](../../../packaging/demo/storyboard.yaml#L99-L108)), which stands in for a ticket being opened. |
| [`packaging/demo/README.md`](../../../packaging/demo/README.md) | [`packaging/demo/README.md:62`](../../../packaging/demo/README.md#L62) says the text record is scanned for credentials before it is committed. The scan runs in `DemoCheck`, under pytest and CI, not inside `render.sh --update`. Say it is scanned by the checks that run on every pull request. |
| [`packaging/demo/storyboard.yaml`](../../../packaging/demo/storyboard.yaml) | For the film itself: the health scene shows the doctor's `[x] failed Nothing is installed`. The `spec init --yes` output (about 60 lines) scrolls past a terminal of about 40 rows within its 6 s scene. The upgrade and adoption scenes both say there is nothing to do. All of this is real output and is allowed, but a sample step that installs the harness first, or a different choice of commands, would show more of what the tool does. |
| [`packaging/demo/README.md`](../../../packaging/demo/README.md) | Step 4 says `env -i` starts the recording with no other variable ([`packaging/demo/README.md:96-98`](../../../packaging/demo/README.md#L96-L98)). In fact the render script also unsets `TMPDIR` after sourcing `sample.env` (Chrome refuses long socket paths) and adds the tool folder to `PATH` ([`packaging/demo/render.sh:119-126`](../../../packaging/demo/render.sh#L119-L126)). Step 4 mentions the tool folder, but the `TMPDIR` unset could get a short clause. This is wording polish, not a false claim. |
