# 🎫 T9.67: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The tables and charts are rendered from the data file and the head-to-head result, a changed result moves them with no hand edit, and while the full run is missing no score is shown (acceptance criteria 2, 5 and 10 of [TICKET.md](TICKET.md)).
- A broken fixture fails the check exactly once, and the check runs in CI (acceptance criterion 17 of [TICKET.md](TICKET.md)).
- Charts are SVG with a text alternative and read on the light and dark themes ([`docs/specs/05-non-functional/accessibility.md`](../../../docs/specs/05-non-functional/accessibility.md)).
- The page states only sourced facts and claims no win that a measure does not show ([`docs/specs/06-decisions/distribution/d64-promotion.md`](../../../docs/specs/06-decisions/distribution/d64-promotion.md), [`docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md`](../../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)).
- A fact the specifications do not give gets the most conservative reading ([`docs/harness/rules/tkt-8.md`](../../../docs/harness/rules/tkt-8.md)).
- Code follows [`AGENT.md`](../../../AGENT.md): kebab-case data keys (D38), one class per file, at most five Python files a folder, British English and no em dash.
- The head-to-head result page is written by `ResultPage` in [`tests/e2e/benchmark/page/page.py`](../../../tests/e2e/benchmark/page/page.py), so a reader has to fit its format.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Which tools are scored | The ten tools of the 23 December matrix | The list of the requirement | Four required tools have no cell |
| [📜 D2](#d2) | Which version of the engine is scored | Release 1.0.0, tickets tagged | Only what is merged | Some cells rest on running tickets |
| [📜 D3](#d3) | What an engine cell rests on | A published page or a repository address | Technical and manual pages only | Some evidence leaves the site |
| [📜 D4](#d4) | How the page stays fresh | Committed blocks, rewritten by a test on request | A command line or a site hook | A rewrite is a manual step |
| [📜 D5](#d5) | How charts read on both themes | One SVG on its own light background | A light and a dark copy | A light box on a dark page |
| [📜 D6](#d6) | Which rows are measured | The five head-to-head measures | Every row of the head-to-head | Other rows rest on reading |
| [📜 D7](#d7) | A pending head-to-head | No chart, a pending note | An empty chart | No picture until the run |
| [📜 D8](#d8) | How the data file is read | Hand-written readers, split in three classes | Pydantic models | Longer code |
| [📜 D9](#d9) | Overlap of chart labels | An estimated width per character | Real font metrics | An estimate, not a measure |
| [📜 D10](#d10) | Order of the bars | ✅, 🔌, 🟡, engine last on a tie | File order | The engine loses ties |
| [📜 D11](#d11) | Claims on the pages | Every claim reported | Compare with the result | A true claim would be reported too |
| [📜 D12](#d12) | Contenders of the claim check | Read from the data file | A fixed list | Common words can match |
| [📜 D13](#d13) | "Only" claims | Whole-word criterion names | Substrings | Plural forms are reported |
| [📜 D14](#d14) | Hand prose numbers | No standalone number | Numbers checked against the data | Numbers are written in words |
| [📜 D15](#d15) | Private links | Git's ignore answer when there is a Git folder | Fall back on an exit code | A sub-folder root reads its own file |
| [📜 D16](#d16) | Comparing committed files | Text with universal newlines | Exact bytes | A lone carriage return passes |
| [📜 D17](#d17) | The video | Named with no link | A link | Part of criterion 7 is open |
| [📜 D18](#d18) | Navigation | A fifth section | Under Head-to-head | One more top section |
| [📜 D19](#d19) | The claim row of the README | Generic wording | List the wording words | The row no longer lists them |
| [📜 D20](#d20) | The README diagram | Name `ScorePalette` | Leave it | None of weight |

## <a id="d1"></a>📜 D1: Which tools are scored

**Chosen:** the ten tools the 23 December benchmark scores; Codex, GitHub Copilot, Tessl and ECC are profiled only · **Where:** [`docs/benchmark/benchmark.yaml:160`](../../../docs/benchmark/benchmark.yaml#L160) · **Source:** second plan change, approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Score what the source scores | No tool gets a cell its source does not give (TKT-8) | Criterion 2 names four tools that are not scored |
| Score the list of criterion 2 | Follows the requirement | Cells would have to be filled with no source |
| Score them ❔ | Keeps them in the matrix | Columns with almost nothing to compare |

**Trade-off:** the ticket text no longer matches what was delivered, which is a follow-up.

**Revisit when:** those four tools have sourced cells on these rows.

## <a id="d2"></a>📜 D2: Which version of the engine is scored

**Chosen:** release 1.0.0, with a cell resting on a P0 to P9 ticket marked `ships in 1.0.0` · **Where:** [`docs/benchmark/benchmark.yaml:5`](../../../docs/benchmark/benchmark.yaml#L5) · **Source:** second plan change, approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Release 1.0.0 with tags | D64 scores the version the page documents, and the tag shows what rests on a ticket | T9.38, T9.39 and T9.42 are still running |
| Only what is merged today | Nothing rests on unfinished work | The page would not describe the release it names |

**Trade-off:** some engine cells are promises until those tickets merge. The reviewer asks the person to check this is the claim wanted.

**Revisit when:** T9.69's release check or T9.70 brings the page up to date.

## <a id="d3"></a>📜 D3: What an engine cell rests on

**Chosen:** a page the site publishes, never a folder's read-me page, or a repository address on `develop` · **Where:** [`tests/layout/documentation/benchmark/rule/evidence/evidence.py:42-70`](../../../tests/layout/documentation/benchmark/rule/evidence/evidence.py#L42-L70) · **Source:** second plan change

| Option | For | Against |
| --- | --- | --- |
| ✅ Page or repository address | Code, READMEs and roadmap pages can be cited, and the strict build passes | A reader leaves the site for some evidence |
| Only manual, technical and head-to-head pages | All on the site | A capability with no such page got no cell (the first plan change) |
| A relative link to a README | Short | The strict build does not publish it, which stopped a first run |

**Trade-off:** the check proves that the target exists, not that it says what the cell says.

**Revisit when:** the manual covers every scored capability.

## <a id="d4"></a>📜 D4: How the page stays fresh

**Chosen:** blocks committed between markers, rewritten by a test when `HSCAFFOLD_BENCHMARK_RENDER=1` · **Where:** [`tests/layout/documentation/benchmark/test_render.py:33-44`](../../../tests/layout/documentation/benchmark/test_render.py#L33-L44) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Committed blocks and a test | No command-line module in the test folders and no site hook; CI fails while stale | Someone has to run the rewrite |
| A command-line module | A named command | The plan rules it out in the test folders |
| A site build hook | No rendered text committed | The committed page would not show its tables |

**Trade-off:** one manual step, so a normal test run never changes a tracked file. The rewrite also deletes leftover charts ([`tests/layout/documentation/benchmark/render/page/page.py:358-359`](../../../tests/layout/documentation/benchmark/render/page/page.py#L358-L359)).

**Revisit when:** a release step has to rewrite the page by itself.

## <a id="d5"></a>📜 D5: How charts read on both themes

**Chosen:** one SVG per chart with its own opaque light background and border · **Where:** [`tests/layout/documentation/benchmark/render/palette/palette.py:31-55`](../../../tests/layout/documentation/benchmark/render/palette/palette.py#L31-L55) · **Source:** second plan change, after the person's review

| Option | For | Against |
| --- | --- | --- |
| ✅ One light chart | Reads on a light page, a dark page and a Markdown preview; contrast is fixed once (NFR-ACC-07) | A light box on a dark theme |
| A light and a dark file with theme fragments | Blends with each theme | A Markdown preview shows both, which the person found unreadable |

**Trade-off:** blending with the theme for one readable picture.

**Revisit when:** the chart can follow the theme without showing twice outside the site.

## <a id="d6"></a>📜 D6: Which rows are measured

**Chosen:** tokens, time, person's minutes, defects after the merge and ambiguities found carry a head-to-head measure · **Where:** [`docs/benchmark/benchmark.yaml:128-144`](../../../docs/benchmark/benchmark.yaml#L128-L144) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The five measures of criterion 6 | The other rows can be scored while the result is pending | The other ticks rest on reading, not on a run |
| Every row of the head-to-head | One source for every row | The engine would show no score at all while pending |

**Trade-off:** a reading of REQ-T11-10 criterion 12 that the plan records as an assumption.

**Revisit when:** T9.70 makes the full run.

## <a id="d7"></a>📜 D7: A pending head-to-head

**Chosen:** no chart, only the pending note and the contender versions; the chart joins once measured · **Where:** [`tests/layout/documentation/benchmark/render/chart/chart.py:250`](../../../tests/layout/documentation/benchmark/render/chart/chart.py#L250) · **Source:** second plan change

| Option | For | Against |
| --- | --- | --- |
| ✅ No image while pending | Shows no score and no empty axes | The measured section has no picture |
| A chart with empty bars | Shows the shape to come | Could be read as a score of zero |

**Trade-off:** a picture for honesty. The person's instruction that the chart "stays pending" is read this way.

**Revisit when:** the full run exists.

## <a id="d8"></a>📜 D8: How the data file is read

**Chosen:** hand-written checks in `BenchmarkFile`, with `YamlFields` for raw values and `BenchmarkSections` for the optional sections · **Where:** [`tests/layout/documentation/benchmark/schema/schema.py:46-54`](../../../tests/layout/documentation/benchmark/schema/schema.py#L46-L54) · **Source:** plan, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Three hand-written classes | Errors name the key path; one class per file and short files | Longer than models |
| Pydantic models with `extra="forbid"` | The repository's usual style for models | Not the interface the plan pins |
| One large reader | One place | A much longer file with mixed concerns |

**Trade-off:** length for exact messages. A YAML error is turned into the same `ValueError` ([`tests/layout/documentation/benchmark/schema/schema.py:234`](../../../tests/layout/documentation/benchmark/schema/schema.py#L234)).

**Revisit when:** the data moves into the engine's models.

## <a id="d9"></a>📜 D9: Overlap of chart labels

**Chosen:** 0.6 em per character and 1.2 em per emoji or wide character, with labels wrapped onto at most two lines · **Where:** [`tests/layout/documentation/benchmark/render/label/label.py:22-23`](../../../tests/layout/documentation/benchmark/render/label/label.py#L22-L23) · **Source:** plan change

| Option | For | Against |
| --- | --- | --- |
| ✅ Estimate | Standard library only, and a test can assert no overlap | A real font may be wider or narrower |
| Real font metrics | Exact | The standard library has none, so a new dependency |
| Short or rotated headers | No wrapping | The person found the first headers tiny, cut and overlapping |

**Trade-off:** a guess about glyph width. No rendering in a browser was measured.

**Revisit when:** a label is seen overlapping.

## <a id="d10"></a>📜 D10: Order of the bars

**Chosen:** by ✅, then 🔌, then 🟡; on a full tie the engine comes after the tools it ties with · **Where:** [`tests/layout/documentation/benchmark/render/bar/bar.py:197-218`](../../../tests/layout/documentation/benchmark/render/bar/bar.py#L197-L218) · **Source:** second plan change

| Option | For | Against |
| --- | --- | --- |
| ✅ Sorted, engine last on a tie | The engine is first only when it leads | The engine can sit below a tool with the same counts |
| File order | Stable and simple | The reader has to compare by eye |
| Engine first on a tie | Favours the project | Promotes without a lead |

**Trade-off:** emphasis on the engine for neutrality.

**Revisit when:** another ordering rule is asked for.

## <a id="d11"></a>📜 D11: Claims on the pages

**Chosen:** `claims(None)`, so every claim over a named contender is reported · **Where:** [`tests/layout/documentation/benchmark/check.py:158`](../../../tests/layout/documentation/benchmark/check.py#L158) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ No result consulted | No claim at all can pass while the result is pending | A claim a full run shows would be reported too |
| Pass the result matrix | Follows criterion 12 to the letter: only unshown claims fail | No worker says why it was not done |

**Trade-off:** open point: the reason for not consulting the result is not recorded.

**Revisit when:** T9.70 makes a full run and the page wants to state a win.

## <a id="d12"></a>📜 D12: Contenders of the claim check

**Chosen:** BMAD, OpenSpec and every id and name of the data file but the engine, escaped and bounded by word edges · **Where:** [`tests/e2e/benchmark/claim/claim.py:86-116`](../../../tests/e2e/benchmark/claim/claim.py#L86-L116) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read from the data | A new contender is covered with no code change; BMAD and OpenSpec stay without a data file | Names such as "factory" or "pi" are common words |
| A fixed list in the code | Predictable | Two lists to keep in step, against criterion 12 |

**Trade-off:** possible false reports, recorded as a follow-up.

**Revisit when:** an honest sentence is refused.

## <a id="d13"></a>📜 D13: How an "only" claim names a criterion

**Chosen:** whole-word match of criterion titles and ids · **Where:** [`tests/layout/documentation/benchmark/rule/only/only.py:35-52`](../../../tests/layout/documentation/benchmark/rule/only/only.py#L35-L52) · **Source:** first plan, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole words | A short title cannot pass from inside another word | An inflected form names no criterion and is reported |
| Substring | Catches inflections | False passes |

**Trade-off:** false reports rather than false passes. The check reads only the wording "the only tool read that", so another phrasing is not seen.

**Revisit when:** a paraphrased claim gets through, as one did before the review removed it.

## <a id="d14"></a>📜 D14: Numbers in the hand-written prose

**Chosen:** refuse any standalone number; ids, code spans and link targets are allowed · **Where:** [`tests/layout/documentation/benchmark/rule/prose/prose.py:20`](../../../tests/layout/documentation/benchmark/rule/prose/prose.py#L20) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse numbers | Every figure comes from the data or the result (criterion 4) | Prose writes numbers in words, which the check does not read |
| Compare each number with the data | Allows digits | No rule says which value a number means |

**Trade-off:** a count written in words can go stale unseen.

**Revisit when:** a wrong written number is found.

## <a id="d15"></a>📜 D15: Which links are private

**Chosen:** ask `git check-ignore` when the root has a Git folder, else read the root's ignore file, and refuse the owner's private pages · **Where:** [`tests/layout/documentation/benchmark/rule/link/link.py:71-89`](../../../tests/layout/documentation/benchmark/rule/link/link.py#L71-L89) · **Source:** first plan, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Look for the Git folder | No enclosing repository can answer for the root | A sub-folder of a tree uses its own ignore file only |
| Run Git and fall back on its exit code | Follows Git | An enclosing repository could answer |
| Require every target to be tracked | Strict | The files this ticket adds are untracked until its one commit |

**Trade-off:** "untracked" is checked as "missing or ignored"; CI checks out only tracked files.

**Revisit when:** the check runs on a sub-folder of a tree.

## <a id="d16"></a>📜 D16: Comparing committed files

**Chosen:** compare the text of each chart and block with what the data renders · **Where:** [`tests/layout/documentation/benchmark/render/page/page.py:379-386`](../../../tests/layout/documentation/benchmark/render/page/page.py#L379-L386) · **Source:** first run review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Text with universal newlines | No repository-wide setting | A lone carriage return compares equal |
| An end-of-line rule in Git attributes | Exact bytes | Repository-wide configuration |

**Trade-off:** exactness of line endings.

**Revisit when:** line endings are fixed by Git attributes.

## <a id="d17"></a>📜 D17: The video

**Chosen:** name it as coming with the first published release, with no link · **Where:** [`docs/benchmark/index.md:1320`](../../../docs/benchmark/index.md#L1320) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No link | The strict build passes | Criterion 7 asks for a link, and no roadmap row says which ticket adds it |
| A link | Meets criterion 7 now | The video does not exist before T9.68 |

**Trade-off:** part of criterion 7 is left open.

**Revisit when:** T9.68 delivers the video.

## <a id="d18"></a>📜 D18: Place in the navigation

**Chosen:** a fifth section, Benchmark, after Head-to-head · **Where:** [`mkdocs.yml:83-84`](../../../mkdocs.yml#L83-L84) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Own section | Beside the head-to-head, with its own entry | One more top section for one page |
| Under Head-to-head | Grouped | No reason is recorded beyond the plan's choice |

**Trade-off:** a section for one page.

**Revisit when:** more benchmark pages arrive.

## <a id="d19"></a>📜 D19: The claim row of the end-to-end README

**Chosen:** name `ClaimCheck.WORDING` and the contenders in general, without listing the wording words beside a contender name · **Where:** [`tests/e2e/benchmark/README.md:56`](../../../tests/e2e/benchmark/README.md#L56) · **Source:** K35

| Option | For | Against |
| --- | --- | --- |
| ✅ Generic row | The README stays clear of the claim check and still says which wording and contenders are covered | The row no longer lists the four matched words |
| Keep the word list and move the names to another row | Words visible | A split explanation |
| Name the contenders in the row itself | All in one row | The wording and a name on one line would be reported |

**Trade-off:** the reader opens the code to see the four words.

**Revisit when:** the check can skip a quoted pattern.

## <a id="d20"></a>📜 D20: The layout README's diagram

**Chosen:** add `ScorePalette` to the chart node of the benchmark section · **Where:** [`tests/layout/README.md:113`](../../../tests/layout/README.md#L113) · **Source:** K35

| Option | For | Against |
| --- | --- | --- |
| ✅ Add the name | A one-word change keeps the diagram in step with the palette module | None of weight |
| Leave the diagram as it was | No change | The palette module would be missing |

**Trade-off:** none of weight. The code graph is not redrawn (TKT-29).

**Revisit when:** the phase's graphs are drawn.

## 🧐 Assumptions behind the choices

- The scored set is the ten tools of the 23 December matrix, approved by the person: supports [D1](#d1).
- Harness-Scaffold is scored as release 1.0.0, with tags on cells resting on P0 to P9 tickets: supports [D2](#d2) and [D3](#d3).
- The head-to-head is pending and shows no score: supports [D6](#d6), [D7](#d7) and [D11](#d11).
- The video is named with no link: supports [D17](#d17).
- The claim row was rewritten generically, and the contender list stays in the Business logic bullet: supports [D19](#d19).
- `ScorePalette` was added to the diagram, which is not redrawn: supports [D20](#d20).
