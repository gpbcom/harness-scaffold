# 🎫 T3.12: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every state of every screen has its mock-up and screenshots, and a clean project prints nothing in plain mode (criteria 1 to 5 of [TICKET.md](TICKET.md), [BR-F10-02](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)).
- Freshness is judged by fingerprints, with no browser and no network call ([BR-F10-04](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [UC-F10-05](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)).
- The check writes nothing and exits 0, 1 or 2 (criteria 6, 9 and 10 of [TICKET.md](TICKET.md)).
- A command class holds no logic, a folder holds at most five Python files, one class per file, and layers only look down ([AGENT.md](../../../AGENT.md)).
- The same output and exit code on Windows, macOS and Linux ([Platforms](../../../docs/specs/05-non-functional/platforms.md)).
- The mock-ups, screenshots and manifest are those T3.10 and T3.11 build, in [`src/hscaffold/module/spec/mockup/mockup.py`](../../../src/hscaffold/module/spec/mockup/mockup.py) and [`src/hscaffold/module/spec/screenshot/screenshot.py`](../../../src/hscaffold/module/spec/screenshot/screenshot.py).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How to tell that a picture is out of date | Fingerprints | File times | A changed source is not named precisely |
| [📜 D2](#d2) | Where expected paths and digests come from | Reuse the drawing and capture flows | Derive them in the check | The check depends on two flows |
| [📜 D3](#d3) | What one gap is | One `FreshnessFinding` model | Reuse the result models of the drawing flows | A new model and its exceptions |
| [📜 D4](#d4) | How to narrow the check | Read the whole tree, keep the pages asked for | Read only what is asked for | A narrowed run costs as much reading |
| [📜 D5](#d5) | How many reasons a screenshot gets | The first rule it breaks | Every rule it breaks | A second problem shows on the next run |
| [📜 D6](#d6) | A native desktop screen | A note | A failure | A missing native picture never fails CI |
| [📜 D7](#d7) | Orphaned files | Notes, on a whole-tree run only | On every run | A narrowed run lists none |
| [📜 D8](#d8) | Shape of the text report | One line per finding | Grouped per screen, as the mock-up | Less readable on a terminal |
| [📜 D9](#d9) | Where the command class lives | `command/spec/gui/check.py` | `command/spec/mockup_check.py` | Differs from TICKET.md |
| [📜 D10](#d10) | The `--fix` option | Not built | Build it | The person runs the hinted commands |

## <a id="d1"></a>📜 D1: How to tell that a picture is out of date

**Chosen:** compare fingerprints · **Where:** [`src/hscaffold/module/spec/freshness/mockup/mockup.py:110`](../../../src/hscaffold/module/spec/freshness/mockup/mockup.py#L110) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Fingerprints of the sources | [BR-F10-04](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md) and [UC-F10-05](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) ask for it; a clone or copy gives the same verdict (criterion 4); the digests already exist in the drawing and capture flows | The finding for a stale mock-up lists all its sources, not the one that changed |
| File times | Needs no digest; the roadmap wording is 'a screenshot older than its specification' | A fresh clone resets file times, which criterion 4 forbids |

**Trade-off:** the check reads and hashes files to compare them, and cannot say which source changed.

**Revisit when:** the stale message must name the changed source (first follow-up), which needs a digest per source.

## <a id="d2"></a>📜 D2: Where the expected paths and digests come from

**Chosen:** reuse the targets of the drawing and capture flows and the manifest reader · **Where:** [`src/hscaffold/module/spec/freshness/freshness.py:189-194`](../../../src/hscaffold/module/spec/freshness/freshness.py#L189-L194) · **Source:** plan (K15), reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ `SpecMockups.targets`, `SpecScreenshots.screenshot_targets`, `ScreenshotManifestFile` | Paths and digests are computed in one place, so the check cannot disagree with the commands that draw | The check depends on the shape of two flows, and discards the problem list of the screenshot targets, covering a missing mock-up itself |
| Derive paths and digests in the check | No dependency on the flows; the check could shape targets for itself | Two copies of the naming and digest rules that can drift |

**Trade-off:** a missing mock-up is handled twice over: the screenshot flow leaves it out of its targets, and [`src/hscaffold/module/spec/freshness/screenshot/screenshot.py:210-241`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L210-L241) rebuilds its screenshot gaps, one per theme.

**Revisit when:** the drawing or capture flows change what a target is, or a check needs a target they do not give.

## <a id="d3"></a>📜 D3: What one gap is

**Chosen:** one frozen `FreshnessFinding` with status, check and problem enums · **Where:** [`src/hscaffold/model/module/spec/freshness/finding/finding.py:27-66`](../../../src/hscaffold/model/module/spec/freshness/finding/finding.py#L27-L66) · **Source:** plan (K09)

| Option | For | Against |
| --- | --- | --- |
| ✅ One model for pages, mock-ups, the manifest and screenshots | Gives the JSON fields that criterion 11 asks for, one sort order and one line format; AGENT.md asks for Pydantic models with a validator per field | A new model, its enums and eleven field exceptions |
| Reuse the result models of the drawing and capture flows | No new model | They record what a run did with a picture, not the failure or note status, the check or the hint the report needs |

**Trade-off:** more model code for a report that any consumer can read.

**Revisit when:** a second report of the engine needs the same shape, and a shared base class is then due (AGENT.md, similar logic written once).

## <a id="d4"></a>📜 D4: How to narrow the check

**Chosen:** read the whole tree, then keep only the pages asked for · **Where:** [`src/hscaffold/module/spec/freshness/freshness.py:196-202`](../../../src/hscaffold/module/spec/freshness/freshness.py#L196-L202) · **Source:** plan (K13), UC-F10-05 flow 1a

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter after reading; both options together intersect | [UC-F10-05](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) says everything else is resolved against the whole tree; one code path for the full and narrowed runs | Every run reads every page and computes every digest |
| Read only the pages of the screen or change | Less reading on a large tree | Fingerprints depend on shared entity, persona and token pages, so a partial read could judge against wrong sources |

**Trade-off:** speed for correctness. Read from the code: [`src/hscaffold/module/spec/freshness/scope/scope.py:90-128`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L90-L128) looks only at pages, mock-up sources, mock-ups and screenshots, and [`src/hscaffold/module/spec/gate/base/base.py`](../../../src/hscaffold/module/spec/gate/base/base.py) lists no deleted file, so under `--changed` a deleted picture, or a change to `harness.yaml` alone, selects no page. The full run still reports them. Whether this is intended is an open point.

**Revisit when:** the check runs in a hook or a done check where a deleted picture or a changed `harness.yaml` must be caught by `--changed`.

## <a id="d5"></a>📜 D5: How many reasons a screenshot gets

**Chosen:** the first rule it breaks, in a fixed order · **Where:** [`src/hscaffold/module/spec/freshness/screenshot/screenshot.py:120-163`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L120-L163) · **Source:** plan (K11), reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ First broken rule | At most one finding per screenshot; the earlier rules make the later ones meaningless (a missing file has no size) | A stale picture of the wrong size shows only as stale |
| Every rule broken | The person sees all problems at once | Repeated findings that one redraw clears |

**Trade-off:** completeness for a short report. The manifest problem is named once, and left out when every interface is native ([`src/hscaffold/module/spec/freshness/screenshot/screenshot.py:263`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L263)).

**Revisit when:** a problem survives the hinted command often enough to matter.

## <a id="d6"></a>📜 D6: A native desktop screen

**Chosen:** report it as a note, "not captured" · **Where:** [`src/hscaffold/module/spec/freshness/screenshot/screenshot.py:99-102`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L99-L102) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Note | [Q13](../../../docs/specs/07-questions/q13-capture-of-native-desktop-applications.md) is open; [UC-F10-05](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) flow 5c says never a failure; TKT-8 asks for the cautious option | A native screen with no picture never fails CI |
| Failure | No screen could go unpictured | No command can capture it, so the check could never pass |

**Trade-off:** native screens are not enforced.

**Revisit when:** [Q13](../../../docs/specs/07-questions/q13-capture-of-native-desktop-applications.md) is answered and native capture exists.

## <a id="d7"></a>📜 D7: Orphaned files

**Chosen:** notes, listed only when the whole tree is checked · **Where:** [`src/hscaffold/module/spec/freshness/freshness.py:204-208`](../../../src/hscaffold/module/spec/freshness/freshness.py#L204-L208) · **Source:** plan (K12, K15)

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole tree only | A narrowed run does not hold every expected path, so it would call other screens' files orphans | `--screen` and `--changed` never list orphans |
| Every run, comparing with the unfiltered targets | Orphans always visible | Adds findings outside the pages the person asked for (criterion 12) |

**Trade-off:** orphans wait for a full run. They are notes because criterion 10 asks for exit code 0 ([BR-F10-02](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [UC-F10-05](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)).

**Revisit when:** CI only ever runs narrowed checks.

## <a id="d8"></a>📜 D8: Shape of the text report

**Chosen:** one line per finding, failures first · **Where:** [`src/hscaffold/module/spec/freshness/report/report.py:148-172`](../../../src/hscaffold/module/spec/freshness/report/report.py#L148-L172) · **Source:** plan (K14), review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Flat lines | Each line stands alone, for plain mode, hooks and `grep`; nothing is printed for a clean project (criterion 5) | Repeats the screen on each line |
| Grouped per screen with a Checks count line | Matches the [S-F10-01](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) mock-up | The grouping is a Proposed item of the screen page |

**Trade-off:** terminal readability for one format in both modes.

**Revisit when:** the screen page is confirmed, or the second follow-up is taken up.

## <a id="d9"></a>📜 D9: Where the command class lives

**Chosen:** `command/spec/gui/check.py` · **Where:** [`src/hscaffold/command/spec/gui/check.py:17`](../../../src/hscaffold/command/spec/gui/check.py#L17) · **Source:** plan (K16), review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ In the `gui` folder | `command/spec/` already holds five Python files and AGENT.md allows no more; the screenshots command of T3.11 is already there | Differs from the path TICKET.md names |
| `command/spec/mockup_check.py`, as TICKET.md says | Matches the ticket text | A sixth file in the folder, which the `files-per-folder` convention test fails |

**Trade-off:** the ticket text and the code disagree on one path, recorded here.

**Revisit when:** the `spec` commands are reorganised.

## <a id="d10"></a>📜 D10: The `--fix` option

**Chosen:** not built · **Where:** [`src/hscaffold/command/spec/gui/check.py:72-82`](../../../src/hscaffold/command/spec/gui/check.py#L72-L82) · **Source:** ticket assumption, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Check only | The roadmap row asks for a check and its report; the check then only reads | The person runs the command in each hint |
| Build `--fix` (flow 4a of [UC-F10-05](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)) | One command clears the gaps | Proposed, and would write files and start a browser inside a check |

**Trade-off:** one more step for the person.

**Revisit when:** the owner confirms `--fix`.

## 🧐 Assumptions behind the choices

- Freshness is judged by fingerprints, not file times: supports [D1](#d1).
- Screenshot paths and `gui-manifest.json` come from E-F10-04, settled by reusing the code of T3.11: supports [D2](#d2).
- Q13 is open, so a native desktop screenshot is a note: supports [D6](#d6).
- The command name and options are Proposed in UC-F10-05 and used as written: supports [D9](#d9) and [D4](#d4).
- `--fix` is not built: supports [D10](#d10).
