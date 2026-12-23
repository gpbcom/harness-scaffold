# 🎫 T3.34: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A finding is a question, never a refusal, and the exit code is unchanged (BR-F4-08, D47; acceptance criteria 7 and 8).
- NFR-PERF-03: 1,000 specification pages checked in under 10 seconds (Proposed).
- The harness is standard library only for its parsing, and AGENT.md logs every function except those that run for every event.
- One class per file, folders of one entity, files named without their folder's name (AGENT.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the glossary table lives in the flow tests | Inside the D1 decision page | A new `00-vision/glossary.md` page, or `01-users/glossary.md` with a README row | The glossary shares a page with decision sections. |
| [📜 D2](#d2) | Plural handling of terms | A conservative `_singular` (`-ies` to `-y` | A dictionary of irregular words | Irregular plurals are left to the guard; `series` and `species` lose their form. |
| [📜 D3](#d3) | Guard against the term written in its own plural | Treat a stem match as the term itself when the term's exact pattern | Rely only on the normalised-text check | One more compiled pattern list per row. |
| [📜 D4](#d4) | Compiling alias patterns | Compile each alias's exact pattern once per run | Cache inside `GlossaryVariant` | Wider tuple signatures. |
| [📜 D5](#d5) | Logging of the word normaliser | `normalised` | Log at a lower level | No per-call record. |
| [📜 D6](#d6) | Test of the log volume | A `caplog` DEBUG run over a 2 | Run the speed test with a handler attached | It can pass on zero records if propagation is turned off (follow-up). |
| [📜 D7](#d7) | Stem only words longer than five letters | Stem only words longer than `STEM_LETTERS` in `pattern()` | Stem words of `STEM_LETTERS` letters or more, as the interface text says | A five-letter word is matched exactly with its optional plural, so fewer variant |
| [📜 D8](#d8) | Reading the Markdown table | A hand parser with one separator-row regex | A Markdown library | A `|` inside a cell is not supported. |
| [📜 D9](#d9) | Error type for an unreadable glossary | Convert `SESpecPageUnreadable` and `SEInvalidGlossaryTermException` into `SEGlos | Let the underlying exceptions propagate | A log line per conversion, and one bad row skips the whole glossary (follow-up). |
| [📜 D10](#d10) | How a check scans the pages | Compile each term once per run | `SpecDocument.matches` per term and page | Reuses the document's offsets directly; one alternation could not tell which ter |
| [📜 D11](#d11) | The nearest term for an absent word | `difflib.get_close_matches` over the normalised terms | A hand-written edit distance | O(terms) per candidate. |
| [📜 D12](#d12) | Other page of a second word | Cache per term row the page that uses the term as written | Search every page again per finding | A dictionary to keep. |
| [📜 D13](#d13) | Definition and bold senses in drift | Run `re.finditer` on `SpecDocument.masked` | `SpecDocument.matches` | Reads the document's masked text directly. |
| [📜 D14](#d14) | Notices beside questions | A `notices` list on each check | `dict.fromkeys` dedup | An O(n) scan. |
| [📜 D15](#d15) | Validators of the term model | Validation inline in each validator | A private `_stripped` helper like `SpecTemplate` | The strip and empty checks repeat. |
| [📜 D16](#d16) | Documentation of the checks | A subsection 'The glossary checks' with its own flowchart | Fold it into the clarification flowchart only | A longer README. |
| [📜 D17](#d17) | Test style | Private helper methods in each test class writing real files under `tmp_path` | A shared `helpers.py` or fixtures | Longer classes and a few duplicated lines. |

## <a id="d1"></a>📜 D1: Where the glossary table lives in the flow tests

**Chosen:** Inside the D1 decision page, named in `GlossaryCheck(page)` and `DriftCheck(page)` · **Where:** [`tests/module/spec/glossary/test_flow.py:23`](../../../tests/module/spec/glossary/test_flow.py#L23) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The ID check refuses any non-README page whose file name has no ID; the decision page already passes every structural check. | The glossary shares a page with decision sections. |
| A new `00-vision/glossary.md` page, or `01-users/glossary.md` with a README row | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** The glossary shares a page with decision sections.

**Revisit when:** the ID check exempts the configured glossary page (follow-up 1).

## <a id="d2"></a>📜 D2: Plural handling of terms

**Chosen:** A conservative `_singular` (`-ies` to `-y`, `-ses` to `-se` except after the listed stems, `-zes`), plus the exact-pattern guard · **Where:** [`src/hscaffold/module/spec/glossary/variant/variant.py:45`](../../../src/hscaffold/module/spec/glossary/variant/variant.py#L45) · **Source:** FIX round, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Small, standard library only, and fixes `phases` while keeping `aliases`. | Irregular plurals are left to the guard; `series` and `species` lose their form. |
| A dictionary of irregular words; cutting `es` always | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** Irregular plurals are left to the guard; `series` and `species` lose their form.

**Revisit when:** a real corpus shows missed or false plurals; add the `-ies` exceptions listed as a follow-up.

## <a id="d3"></a>📜 D3: Guard against the term written in its own plural

**Chosen:** Treat a stem match as the term itself when the term's exact pattern, or an alias's, fully matches the spelling · **Where:** [`src/hscaffold/module/spec/glossary/check/check.py:190`](../../../src/hscaffold/module/spec/glossary/check/check.py#L190) · **Source:** FIX round

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Safe against any normaliser error. | One more compiled pattern list per row. |
| Rely only on the normalised-text check; make `_singular` perfect | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** One more compiled pattern list per row.

**Revisit when:** the normaliser is replaced by a proper stemmer.

## <a id="d4"></a>📜 D4: Compiling alias patterns

**Chosen:** Compile each alias's exact pattern once per run, as a fourth element of the compiled tuple · **Where:** [`src/hscaffold/module/spec/glossary/check/check.py:335`](../../../src/hscaffold/module/spec/glossary/check/check.py#L335) · **Source:** FIX round

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | No recompilation for each of 1,000 pages (NFR-PERF-03). | Wider tuple signatures. |
| Cache inside `GlossaryVariant`; compile per page as before | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** Wider tuple signatures.

**Revisit when:** the tuple grows again: replace it with a small model.

## <a id="d5"></a>📜 D5: Logging of the word normaliser

**Chosen:** `normalised`, `exact`, `pattern` and `_singular` are silent, with the 'Runs for every event' Notes bullet, and the checks log counts only · **Where:** [`src/hscaffold/module/spec/glossary/variant/variant.py`](../../../src/hscaffold/module/spec/glossary/variant/variant.py) · **Source:** FIX round

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | AGENT.md exempts code that runs for every event; before the fix a 6,000-word page wrote more than 2,000 DEBUG records. | No per-call record. |
| Log at a lower level; sample the logs | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** No per-call record.

**Revisit when:** a defect needs per-word tracing.

## <a id="d6"></a>📜 D6: Test of the log volume

**Chosen:** A `caplog` DEBUG run over a 2,000-word page, bounded below 1,000 records · **Where:** [`tests/module/spec/glossary/test_speed.py`](../../../tests/module/spec/glossary/test_speed.py) · **Source:** FIX round

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Fast, and tests growth with words rather than timing. | It can pass on zero records if propagation is turned off (follow-up). |
| Run the speed test with a handler attached | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** It can pass on zero records if propagation is turned off (follow-up).

**Revisit when:** the logging setup changes; also assert at least one record.

## <a id="d7"></a>📜 D7: Stem only words longer than five letters

**Chosen:** Stem only words longer than `STEM_LETTERS` in `pattern()` · **Where:** [`src/hscaffold/module/spec/glossary/variant/variant.py:24`](../../../src/hscaffold/module/spec/glossary/variant/variant.py#L24) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Satisfies the K03 test, written first and left unchanged. | A five-letter word is matched exactly with its optional plural, so fewer variants are found. |
| Stem words of `STEM_LETTERS` letters or more, as the interface text says | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** A five-letter word is matched exactly with its optional plural, so fewer variants are found.

**Revisit when:** the interface text or the test is changed.

## <a id="d8"></a>📜 D8: Reading the Markdown table

**Chosen:** A hand parser with one separator-row regex, cells split on `|` · **Where:** [`src/hscaffold/module/spec/glossary/page/page.py:64`](../../../src/hscaffold/module/spec/glossary/page/page.py#L64) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The brief demands standard library only. | A `|` inside a cell is not supported. |
| A Markdown library; reuse a coverage-table reader of the spec module | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** A `|` inside a cell is not supported.

**Revisit when:** glossary definitions need a pipe.

## <a id="d9"></a>📜 D9: Error type for an unreadable glossary

**Chosen:** Convert `SESpecPageUnreadable` and `SEInvalidGlossaryTermException` into `SEGlossaryUnreadable` with `raise ... from error` · **Where:** [`src/hscaffold/module/spec/glossary/page/page.py:156`](../../../src/hscaffold/module/spec/glossary/page/page.py#L156) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | One type for callers: both checks catch it and give one notice (AC6). | A log line per conversion, and one bad row skips the whole glossary (follow-up). |
| Let the underlying exceptions propagate | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** A log line per conversion, and one bad row skips the whole glossary (follow-up).

**Revisit when:** rows are read one by one.

## <a id="d10"></a>📜 D10: How a check scans the pages

**Chosen:** Compile each term once per run, scan each page's masked text once and use `bisect` on the document offsets; drift reads words once and looks runs up in a dictionary · **Where:** [`src/hscaffold/module/spec/glossary/check/check.py:292`](../../../src/hscaffold/module/spec/glossary/check/check.py#L292) · **Source:** K10, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Avoids `re.compile` cache thrash above 512 terms, and the cost scales with words, not terms times pages (NFR-PERF-03). | Reuses the document's offsets directly; one alternation could not tell which term matched. |
| `SpecDocument.matches` per term and page; one alternation of all terms; one regex per term per page | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** Reuses the document's offsets directly; one alternation could not tell which term matched.

**Revisit when:** the 1,000-page measure is exceeded.

## <a id="d11"></a>📜 D11: The nearest term for an absent word

**Chosen:** `difflib.get_close_matches` over the normalised terms, mapped back to the glossary spelling · **Where:** [`src/hscaffold/module/spec/glossary/check/check.py:224`](../../../src/hscaffold/module/spec/glossary/check/check.py#L224) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Standard library, matches the pinned interface. | O(terms) per candidate. |
| A hand-written edit distance | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** O(terms) per candidate.

**Revisit when:** the glossary grows far past the project's size.

## <a id="d12"></a>📜 D12: Other page of a second word

**Chosen:** Cache per term row the page that uses the term as written, looked up lazily · **Where:** [`src/hscaffold/module/spec/glossary/check/check.py:130`](../../../src/hscaffold/module/spec/glossary/check/check.py#L130) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Pays the scan only for terms with a second-word finding. | A dictionary to keep. |
| Search every page again per finding; precompute for every term | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** A dictionary to keep.

**Revisit when:** most terms have findings.

## <a id="d13"></a>📜 D13: Definition and bold senses in drift

**Chosen:** Run `re.finditer` on `SpecDocument.masked` · **Where:** [`src/hscaffold/module/spec/glossary/drift/drift.py:43`](../../../src/hscaffold/module/spec/glossary/drift/drift.py#L43) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | `matches` returns only the whole match, so the bold text would need a second parse; `masked` still excludes code and comments. | Reads the document's masked text directly. |
| `SpecDocument.matches` | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** Reads the document's masked text directly.

**Revisit when:** `matches` returns groups.

## <a id="d14"></a>📜 D14: Notices beside questions

**Chosen:** A `notices` list on each check, merged in `_gather` with a membership test only after `questions` returned · **Where:** [`src/hscaffold/module/spec/clarification/clarification.py:147`](../../../src/hscaffold/module/spec/clarification/clarification.py#L147) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Order is kept and a repeat is never added; notices are few so the scan is cheap. A notice never changes the exit code (BR-F4-08). | An O(n) scan. |
| `dict.fromkeys` dedup; a set | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** An O(n) scan.

**Revisit when:** notices number in the thousands.

## <a id="d15"></a>📜 D15: Validators of the term model

**Chosen:** Validation inline in each validator, `# noqa: N804` on the after-validator, as sibling models do · **Where:** [`src/hscaffold/model/module/spec/glossary/term/term.py:40`](../../../src/hscaffold/model/module/spec/glossary/term/term.py#L40) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | No helper call with the `cls` workaround and its `type: ignore`. | The strip and empty checks repeat. |
| A private `_stripped` helper like `SpecTemplate`; renaming `self` to `cls` | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** The strip and empty checks repeat.

**Revisit when:** a third model needs the same checks.

## <a id="d16"></a>📜 D16: Documentation of the checks

**Chosen:** A subsection 'The glossary checks' with its own flowchart, a notices node in the clarification flowchart, and a 'The glossary term' section with tables in the model README · **Where:** [`src/hscaffold/module/spec/README.md:520`](../../../src/hscaffold/module/spec/README.md#L520) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | A dedicated diagram shows the order of the two checks and their single notice; full tables match the other models. | A longer README. |
| Fold it into the clarification flowchart only; add the fields to the Overview table only | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** A longer README.

**Revisit when:** the checks are wired into the command.

## <a id="d17"></a>📜 D17: Test style

**Chosen:** Private helper methods in each test class writing real files under `tmp_path`, parametrised cases, `model_validate` for bad values; K06 duplicates its small table writer · **Where:** [`tests/module/spec/glossary/check/test_check.py:19`](../../../tests/module/spec/glossary/check/test_check.py#L19) · **Source:** K01 to K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The briefs allow no shared helpers file and the repository prefers real things to mocks. | Longer classes and a few duplicated lines. |
| A shared `helpers.py` or fixtures; mocks of `SpecTree`; one test per case | Named by the worker or the review as the other way. | Not chosen here: see the chosen option. |

**Trade-off:** Longer classes and a few duplicated lines.

**Revisit when:** several test files need the same builders.

## 🧐 Assumptions behind the choices

- The plural rules are a conservative heuristic and irregular plurals fall to the exact-pattern guard: supports [D2](#d2) and [D3](#d3).
- A bound of 1,000 DEBUG records for a page of 6,000 words is a sound proxy for logging that grows with pages, not words: supports [D5](#d5) and [D6](#d6).
