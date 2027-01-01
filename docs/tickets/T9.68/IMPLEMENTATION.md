# 🎫 T9.68: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The film shows only real output: every command it runs is a command of the manual ([D64](../../specs/06-decisions/distribution/d64-promotion.md), [TICKET.md](TICKET.md) criteria 5 to 9).
- The same sources give the same text record twice, and the main cut and GIF have fixed limits of length, size and weight ([TICKET.md](TICKET.md) criteria 3, 10 and 11).
- No credential, machine path, user name or e-mail address but the sample's may appear ([TICKET.md](TICKET.md) criterion 18).
- Text has a contrast of at least 4.5 to 1 ([accessibility](../../specs/05-non-functional/accessibility.md#measure), NFR-ACC-07).
- A process call is made only in an `AsyncRunnable` in Python code (REQ-T01-10), and no Python of the engine is needed by a promotional asset.
- The root [README](../../../README.md), the site's home page and the release pipeline belong to T9.69 ([TICKET.md](TICKET.md), Out of scope).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Who writes the text record | Python, in the manual sandbox | VHS text output | Picture and record are two runs |
| [📜 D2](#d2) | One source for the scenes | Storyboard, generated files committed | Hand-written tape | Derived files to keep current |
| [📜 D3](#d3) | Where the code lives | Test helpers and bash | Python in `packaging/` | Bash logic tested only through the workflow tests and runs |
| [📜 D4](#d4) | How tools are pinned in CI | Version and SHA-256 digest | Version pin only | Digests to update with each version |
| [📜 D5](#d5) | Automerge and the new workflow | Append to the list | Keep the workflow off `pull_request` | A list to edit by hand |
| [📜 D6](#d6) | Scenes that cannot run live | Help output | Add and check a rule | Two scenes show help, not work |
| [📜 D7](#d7) | Poster and captions of the site | Committed copies | Taken from a render | Duplicate files |
| [📜 D8](#d8) | Rasterising the title cards | Playwright screenshot of SVG | Committed PNG | Chromium needed |
| [📜 D9](#d9) | How `--update` treats a changed record | Pass only a differing record | Separate update step | Another failure could pass with it |
| [📜 D10](#d10) | How the record describes the recording environment, and the GIF's placement | Name the source, keep the reference | List all variables, drop the claim | Less detail |

## <a id="d1"></a>📜 D1: Who writes the text record

**Chosen:** `TextRecord` runs the commands in the manual's sandbox and masks them with `OutputMask` · **Where:** [`tests/layout/documentation/demo/record/record.py:86-101`](../../../tests/layout/documentation/demo/record/record.py#L86-L101) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `TextRecord` in Python, in the manual's sandbox | Same project, commit identity, environment and masks as the manual's tests (criteria 3, 6, 7); the same sources give the same text; testable without VHS | The record and the picture come from two runs: nothing compares the pixels of the film with the record |
| VHS's own text output | Records exactly what the recorder showed | Would not reuse the manual's sandbox and masks, which criteria 6 and 7 ask for |

**Trade-off:** The record proves what the commands print, not what VHS drew. The two share the commands and the environment.

**Revisit when:** A render shows something the record does not, for example a wrapped or cut line.

## <a id="d2"></a>📜 D2: One source for the scenes

**Chosen:** The storyboard; the tape and the captions are generated from it, committed and checked for staleness · **Where:** [`tests/layout/documentation/demo/check.py:334-358`](../../../tests/layout/documentation/demo/check.py#L334-L358) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Storyboard plus committed generated files | A scene changes in one place; `render.sh` and the site read plain files; the diff of a change is visible in review | Generated files must be kept up to date, which the `stale` rule enforces |
| Hand-written tape and captions | No generator to maintain | Three places to keep in step, and no guarantee that the shown commands are the manual's |

**Trade-off:** A generator and four committed derived files (tape, captions, site captions, site poster) in exchange for one source.

**Revisit when:** A scene needs something the storyboard cannot express, such as the browser scene of criterion 17.

## <a id="d3"></a>📜 D3: Where the code lives

**Chosen:** Checks and generators are test helpers in `tests/layout/documentation/demo/`; the render pipeline is bash; no model in `src/` · **Where:** [`packaging/demo/render.sh:1-7`](../../../packaging/demo/render.sh#L1-L7) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Test helpers plus a bash script | Follows the benchmark's layout; no Python of `packaging/` starts a process (REQ-T01-10); no `src/` model for a promotional asset | The render script imports the test helpers ([`packaging/demo/render.sh:59-64`](../../../packaging/demo/render.sh#L59-L64)), and a generator cannot be run from the engine |
| Python pipeline in `packaging/` | One language, unit-testable steps | Process calls outside an `AsyncRunnable`, which REQ-T01-10 forbids |
| Models and a module in `src/hscaffold/` | Typed Pydantic models and the usual layers | Ships promotion code in the engine's package, which no requirement asks for |

**Trade-off:** Data holders are `NamedTuple`s under `tests/`, and the shell script is harder to unit test: it is checked by the workflow tests and by running it.

**Revisit when:** The engine itself needs to render films, or the script grows beyond the steps it has now.

## <a id="d4"></a>📜 D4: How tools are pinned in CI

**Chosen:** Each download pinned by version and checked against a SHA-256 digest · **Where:** [`.github/workflows/demo.yml:25-36`](../../../.github/workflows/demo.yml#L25-L36) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Version and digest | A replaced release file fails the run; the workflow comment states it | Every version bump means new digests |
| Version pin only | Less to maintain; the plan chose this, since the specifications ask for a version pin and a worker cannot check a checksum offline | A changed release file would be installed silently |

**Trade-off:** Digest upkeep on each bump. The plan had decided on version pins only; the reason for adding digests is not recorded (open point).

**Revisit when:** A tool is installed from a source that signs its releases, or a check of digests becomes a repository rule.

## <a id="d5"></a>📜 D5: Automerge and the new workflow

**Chosen:** Append `Screencast` to the waited list of `automerge.yml` and of its test, one entry per line · **Where:** [`.github/workflows/automerge.yml:17`](../../../.github/workflows/automerge.yml#L17) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Append to the hand-kept list | The test that compares it with the workflow files catches an omission (L-136) | The list is edited for every new pull request workflow |
| Keep `demo.yml` off `pull_request` | No change to automerge | Breaks criterion 4 and the workflow contract |
| Derive the list from the workflow files | Never out of date | GitHub's `workflow_run` takes a literal list, so it would need a generator that does not exist |

**Trade-off:** A hand-edited list, guarded by a test.

**Revisit when:** The list of workflows grows often enough for the edits to be a burden.

## <a id="d6"></a>📜 D6: Scenes that cannot run live

**Chosen:** The rule and ticket scenes show `--help`, and the ticket scene states that parallel agents are not run · **Where:** [`packaging/demo/storyboard.yaml:81-108`](../../../packaging/demo/storyboard.yaml#L81-L108) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ `rule --help` and `ticket open --help` | Real output, no path or credential in the record | Shows less than criterion 16 proposes (a rule added and checked, a ticket opened) |
| Run `rule new` then `rule check` | Shows what criterion 16 proposes | `rule new` prints a `<project>/...` path, which criterion 18 and `RecordScan` forbid, and `rule check` needs RULE-1 added and enforced first (review follow-up) |

**Trade-off:** A weaker film for two scenes, in exchange for a record that passes the scan. It is not recorded as an assumption; the review asks to raise it with the owner.

**Revisit when:** The owner answers on the proposed scenes, or a sample step can prepare a rule without printing a masked path.

## <a id="d7"></a>📜 D7: Poster and captions of the site

**Chosen:** Committed copies in `docs/demo/` of the opening card and of the captions · **Where:** [`tests/layout/documentation/demo/check.py:347-351`](../../../tests/layout/documentation/demo/check.py#L347-L351) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Committed copies, checked equal | A build with no rendered video shows the poster and passes `mkdocs build --strict` (criterion 20) | Two duplicate files, which the `stale` rule keeps equal |
| Take them from a render | No duplicates | A site build would need VHS, ffmpeg and Chromium |

**Trade-off:** Duplicated files for a site build with no rendering tools. The MP4 itself is not there until something places it.

**Revisit when:** The release pipeline (T9.69) places the render in the site and could place these files too.

## <a id="d8"></a>📜 D8: Rasterising the title cards

**Chosen:** SVG sources in `packaging/demo/card/`, screenshot by Playwright · **Where:** [`packaging/demo/render.sh:90-102`](../../../packaging/demo/render.sh#L90-L102) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Playwright screenshot | Already in the development dependencies; renders SVG gradients and text in a browser | The render needs Chromium, and the card text uses the fonts of the machine |
| PNG files committed | No rasteriser at render time | Binary files that no check can read for text, colours or the version |

**Trade-off:** A browser in the render job; the SVG stays readable and checkable.

**Revisit when:** The card fonts differ between machines enough to be seen.

## <a id="d9"></a>📜 D9: How `--update` treats a changed record

**Chosen:** With `--update`, a failing record test is passed over only when it wrote a record that differs from the committed one · **Where:** [`packaging/demo/render.sh:46-56`](../../../packaging/demo/render.sh#L46-L56) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Pass only that failure | The new record can be written; any other failure still stops the render | The condition cannot tell which test of the folder failed: a second failure beside a differing record is passed over too |
| Separate command to update the record, then render | No condition in the script | Two steps that can be run out of step |

**Trade-off:** One conditional in bash, whose limit is stated here from the code; no test of that case was read.

**Revisit when:** An update hides a failing record test.

## <a id="d10"></a>📜 D10: How the record describes the recording environment, and the GIF's placement

**Chosen:** The folder README names the sandbox environment exported by `sample.env` under `env -i`, and says T9.69 will show the GIF in the root README · **Where:** [`packaging/demo/README.md:96-98`](../../../packaging/demo/README.md#L96-L98) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the source of the environment and keep the forward reference | Names the source without listing variables the sandbox may change; keeps the reference to the approved follow-up ticket | Leaves out the `TMPDIR` unset (follow-up) |
| List every variable, or drop the GIF claim | Complete, or no promise to keep | A list goes stale; dropping the claim removes the planned placement |

**Trade-off:** A short description that a reader must follow to the code for detail.

**Revisit when:** T9.69 places the GIF, or the sandbox's environment changes.

## 🧐 Assumptions behind the choices

None.
