# 🎫 T5.30: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No icon is written in a template or in Python outside the terminal, and a changed icon changes in every document (acceptance criteria 1 and 3 of [TICKET.md](TICKET.md)).
- A project without icons gets the same `spec check` result as before (D47, criterion 4 of [TICKET.md](TICKET.md)).
- Files rendered for AI coding tools stay plain, with the same bytes (BR-F7-02, criterion 5).
- Models are Pydantic and never log; no `@classmethod` in `src/`; one class per file ([`AGENT.md`](../../../AGENT.md)).
- Files outside a task's list could not be edited by it, and SpecDocument belongs to T3.37 (decisions of K12).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How checks tolerate icons | Compare headings by their words with `DocumentHeading` | Hard-code icons or loosen to substring | Leading symbol tokens are dropped, an alphanumeric-looking symbol is not |
| [📜 D2](#d2) | Where icons are filled in spec folders | After the override merge | Before the merge | Overrides may hold placeholders or literal icons |
| [📜 D3](#d3) | Class-level `WITHDRAWN` and `STATUS` | Built from `DocumentIcons` at import | Literals, a property or a method | The list is read at import, a broken list fails the import |
| [📜 D4](#d4) | The up-link marker | `"Up]("` | `"[Up]("` as briefed | Matches the footer in either form |
| [📜 D5](#d5) | Test helper headings | Words only, after `fill` | Iconed headings | Tests outside the list keep passing |
| [📜 D6](#d6) | Messages of the section check | Page heading as written, template section by its words | Template heading as filled | Messages unchanged without icons |
| [📜 D7](#d7) | Flowchart heading lookup | `_written` helper in the check | Change `SpecDocument.diagrams` | One more helper method |
| [📜 D8](#d8) | Reading the shipped template in tests | Through `DocumentIcons().fill` and `DocumentHeading().words` | A regex or raw placeholders | Tests depend on both classes |
| [📜 D9](#d9) | Where the READMEs describe the icons | One new subsection in each README | Spread notes or a separate README | Longer READMEs, some repetition |
| [📜 D10](#d10) | The `document/` README wording | Icons change in the shipped `app.yaml` | "A project changes its icons" | Documents that no project override exists yet |

## <a id="d1"></a>📜 D1: How checks tolerate icons

**Chosen:** compare headings by their words · **Where:** [`src/hscaffold/module/document/heading/heading.py:27-48`](../../../src/hscaffold/module/document/heading/heading.py#L27-L48) · **Source:** K12 and K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Words of the heading, leading symbol tokens dropped | Matches the words-based comparison of REQ-T07-09; no icon written in a check; a page without icons gives the same result (D47) | A symbol counted as a letter (U+2139) keeps its icon, see the follow-up |
| Hard-code the icons in a test or a check | Simple | Writes icons in code, against criterion 1 |
| Loosen to a substring match | No new class | Accepts wrong headings |

**Trade-off:** a rare symbol is not stripped; no template uses one today.

**Revisit when:** a template heading starts with a symbol that `isalnum()` accepts.

## <a id="d2"></a>📜 D2: Where icons are filled in spec folders

**Chosen:** fill after the override merge, and check an overriding page template on its filled text, by words · **Where:** [`src/hscaffold/module/spec/folder/folder.py:257-262`](../../../src/hscaffold/module/spec/folder/folder.py#L257-L262) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Fill after the merge | An override with placeholders and one with literal icons are both accepted; the override is used as written | The merge works on text with placeholders |
| Fill before the merge | Overrides see final icons | Overrides would have to match filled text |
| Check the raw override | No fill needed | A literal-icon override would fail the words check |

**Trade-off:** none known beyond the above.

**Revisit when:** REQ-T07-03 changes how overrides are merged.

## <a id="d3"></a>📜 D3: Class-level `WITHDRAWN` and `STATUS`

**Chosen:** build them at class level from `DocumentIcons` · **Where:** [`src/hscaffold/module/spec/change/page/page.py:29`](../../../src/hscaffold/module/spec/change/page/page.py#L29), [`src/hscaffold/module/spec/change/readme/readme.py:25`](../../../src/hscaffold/module/spec/change/readme/readme.py#L25), [`src/hscaffold/module/spec/coverage/drawing/drawing.py:51`](../../../src/hscaffold/module/spec/coverage/drawing/drawing.py#L51) · **Source:** K03 and K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Class attribute from `DocumentIcons` | Tests read the class attribute; no icon in Python; the scan stays honest | The list is read when the module is imported; cached per process |
| Literals, with the files exempted from the scan | Trivial | Hides icons from the scan |
| Escape sequence at run time | No import-time read | Still an icon written in Python |
| A property or method | Lazy | Breaks tests that use the class attribute |

**Trade-off:** a broken list fails the import with a traceback. Recorded as a follow-up.

**Revisit when:** the tests no longer need the class attribute.

## <a id="d4"></a>📜 D4: The up-link marker

**Chosen:** `UP = "Up]("` · **Where:** [`src/hscaffold/module/spec/page/navigation/navigation.py:42`](../../../src/hscaffold/module/spec/page/navigation/navigation.py#L42) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `"Up]("` | Found in every up link, including the footer up link that the tests write | A looser marker |
| `"[Up]("` as briefed | Stricter | Not found in that footer, 11 tests failed |
| Change `SpecDocument.ARROW` | Would allow the stricter marker | Owned by T3.37, forbidden |
| Edit the tests outside the list | Would allow the stricter marker | Outside the task's file list |

**Trade-off:** a looser match, with no icon written in Python.

**Revisit when:** T3.37's document class is open to change.

## <a id="d5"></a>📜 D5: Test helper headings

**Chosen:** the check helper writes each page heading as its words, after filling the template · **Where:** [`tests/module/spec/check/helpers.py:107`](../../../tests/module/spec/check/helpers.py#L107) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Words only | Many tests outside the list replace plain `## Why` text and keep passing | The helper does not show iconed pages |
| Iconed headings | Closer to real pages | Would need rewriting `check/test_check.py` and `impact/page/test_page.py` |

**Trade-off:** icon coverage sits in the dedicated icon tests.

**Revisit when:** those tests are rewritten for another reason.

## <a id="d6"></a>📜 D6: Messages of the section check

**Chosen:** keep the page heading as written, quote a missing template section by its words · **Where:** [`src/hscaffold/module/spec/check/structure/page/section.py:128-140`](../../../src/hscaffold/module/spec/check/structure/page/section.py#L128-L140) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ As written for pages, by words for templates | Messages identical to before without icons (D47); a missing section reads the same whatever its icon | A message does not show the template's icon |
| Quote the filled template heading | Exact | Message depends on the list |
| Strip icons from every message | Uniform | Alters the page heading the author wrote |

**Trade-off:** none beyond the above.

**Revisit when:** D47 is superseded.

## <a id="d7"></a>📜 D7: Flowchart heading lookup

**Chosen:** `_written` finds the page's own heading by words · **Where:** [`src/hscaffold/module/spec/check/structure/page/flowchart.py:61`](../../../src/hscaffold/module/spec/check/structure/page/flowchart.py#L61) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ A helper in the check | `SpecDocument` untouched | One more method |
| Change `SpecDocument.diagrams` to match by words | One place | Owned by T3.37, forbidden |

**Trade-off:** one more helper.

**Revisit when:** T3.37's class is changed.

## <a id="d8"></a>📜 D8: Reading the shipped template in tests

**Chosen:** `DocumentIcons().fill` and `DocumentHeading().words` · **Where:** [`tests/module/spec/coverage/drawing/test_drawing.py`](../../../tests/module/spec/coverage/drawing/test_drawing.py) and [`tests/command/spec/variant/test_variant.py:107`](../../../tests/command/spec/variant/test_variant.py#L107) · **Source:** K05, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ The product's own classes | Follows the list; no icon in the test | Needs both classes working |
| A regex in the test | Independent | Duplicates the logic |
| Raw placeholders | Simple | Breaks when a placeholder changes |

The same task used an icon-only token (a star) for the "different icon" case in [`tests/module/spec/check/structure/page/test_words.py`](../../../tests/module/spec/check/structure/page/test_words.py), rather than make `DocumentHeading` drop digit tokens, which the specification keeps.

**Trade-off:** tests fail together if the classes break.

**Revisit when:** the heading rule changes.

## <a id="d9"></a>📜 D9: Where the READMEs describe the icons

**Chosen:** one subsection each ([`src/hscaffold/module/spec/README.md:349`](../../../src/hscaffold/module/spec/README.md#L349), [`src/hscaffold/conf/README.md:122`](../../../src/hscaffold/conf/README.md#L122), the ticket and rule READMEs), and the plain rule index and AI templates stated as unfilled · **Source:** K18, K19; TKT-29

| Option | For | Against |
| --- | --- | --- |
| ✅ One subsection per README | One place to read each behaviour; conf holds the field list once | Longer READMEs, some repetition of the status lines |
| Spread across existing subsections | No new heading | Hard to find |
| A separate icons README | Single page | The document module already has one |

**Trade-off:** the duplicate "Checking a ticket" subsections of the ticket README were left (follow-up).

**Revisit when:** the READMEs are restructured.

## <a id="d10"></a>📜 D10: The `document/` README wording

**Chosen:** say the icons change in the engine's shipped `app.yaml`, which a project does not edit · **Where:** [`src/hscaffold/module/document/README.md`](../../../src/hscaffold/module/document/README.md) · **Source:** K17, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Shipped file only | The code reads only the shipped section | Says a project cannot yet change them |
| "A project changes its icons in one file" | Matches the intent | Untrue today |
| Point to a project override file | Natural | None exists |

**Trade-off:** honest but limited.

**Revisit when:** a project override of the list is built (open point: no ticket named in the reports).

## 🧐 Assumptions behind the choices

None.
