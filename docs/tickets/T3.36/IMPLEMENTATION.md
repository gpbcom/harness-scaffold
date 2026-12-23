# 🎫 T3.36: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A page pair is a candidate only when a value differs next to two shared IDs, the conservative reading of UC-F4-09 ([TICKET.md](TICKET.md)).
- The search asks and never refuses, never changes the exit code and never edits a page (BR-F4-08, D47; acceptance criteria 5, 7 and 8 in [TICKET.md](TICKET.md)).
- 1,000 pages in under 10 seconds without an agent (NFR-PERF-03, Proposed; [TICKET.md](TICKET.md)).
- The rules of [`AGENT.md`](../../../AGENT.md): one class per file, no `@classmethod` or nested function, a docstring and a log on each function, async after sync, no module-level code.
- Tests use `asyncio.run`, no async test, and no mock, as [`AGENT.md`](../../../AGENT.md) says.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the check is wired into `spec check` | `checks=None` means the contradiction check, `[]` means none | Keep the falsy test with a flag | Callers who want structural checks only must pass `[]`, and the structural test helper now does ([`helpers.py:178`](../../../tests/module/spec/check/helpers.py#L178)). |
| [📜 D2](#d2) | How candidate pairs are found | ID-to-pages index, count shared IDs per pair, compare lines only within qualifying pairs | Compare every pair of pages | The lines of one pair are still compared in a lines-a by lines-b loop. |
| [📜 D3](#d3) | How values are extracted from a line | Four compiled regexes (limit, number, modal, enum), built once, with numbers starting inside a limit span dropped | One combined regex | Slightly more than one pass in total. |
| [📜 D4](#d4) | Where the agent confirms a pair | A `_review_all` async helper returns (kept candidates, failure count) and one `asyncio.run` runs it in the sync `confirm` | Store the count on an attribute | A tuple return to unpack. |
| [📜 D5](#d5) | What the agent's answer must be | A real `bool`, checked with `isinstance`; anything else keeps the pair possible with a warning | Coerce truthy values | `1` or `"true"` are refused, even if a human would accept them. |
| [📜 D6](#d6) | How a proposed edit is built | Replace each differing value span in the target line; no edit unless every span occurs exactly once | Always give an edit | Some questions carry no edit. |
| [📜 D7](#d7) | How the vocabulary model validates its three fields | One shared `validate_spellings` validator, its exception picked from an `ERRORS` ClassVar by field name | Three validators | The validator is not named after one field, because validators cannot call instance helpers or static methods. |
| [📜 D8](#d8) | How `first` and `second` and the sorted-unique ID checks are written | Written out separately for each field and for statement and candidate | A shared helper | Some duplication. |
| [📜 D9](#d9) | How `with_status` makes a new candidate | It rebuilds through the constructor | `model_copy` | A little more work per candidate. |
| [📜 D10](#d10) | What keeps the notices of a check | Keep de-duplication and log at WARNING only when a check gave notices | Warn for every check | Notices of a check are not logged as text. |
| [📜 D11](#d11) | How the failing agent errors are built | One `_failed` helper builds `SEContradictionAgentFailed`, each caller logs the cause at ERROR before raising | A shared base class | Each caller logs before raising (raise-log rule). |
| [📜 D12](#d12) | Where `ContradictionSearch.read` lives | Repeated from `SpecCheck.read` with its own message and progress label | Move it into `SpecFlow` | Duplicated code, a follow-up. |
| [📜 D13](#d13) | How the tests build their corpus | Small pages in `tmp_path` with helper classes or methods, not `conftest.py` fixtures; `ContradictionProject` subclasses `CheckProject` | Fixtures in `conftest.py` | Helpers depend on `CheckProject` internals, and the test data is local to each file. `generate()` writes ID-conformant pages so the check does not skip them. |
| [📜 D14](#d14) | How the speed budget is tested | `test_speed.py` calls `ContradictionCheck().questions` on a generated tree | Time the whole flow | It does not time the console or the record. |
| [📜 D15](#d15) | How `conf/README.md` was merged | Rebuilt from develop's text with one `spec-contradiction` row between `spec-templates` and `spec-screen-templates` | Resolve the conflict hunks by hand | The row sits in section order and a line separates it from develop's hunk. |

## <a id="d1"></a>📜 D1: How the check is wired into `spec check`

**Chosen:** `checks=None` means the contradiction check, `[]` means none · **Where:** [`check.py:90`](../../../src/hscaffold/module/spec/check/check.py#L90) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `checks=None` means the contradiction check, `[]` means none | Tells `None` from an empty list as the interface says, with no extra parameter. | Callers who want structural checks only must pass `[]`, and the structural test helper now does ([`helpers.py:178`](../../../tests/module/spec/check/helpers.py#L178)). |
| Keep the falsy test and add a separate flag | None recorded. | A flag is clearer to read, but adds a parameter the interface did not ask for. |

**Trade-off:** Callers who want structural checks only must pass `[]`, and the structural test helper now does ([`helpers.py:178`](../../../tests/module/spec/check/helpers.py#L178)).

**Revisit when:** A second semantic check joins the default list.

## <a id="d2"></a>📜 D2: How candidate pairs are found

**Chosen:** ID-to-pages index, count shared IDs per pair, compare lines only within qualifying pairs · **Where:** [`pair.py:129`](../../../src/hscaffold/module/spec/contradiction/pair/pair.py#L129) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ ID-to-pages index, count shared IDs per pair, compare lines only within qualifying pairs | Cost grows with pages sharing IDs, which serves NFR-PERF-03 (1,000 pages in under 10 seconds, no agent). Citations are cached per path. | The lines of one pair are still compared in a lines-a by lines-b loop. |
| Compare every pair of pages; index lines by ID tuples | None recorded. | Quadratic in pages, which the budget does not allow. |

**Trade-off:** The lines of one pair are still compared in a lines-a by lines-b loop.

**Revisit when:** A page cites hundreds of lines.

## <a id="d3"></a>📜 D3: How values are extracted from a line

**Chosen:** Four compiled regexes (limit, number, modal, enum), built once, with numbers starting inside a limit span dropped · **Where:** [`value.py:58-74`](../../../src/hscaffold/module/spec/contradiction/value/value.py#L58-L74) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Four compiled regexes (limit, number, modal, enum), built once, with numbers starting inside a limit span dropped | Four simple passes keep the NUMBER and LIMIT overlap rule easy. Spellings are sorted longest first and mapped back by a lower-cased lookup dict, smaller than a named group per key. Matches are sorted with `operator.itemgetter`, not a lambda. | Slightly more than one pass in total. |
| One combined alternation regex; re-scan per spelling | None recorded. | One regex would be a single pass but the overlap rule becomes hard to read. |

**Trade-off:** Slightly more than one pass in total.

**Revisit when:** The speed test of 1,000 pages nears its budget.

## <a id="d4"></a>📜 D4: Where the agent confirms a pair

**Chosen:** A `_review_all` async helper returns (kept candidates, failure count) and one `asyncio.run` runs it in the sync `confirm` · **Where:** [`contradiction.py:160`](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L160) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ A `_review_all` async helper returns (kept candidates, failure count) and one `asyncio.run` runs it in the sync `confirm` | No hidden state, one event loop, and `confirm` stays sync as briefed (tests use `asyncio.run`, never async tests). | A tuple return to unpack. |
| Store the failure count on an attribute; one `asyncio.run` per candidate | None recorded. | An attribute is hidden state, and a loop per candidate is slower. |

**Trade-off:** A tuple return to unpack.

**Revisit when:** The check becomes an `asyncrunnable` of its own.

## <a id="d5"></a>📜 D5: What the agent's answer must be

**Chosen:** A real `bool`, checked with `isinstance`; anything else keeps the pair possible with a warning · **Where:** [`agent.py:117`](../../../src/hscaffold/module/spec/contradiction/agent/agent.py#L117) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ A real `bool`, checked with `isinstance`; anything else keeps the pair possible with a warning | Matches the criterion that an answer outside the brief keeps the candidate as possible (BR-F4-08). | `1` or `"true"` are refused, even if a human would accept them. |
| Coerce truthy values | None recorded. | Coercion could clear a real contradiction on a sloppy answer. |

**Trade-off:** `1` or `"true"` are refused, even if a human would accept them.

**Revisit when:** Agents are seen returning loose answers often.

## <a id="d6"></a>📜 D6: How a proposed edit is built

**Chosen:** Replace each differing value span in the target line; no edit unless every span occurs exactly once · **Where:** [`contradiction.py:92-143`](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L92-L143) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Replace each differing value span in the target line; no edit unless every span occurs exactly once | No edit is better than a wrong one, as the brief requires, and the run never changes a page by itself. | Some questions carry no edit. |
| Replace the first occurrence; always give an edit | None recorded. | A wrong edit would break the conservative rule of TKT-8. |

**Trade-off:** Some questions carry no edit.

**Revisit when:** Spans are tagged with their offsets in the model.

## <a id="d7"></a>📜 D7: How the vocabulary model validates its three fields

**Chosen:** One shared `validate_spellings` validator, its exception picked from an `ERRORS` ClassVar by field name · **Where:** [`vocabulary.py:49`](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py#L49) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ One shared `validate_spellings` validator, its exception picked from an `ERRORS` ClassVar by field name | The rule is written once. | The validator is not named after one field, because validators cannot call instance helpers or static methods. |
| Three near-identical validators; a helper class in another file | None recorded. | Three copies repeat the rule. |

**Trade-off:** The validator is not named after one field, because validators cannot call instance helpers or static methods.

**Revisit when:** A field needs its own rule.

## <a id="d8"></a>📜 D8: How `first` and `second` and the sorted-unique ID checks are written

**Chosen:** Written out separately for each field and for statement and candidate · **Where:** [`candidate.py:48`](../../../src/hscaffold/model/module/spec/contradiction/candidate/candidate.py#L48) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Written out separately for each field and for statement and candidate | Follows the rules, which forbid `staticmethod`, `classmethod` and nested functions, and the exceptions differ by field. | Some duplication. |
| A shared helper; a shared base class | None recorded. | A helper cannot be written in this layout without breaking a rule. |

**Trade-off:** Some duplication.

**Revisit when:** The rules allow a shared validator helper.

## <a id="d9"></a>📜 D9: How `with_status` makes a new candidate

**Chosen:** It rebuilds through the constructor · **Where:** [`candidate.py:168`](../../../src/hscaffold/model/module/spec/contradiction/candidate/candidate.py#L168) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ It rebuilds through the constructor | The new candidate is validated again. | A little more work per candidate. |
| `model_copy(update=...)` | None recorded. | `model_copy` skips validation, so a bad status could pass. |

**Trade-off:** A little more work per candidate.

**Revisit when:** Validation shows in profiles.

## <a id="d10"></a>📜 D10: What keeps the notices of a check

**Chosen:** Keep de-duplication and log at WARNING only when a check gave notices · **Where:** [`clarification.py:174-180`](../../../src/hscaffold/module/spec/clarification/clarification.py#L174-L180) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep de-duplication and log at WARNING only when a check gave notices | An existing test expects one warning for a crashing check and a repeated notice shown once. | Notices of a check are not logged as text. |
| Append every notice; warn for every check that returned; keep the DEBUG log | None recorded. | A warning on every check breaks that test. |

**Trade-off:** Notices of a check are not logged as text.

**Revisit when:** The notices become findings of their own.

## <a id="d11"></a>📜 D11: How the failing agent errors are built

**Chosen:** One `_failed` helper builds `SEContradictionAgentFailed`, each caller logs the cause at ERROR before raising · **Where:** [`agent.py:68`](../../../src/hscaffold/module/spec/contradiction/agent/agent.py#L68) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One `_failed` helper builds `SEContradictionAgentFailed`, each caller logs the cause at ERROR before raising | Small repetition against a base for two agents with different inputs and outputs. | Each caller logs before raising (raise-log rule). |
| Inline construction at each raise; a base class shared with `HeadlessProposalAgent` | None recorded. | A base class couples two unrelated agents. |

**Trade-off:** Each caller logs before raising (raise-log rule).

**Revisit when:** A third agent of the same shape appears.

## <a id="d12"></a>📜 D12: Where `ContradictionSearch.read` lives

**Chosen:** Repeated from `SpecCheck.read` with its own message and progress label · **Where:** [`search.py:70`](../../../src/hscaffold/module/spec/contradiction/search/search.py#L70) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Repeated from `SpecCheck.read` with its own message and progress label | The brief named only these files, and `spec/flow.py` was not among them. | Duplicated code, a follow-up. |
| Move `read` into `SpecFlow`; call `SpecCheck.read` | None recorded. | Sharing needed a change outside the ticket's files. |

**Trade-off:** Duplicated code, a follow-up.

**Revisit when:** The next ticket touches `specflow`.

## <a id="d13"></a>📜 D13: How the tests build their corpus

**Chosen:** Small pages in `tmp_path` with helper classes or methods, not `conftest.py` fixtures; `ContradictionProject` subclasses `CheckProject` · **Where:** [`helpers.py:19`](../../../tests/module/spec/contradiction/search/helpers.py#L19) · **Source:** K03, K04, K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Small pages in `tmp_path` with helper classes or methods, not `conftest.py` fixtures; `ContradictionProject` subclasses `CheckProject` | Respects the no-module-level-code rule and mirrors `CheckProject`. Each corpus holds only what its test needs. | Helpers depend on `CheckProject` internals, and the test data is local to each file. `generate()` writes ID-conformant pages so the check does not skip them. |
| `conftest.py` fixtures; `helpers.py` module functions; reuse `CheckProject` as is | None recorded. | Fixtures hide the setup. |

**Trade-off:** Helpers depend on `CheckProject` internals, and the test data is local to each file. `generate()` writes ID-conformant pages so the check does not skip them.

**Revisit when:** Another ticket needs the same corpus.

## <a id="d14"></a>📜 D14: How the speed budget is tested

**Chosen:** `test_speed.py` calls `ContradictionCheck().questions` on a generated tree · **Where:** [`test_speed.py:17`](../../../tests/module/spec/contradiction/search/test_speed.py#L17) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `test_speed.py` calls `ContradictionCheck().questions` on a generated tree | Isolates the search from the structural checks and the console, as briefed (NFR-PERF-03). | It does not time the console or the record. |
| Time `SpecCheck` or `ContradictionSearch.search` on 1,000 real pages | None recorded. | The full flow mixes costs not under this ticket. |

**Trade-off:** It does not time the console or the record.

**Revisit when:** The budget leaves proposed.

## <a id="d15"></a>📜 D15: How `conf/README.md` was merged

**Chosen:** Rebuilt from develop's text with one `spec-contradiction` row between `spec-templates` and `spec-screen-templates` · **Where:** [`README.md:101`](../../../src/hscaffold/conf/README.md#L101) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Rebuilt from develop's text with one `spec-contradiction` row between `spec-templates` and `spec-screen-templates` | The file is develop's text plus one line, so no conflict hunk is touched. | The row sits in section order and a line separates it from develop's hunk. |
| Resolve each conflict hunk; rebase onto develop; append the row at the end | None recorded. | Hand merging risked a mistaken hunk. |

**Trade-off:** The row sits in section order and a line separates it from develop's hunk.

**Revisit when:** The table is generated.

## 🧐 Assumptions behind the choices

- `hscaffold spec contradictions` stays Proposed and unwired: supports [D1](#d1) and [D12](#d12), since `ContradictionSearch` exists as a module flow only.
