# T5.31: This repository's specification and ticket pages restyled from the icon list

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list)
- [📜 D53](../../specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)
- [📌 REQ-T07-09 Every generated document takes its icons from one list](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📄 T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md)
<!-- /ticket:specs -->

## Summary

T5.31 restyles this repository's specification pages and the documents of its merged tickets with the icon list of REQ-T07-09 (D53). The bootstrap harness's templates, and the code that writes or reads their headings, move to the list too. Pages written before keep passing every check, because headings are matched by their words (D47).

The restyle is a deterministic harness tool, not hand editing. It has four parts:
- **The icon list:** `IconList` reads the engine's `document-icons` list in `src/hscaffold/conf/app.yaml` (from T5.30), plus a JSON of aliases for this repository's own heading words, state words and ID patterns.
- **The restyler:** `PageRestyler` gives icons to titles, `##` headings, state lines and listed item links. It adds an `<a id="<words>">` anchor wherever a heading that gains an icon is linked by its words, so every link keeps resolving.
- **The check:** `IconCheck` is the criterion-1 check. Its `plain()` comparison proves that only icons and anchors changed (criterion 2).
- **The command:** `.claude/scripts/docs/icons.py` with `restyle`, `check` and `same`.

The code that writes or reads these headings is changed in the same ticket so that pages with and without icons both pass:
- `MarkdownHeadingWords`: a shared helper that matches a heading by its words.
- `TicketChecker`: the new statuses are 📋 Planned and 🔄 In progress, and the old ones are still accepted.
- `EventsLog` and the timings writer: they write 📆 Events and find the old 📝 Events by its words.
- The plan writer, view, page and `plan.py check`: a view that differs only by its icons is not out of date.
- The efficiency readers.
- The ticket templates and the instructions of the ticket-writer and explainer agents.

Wave 1 has eight test-writers, one per behaviour. The implementers follow their tests. Two run tasks then restyle `docs/specs/` and the merged ticket folders, one after the other, because both extend the one alias file. A doc-writer updates `tests/README.md` for the new test folders.

Nothing was done for the coordinator's relayed message ("Claim all the tickets..."): it was addressed to the main session, not to this planner (TKT-19).

## Assumptions

- The roadmap row's "Done when" is taken as the acceptance criteria, completed by criterion 8 of REQ-T07-09 for the links.
- No use case or business rule is named for the restyling, so the criteria cite REQ-T07-09, D53 and D47.
- The `docs/technical/` folder holds no page on icons, so the technical pages are those of `docs/specs/03-technical/`.
- "Merged tickets" is taken as the tickets whose pull request is merged into `develop`; a ticket still open is left as it is.
- The planner's general rule says docs/specs/ is read-only. This ticket's roadmap row and D53 ('This repository's own specification and ticket pages are restyled ... by T5.31') put docs/specs/ in scope, so K18 changes it. It changes only icons and anchors, only through `icons.py restyle`, never by hand, and `icons.py same` proves that the text without icons and anchors is unchanged (criterion 2).
- 'Merged tickets' are taken as the tracked ticket folders that DoneDefinition.done_tickets lists as done. The open tickets (T3.11, T5.09, T5.12, T5.13, T5.26, T5.31, T6.01, T6.08, T7.05, T7.11, T8.05, T9.03, T9.04, T9.06) are left as they are, as TICKET.md's assumption says. K19 passes --done explicitly, so that a ticket merged during the run is not written outside its files.
- A ticket's 'pages' are the six TKT-1 documents: TICKET.md, PLAN.md, PROGRESS.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md. tests-evidences/, docs/tickets/README.md, LESSONS.md and the efficiency reports are not restyled.
- 'Section headings' are # and ## headings (REQ-T07-09 criterion 1 names the title and the section headings). ### and deeper headings are left as they are. This keeps the plan view's task anchors and the timings readers' run headings (RUN_HEADING) unchanged.
- A 'listed item' is a '- ' bullet or a table cell whose first content is a link whose text starts with an ID. Breadcrumbs, prose links and icons that are not in the list are not judged. The plan view's agent labels (🧪, 🐍, 🖥️, 📝 doc-writer) and the model icons of the timings are no heading, state or listed item, so they stay, which keeps every plan's view stable.
- Following the list's states, a ticket's statuses become 📋 Planned, 🔄 In progress and ✅ Done. The old 🟡 Planned and 🔵 In progress stay accepted by check_ticket for pages written before (D47). The ticket-writer agent's instruction changes only its status string, and no other icon is added to agent definitions (criterion 11).
- The harness reads the one list the engine reads: the document-icons section of src/hscaffold/conf/app.yaml from T5.30. The words of this repository's headings, states and ID patterns that the list does not hold are mapped to entry names in .claude/skills/ticket/templates/document-icons.json, which holds no icon. A heading that fits no entry is reported, not given an invented icon.
- A heading that gains an icon keeps its links working through an `<a id="<words-slug>"></a>` tag, added only where some page links to that anchor. GitHub's slug of '## 🧭 Purpose' is '-purpose', so the words-only anchor (criterion 8) needs the tag.
- No legend of the icons is added to docs/specs/README.md: REQ-T07-09 criterion 10 is about projects the engine writes, and T5.31's acceptance criteria do not ask for it.
- `plan.py check` treats a view that differs only by heading icons or anchor tags as up to date (PlanPage.same_view), so that the PLAN.md of the tickets running now stays valid (D47).
- The reports/efficiency/parsing readers and plans/commands/plan_command.py are outside the roadmap row's areas, but no open ticket holds them. They are changed because the restyle would otherwise change the results of `efficiency.py collect` and `plan.py check` (criterion 6).
- The icons.py command is run by workers and maintainers, not by the person, so it gets no skill under TKT-34. It sits in .claude/scripts/docs/ because .claude/scripts/tickets/ already holds five Python files.
- DRAFT_PULL_REQUEST.md is a pull request body, not a ticket document, and stays plain.
- No README under .claude/scripts/ or src/ covers the changed harness code. tests/README.md is the only README above changed code, so K20 owns it. The relayed coordinator message ('Claim all the tickets...') was addressed to the main session, not to this planner: nothing was done for it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 3 | [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | 5 of 5 |
| 4 | [K12](#k12), [K17](#k17) | 2 of 2 |
| 5 | [K18](#k18), [K20](#k20) | 2 of 2 |
| 6 | [K19](#k19), [K23](#k23) | 2 of 2 |
| 7 | [K21](#k21), [K22](#k22), [K24](#k24) | 3 of 3 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: a heading matched by its words, its icon and anchor left out | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests: the icon list and the page restyler | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K03](#k03) Tests: the icon check and the icons command | 🧪 test-writer | none | [K11](#k11), [K12](#k12) |
| 1 | [K04](#k04) Tests: TICKET.md checked by heading words, with the list's statuses | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests: PROGRESS.md events written under 📆 Events, the old 📝 Events still found | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests: PLAN.md headings take the list's icons, a view written before is not out of date | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests: the efficiency readers find a section by its words | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests: the bootstrap harness's ticket templates carry the list's icons | 🧪 test-writer | none | [K17](#k17) |
| 2 | [K09](#k09) MarkdownHeadingWords: a heading read by its words | 🐍 implementer | [K01](#k01) | [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) |
| 2 | [K10](#k10) The icon list of the bootstrap harness: entries, aliases and their exceptions | 🐍 implementer | [K02](#k02) | [K11](#k11), [K17](#k17) |
| 3 | [K11](#k11) PageRestyler and IconCheck: restyle a page and check it against the list | 🐍 implementer | [K02](#k02), [K03](#k03), [K09](#k09), [K10](#k10) | [K12](#k12), [K17](#k17) |
| 3 | [K13](#k13) TicketChecker reads headings by their words and knows the list's statuses | 🐍 implementer | [K04](#k04), [K09](#k09) | [K17](#k17), [K20](#k20), [K19](#k19) |
| 3 | [K14](#k14) EventsLog writes 📆 Events and finds the old 📝 Events by its words | 🐍 implementer | [K05](#k05), [K09](#k09) | [K20](#k20), [K19](#k19) |
| 3 | [K15](#k15) The plan rendering takes the list's icons, and plan.py check ignores icons | 🐍 implementer | [K06](#k06), [K09](#k09) | [K20](#k20), [K19](#k19) |
| 3 | [K16](#k16) The efficiency readers find PROGRESS.md and REVIEW.md sections by their words | 🐍 implementer | [K07](#k07), [K09](#k09) | [K20](#k20), [K19](#k19) |
| 4 | [K12](#k12) RepositoryPages and the icons.py command: restyle, check and compare the repository's pages | 🐍 implementer | [K03](#k03), [K11](#k11) | [K18](#k18), [K20](#k20) |
| 4 | [K17](#k17) The bootstrap harness's ticket templates and agent instructions take the list's icons | 🐍 implementer | [K08](#k08), [K10](#k10), [K11](#k11), [K13](#k13) | [K18](#k18), [K20](#k20) |
| 5 | [K18](#k18) Restyle every page of docs/specs/ from the icon list | 🐍 implementer | [K12](#k12), [K17](#k17) | [K19](#k19), [K23](#k23) |
| 5 | [K20](#k20) tests/README.md names the new harness test folders | 📝 doc-writer | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |
| 6 | [K19](#k19) Restyle the documents of the merged tickets from the icon list | 🐍 implementer | [K18](#k18), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | [K21](#k21), [K24](#k24) |
| 7 | [K21](#k21) The conf README names the review icon | 📝 doc-writer | [K19](#k19) | none |
| 6 | [K23](#k23) DocumentHeading reads a heading's words without its HTML anchor | 🐍 implementer | [K18](#k18) | [K22](#k22) |
| 7 | [K22](#k22) The document module README describes the anchor-blind heading | 📝 doc-writer | [K23](#k23) | none |
| 7 | [K24](#k24) The tickets merged during the run take the icon list | 🐍 implementer | [K19](#k19) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: a heading matched by its words, its icon and anchor left out"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the icon list and the page restyler"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the icon check and the icons command"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: TICKET.md checked by heading words, with the list's statuses"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: PROGRESS.md events written under 📆 Events, the old 📝 Events still found"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: PLAN.md headings take the list's icons, a view written before is not out of date"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the efficiency readers find a section by its words"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the bootstrap harness's ticket templates carry the list's icons"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>MarkdownHeadingWords: a heading read by its words"]:::implementer
    K10["K10 · 🐍 implementer<br/>The icon list of the bootstrap harness: entries, aliases and their exceptions"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>PageRestyler and IconCheck: restyle a page and check it against the list"]:::implementer
    K13["K13 · 🐍 implementer<br/>TicketChecker reads headings by their words and knows the list's statuses"]:::implementer
    K14["K14 · 🐍 implementer<br/>EventsLog writes 📆 Events and finds the old 📝 Events by its words"]:::implementer
    K15["K15 · 🐍 implementer<br/>The plan rendering takes the list's icons, and plan.py check ignores icons"]:::implementer
    K16["K16 · 🐍 implementer<br/>The efficiency readers find PROGRESS.md and REVIEW.md sections by their words"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>RepositoryPages and the icons.py command: restyle, check and compare the repository's pages"]:::implementer
    K17["K17 · 🐍 implementer<br/>The bootstrap harness's ticket templates and agent instructions take the list's icons"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K18["K18 · 🐍 implementer<br/>Restyle every page of docs/specs/ from the icon list"]:::implementer
    K20["K20 · 📝 doc-writer<br/>tests/README.md names the new harness test folders"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K19["K19 · 🐍 implementer<br/>Restyle the documents of the merged tickets from the icon list"]:::implementer
    K23["K23 · 🐍 implementer<br/>DocumentHeading reads a heading's words without its HTML anchor"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K21["K21 · 📝 doc-writer<br/>The conf README names the review icon"]:::doc_writer
    K22["K22 · 📝 doc-writer<br/>The document module README describes the anchor-blind heading"]:::doc_writer
    K24["K24 · 🐍 implementer<br/>The tickets merged during the run take the icon list"]:::implementer
  end
  K01 --> K09
  K02 --> K10
  K02 --> K11
  K03 --> K11
  K09 --> K11
  K10 --> K11
  K04 --> K13
  K09 --> K13
  K05 --> K14
  K09 --> K14
  K06 --> K15
  K09 --> K15
  K07 --> K16
  K09 --> K16
  K03 --> K12
  K11 --> K12
  K08 --> K17
  K10 --> K17
  K11 --> K17
  K13 --> K17
  K12 --> K18
  K17 --> K18
  K12 --> K20
  K13 --> K20
  K14 --> K20
  K15 --> K20
  K16 --> K20
  K17 --> K20
  K18 --> K19
  K13 --> K19
  K14 --> K19
  K15 --> K19
  K16 --> K19
  K19 --> K21
  K18 --> K23
  K23 --> K22
  K19 --> K24
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: a heading matched by its words, its icon and anchor left out

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/harness/markdown/test_heading_words.py`

**Done when:** `uv run pytest tests/harness/markdown -n 2` collects the tests and they fail only because `bootstrap_harness.markdown.markdown_heading_words` does not exist yet.

**Brief:**

Write the tests of the new bootstrap harness class MarkdownHeadingWords (interface below). Every heading reader of the harness uses it to match a heading by its words, so that a page with icons and a page written before them both pass (criteria 8 and 9 of REQ-T07-09, D47).

Specifications:
- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md (criteria 8 and 9)
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Cover these cases, with pytest.mark.parametrize where they share a behaviour:
- words() on a heading line, a heading text, an icon with a variation selector (U+FE0F, e.g. "⚙️ How it works", "🕸️ Task graph", "⏱️ Timings"), several anchor tags, no icon, and an ID-led heading ("K01: Title" keeps "K01: Title").
- icon() returns the leading icon, or "" when there is none.
- level() on headings of levels 1 to 6, and on lines that are no heading ("#hashtag", plain text).
- same() is true for "## 📝 Events" against "## 📆 Events" and "Events", and false for "Events" against "Event log".
- find() returns the first matching index, ignores a heading of another level, and returns None when there is no such heading.

Tests follow AGENT.md, "Tests": one TestMarkdownHeadingWords class, sentence names, no __init__.py. They import the class with .claude/scripts on pytest's pythonpath.

Interface (the tests and the code meet on it): Module bootstrap_harness.markdown.markdown_heading_words (.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py), standard library only.

class MarkdownHeadingWords: silent like MarkdownAnchors, no constructor arguments, no logger.
- HEADING: ClassVar[re.Pattern[str]]: a heading line, r"^(#{1,6}) (.*)$".
- ANCHOR: ClassVar[re.Pattern[str]]: an `<a id="..."></a>` tag.
- def words(self, heading: str) -> str: the heading, given as a line or as its text, without its # marks, its &lt;a id> tags and its leading icons, stripped. Icons are emoji with their U+FE0F variation selector and zero-width joiners. Examples:
  - "## &lt;a id=\"x\">&lt;/a>📆 Events" -> "Events"
  - "⚙️ How it works" -> "How it works"
  - "Events" -> "Events"
  - "### &lt;a id=\"k01\">&lt;/a>K01: Title" -> "K01: Title"
- def icon(self, heading: str) -> str: its leading icon after the # marks and the anchor tags, or "" when it has none. "## 🕸️ Task graph" -> "🕸️".
- def level(self, line: str) -> int: the number of # marks of a heading line, or 0 for a line that is no heading.
- def same(self, left: str, right: str) -> bool: words(left) == words(right), case-sensitive.
- def find(self, lines: Sequence[str], level: int, words: str) -> Optional[int]: the index of the first line that is a heading of exactly that level with those words, or None.

Raises nothing.

### <a id="k02"></a>K02: Tests: the icon list and the page restyler

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/harness/icons/test_icon_list.py`
- `tests/harness/icons/test_page_restyler.py`

**Done when:** `uv run pytest tests/harness/icons/test_icon_list.py tests/harness/icons/test_page_restyler.py -n 2` collects the tests and they fail only because `bootstrap_harness.tickets.icons` does not exist yet.

**Brief:**

Write the tests of IconList and PageRestyler of the new package bootstrap_harness.tickets.icons (interface below). Together they restyle a page: the title, the # and ## headings, the state lines and the listed items, each with the icon of the list, and nothing else.

Specifications:
- REQ-T07-09 and its icon list: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list (criteria 1, 2, 3 and 8)
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md (one icon, one meaning; a wrong icon is replaced)
- T7: docs/specs/03-technical/t07-templates-and-managed-files/README.md

Build every fixture under tmp_path: a small src/hscaffold/conf/app.yaml with a `document-icons:` section, a .claude/skills/ticket/templates/document-icons.json, and page texts. Never read the real repository.

IconList:
- entries are read in order.
- for_heading matches casefolded words with spaces collapsed, then falls back to the alias.
- for_state works only among state entries, then the state aliases.
- for_kind uses the regex patterns in file order ("T5.31" a ticket, "T7" a technical capability, "UC-F4-10" a use case).
- An alias naming no entry raises SEIconListUnknownEntry.
- A missing or unreadable app.yaml or JSON, or a missing section, raises SEIconListUnreadable.
- icon_of and every_icon.

PageRestyler:
- A heading gets its icon.
- A wrong leading icon of the list is replaced ("## 📝 Events" -> "## 📆 Events").
- A right icon is kept.
- A ticket document's title gets the ticket icon.
- An ID-led heading gets its kind's icon.
- A heading with no entry is left as it is.
- Level 3 and deeper headings are left as they are.
- `<a id="<slug>"></a>` is added only when the words-only slug is in linked and the page lacks that id.
- **Status:**, **Plan:** and **Push:** state icons are set or replaced.
- List bullets and table cells whose link text starts with an ID get their kind icon.
- Fenced blocks and HTML comments are never changed.
- Restyling is idempotent.
- An unknown kind raises SEIconPageKindUnknown.

Tests follow AGENT.md, "Tests": one Test&lt;Subject> class per file, sentence names, pytest.raises with the specific exception.

Interface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.

Module bootstrap_harness.tickets.icons.models.icon_entry
- class IconEntry(NamedTuple), fields in this order:
  - name: str: the entry's name in the list, kebab-case ("events").
  - group: str: its group, as the list writes it ("state", ...).
  - icon: str: "📆".
  - words: Tuple[str, ...]: its words, as written.

Package bootstrap_harness.tickets.icons.models.exceptions
- File icon_errors.py, re-exported in a sorted __all__.
- class SEIconError(Exception): base of the family.
- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.
- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.
- class SEIconPageKindUnknown(SEIconError): a page kind other than "spec" or "ticket".

Data file .claude/skills/ticket/templates/document-icons.json
- Shape: {"headings": {"&lt;heading words>": "&lt;entry name>"}, "states": {"&lt;state words>": "&lt;entry name>"}, "kinds": {"&lt;regular expression of an ID>": "&lt;entry name>"}}.
- Every value is an entry name of the list, never an icon.
- kinds keys are full-matched against an ID, and the first in file order wins (e.g. "^T\\d+\\.\\d{2}$": "ticket", "^T\\d+$": "technical-capability", "^UC-F\\d+-\\d+$": "use-case", "^D\\d+$": "decision").

Module bootstrap_harness.tickets.icons.icon_list
- class IconList:
  - APP_CONFIG: ClassVar[Path] = Path("src/hscaffold/conf/app.yaml")
  - SECTION: ClassVar[str] = "document-icons"
  - ALIASES: ClassVar[Path] = Path(".claude/skills/ticket/templates/document-icons.json")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.
  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.
  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.
  - def every_icon(self) -> List[str]
  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the "headings" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.
  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group "state", then the "states" aliases.
  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first "kinds" pattern that full-matches the ID, else None.

Module bootstrap_harness.tickets.icons.page_restyler
- class PageRestyler:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str
- kind is "spec" or "ticket". Any other kind raises SEIconPageKindUnknown.
- Each level-1 or level-2 heading is looked up in this order:
  - the title of a ticket page takes the "ticket" entry;
  - a heading whose first token, without a trailing ":", is an ID takes for_kind;
  - any other heading takes for_heading of its MarkdownHeadingWords words.
- When an entry is found:
  - the heading is written "&lt;#marks> [&lt;existing and added a-id tags>]&lt;icon> &lt;words>";
  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;
  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id="&lt;slug>", `<a id="<slug>"></a>` is written right after the # marks and their space.
- A heading with no entry is left as it is.
- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.
- A "- " bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced ("[📝 UC-F4-10 ...](...)").
- Fenced code blocks, HTML comments and level-3+ headings are never changed.
- restyle(restyle(t)) == restyle(t).

Module bootstrap_harness.tickets.icons.icon_check
- class IconCheck:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def problems(self, text: str, kind: str) -> List[str]
  - def plain(self, text: str) -> str
  - def same_text(self, before: str, after: str) -> bool
- problems returns "line &lt;n>: &lt;what>: &lt;line>" for:
  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);
  - each such heading with no entry ("no entry of the list for the heading words &lt;words>");
  - each state value without its icon or with another;
  - each listed item link without its kind icon or with another.
  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.
- plain returns the text with every icon of every_icon() and the one space after it removed, and every &lt;a id="...">&lt;/a> tag removed.
- same_text is plain(before) == plain(after).

Module bootstrap_harness.tickets.icons.repository_pages
- class RepositoryPages:
  - SPECS: ClassVar[str] = "docs/specs"
  - TICKETS: ClassVar[str] = "docs/tickets"
  - DOCUMENTS: ClassVar[Tuple[str, ...]] = ("TICKET.md", "PLAN.md", "PROGRESS.md", "EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.
  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/&lt;ID>/ for each ID in done, sorted.
  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with "#anchor", the anchors asked. Relative links are resolved, and a bare "#anchor" targets its own page.

Module bootstrap_harness.tickets.icons.commands.icons_command
- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.
- def handle(self, argv: List[str]) -> int
- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.
- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints "restyled &lt;n> page(s)". Exit 0.
- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints "&lt;path relative to root>: &lt;problem>" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.
- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints "&lt;relative path>: its text changed beyond icons and anchors" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.
- Pages: spec pages are of kind "spec". Ticket pages are of kind "ticket", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.
- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.
- --root defaults to the repository root.
- An SEIconError is printed as one line, with exit 1.

### <a id="k03"></a>K03: Tests: the icon check and the icons command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/harness/icons/test_icon_check.py`
- `tests/harness/icons/test_icons_command.py`
- `tests/harness/icons/test_repository_pages.py`
- `tests/harness/icons/page/helpers.py`
- `tests/harness/icons/page/test_icon_check.py`
- `tests/harness/icons/page/test_icons_command.py`
- `tests/harness/icons/page/test_repository_pages.py`

**Done when:** `uv run pytest tests/harness/icons/test_icon_check.py tests/harness/icons/test_icons_command.py -n 2` collects the tests and they fail only because the package and the command do not exist yet.

**Brief:**

Write the tests of IconCheck, RepositoryPages and the command .claude/scripts/docs/icons.py (interface below).

The check is the one acceptance criteria 1 and 4 name: no heading, state or listed item lacks its icon, and no icon is used against the list. plain and same_text prove criterion 2: once the icons and anchors are taken out, the text is unchanged. same runs the criterion-2 comparison on the repository.

Specifications:
- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md (criteria 1 to 3 and 8)
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Build every fixture under tmp_path: a small app.yaml `document-icons` list, document-icons.json, docs/specs pages, and docs/tickets/T9.98/ and T9.99/ folders. For `same`, the tmp root is a git repository with a first commit.

IconCheck:
- It reports a bare heading, a wrong icon (📝 on Events), a heading with no entry, a bare or wrong state, and a listed item link with no kind icon or the wrong one, each with its line number.
- A restyled page has no problem, and level-3 headings are not judged.
- plain removes icons and a-id tags.
- same_text is true for a page and its restyled copy, and false when a word changed.
- An unknown kind raises SEIconPageKindUnknown.

RepositoryPages:
- spec_pages and ticket_pages are sorted, and ticket_pages only includes the IDs given.
- linked_anchors resolves relative links, `../` links and bare #anchors.

IconsCommand: run the command file as a child process with --root and --done.
- restyle then check prints nothing and exits 0.
- check on bare pages lists the problems and exits 1.
- --only tickets leaves docs/specs untouched.
- A ticket folder not in --done is never written.
- same --ref HEAD after restyle prints nothing.
- same after a word is changed names the page and exits 1.
- A link to a heading that gained an icon still resolves after restyle, checked with MarkdownAnchors().anchors_of (criterion 8).
- Running restyle twice changes nothing the second time (TKT-23).

Tests follow AGENT.md, "Tests".

Interface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.

Module bootstrap_harness.tickets.icons.models.icon_entry
- class IconEntry(NamedTuple), fields in this order:
  - name: str: the entry's name in the list, kebab-case ("events").
  - group: str: its group, as the list writes it ("state", ...).
  - icon: str: "📆".
  - words: Tuple[str, ...]: its words, as written.

Package bootstrap_harness.tickets.icons.models.exceptions
- File icon_errors.py, re-exported in a sorted __all__.
- class SEIconError(Exception): base of the family.
- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.
- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.
- class SEIconPageKindUnknown(SEIconError): a page kind other than "spec" or "ticket".

Data file .claude/skills/ticket/templates/document-icons.json
- Shape: {"headings": {"&lt;heading words>": "&lt;entry name>"}, "states": {"&lt;state words>": "&lt;entry name>"}, "kinds": {"&lt;regular expression of an ID>": "&lt;entry name>"}}.
- Every value is an entry name of the list, never an icon.
- kinds keys are full-matched against an ID, and the first in file order wins (e.g. "^T\\d+\\.\\d{2}$": "ticket", "^T\\d+$": "technical-capability", "^UC-F\\d+-\\d+$": "use-case", "^D\\d+$": "decision").

Module bootstrap_harness.tickets.icons.icon_list
- class IconList:
  - APP_CONFIG: ClassVar[Path] = Path("src/hscaffold/conf/app.yaml")
  - SECTION: ClassVar[str] = "document-icons"
  - ALIASES: ClassVar[Path] = Path(".claude/skills/ticket/templates/document-icons.json")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.
  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.
  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.
  - def every_icon(self) -> List[str]
  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the "headings" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.
  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group "state", then the "states" aliases.
  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first "kinds" pattern that full-matches the ID, else None.

Module bootstrap_harness.tickets.icons.page_restyler
- class PageRestyler:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str
- kind is "spec" or "ticket". Any other kind raises SEIconPageKindUnknown.
- Each level-1 or level-2 heading is looked up in this order:
  - the title of a ticket page takes the "ticket" entry;
  - a heading whose first token, without a trailing ":", is an ID takes for_kind;
  - any other heading takes for_heading of its MarkdownHeadingWords words.
- When an entry is found:
  - the heading is written "&lt;#marks> [&lt;existing and added a-id tags>]&lt;icon> &lt;words>";
  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;
  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id="&lt;slug>", `<a id="<slug>"></a>` is written right after the # marks and their space.
- A heading with no entry is left as it is.
- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.
- A "- " bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced ("[📝 UC-F4-10 ...](...)").
- Fenced code blocks, HTML comments and level-3+ headings are never changed.
- restyle(restyle(t)) == restyle(t).

Module bootstrap_harness.tickets.icons.icon_check
- class IconCheck:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def problems(self, text: str, kind: str) -> List[str]
  - def plain(self, text: str) -> str
  - def same_text(self, before: str, after: str) -> bool
- problems returns "line &lt;n>: &lt;what>: &lt;line>" for:
  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);
  - each such heading with no entry ("no entry of the list for the heading words &lt;words>");
  - each state value without its icon or with another;
  - each listed item link without its kind icon or with another.
  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.
- plain returns the text with every icon of every_icon() and the one space after it removed, and every &lt;a id="...">&lt;/a> tag removed.
- same_text is plain(before) == plain(after).

Module bootstrap_harness.tickets.icons.repository_pages
- class RepositoryPages:
  - SPECS: ClassVar[str] = "docs/specs"
  - TICKETS: ClassVar[str] = "docs/tickets"
  - DOCUMENTS: ClassVar[Tuple[str, ...]] = ("TICKET.md", "PLAN.md", "PROGRESS.md", "EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.
  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/&lt;ID>/ for each ID in done, sorted.
  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with "#anchor", the anchors asked. Relative links are resolved, and a bare "#anchor" targets its own page.

Module bootstrap_harness.tickets.icons.commands.icons_command
- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.
- def handle(self, argv: List[str]) -> int
- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.
- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints "restyled &lt;n> page(s)". Exit 0.
- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints "&lt;path relative to root>: &lt;problem>" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.
- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints "&lt;relative path>: its text changed beyond icons and anchors" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.
- Pages: spec pages are of kind "spec". Ticket pages are of kind "ticket", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.
- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.
- --root defaults to the repository root.
- An SEIconError is printed as one line, with exit 1.

### <a id="k04"></a>K04: Tests: TICKET.md checked by heading words, with the list's statuses

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/harness/check_ticket/test_check_ticket_icons.py`
- `tests/harness/check_ticket/helpers.py`
- `tests/harness/check_ticket/test_check_ticket.py`

**Done when:** `uv run pytest tests/harness/check_ticket -n 2` collects the tests, and the new ones fail only on the behaviour TicketChecker does not have yet.

**Brief:**

Write the tests of TicketChecker (`check_ticket.py`, TKT-2) once it reads a ticket's headings by their words. A TICKET.md written from the restyled template passes, and so does a TICKET.md of an open ticket written before the icons (D47).

Specifications:
- REQ-T07-09 (criteria 1, 2 and 9, and the state icons of the list): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Put the new tests in tests/harness/check_ticket/test_check_ticket_icons.py. Cover these cases:
- A ticket with "# 🎫 T9.99: Title", every heading with an icon ("## 🛣️ Roadmap", "## 🔭 What it delivers", ...) and **Status:** 📋 Planned passes.
- A ticket with the same headings and no icons, and **Status:** 🟡 Planned or 🔵 In progress, still passes.
- 🔄 In progress and ✅ Done pass.
- An unknown status is still refused.
- Missing, unknown and out-of-order headings are still reported, named by their words.
- The Roadmap, Technical pages, Screens and Budgets touched, and Acceptance criteria checks still run under headings that carry an icon. For example, a broken criterion under "## ☑️ Acceptance criteria" is still reported.

Update helpers.py and test_check_ticket.py only where an existing assertion pins the old status set or a heading text. Keep every existing behaviour test.

Interface (the tests and the code meet on it): Module bootstrap_harness.tickets.ticket_checker (changed): class TicketChecker keeps its constructor `__init__(self, root: Path, logger: Optional[Logger] = None)` and `check_ticket(self, ticket_id: str) -> List[str]`, whose problems are each prefixed with "docs/tickets/&lt;ID>/TICKET.md: ".

Statuses:
- STATUSES: ClassVar[Tuple[str, ...]] = ("📋 Planned", "🔄 In progress", "✅ Done").
- OLD_STATUSES: ClassVar[Tuple[str, ...]] = ("🟡 Planned", "🔵 In progress"). They are accepted and never refused (D47).
- The unknown-status message lists STATUSES.

Headings:
- HEADINGS and OPTIONAL_HEADING stay words only ("Roadmap", "What it delivers", ..., "Assumptions").
- Each "## " heading is compared by MarkdownHeadingWords().words(heading) (bootstrap_harness.markdown.markdown_heading_words), so "## 🛣️ Roadmap" and "## Roadmap" both pass.
- The missing, unknown and out-of-order messages name the words.
- The section bodies are keyed by heading words before the Roadmap, technical, touched, front-end (TicketScreens.check_front_end) and criteria checks read them.

Title: the first line may be "# &lt;ID>: &lt;title>", "# &lt;icon> &lt;ID>: &lt;title>" or carry an &lt;a id> tag before them. Any other first line keeps the message "the first line must be '# &lt;ID>: &lt;title>': ...".

Raises nothing new.

### <a id="k05"></a>K05: Tests: PROGRESS.md events written under 📆 Events, the old 📝 Events still found

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/harness/progress/records/test_progress_events.py`
- `tests/harness/progress/records/test_progress_timings_file.py`

**Done when:** `uv run pytest tests/harness/progress/records -n 2` collects the tests, and the changed ones fail only on the behaviour EventsLog and the timings writer do not have yet.

**Brief:**

Update the tests of EventsLog (`progress.py event` and `review`, TKT-10) and of the timings file for the icon list. Events take 📆, because 📝 means a use case in the list (criterion 4 of the ticket). A PROGRESS.md of an open ticket written with "## 📝 Events" must keep receiving its rows under that heading, never under a second section (D47).

Specifications:
- REQ-T07-09 (the ticket document sections: 📆 Events, ⏱️ Timings, 🔜 Follow-ups): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

The folder tests/harness/progress/records is at the five-file limit, so add no file: change the two files listed.

Cover these cases:
- A new PROGRESS.md starts with "# 🎫 &lt;ID>: Progress" and gets "## 📆 Events".
- Rows added to a page holding "## 📝 Events" go under it, with no second Events heading and the heading unchanged.
- A page holding "## Events" without an icon is treated the same way.
- The section is placed before "## 🔜 Follow-ups", "&lt;!-- timings -->" or "## ⏱️ Timings", and before "## Follow-ups" without its icon too.
- Adding the same rows twice changes nothing.
- The timings writer starts a new file with "# 🎫 &lt;ID>: Progress".

Replace the existing assertions on "## 📝 Events" for new pages with "## 📆 Events".

Interface (the tests and the code meet on it): Module bootstrap_harness.reports.progress.events.events_log (changed): class EventsLog keeps its constructor and public methods.
- HEADING: ClassVar[str] = "## 📆 Events"
- WORDS: ClassVar[str] = "Events"
- AFTER_EVENTS: ClassVar[Tuple[str, ...]] = ("Follow-ups", "Timings"): the words of the ## headings the section goes before, matched with MarkdownHeadingWords (bootstrap_harness.markdown.markdown_heading_words).
- TIMINGS_MARKER: ClassVar[str] = "&lt;!-- timings -->": the section also goes before this line.
- An existing level-2 heading whose words are "Events", with any leading icon or none (the "## 📝 Events" of a page written before), is found with MarkdownHeadingWords().find(lines, 2, WORDS), and the rows are appended to its table. It is never renamed nor doubled.
- When there is none, HEADING is written.
- A PROGRESS.md made from nothing starts "# 🎫 &lt;ID>: Progress\n".

Module bootstrap_harness.reports.progress.timings.timings_writer (changed): a PROGRESS.md made from nothing starts "# 🎫 &lt;ID>: Progress\n". The "## ⏱️ Timings" heading is unchanged.

Raises nothing new.

### <a id="k06"></a>K06: Tests: PLAN.md headings take the list's icons, a view written before is not out of date

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/harness/plan/test_plan_icons.py`
- `tests/harness/plan/test_plan_page.py`

**Done when:** `uv run pytest tests/harness/plan -n 2` collects the tests, and the new ones fail only on the behaviour the plan rendering does not have yet.

**Brief:**

Write the tests of the plan rendering once its headings take the list's icons (TKT-3, criterion 5 of the ticket):
- PlanView writes 🌊 Waves, 🕸️ Dependency graph and 🔧 Tasks.
- PlanWriter writes 🎫 on the title, and 📑 Summary, 🧐 Assumptions and 🕸️ Task graph.
- Both read a TICKET.md title and its Assumptions with or without an icon.
- PlanPage.same_view and `plan.py check` must not call the view of a plan written before the icons out of date (D47), since open tickets are running with such plans.

Specifications:
- REQ-T07-09 (the ticket document sections: 🕸️ Dependency graph and task graph, 🌊 Wave, 🔧 Task, 📑 Summary, 🧐 Assumptions, 🎫 Ticket): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Put the new tests in tests/harness/plan/test_plan_icons.py. Cover these cases:
- render_view headings.
- Task headings `### <a id="k01"></a>K01: ...` are unchanged.
- OLD_WAVES and TASK_GRAPH match with and without an icon.
- PlanWriter output headings and title.
- PlanWriter reads "# 🎫 T9.99: Title" and "# T9.99: Title", and "## 🧐 Assumptions" and "## Assumptions", from a TICKET.md.
- same_view is true for a page whose headings lack the icons the new view writes, and false when a task line differs.
- `python3 .claude/scripts/tickets/plan.py check --ticket <ID>`, run as a child process on a tmp repository, prints nothing for a plan whose view has the old plain headings.

In test_plan_page.py, change only the assertions that pin the old plain headings.

Interface (the tests and the code meet on it): Module bootstrap_harness.plans.rendering.plan_view (changed): PlanView.render_view(self, graph: List[JsonTypes.Object]) -> str writes "## 🌊 Waves", "## 🕸️ Dependency graph" and "## 🔧 Tasks".
- Task headings stay `### <a id="k01"></a>K01: <title>`.
- AGENT_ICONS, START and END are unchanged.

Module bootstrap_harness.plans.rendering.plan_page (changed): class PlanPage keeps its constructor and `render(self, text: str) -> str`.
- OLD_WAVES matches "## Waves" with or without a leading icon.
- TASK_GRAPH matches "## Task graph" with or without a leading icon.
- New: def same_view(self, text: str, rendered: str) -> bool. It is True when the two texts are equal once each heading line (# to ######) is reduced to its # marks, a space and MarkdownHeadingWords().words(line) (bootstrap_harness.markdown.markdown_heading_words). So a page whose headings differ from the rendered view only by their icons or anchor tags is not out of date. Raises nothing.

Module bootstrap_harness.plans.rendering.plan_writer (changed): class PlanWriter.
- It writes "# 🎫 &lt;ID>: &lt;title>", then "## 📑 Summary", "## 🧐 Assumptions" and "## 🕸️ Task graph". The **Plan:** line is unchanged.
- TITLE reads "# &lt;ID>: &lt;title>" of TICKET.md with or without a leading icon or anchor tag.
- ASSUMPTIONS reads the ## Assumptions section with or without a leading icon.

Module bootstrap_harness.plans.commands.plan_command (changed): `plan.py check --ticket <ID>` reports "the readable view is out of date" only when not PlanPage().same_view(text, rendered).

### <a id="k07"></a>K07: Tests: the efficiency readers find a section by its words

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/harness/efficiency/parsing/test_icon_sections.py`

**Done when:** `uv run pytest tests/harness/efficiency/parsing -n 2` collects the tests, and they fail only on the behaviour the readers do not have yet.

**Brief:**

Write the tests of the efficiency report's readers once they find a section of PROGRESS.md or REVIEW.md by its words. After the restyle, merged tickets' PROGRESS.md files say "## 📆 Events" and open ones still say "## 📝 Events". `efficiency.py collect` must count the same events as before (criterion 6 of the ticket, D47).

Specifications:
- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

tests/harness/efficiency is at the five-file limit, so the new file goes in the sub-folder tests/harness/efficiency/parsing/.

Cover these cases:
- ProgressText.section finds "## 📆 Events", "## 📝 Events" and "## Events" when asked for "Events" or "📝 Events".
- It also finds "## 🔜 Follow-ups" and "## Follow-ups".
- EventReader.events returns the same rows under each heading.
- The follow-ups are counted under either heading.
- DocumentReader counts the bullets of "## 🧐 Assumptions accepted" and of "## Assumptions accepted".
- An absent section gives an empty body.

Write one TestIconSections class.

Interface (the tests and the code meet on it): Module bootstrap_harness.reports.efficiency.parsing.progress_text (changed): ProgressText.section(self, text: str, heading: str) -> str returns the body of the first ## or ### section whose heading words start with the words of `heading`.
- The words of both sides come from MarkdownHeadingWords().words (bootstrap_harness.markdown.markdown_heading_words), with leading icons and &lt;a id> tags removed.
- It returns "" when there is no such section.

Module bootstrap_harness.reports.efficiency.parsing.event_reader (changed): EventReader.events(self, text: str) -> List[Dict[str, str]] reads the section "Events", and the follow-ups are read from the section "Follow-ups". Both headings are found with or without an icon.

Module bootstrap_harness.reports.efficiency.parsing.document_reader (changed): the bullets of "Assumptions accepted" are counted under a heading with or without an icon. Its public method signatures are unchanged.

Raises nothing new.

### <a id="k08"></a>K08: Tests: the bootstrap harness's ticket templates carry the list's icons

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/harness/icons/test_ticket_templates.py`

**Done when:** `uv run pytest tests/harness/icons/test_ticket_templates.py -n 2` collects the tests, and they fail only because the package or the restyled templates do not exist yet.

**Brief:**

Write the test of acceptance criterion 5: the bootstrap harness's ticket templates give a new ticket's documents the icons of the list. For each template in .claude/skills/ticket/templates/:
- Templates: TICKET.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md. DRAFT_PULL_REQUEST.md is a pull request body, not a ticket document, and is left out.
- Run IconCheck(IconList(&lt;repository root>)).problems(text, "ticket") on the template with its HTML comments removed, and assert that there are none. This reads the real list of src/hscaffold/conf/app.yaml and the real document-icons.json.
- Assert that the TICKET.md template's status line is "**Status:** 📋 Planned".
- Assert that no ## heading of the four templates starts with an icon of the list that means something else: no 📝 Events and no 📝 Assumptions, 🔗 Evidence, ⚙️ How it works or 🧱 Files and lines changed.
- Write a parametrised test per template, so that a template added to the list later is covered by adding its name.

Specifications:
- REQ-T07-09 (criteria 1 to 3, and the ticket document sections of the list): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- T7 Templates and managed files: docs/specs/03-technical/t07-templates-and-managed-files/README.md

Write one TestTicketTemplates class.

Interface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.

Module bootstrap_harness.tickets.icons.models.icon_entry
- class IconEntry(NamedTuple), fields in this order:
  - name: str: the entry's name in the list, kebab-case ("events").
  - group: str: its group, as the list writes it ("state", ...).
  - icon: str: "📆".
  - words: Tuple[str, ...]: its words, as written.

Package bootstrap_harness.tickets.icons.models.exceptions
- File icon_errors.py, re-exported in a sorted __all__.
- class SEIconError(Exception): base of the family.
- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.
- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.
- class SEIconPageKindUnknown(SEIconError): a page kind other than "spec" or "ticket".

Data file .claude/skills/ticket/templates/document-icons.json
- Shape: {"headings": {"&lt;heading words>": "&lt;entry name>"}, "states": {"&lt;state words>": "&lt;entry name>"}, "kinds": {"&lt;regular expression of an ID>": "&lt;entry name>"}}.
- Every value is an entry name of the list, never an icon.
- kinds keys are full-matched against an ID, and the first in file order wins (e.g. "^T\\d+\\.\\d{2}$": "ticket", "^T\\d+$": "technical-capability", "^UC-F\\d+-\\d+$": "use-case", "^D\\d+$": "decision").

Module bootstrap_harness.tickets.icons.icon_list
- class IconList:
  - APP_CONFIG: ClassVar[Path] = Path("src/hscaffold/conf/app.yaml")
  - SECTION: ClassVar[str] = "document-icons"
  - ALIASES: ClassVar[Path] = Path(".claude/skills/ticket/templates/document-icons.json")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.
  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.
  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.
  - def every_icon(self) -> List[str]
  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the "headings" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.
  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group "state", then the "states" aliases.
  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first "kinds" pattern that full-matches the ID, else None.

Module bootstrap_harness.tickets.icons.page_restyler
- class PageRestyler:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str
- kind is "spec" or "ticket". Any other kind raises SEIconPageKindUnknown.
- Each level-1 or level-2 heading is looked up in this order:
  - the title of a ticket page takes the "ticket" entry;
  - a heading whose first token, without a trailing ":", is an ID takes for_kind;
  - any other heading takes for_heading of its MarkdownHeadingWords words.
- When an entry is found:
  - the heading is written "&lt;#marks> [&lt;existing and added a-id tags>]&lt;icon> &lt;words>";
  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;
  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id="&lt;slug>", `<a id="<slug>"></a>` is written right after the # marks and their space.
- A heading with no entry is left as it is.
- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.
- A "- " bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced ("[📝 UC-F4-10 ...](...)").
- Fenced code blocks, HTML comments and level-3+ headings are never changed.
- restyle(restyle(t)) == restyle(t).

Module bootstrap_harness.tickets.icons.icon_check
- class IconCheck:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def problems(self, text: str, kind: str) -> List[str]
  - def plain(self, text: str) -> str
  - def same_text(self, before: str, after: str) -> bool
- problems returns "line &lt;n>: &lt;what>: &lt;line>" for:
  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);
  - each such heading with no entry ("no entry of the list for the heading words &lt;words>");
  - each state value without its icon or with another;
  - each listed item link without its kind icon or with another.
  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.
- plain returns the text with every icon of every_icon() and the one space after it removed, and every &lt;a id="...">&lt;/a> tag removed.
- same_text is plain(before) == plain(after).

Module bootstrap_harness.tickets.icons.repository_pages
- class RepositoryPages:
  - SPECS: ClassVar[str] = "docs/specs"
  - TICKETS: ClassVar[str] = "docs/tickets"
  - DOCUMENTS: ClassVar[Tuple[str, ...]] = ("TICKET.md", "PLAN.md", "PROGRESS.md", "EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.
  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/&lt;ID>/ for each ID in done, sorted.
  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with "#anchor", the anchors asked. Relative links are resolved, and a bare "#anchor" targets its own page.

Module bootstrap_harness.tickets.icons.commands.icons_command
- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.
- def handle(self, argv: List[str]) -> int
- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.
- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints "restyled &lt;n> page(s)". Exit 0.
- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints "&lt;path relative to root>: &lt;problem>" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.
- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints "&lt;relative path>: its text changed beyond icons and anchors" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.
- Pages: spec pages are of kind "spec". Ticket pages are of kind "ticket", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.
- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.
- --root defaults to the repository root.
- An SEIconError is printed as one line, with exit 1.

### <a id="k09"></a>K09: MarkdownHeadingWords: a heading read by its words

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py`

**Done when:** `uv run pytest tests/harness/markdown -n 2` passes, and `uv run ruff check .claude/scripts/bootstrap_harness/markdown` and `uv run ruff format --check .claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py` print no error.

**Brief:**

Create the class MarkdownHeadingWords of the bootstrap harness (interface below), so that K01's tests pass. It mirrors, for the harness, the engine's DocumentHeading.words of T5.30 (hscaffold.module.document.heading.heading), without importing it: the harness uses the standard library only.

Specifications:
- REQ-T07-09, criteria 8 and 9 (a heading matched by its words, so that adding an icon breaks nothing): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Write it to AGENT.md's "Harness code" rules and to the neighbouring markdown_anchors.py:
- no module docstring;
- a Google docstring on the class and every method;
- ClassVar constants;
- a silent class with a Notes bullet saying it runs for every heading.

Detect icons without hard-coding the list: a leading run of characters whose unicodedata category is So or Sk, plus U+FE0F, U+200D and the keycap U+20E3, followed by one space.

Interface (the tests and the code meet on it): Module bootstrap_harness.markdown.markdown_heading_words (.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py), standard library only.

class MarkdownHeadingWords: silent like MarkdownAnchors, no constructor arguments, no logger.
- HEADING: ClassVar[re.Pattern[str]]: a heading line, r"^(#{1,6}) (.*)$".
- ANCHOR: ClassVar[re.Pattern[str]]: an `<a id="..."></a>` tag.
- def words(self, heading: str) -> str: the heading, given as a line or as its text, without its # marks, its &lt;a id> tags and its leading icons, stripped. Icons are emoji with their U+FE0F variation selector and zero-width joiners. Examples:
  - "## &lt;a id=\"x\">&lt;/a>📆 Events" -> "Events"
  - "⚙️ How it works" -> "How it works"
  - "Events" -> "Events"
  - "### &lt;a id=\"k01\">&lt;/a>K01: Title" -> "K01: Title"
- def icon(self, heading: str) -> str: its leading icon after the # marks and the anchor tags, or "" when it has none. "## 🕸️ Task graph" -> "🕸️".
- def level(self, line: str) -> int: the number of # marks of a heading line, or 0 for a line that is no heading.
- def same(self, left: str, right: str) -> bool: words(left) == words(right), case-sensitive.
- def find(self, lines: Sequence[str], level: int, words: str) -> Optional[int]: the index of the first line that is a heading of exactly that level with those words, or None.

Raises nothing.

### <a id="k10"></a>K10: The icon list of the bootstrap harness: entries, aliases and their exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/icons/__init__.py`
- `.claude/scripts/bootstrap_harness/tickets/icons/icon_list.py`
- `.claude/scripts/bootstrap_harness/tickets/icons/models/__init__.py`
- `.claude/scripts/bootstrap_harness/tickets/icons/models/icon_entry.py`
- `.claude/scripts/bootstrap_harness/tickets/icons/models/exceptions/__init__.py`
- `.claude/scripts/bootstrap_harness/tickets/icons/models/exceptions/icon_errors.py`
- `.claude/skills/ticket/templates/document-icons.json`

**Done when:** `uv run pytest tests/harness/icons/test_icon_list.py -n 2` passes, and `uv run ruff check .claude/scripts/bootstrap_harness/tickets/icons` prints no error.

**Brief:**

Create the package bootstrap_harness.tickets.icons with IconEntry, the SEIcon* exceptions and IconList, and the alias file document-icons.json (interface below), so that the IconList tests of K02 (tests/harness/icons/test_icon_list.py) pass.

IconList reads the one list the engine reads, the `document-icons` section of src/hscaffold/conf/app.yaml from T5.30, with yaml. It writes no icon of its own (criterion 5 of REQ-T07-09). The JSON holds only names of entries of the list:
- the heading words of this repository's pages that the list's words do not hold, such as "What it delivers" (🔭), "Technical pages it builds on" (🏗️), "Assumptions" (🧐), "Events" (📆), "Evidence" (🧾), "Look at first" (🔦), "Follow-ups" (🔜), "Dependency graph" and "Task graph" (🕸️), "Files and lines changed" (📁), "How to test it" (🧪);
- the state words, such as "In progress" (running) and "Planned" (planned);
- the ID patterns of every kind: UC, BR, FL, E, S, REQ, IF, D, Q, F, T&lt;n>, T&lt;n>.&lt;nn>, NFR, P&lt;n>, E&lt;n>.&lt;n>, S&lt;n> and the others the specifications use.

Read each entry name from app.yaml. Seed the headings with those of the ticket templates in .claude/skills/ticket/templates/ and of the TKT-1 documents (the run tasks add the rest). Never write an icon in the JSON or in Python.

Specifications:
- REQ-T07-09 and its icon list: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- T7: docs/specs/03-technical/t07-templates-and-managed-files/README.md

Write the code to AGENT.md's "Harness code" rules (TKT-33):
- standard library and yaml only;
- data holders as NamedTuple;
- exceptions in models/exceptions/icon_errors.py with a sorted __all__;
- the logger as the last argument, logging lazily, an ERROR log before each raise;
- open files with encoding="utf-8".

The folder .claude/scripts/bootstrap_harness/tickets/ has four Python files, so add none there: everything goes in icons/.

Interface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.

Module bootstrap_harness.tickets.icons.models.icon_entry
- class IconEntry(NamedTuple), fields in this order:
  - name: str: the entry's name in the list, kebab-case ("events").
  - group: str: its group, as the list writes it ("state", ...).
  - icon: str: "📆".
  - words: Tuple[str, ...]: its words, as written.

Package bootstrap_harness.tickets.icons.models.exceptions
- File icon_errors.py, re-exported in a sorted __all__.
- class SEIconError(Exception): base of the family.
- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.
- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.
- class SEIconPageKindUnknown(SEIconError): a page kind other than "spec" or "ticket".

Data file .claude/skills/ticket/templates/document-icons.json
- Shape: {"headings": {"&lt;heading words>": "&lt;entry name>"}, "states": {"&lt;state words>": "&lt;entry name>"}, "kinds": {"&lt;regular expression of an ID>": "&lt;entry name>"}}.
- Every value is an entry name of the list, never an icon.
- kinds keys are full-matched against an ID, and the first in file order wins (e.g. "^T\\d+\\.\\d{2}$": "ticket", "^T\\d+$": "technical-capability", "^UC-F\\d+-\\d+$": "use-case", "^D\\d+$": "decision").

Module bootstrap_harness.tickets.icons.icon_list
- class IconList:
  - APP_CONFIG: ClassVar[Path] = Path("src/hscaffold/conf/app.yaml")
  - SECTION: ClassVar[str] = "document-icons"
  - ALIASES: ClassVar[Path] = Path(".claude/skills/ticket/templates/document-icons.json")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.
  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.
  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.
  - def every_icon(self) -> List[str]
  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the "headings" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.
  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group "state", then the "states" aliases.
  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first "kinds" pattern that full-matches the ID, else None.

Module bootstrap_harness.tickets.icons.page_restyler
- class PageRestyler:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str
- kind is "spec" or "ticket". Any other kind raises SEIconPageKindUnknown.
- Each level-1 or level-2 heading is looked up in this order:
  - the title of a ticket page takes the "ticket" entry;
  - a heading whose first token, without a trailing ":", is an ID takes for_kind;
  - any other heading takes for_heading of its MarkdownHeadingWords words.
- When an entry is found:
  - the heading is written "&lt;#marks> [&lt;existing and added a-id tags>]&lt;icon> &lt;words>";
  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;
  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id="&lt;slug>", `<a id="<slug>"></a>` is written right after the # marks and their space.
- A heading with no entry is left as it is.
- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.
- A "- " bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced ("[📝 UC-F4-10 ...](...)").
- Fenced code blocks, HTML comments and level-3+ headings are never changed.
- restyle(restyle(t)) == restyle(t).

Module bootstrap_harness.tickets.icons.icon_check
- class IconCheck:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def problems(self, text: str, kind: str) -> List[str]
  - def plain(self, text: str) -> str
  - def same_text(self, before: str, after: str) -> bool
- problems returns "line &lt;n>: &lt;what>: &lt;line>" for:
  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);
  - each such heading with no entry ("no entry of the list for the heading words &lt;words>");
  - each state value without its icon or with another;
  - each listed item link without its kind icon or with another.
  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.
- plain returns the text with every icon of every_icon() and the one space after it removed, and every &lt;a id="...">&lt;/a> tag removed.
- same_text is plain(before) == plain(after).

Module bootstrap_harness.tickets.icons.repository_pages
- class RepositoryPages:
  - SPECS: ClassVar[str] = "docs/specs"
  - TICKETS: ClassVar[str] = "docs/tickets"
  - DOCUMENTS: ClassVar[Tuple[str, ...]] = ("TICKET.md", "PLAN.md", "PROGRESS.md", "EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.
  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/&lt;ID>/ for each ID in done, sorted.
  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with "#anchor", the anchors asked. Relative links are resolved, and a bare "#anchor" targets its own page.

Module bootstrap_harness.tickets.icons.commands.icons_command
- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.
- def handle(self, argv: List[str]) -> int
- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.
- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints "restyled &lt;n> page(s)". Exit 0.
- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints "&lt;path relative to root>: &lt;problem>" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.
- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints "&lt;relative path>: its text changed beyond icons and anchors" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.
- Pages: spec pages are of kind "spec". Ticket pages are of kind "ticket", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.
- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.
- --root defaults to the repository root.
- An SEIconError is printed as one line, with exit 1.

### <a id="k11"></a>K11: PageRestyler and IconCheck: restyle a page and check it against the list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K03](#k03), [K09](#k09), [K10](#k10) | [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/icons/page_restyler.py`
- `.claude/scripts/bootstrap_harness/tickets/icons/icon_check.py`

**Done when:** `uv run pytest tests/harness/icons/test_page_restyler.py tests/harness/icons/test_icon_check.py -n 2` passes for the PageRestyler and IconCheck tests, and `uv run ruff check .claude/scripts/bootstrap_harness/tickets/icons` prints no error.

**Brief:**

Create PageRestyler and IconCheck (interface below) on IconList (K10), MarkdownHeadingWords (K09) and MarkdownAnchors (bootstrap_harness.markdown.markdown_anchors), so that tests/harness/icons/test_page_restyler.py (K02) and the IconCheck tests of tests/harness/icons/test_icon_check.py (K03) pass.

The restyler changes only icons and anchors:
- titles and ## headings (level 3 and deeper are left as they are);
- the state values of **Status:**, **Plan:** and **Push:**;
- the kind icon of a listed item link.

The words, the IDs and the link targets never change (criterion 2). A heading linked by its words-only anchor gets an `<a id>` tag, so every link still resolves (criteria 3 and 8). An icon of the list used with another meaning is replaced (criterion 4, e.g. 📝 on Events becomes 📆). Fenced code and HTML comments are never touched. Both classes share one way to find a heading's entry, so put it in IconCheck's use of PageRestyler, or give IconCheck a PageRestyler. Never write two copies of the rule.

Specifications:
- REQ-T07-09 (criteria 1, 2, 3 and 8, and the icon list): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Write the code to AGENT.md's "Harness code" rules (TKT-33):
- no icon literal in Python (every icon comes from IconList);
- ClassVar regexes;
- a Google docstring on everything;
- lazy logs, with an ERROR log before each raise.

Interface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.

Module bootstrap_harness.tickets.icons.models.icon_entry
- class IconEntry(NamedTuple), fields in this order:
  - name: str: the entry's name in the list, kebab-case ("events").
  - group: str: its group, as the list writes it ("state", ...).
  - icon: str: "📆".
  - words: Tuple[str, ...]: its words, as written.

Package bootstrap_harness.tickets.icons.models.exceptions
- File icon_errors.py, re-exported in a sorted __all__.
- class SEIconError(Exception): base of the family.
- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.
- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.
- class SEIconPageKindUnknown(SEIconError): a page kind other than "spec" or "ticket".

Data file .claude/skills/ticket/templates/document-icons.json
- Shape: {"headings": {"&lt;heading words>": "&lt;entry name>"}, "states": {"&lt;state words>": "&lt;entry name>"}, "kinds": {"&lt;regular expression of an ID>": "&lt;entry name>"}}.
- Every value is an entry name of the list, never an icon.
- kinds keys are full-matched against an ID, and the first in file order wins (e.g. "^T\\d+\\.\\d{2}$": "ticket", "^T\\d+$": "technical-capability", "^UC-F\\d+-\\d+$": "use-case", "^D\\d+$": "decision").

Module bootstrap_harness.tickets.icons.icon_list
- class IconList:
  - APP_CONFIG: ClassVar[Path] = Path("src/hscaffold/conf/app.yaml")
  - SECTION: ClassVar[str] = "document-icons"
  - ALIASES: ClassVar[Path] = Path(".claude/skills/ticket/templates/document-icons.json")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.
  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.
  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.
  - def every_icon(self) -> List[str]
  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the "headings" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.
  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group "state", then the "states" aliases.
  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first "kinds" pattern that full-matches the ID, else None.

Module bootstrap_harness.tickets.icons.page_restyler
- class PageRestyler:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str
- kind is "spec" or "ticket". Any other kind raises SEIconPageKindUnknown.
- Each level-1 or level-2 heading is looked up in this order:
  - the title of a ticket page takes the "ticket" entry;
  - a heading whose first token, without a trailing ":", is an ID takes for_kind;
  - any other heading takes for_heading of its MarkdownHeadingWords words.
- When an entry is found:
  - the heading is written "&lt;#marks> [&lt;existing and added a-id tags>]&lt;icon> &lt;words>";
  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;
  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id="&lt;slug>", `<a id="<slug>"></a>` is written right after the # marks and their space.
- A heading with no entry is left as it is.
- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.
- A "- " bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced ("[📝 UC-F4-10 ...](...)").
- Fenced code blocks, HTML comments and level-3+ headings are never changed.
- restyle(restyle(t)) == restyle(t).

Module bootstrap_harness.tickets.icons.icon_check
- class IconCheck:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def problems(self, text: str, kind: str) -> List[str]
  - def plain(self, text: str) -> str
  - def same_text(self, before: str, after: str) -> bool
- problems returns "line &lt;n>: &lt;what>: &lt;line>" for:
  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);
  - each such heading with no entry ("no entry of the list for the heading words &lt;words>");
  - each state value without its icon or with another;
  - each listed item link without its kind icon or with another.
  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.
- plain returns the text with every icon of every_icon() and the one space after it removed, and every &lt;a id="...">&lt;/a> tag removed.
- same_text is plain(before) == plain(after).

Module bootstrap_harness.tickets.icons.repository_pages
- class RepositoryPages:
  - SPECS: ClassVar[str] = "docs/specs"
  - TICKETS: ClassVar[str] = "docs/tickets"
  - DOCUMENTS: ClassVar[Tuple[str, ...]] = ("TICKET.md", "PLAN.md", "PROGRESS.md", "EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.
  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/&lt;ID>/ for each ID in done, sorted.
  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with "#anchor", the anchors asked. Relative links are resolved, and a bare "#anchor" targets its own page.

Module bootstrap_harness.tickets.icons.commands.icons_command
- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.
- def handle(self, argv: List[str]) -> int
- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.
- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints "restyled &lt;n> page(s)". Exit 0.
- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints "&lt;path relative to root>: &lt;problem>" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.
- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints "&lt;relative path>: its text changed beyond icons and anchors" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.
- Pages: spec pages are of kind "spec". Ticket pages are of kind "ticket", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.
- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.
- --root defaults to the repository root.
- An SEIconError is printed as one line, with exit 1.

### <a id="k13"></a>K13: TicketChecker reads headings by their words and knows the list's statuses

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K17](#k17), [K20](#k20), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/ticket_checker.py`

**Done when:** `uv run pytest tests/harness/check_ticket -n 2` passes, and `python3 .claude/skills/ticket/scripts/check_ticket.py T5.30` prints nothing.

**Brief:**

Change TicketChecker (`check_ticket.py`, TKT-2) as the interface below says, so that tests/harness/check_ticket (K04) passes. A TICKET.md from the restyled template passes, and a TICKET.md of an open ticket written before the icons passes as before (D47).

Specifications:
- REQ-T07-09 (state icons: 📋 planned, 🔄 under way, ✅ finished): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Use MarkdownHeadingWords of bootstrap_harness.markdown.markdown_heading_words (K09) and build a body dictionary keyed by words. Do not change MarkdownSectionParser, which other checks use. Keep every other check and message as it is. Follow AGENT.md's "Harness code" rules, and update the class docstring's Attributes with OLD_STATUSES.

Interface (the tests and the code meet on it): Module bootstrap_harness.tickets.ticket_checker (changed): class TicketChecker keeps its constructor `__init__(self, root: Path, logger: Optional[Logger] = None)` and `check_ticket(self, ticket_id: str) -> List[str]`, whose problems are each prefixed with "docs/tickets/&lt;ID>/TICKET.md: ".

Statuses:
- STATUSES: ClassVar[Tuple[str, ...]] = ("📋 Planned", "🔄 In progress", "✅ Done").
- OLD_STATUSES: ClassVar[Tuple[str, ...]] = ("🟡 Planned", "🔵 In progress"). They are accepted and never refused (D47).
- The unknown-status message lists STATUSES.

Headings:
- HEADINGS and OPTIONAL_HEADING stay words only ("Roadmap", "What it delivers", ..., "Assumptions").
- Each "## " heading is compared by MarkdownHeadingWords().words(heading) (bootstrap_harness.markdown.markdown_heading_words), so "## 🛣️ Roadmap" and "## Roadmap" both pass.
- The missing, unknown and out-of-order messages name the words.
- The section bodies are keyed by heading words before the Roadmap, technical, touched, front-end (TicketScreens.check_front_end) and criteria checks read them.

Title: the first line may be "# &lt;ID>: &lt;title>", "# &lt;icon> &lt;ID>: &lt;title>" or carry an &lt;a id> tag before them. Any other first line keeps the message "the first line must be '# &lt;ID>: &lt;title>': ...".

Raises nothing new.

### <a id="k14"></a>K14: EventsLog writes 📆 Events and finds the old 📝 Events by its words

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K09](#k09) | [K20](#k20), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/reports/progress/events/events_log.py`
- `.claude/scripts/bootstrap_harness/reports/progress/timings/timings_writer.py`

**Done when:** `uv run pytest tests/harness/progress -n 2` passes, and `uv run ruff check .claude/scripts/bootstrap_harness/reports/progress` prints no error.

**Brief:**

Change EventsLog and the timings writer as the interface below says, so that tests/harness/progress/records (K05) passes.

Events take 📆, because 📝 means a use case in the list (criterion 4 of the ticket). An open ticket's PROGRESS.md written with "## 📝 Events" keeps receiving its rows under that heading, with no second section (D47). A new PROGRESS.md starts with the ticket icon. Use MarkdownHeadingWords of bootstrap_harness.markdown.markdown_heading_words (K09).

Specifications:
- REQ-T07-09 (ticket document sections 📆 Events, ⏱️ Timings, 🔜 Follow-ups, and 🎫 Ticket): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Also update the docstrings of these two files that say "📝 Events" to "📆 Events". Follow AGENT.md's "Harness code" rules. The class docstring Attributes list WORDS and TIMINGS_MARKER.

Interface (the tests and the code meet on it): Module bootstrap_harness.reports.progress.events.events_log (changed): class EventsLog keeps its constructor and public methods.
- HEADING: ClassVar[str] = "## 📆 Events"
- WORDS: ClassVar[str] = "Events"
- AFTER_EVENTS: ClassVar[Tuple[str, ...]] = ("Follow-ups", "Timings"): the words of the ## headings the section goes before, matched with MarkdownHeadingWords (bootstrap_harness.markdown.markdown_heading_words).
- TIMINGS_MARKER: ClassVar[str] = "&lt;!-- timings -->": the section also goes before this line.
- An existing level-2 heading whose words are "Events", with any leading icon or none (the "## 📝 Events" of a page written before), is found with MarkdownHeadingWords().find(lines, 2, WORDS), and the rows are appended to its table. It is never renamed nor doubled.
- When there is none, HEADING is written.
- A PROGRESS.md made from nothing starts "# 🎫 &lt;ID>: Progress\n".

Module bootstrap_harness.reports.progress.timings.timings_writer (changed): a PROGRESS.md made from nothing starts "# 🎫 &lt;ID>: Progress\n". The "## ⏱️ Timings" heading is unchanged.

Raises nothing new.

### <a id="k15"></a>K15: The plan rendering takes the list's icons, and plan.py check ignores icons

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K09](#k09) | [K20](#k20), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/plans/rendering/plan_view.py`
- `.claude/scripts/bootstrap_harness/plans/rendering/plan_page.py`
- `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py`
- `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`
- `tests/harness/check_plan/pages/test_page_writer.py`

**Done when:** `uv run pytest tests/harness/plan tests/harness/check_plan -n 2` passes, and `python3 .claude/scripts/tickets/plan.py check --ticket T5.30` prints nothing.

**Brief:**

Change the plan rendering and `plan.py check` as the interface below says, so that tests/harness/plan (K06) passes:
- PlanView writes 🌊 Waves, 🕸️ Dependency graph and 🔧 Tasks.
- PlanWriter writes the 🎫 title, 📑 Summary, 🧐 Assumptions and 🕸️ Task graph.
- The readers accept a heading with or without its icon.
- `plan.py check` uses PlanPage.same_view, so the plans of the tickets running now, rendered before the icons, are not out of date (D47).

Use MarkdownHeadingWords of bootstrap_harness.markdown.markdown_heading_words (K09). Keep AGENT_ICONS: the agent labels are no heading, state or listed item of the list. Keep task headings unchanged (level 3). Rendering must still never change the task graph (TKT-3).

Specifications:
- REQ-T07-09 (🕸️ Dependency graph and task graph, 🌊 Wave, 🔧 Task, 📑 Summary, 🧐 Assumptions, 🎫 Ticket): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Follow AGENT.md's "Harness code" rules.

Interface (the tests and the code meet on it): Module bootstrap_harness.plans.rendering.plan_view (changed): PlanView.render_view(self, graph: List[JsonTypes.Object]) -> str writes "## 🌊 Waves", "## 🕸️ Dependency graph" and "## 🔧 Tasks".
- Task headings stay `### <a id="k01"></a>K01: <title>`.
- AGENT_ICONS, START and END are unchanged.

Module bootstrap_harness.plans.rendering.plan_page (changed): class PlanPage keeps its constructor and `render(self, text: str) -> str`.
- OLD_WAVES matches "## Waves" with or without a leading icon.
- TASK_GRAPH matches "## Task graph" with or without a leading icon.
- New: def same_view(self, text: str, rendered: str) -> bool. It is True when the two texts are equal once each heading line (# to ######) is reduced to its # marks, a space and MarkdownHeadingWords().words(line) (bootstrap_harness.markdown.markdown_heading_words). So a page whose headings differ from the rendered view only by their icons or anchor tags is not out of date. Raises nothing.

Module bootstrap_harness.plans.rendering.plan_writer (changed): class PlanWriter.
- It writes "# 🎫 &lt;ID>: &lt;title>", then "## 📑 Summary", "## 🧐 Assumptions" and "## 🕸️ Task graph". The **Plan:** line is unchanged.
- TITLE reads "# &lt;ID>: &lt;title>" of TICKET.md with or without a leading icon or anchor tag.
- ASSUMPTIONS reads the ## Assumptions section with or without a leading icon.

Module bootstrap_harness.plans.commands.plan_command (changed): `plan.py check --ticket <ID>` reports "the readable view is out of date" only when not PlanPage().same_view(text, rendered).

### <a id="k16"></a>K16: The efficiency readers find PROGRESS.md and REVIEW.md sections by their words

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K09](#k09) | [K20](#k20), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/reports/efficiency/parsing/progress_text.py`
- `.claude/scripts/bootstrap_harness/reports/efficiency/parsing/event_reader.py`
- `.claude/scripts/bootstrap_harness/reports/efficiency/parsing/document_reader.py`

**Done when:** `uv run pytest tests/harness/efficiency -n 2` passes, and `uv run ruff check .claude/scripts/bootstrap_harness/reports/efficiency/parsing` prints no error.

**Brief:**

Change ProgressText.section, EventReader and DocumentReader as the interface below says, so that tests/harness/efficiency (K07's tests/harness/efficiency/parsing/test_icon_sections.py and the existing ones) passes.

After the restyle, merged tickets say "## 📆 Events" and "## 🧐 Assumptions accepted", while open ones still say "## 📝 Events". `efficiency.py collect` must count the same events, follow-ups and assumptions as before (criterion 6 of the ticket, D47). Use MarkdownHeadingWords of bootstrap_harness.markdown.markdown_heading_words (K09), and update the docstrings that say "📝 Events".

Specifications:
- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Follow AGENT.md's "Harness code" rules.

Interface (the tests and the code meet on it): Module bootstrap_harness.reports.efficiency.parsing.progress_text (changed): ProgressText.section(self, text: str, heading: str) -> str returns the body of the first ## or ### section whose heading words start with the words of `heading`.
- The words of both sides come from MarkdownHeadingWords().words (bootstrap_harness.markdown.markdown_heading_words), with leading icons and &lt;a id> tags removed.
- It returns "" when there is no such section.

Module bootstrap_harness.reports.efficiency.parsing.event_reader (changed): EventReader.events(self, text: str) -> List[Dict[str, str]] reads the section "Events", and the follow-ups are read from the section "Follow-ups". Both headings are found with or without an icon.

Module bootstrap_harness.reports.efficiency.parsing.document_reader (changed): the bullets of "Assumptions accepted" are counted under a heading with or without an icon. Its public method signatures are unchanged.

Raises nothing new.

### <a id="k12"></a>K12: RepositoryPages and the icons.py command: restyle, check and compare the repository's pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K11](#k11) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/icons/repository_pages.py`
- `.claude/scripts/bootstrap_harness/tickets/icons/commands/__init__.py`
- `.claude/scripts/bootstrap_harness/tickets/icons/commands/icons_command.py`
- `.claude/scripts/docs/icons.py`

**Done when:** `uv run pytest tests/harness/icons -n 2` passes except tests/harness/icons/test_ticket_templates.py (K17's), and `uv run ruff check .claude/scripts/bootstrap_harness/tickets/icons .claude/scripts/docs/icons.py` prints no error.

**Brief:**

Create RepositoryPages, IconsCommand and the command file .claude/scripts/docs/icons.py (interface below), so that tests/harness/icons/test_icon_check.py (the RepositoryPages tests) and tests/harness/icons/test_icons_command.py (K03) pass.

The command:
- restyles docs/specs/ pages and the TKT-1 documents of the done tickets;
- checks them for criterion 1 of the ticket;
- compares them with a git ref for criterion 2.

It can run again on the same input and does nothing twice (TKT-23), and runs anywhere (TKT-24). It touches only the ticket folders of --done, else those of DoneDefinition.done_tickets: a ticket still open is left as it is.

Specifications:
- REQ-T07-09 (criteria 1 to 3 and 8): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md
- D53 (only icons change, words, IDs and links stay): docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Write it to AGENT.md's "Harness code" rules:
- the command file holds only the `if __name__ == "__main__":` block, written like .claude/scripts/docs/readmes.py;
- IconsCommand subclasses HarnessCommand and works in handle(argv);
- argparse is allowed;
- git runs through subprocess with a list of arguments.

This command is run by workers and maintainers, not by the person, so it gets no skill (TKT-34).

Interface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.

Module bootstrap_harness.tickets.icons.models.icon_entry
- class IconEntry(NamedTuple), fields in this order:
  - name: str: the entry's name in the list, kebab-case ("events").
  - group: str: its group, as the list writes it ("state", ...).
  - icon: str: "📆".
  - words: Tuple[str, ...]: its words, as written.

Package bootstrap_harness.tickets.icons.models.exceptions
- File icon_errors.py, re-exported in a sorted __all__.
- class SEIconError(Exception): base of the family.
- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.
- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.
- class SEIconPageKindUnknown(SEIconError): a page kind other than "spec" or "ticket".

Data file .claude/skills/ticket/templates/document-icons.json
- Shape: {"headings": {"&lt;heading words>": "&lt;entry name>"}, "states": {"&lt;state words>": "&lt;entry name>"}, "kinds": {"&lt;regular expression of an ID>": "&lt;entry name>"}}.
- Every value is an entry name of the list, never an icon.
- kinds keys are full-matched against an ID, and the first in file order wins (e.g. "^T\\d+\\.\\d{2}$": "ticket", "^T\\d+$": "technical-capability", "^UC-F\\d+-\\d+$": "use-case", "^D\\d+$": "decision").

Module bootstrap_harness.tickets.icons.icon_list
- class IconList:
  - APP_CONFIG: ClassVar[Path] = Path("src/hscaffold/conf/app.yaml")
  - SECTION: ClassVar[str] = "document-icons"
  - ALIASES: ClassVar[Path] = Path(".claude/skills/ticket/templates/document-icons.json")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.
  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.
  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.
  - def every_icon(self) -> List[str]
  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the "headings" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.
  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group "state", then the "states" aliases.
  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first "kinds" pattern that full-matches the ID, else None.

Module bootstrap_harness.tickets.icons.page_restyler
- class PageRestyler:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str
- kind is "spec" or "ticket". Any other kind raises SEIconPageKindUnknown.
- Each level-1 or level-2 heading is looked up in this order:
  - the title of a ticket page takes the "ticket" entry;
  - a heading whose first token, without a trailing ":", is an ID takes for_kind;
  - any other heading takes for_heading of its MarkdownHeadingWords words.
- When an entry is found:
  - the heading is written "&lt;#marks> [&lt;existing and added a-id tags>]&lt;icon> &lt;words>";
  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;
  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id="&lt;slug>", `<a id="<slug>"></a>` is written right after the # marks and their space.
- A heading with no entry is left as it is.
- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.
- A "- " bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced ("[📝 UC-F4-10 ...](...)").
- Fenced code blocks, HTML comments and level-3+ headings are never changed.
- restyle(restyle(t)) == restyle(t).

Module bootstrap_harness.tickets.icons.icon_check
- class IconCheck:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def problems(self, text: str, kind: str) -> List[str]
  - def plain(self, text: str) -> str
  - def same_text(self, before: str, after: str) -> bool
- problems returns "line &lt;n>: &lt;what>: &lt;line>" for:
  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);
  - each such heading with no entry ("no entry of the list for the heading words &lt;words>");
  - each state value without its icon or with another;
  - each listed item link without its kind icon or with another.
  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.
- plain returns the text with every icon of every_icon() and the one space after it removed, and every &lt;a id="...">&lt;/a> tag removed.
- same_text is plain(before) == plain(after).

Module bootstrap_harness.tickets.icons.repository_pages
- class RepositoryPages:
  - SPECS: ClassVar[str] = "docs/specs"
  - TICKETS: ClassVar[str] = "docs/tickets"
  - DOCUMENTS: ClassVar[Tuple[str, ...]] = ("TICKET.md", "PLAN.md", "PROGRESS.md", "EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.
  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/&lt;ID>/ for each ID in done, sorted.
  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with "#anchor", the anchors asked. Relative links are resolved, and a bare "#anchor" targets its own page.

Module bootstrap_harness.tickets.icons.commands.icons_command
- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.
- def handle(self, argv: List[str]) -> int
- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.
- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints "restyled &lt;n> page(s)". Exit 0.
- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints "&lt;path relative to root>: &lt;problem>" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.
- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints "&lt;relative path>: its text changed beyond icons and anchors" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.
- Pages: spec pages are of kind "spec". Ticket pages are of kind "ticket", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.
- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.
- --root defaults to the repository root.
- An SEIconError is printed as one line, with exit 1.

### <a id="k17"></a>K17: The bootstrap harness's ticket templates and agent instructions take the list's icons

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K10](#k10), [K11](#k11), [K13](#k13) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `.claude/skills/ticket/templates/TICKET.md`
- `.claude/skills/ticket/templates/EXPLAIN.md`
- `.claude/skills/ticket/templates/IMPLEMENTATION.md`
- `.claude/skills/ticket/templates/REVIEW.md`
- `.claude/skills/ticket/templates/document-icons.json`
- `.claude/agents/ticket-writer.md`
- `.claude/agents/explainer.md`

**Done when:** `uv run pytest tests/harness/icons/test_ticket_templates.py tests/harness/check_ticket -n 2` passes.

**Brief:**

Give the bootstrap harness's ticket templates the icons of the list, so that the next tickets' documents carry them (criterion 5), and so that tests/harness/icons/test_ticket_templates.py (K08) passes.

The templates are TICKET.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md of .claude/skills/ticket/templates/:
- The title takes 🎫: "# 🎫 {{ID}}: {{Title}}".
- Each ## heading takes the icon its words have in the list, for example:
  - TICKET.md: 🛣️ Roadmap, 🔭 What it delivers, 🏗️ Technical pages it builds on, 🖥️ Screens touched, 📊 Budgets touched, ☑️ Acceptance criteria, 🚫 Out of scope, 🧐 Assumptions.
  - EXPLAIN.md: 🏗️ How it works instead of ⚙️, 📁 Files and lines changed instead of 🧱, 🧾 Evidence instead of 🔗, 🧐 Assumptions accepted instead of 📝.
  - REVIEW.md: 🆕 What changed, 🔦 Look at first, 🔜 Follow-ups.
- The TICKET.md status becomes "**Status:** 📋 Planned".
- Let the check decide each icon: run IconCheck on the template text with its comments removed. When a heading has no entry, add its words to the "headings" of document-icons.json with the entry name the list gives that section. Never add an icon of your own.

Leave DRAFT_PULL_REQUEST.md plain: a pull request body is no ticket document.

In .claude/agents/ticket-writer.md, change only the status the ticket-writer writes, from `**Status:** 🟡 Planned` to `**Status:** 📋 Planned`. In .claude/agents/explainer.md, change only the section names it cites to the template's new ones (🧾 Evidence, 🧐 Assumptions accepted). The agent definitions otherwise stay plain and gain no icon (REQ-T07-09 criterion 11).

Keep the words of every heading: TicketChecker (K13) reads them by their words.

Specifications:
- REQ-T07-09 (the list, criteria 1 to 3, 5 and 11): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- T7 Templates and managed files: docs/specs/03-technical/t07-templates-and-managed-files/README.md

Interface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.

Module bootstrap_harness.tickets.icons.models.icon_entry
- class IconEntry(NamedTuple), fields in this order:
  - name: str: the entry's name in the list, kebab-case ("events").
  - group: str: its group, as the list writes it ("state", ...).
  - icon: str: "📆".
  - words: Tuple[str, ...]: its words, as written.

Package bootstrap_harness.tickets.icons.models.exceptions
- File icon_errors.py, re-exported in a sorted __all__.
- class SEIconError(Exception): base of the family.
- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.
- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.
- class SEIconPageKindUnknown(SEIconError): a page kind other than "spec" or "ticket".

Data file .claude/skills/ticket/templates/document-icons.json
- Shape: {"headings": {"&lt;heading words>": "&lt;entry name>"}, "states": {"&lt;state words>": "&lt;entry name>"}, "kinds": {"&lt;regular expression of an ID>": "&lt;entry name>"}}.
- Every value is an entry name of the list, never an icon.
- kinds keys are full-matched against an ID, and the first in file order wins (e.g. "^T\\d+\\.\\d{2}$": "ticket", "^T\\d+$": "technical-capability", "^UC-F\\d+-\\d+$": "use-case", "^D\\d+$": "decision").

Module bootstrap_harness.tickets.icons.icon_list
- class IconList:
  - APP_CONFIG: ClassVar[Path] = Path("src/hscaffold/conf/app.yaml")
  - SECTION: ClassVar[str] = "document-icons"
  - ALIASES: ClassVar[Path] = Path(".claude/skills/ticket/templates/document-icons.json")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.
  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.
  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.
  - def every_icon(self) -> List[str]
  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the "headings" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.
  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group "state", then the "states" aliases.
  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first "kinds" pattern that full-matches the ID, else None.

Module bootstrap_harness.tickets.icons.page_restyler
- class PageRestyler:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str
- kind is "spec" or "ticket". Any other kind raises SEIconPageKindUnknown.
- Each level-1 or level-2 heading is looked up in this order:
  - the title of a ticket page takes the "ticket" entry;
  - a heading whose first token, without a trailing ":", is an ID takes for_kind;
  - any other heading takes for_heading of its MarkdownHeadingWords words.
- When an entry is found:
  - the heading is written "&lt;#marks> [&lt;existing and added a-id tags>]&lt;icon> &lt;words>";
  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;
  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id="&lt;slug>", `<a id="<slug>"></a>` is written right after the # marks and their space.
- A heading with no entry is left as it is.
- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.
- A "- " bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced ("[📝 UC-F4-10 ...](...)").
- Fenced code blocks, HTML comments and level-3+ headings are never changed.
- restyle(restyle(t)) == restyle(t).

Module bootstrap_harness.tickets.icons.icon_check
- class IconCheck:
  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None
  - def problems(self, text: str, kind: str) -> List[str]
  - def plain(self, text: str) -> str
  - def same_text(self, before: str, after: str) -> bool
- problems returns "line &lt;n>: &lt;what>: &lt;line>" for:
  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);
  - each such heading with no entry ("no entry of the list for the heading words &lt;words>");
  - each state value without its icon or with another;
  - each listed item link without its kind icon or with another.
  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.
- plain returns the text with every icon of every_icon() and the one space after it removed, and every &lt;a id="...">&lt;/a> tag removed.
- same_text is plain(before) == plain(after).

Module bootstrap_harness.tickets.icons.repository_pages
- class RepositoryPages:
  - SPECS: ClassVar[str] = "docs/specs"
  - TICKETS: ClassVar[str] = "docs/tickets"
  - DOCUMENTS: ClassVar[Tuple[str, ...]] = ("TICKET.md", "PLAN.md", "PROGRESS.md", "EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md")
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.
  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/&lt;ID>/ for each ID in done, sorted.
  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with "#anchor", the anchors asked. Relative links are resolved, and a bare "#anchor" targets its own page.

Module bootstrap_harness.tickets.icons.commands.icons_command
- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.
- def handle(self, argv: List[str]) -> int
- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.
- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints "restyled &lt;n> page(s)". Exit 0.
- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints "&lt;path relative to root>: &lt;problem>" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.
- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints "&lt;relative path>: its text changed beyond icons and anchors" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.
- Pages: spec pages are of kind "spec". Ticket pages are of kind "ticket", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.
- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.
- --root defaults to the repository root.
- An SEIconError is printed as one line, with exit 1.

### <a id="k18"></a>K18: Restyle every page of docs/specs/ from the icon list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K12](#k12), [K17](#k17) | [K19](#k19), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `docs/specs/**/*.md`
- `.claude/skills/ticket/templates/document-icons.json`
- `tests/module/setup/interview/catalog/coverage/coverage/test_page.py`

**Done when:** `python3 .claude/scripts/docs/icons.py check --only specs` and `python3 .claude/scripts/docs/icons.py same --ref HEAD --only specs` both print nothing and exit 0, and `uv run hscaffold spec check` gives the same output and exit code as before the restyle.

**Brief:**

Restyle the specification pages of this repository with the tool of K12. Never edit a page by hand: only the command writes docs/specs/, and only icons and anchors change.

Specifications:
- REQ-T07-09 (the list, criteria 1 to 3 and 8): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53 (words, IDs and links unchanged): docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Steps, from the root of your worktree:
1. Run `uv run hscaffold spec check` and keep its output and exit code, the "before".
2. Run `python3 .claude/scripts/docs/icons.py check --only specs`. For each heading that has no entry of the list, add its words to "headings" of .claude/skills/ticket/templates/document-icons.json, with the entry the list gives that section or kind. The list's own rule applies: a section about a kind of item takes that kind's icon. Do the same for a missing state word ("states") or ID pattern ("kinds"). Values are entry names, never icons. If a heading fits no entry of the list at all, do not invent one: report it in your result.
3. Run `python3 .claude/scripts/docs/icons.py restyle --only specs`.
4. Run icons.py check --only specs, which must print nothing.
5. Run `python3 .claude/scripts/docs/icons.py same --ref HEAD --only specs`, which must print nothing (criterion 2).
6. Run `uv run hscaffold spec check` again. It must give the same findings and exit code as step 1 (criterion 6). Report both in your result.

The page docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-... holds the list in its tables: its table cells are no listed item links, so check that their icons stay as they are. If the code of K11 or K12 gives a wrong result, report the file in blocked_by, never work around it (TKT-19).

### <a id="k20"></a>K20: tests/README.md names the new harness test folders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `tests/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests` prints nothing.

**Brief:**

Update tests/README.md for this ticket's new harness test folders (TKT-29):
- tests/harness/markdown/: the heading read by its words;
- tests/harness/icons/: the icon list, the page restyler, the icon check, the icons.py command and the ticket templates;
- tests/harness/efficiency/parsing/: sections found by their words.

State what each one covers, in the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Change nothing else, and draw no graph: no task touches a .graphify/ folder.

Specifications:
- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md

### <a id="k19"></a>K19: Restyle the documents of the merged tickets from the icon list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K18](#k18), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | [K21](#k21), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `docs/tickets/T0.*/*.md`
- `docs/tickets/T1.*/*.md`
- `docs/tickets/T2.*/*.md`
- `docs/tickets/T4.*/*.md`
- `docs/tickets/T3.0*/*.md`
- `docs/tickets/T3.10/*.md`
- `docs/tickets/T3.13/*.md`
- `docs/tickets/T3.14/*.md`
- `docs/tickets/T3.15/*.md`
- `docs/tickets/T3.16/*.md`
- `docs/tickets/T3.17/*.md`
- `docs/tickets/T3.18/*.md`
- `docs/tickets/T3.19/*.md`
- `docs/tickets/T3.2*/*.md`
- `docs/tickets/T3.3*/*.md`
- `docs/tickets/T5.01/*.md`
- `docs/tickets/T5.02/*.md`
- `docs/tickets/T5.03/*.md`
- `docs/tickets/T5.04/*.md`
- `docs/tickets/T5.05/*.md`
- `docs/tickets/T5.06/*.md`
- `docs/tickets/T5.07/*.md`
- `docs/tickets/T5.08/*.md`
- `docs/tickets/T5.11/*.md`
- `docs/tickets/T5.14/*.md`
- `docs/tickets/T5.16/*.md`
- `docs/tickets/T5.22/*.md`
- `docs/tickets/T5.28/*.md`
- `docs/tickets/T5.30/*.md`
- `docs/tickets/T6.05/*.md`
- `docs/tickets/T6.06/*.md`
- `docs/tickets/T7.01/*.md`
- `docs/tickets/T7.02/*.md`
- `docs/tickets/T7.03/*.md`
- `docs/tickets/T7.04/*.md`
- `docs/tickets/T7.06/*.md`
- `docs/tickets/T8.01/*.md`
- `docs/tickets/T8.02/*.md`
- `docs/tickets/T8.03/*.md`
- `docs/tickets/T8.04/*.md`
- `docs/tickets/T9.01/*.md`
- `docs/tickets/T9.02/*.md`
- `docs/tickets/T9.09/*.md`
- `docs/tickets/T9.14/*.md`
- `.claude/skills/ticket/templates/document-icons.json`
- `.claude/scripts/bootstrap_harness/tickets/ticket_spec_references.py`
- `T1.07/PLAN.md`
- `T1.10/IMPLEMENTATION.md`
- `T5.14/PLAN.md`
- `docs/tickets/T0.05`
- `.claude/scripts/bootstrap_harness/plans/rendering/plan_view.py`
- `tests/harness/plan/test_plan_page.py`
- `src/hscaffold/conf/app.yaml`
- `tests/module/document/icon/test_list.py`
- `tests/harness/ticket_refs/test_ticket_spec_references.py`

**Done when:** `python3 .claude/scripts/docs/icons.py check --only tickets --done $DONE` and `python3 .claude/scripts/docs/icons.py same --ref HEAD --only tickets --done $DONE` print nothing and exit 0. For every ID of DONE, `plan.py check --ticket <ID>` and `ticket_refs.py check --ticket <ID>` print what they printed before the restyle.

**Brief:**

Restyle the TKT-1 documents of the merged tickets with the tool of K12: TICKET.md, PLAN.md, PROGRESS.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md. Only icons and anchors change, and only the command writes. An icon of the list used with another meaning is replaced (criterion 4): 📝 Events becomes 📆 Events, 📝 Assumptions becomes 🧐, 🔗 Evidence becomes 🧾, ⚙️ How it works becomes 🏗️, and 🟡 Planned in a TICKET.md becomes 📋.

Tickets still open are left as they are: T3.11, T5.09, T5.12, T5.13, T5.26, T5.31, T6.01, T6.08, T7.05, T7.11, T8.05, T9.03, T9.04 and T9.06, and any other folder outside this task's files. tests-evidences/ is left as it is.

Specifications:
- REQ-T07-09 (the ticket document sections, criteria 1 to 3 and 8): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Steps, from the root of your worktree:
1. Build DONE, the comma-separated IDs of the ticket folders that this task's files cover and that exist. Keep only those that DoneDefinition().done_tickets(&lt;root>) of bootstrap_harness.tickets.tree.state.done_definition lists as done, and report any ID left out.
2. Run `python3 .claude/scripts/docs/icons.py check --only tickets --done $DONE`. Add any missing heading, state or ID pattern to .claude/skills/ticket/templates/document-icons.json, as entry names of the list, never icons. Report a heading that fits no entry, and do not invent one.
3. Run `python3 .claude/scripts/docs/icons.py restyle --only tickets --done $DONE`.
4. Run icons.py check, which must print nothing.
5. Run `icons.py same --ref HEAD --only tickets --done $DONE`, which must print nothing.
6. For every ID of DONE, the bootstrap checks give the same result as before (criterion 6). Run each before and after, and report any difference:
   - `python3 .claude/scripts/tickets/plan.py check --ticket <ID>`
   - `python3 .claude/scripts/tickets/ticket_refs.py check --ticket <ID>`
   - the repository's check_ticket command for &lt;ID>
   - `python3 .claude/scripts/reports/efficiency.py collect` for a phase that is done.

If the code of another task gives a wrong result, report its file in blocked_by (TKT-19).

Plan change approved by the person: this task owns `.claude/scripts/bootstrap_harness/tickets/ticket_spec_references.py`, whose interface is pinned in 'interface'. Make section() write each Specifications link with its kind icon from the icon list, and the heading with its icon, so that `ticket_refs.py check --ticket <ID>` prints for each ID of DONE what it printed before the restyle. Keep its tests in tests/harness/ passing, and add one for a link that gets its kind icon and one for a link that already holds it.

Interface: Module .claude/scripts/bootstrap_harness/tickets/ticket_spec_references.py, class TicketSpecReferences(root: Path, logger: Optional[Logger] = None), with its public methods unchanged: spec_kind(target: Path, text: str) -> Optional[str]; references(ticket_md: Path) -> SpecReferences; section(links: List[SpecLink]) -> str; with_section(text: str, block: str) -> str. It reads the icons through IconList(root) of bootstrap_harness.tickets.icons.icon_list (for_heading, for_kind, every_icon), built in its constructor. section() writes its heading with the icon of the Specifications heading entry, and each link as '- [&lt;kind icon> &lt;text>](&lt;href>)', the kind icon being IconList.for_kind of the link's leading spec ID, and no icon when for_kind gives None. references() reads a link's text without a leading icon of the list (every_icon), so a link is never given two icons and the check compares the same way. It raises nothing new: SEIconListUnreadable of the list propagates as it is. Module .claude/scripts/bootstrap_harness/plans/rendering/plan_view.py, class PlanView: `_prose(text: str) -> str` keeps its signature: a text with a heading-like line is fenced like a text with a fence line. The list gains the entry `review` (section, 🔍, words [Review]).

Plan change approved by the person on 2026-12-22, for the headings that fit no entry of the list:
- Add one entry `review` to the `document-icons` section of `src/hscaffold/conf/app.yaml`: group `section`, icon 🔍 (no other entry uses it), words `[Review]`. Then, in `.claude/skills/ticket/templates/document-icons.json`, give it as aliases the exact review round titles of the REVIEW.md files of DONE (such as "Review of T5.12, round 2 (confirm fixes)", "Review: T0.08 (round 2, confirm fixes)" and "What changed since round 1") and the "Verdict: ..." headings, each as it is written.
- Add these headings as aliases of entries already in the list: "Acceptance criteria touched by the fixes" to `acceptance-criteria` (☑️), "What I did not check" to `exceptions` (🚧), "Open points" to `follow-ups` (🔜), "Resolved" to `question` (❓), each "Added by the person: ..." heading to `decision` (📜), and "Sync and render" to `evidence` (🧾).
- In `plan_view.py`, `_prose` also writes a text in a fenced block when one of its lines would read as a Markdown heading (up to three spaces, then one to six `#` and a space or the end of the line), as it already does for a fence line, so that the interface comments of T5.06's plan stop counting as headings. Add a test of it to `tests/harness/plan/test_plan_page.py`, and re-render the plans of DONE whose view changes with `plan.py render --ticket <ID>`, `plan.py check` then printing nothing for them.
- Keep the tests of tests/harness/icons/ and tests/module/ that read the list passing. A heading that still fits no entry is reported, never given an invented one.

Aliases also approved by the person on 2026-12-22, each to an entry already in the list, as written in the pages: the 'What changed ...' headings of the REVIEW.md files (such as 'What changed since the last review', 'What changed since the last round', 'What changed in this round' and 'What changed (in this round)') to `review` (🔍); 'What to look at first' and 'Look first' to `look-first` (🔦); 'Files' to `files` (📁).

### <a id="k21"></a>K21: The conf README names the review icon

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`

**Done when:** `src/hscaffold/conf/README.md` describes the `document-icons` section with the new entry, and `python3 .claude/scripts/docs/readmes.py check` prints nothing for it.

**Brief:**

Plan change approved by the person on 2026-12-22: K19 adds the entry `review` (group `section`, icon 🔍, words [Review]) to the `document-icons` section of `src/hscaffold/conf/app.yaml`. Update `src/hscaffold/conf/README.md` where it describes that section, so it stays true; change nothing else. `python3 .claude/scripts/docs/readmes.py check` prints nothing for the file.

### <a id="k23"></a>K23: DocumentHeading reads a heading's words without its HTML anchor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K18](#k18) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/document/heading/heading.py`
- `tests/module/document/heading/test_heading.py`

**Done when:** `uv run pytest tests/module/document/heading -n 2` passes with the new anchor cases, and `python3 .claude/scripts/docs/icons.py check --only specs` prints nothing.

**Brief:**

Plan change approved by the person on 2026-12-23: the restyle of K18 gives every heading an `<a id=...></a>` anchor, so `DocumentHeading.words()` must drop HTML anchor tags before it reads the words. K18 was already integrated when this fix was first added to it, so it is a task of its own.

Specifications:
- REQ-T07-09 (the list): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53 (words, IDs and links unchanged): docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md

Steps:
1. Add the cases to tests/module/document/heading/test_heading.py first: a heading with an anchor reads the same words as one without, with and without icons, and `same()` holds for the two. Run them and see them fail.
2. Change `words()` as the interface says, then make every test of the file pass.

Interface: `DocumentHeading` in src/hscaffold/module/document/heading/heading.py keeps its constructor `__init__(self, logger: Optional[Logger] = None) -> None` and its two public methods unchanged in name and signature: `words(self, line: str) -> str` and `same(self, left: str, right: str) -> bool`. `words()` first drops every HTML anchor tag (`<a ...>` and `</a>`) from the line, then splits it as today; the anchor pattern is a `ClassVar` of the class, listed under `Attributes:`. No new exception, no new class, no new file.

### <a id="k22"></a>K22: The document module README describes the anchor-blind heading

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K23](#k23) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/document/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/document` prints nothing.

**Brief:**

Plan change approved by the person on 2026-12-22: K18 makes `DocumentHeading.words()` drop HTML anchor tags (`<a ...></a>`) before it reads a heading's words. Update src/hscaffold/module/document/README.md where it describes the heading comparer, so it stays true, in the README's existing shape (the readme skill), plain British English, no em dash. Change nothing else, and draw no graph.

Plan change approved by the person on 2026-12-23: this task now follows K23, which makes the change. If the README links a graph image (`.graphify/graph.svg`) that is not drawn yet, replace that link with the line `> No code graph: drawn when its phase ends (TKT-29).` so that readmes.py check passes; graphs are drawn only when a phase ends.

### <a id="k24"></a>K24: The tickets merged during the run take the icon list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `docs/tickets/T3.11/*.md`
- `docs/tickets/T5.09/*.md`
- `docs/tickets/T5.10/*.md`
- `docs/tickets/T5.12/*.md`
- `docs/tickets/T5.13/*.md`
- `docs/tickets/T5.24/*.md`
- `docs/tickets/T5.29/*.md`
- `docs/tickets/T6.01/*.md`
- `docs/tickets/T6.07/*.md`
- `docs/tickets/T6.08/*.md`
- `docs/tickets/T6.09/*.md`
- `docs/tickets/T6.11/*.md`
- `docs/tickets/T6.15/*.md`
- `docs/tickets/T7.11/*.md`
- `docs/tickets/T8.05/*.md`
- `docs/tickets/T8.06/*.md`
- `docs/tickets/T9.03/*.md`
- `docs/tickets/T9.04/*.md`
- `docs/tickets/T9.05/*.md`
- `docs/tickets/T9.06/*.md`
- `docs/tickets/T5.31/tests-evidences/icons-check.txt`
- `docs/tickets/T5.31/tests-evidences/icons-same.txt`

**Done when:** `python3 .claude/scripts/docs/icons.py check --only tickets --done $ALL` and `python3 .claude/scripts/docs/icons.py same --ref HEAD --only tickets --done $MINE` print nothing and exit 0, their outputs are saved in docs/tickets/T5.31/tests-evidences/icons-check.txt and icons-same.txt, and for every ID of MINE `plan.py check` and `ticket_refs.py check` print what they printed before.

**Brief:**

Plan change approved by the person on 2026-12-23 (review 1, finding 1): the tickets merged while T5.31 ran still carry the old styling (titles such as `# T5.29: Progress`, `**Status:** 🟡 Planned`, `## 📝 Events`), so `icons.py check --only tickets` fails on them. K19 was already integrated when this was found, so it is a task of its own, with the same rules as K19.

Restyle the TKT-1 documents of these merged tickets with the tool of K12: T3.11, T5.09, T5.10, T5.12, T5.13, T5.24, T5.29, T6.01, T6.07, T6.08, T6.09, T6.11, T6.15, T7.11, T8.05, T8.06, T9.03, T9.04, T9.05, T9.06. TICKET.md, PLAN.md, PROGRESS.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md: only icons and anchors change, and only the command writes. The replacements are K19's: 📝 Events becomes 📆 Events, 📝 Assumptions becomes 🧐, 🔗 Evidence becomes 🧾, ⚙️ How it works becomes 🏗️, and 🟡 Planned in a TICKET.md becomes 📋. tests-evidences/ of those tickets is left as it is, and so is every folder outside this task's files, above all every ticket still open.

Specifications:
- REQ-T07-09 (the ticket document sections, criteria 1 to 3 and 8): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list
- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md

Steps, from the root of your worktree:
1. Build MINE, the IDs above that DoneDefinition().done_tickets(&lt;root>) of bootstrap_harness.tickets.tree.state.done_definition lists as done, and report any ID left out. Build ALL, every ID that done_tickets lists and that has a folder in docs/tickets/.
2. Record `plan.py check --ticket <ID>` and `ticket_refs.py check --ticket <ID>` for each ID of MINE.
3. Run `python3 .claude/scripts/docs/icons.py restyle --only tickets --done $MINE`.
4. Run `python3 .claude/scripts/docs/icons.py check --only tickets --done $ALL` and save its output and exit code in docs/tickets/T5.31/tests-evidences/icons-check.txt; run `python3 .claude/scripts/docs/icons.py same --ref HEAD --only tickets --done $MINE` and save its output and exit code in docs/tickets/T5.31/tests-evidences/icons-same.txt.
5. Run step 2's checks again: each prints what it printed before.

If `icons.py check` still names a file outside this task's files, report it in `blocked_by`, and never change it.

<!-- /plan:graph -->

## Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: a heading matched by its words, its icon and anchor left out",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/markdown/test_heading_words.py"
    ],
    "brief": "Write the tests of the new bootstrap harness class MarkdownHeadingWords (interface below). Every heading reader of the harness uses it to match a heading by its words, so that a page with icons and a page written before them both pass (criteria 8 and 9 of REQ-T07-09, D47).\n\nSpecifications:\n- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md (criteria 8 and 9)\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nCover these cases, with pytest.mark.parametrize where they share a behaviour:\n- words() on a heading line, a heading text, an icon with a variation selector (U+FE0F, e.g. \"⚙️ How it works\", \"🕸️ Task graph\", \"⏱️ Timings\"), several anchor tags, no icon, and an ID-led heading (\"K01: Title\" keeps \"K01: Title\").\n- icon() returns the leading icon, or \"\" when there is none.\n- level() on headings of levels 1 to 6, and on lines that are no heading (\"#hashtag\", plain text).\n- same() is true for \"## 📝 Events\" against \"## 📆 Events\" and \"Events\", and false for \"Events\" against \"Event log\".\n- find() returns the first matching index, ignores a heading of another level, and returns None when there is no such heading.\n\nTests follow AGENT.md, \"Tests\": one TestMarkdownHeadingWords class, sentence names, no __init__.py. They import the class with .claude/scripts on pytest's pythonpath.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.markdown.markdown_heading_words (.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py), standard library only.\n\nclass MarkdownHeadingWords: silent like MarkdownAnchors, no constructor arguments, no logger.\n- HEADING: ClassVar[re.Pattern[str]]: a heading line, r\"^(#{1,6}) (.*)$\".\n- ANCHOR: ClassVar[re.Pattern[str]]: an `<a id=\"...\"></a>` tag.\n- def words(self, heading: str) -> str: the heading, given as a line or as its text, without its # marks, its <a id> tags and its leading icons, stripped. Icons are emoji with their U+FE0F variation selector and zero-width joiners. Examples:\n  - \"## <a id=\\\"x\\\"></a>📆 Events\" -> \"Events\"\n  - \"⚙️ How it works\" -> \"How it works\"\n  - \"Events\" -> \"Events\"\n  - \"### <a id=\\\"k01\\\"></a>K01: Title\" -> \"K01: Title\"\n- def icon(self, heading: str) -> str: its leading icon after the # marks and the anchor tags, or \"\" when it has none. \"## 🕸️ Task graph\" -> \"🕸️\".\n- def level(self, line: str) -> int: the number of # marks of a heading line, or 0 for a line that is no heading.\n- def same(self, left: str, right: str) -> bool: words(left) == words(right), case-sensitive.\n- def find(self, lines: Sequence[str], level: int, words: str) -> Optional[int]: the index of the first line that is a heading of exactly that level with those words, or None.\n\nRaises nothing.",
    "done_when": "`uv run pytest tests/harness/markdown -n 2` collects the tests and they fail only because `bootstrap_harness.markdown.markdown_heading_words` does not exist yet.",
    "interface": "Module bootstrap_harness.markdown.markdown_heading_words (.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py), standard library only.\n\nclass MarkdownHeadingWords: silent like MarkdownAnchors, no constructor arguments, no logger.\n- HEADING: ClassVar[re.Pattern[str]]: a heading line, r\"^(#{1,6}) (.*)$\".\n- ANCHOR: ClassVar[re.Pattern[str]]: an `<a id=\"...\"></a>` tag.\n- def words(self, heading: str) -> str: the heading, given as a line or as its text, without its # marks, its <a id> tags and its leading icons, stripped. Icons are emoji with their U+FE0F variation selector and zero-width joiners. Examples:\n  - \"## <a id=\\\"x\\\"></a>📆 Events\" -> \"Events\"\n  - \"⚙️ How it works\" -> \"How it works\"\n  - \"Events\" -> \"Events\"\n  - \"### <a id=\\\"k01\\\"></a>K01: Title\" -> \"K01: Title\"\n- def icon(self, heading: str) -> str: its leading icon after the # marks and the anchor tags, or \"\" when it has none. \"## 🕸️ Task graph\" -> \"🕸️\".\n- def level(self, line: str) -> int: the number of # marks of a heading line, or 0 for a line that is no heading.\n- def same(self, left: str, right: str) -> bool: words(left) == words(right), case-sensitive.\n- def find(self, lines: Sequence[str], level: int, words: str) -> Optional[int]: the index of the first line that is a heading of exactly that level with those words, or None.\n\nRaises nothing.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the icon list and the page restyler",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/icons/test_icon_list.py",
      "tests/harness/icons/test_page_restyler.py"
    ],
    "brief": "Write the tests of IconList and PageRestyler of the new package bootstrap_harness.tickets.icons (interface below). Together they restyle a page: the title, the # and ## headings, the state lines and the listed items, each with the icon of the list, and nothing else.\n\nSpecifications:\n- REQ-T07-09 and its icon list: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list (criteria 1, 2, 3 and 8)\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md (one icon, one meaning; a wrong icon is replaced)\n- T7: docs/specs/03-technical/t07-templates-and-managed-files/README.md\n\nBuild every fixture under tmp_path: a small src/hscaffold/conf/app.yaml with a `document-icons:` section, a .claude/skills/ticket/templates/document-icons.json, and page texts. Never read the real repository.\n\nIconList:\n- entries are read in order.\n- for_heading matches casefolded words with spaces collapsed, then falls back to the alias.\n- for_state works only among state entries, then the state aliases.\n- for_kind uses the regex patterns in file order (\"T5.31\" a ticket, \"T7\" a technical capability, \"UC-F4-10\" a use case).\n- An alias naming no entry raises SEIconListUnknownEntry.\n- A missing or unreadable app.yaml or JSON, or a missing section, raises SEIconListUnreadable.\n- icon_of and every_icon.\n\nPageRestyler:\n- A heading gets its icon.\n- A wrong leading icon of the list is replaced (\"## 📝 Events\" -> \"## 📆 Events\").\n- A right icon is kept.\n- A ticket document's title gets the ticket icon.\n- An ID-led heading gets its kind's icon.\n- A heading with no entry is left as it is.\n- Level 3 and deeper headings are left as they are.\n- `<a id=\"<slug>\"></a>` is added only when the words-only slug is in linked and the page lacks that id.\n- **Status:**, **Plan:** and **Push:** state icons are set or replaced.\n- List bullets and table cells whose link text starts with an ID get their kind icon.\n- Fenced blocks and HTML comments are never changed.\n- Restyling is idempotent.\n- An unknown kind raises SEIconPageKindUnknown.\n\nTests follow AGENT.md, \"Tests\": one Test<Subject> class per file, sentence names, pytest.raises with the specific exception.\n\nInterface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "done_when": "`uv run pytest tests/harness/icons/test_icon_list.py tests/harness/icons/test_page_restyler.py -n 2` collects the tests and they fail only because `bootstrap_harness.tickets.icons` does not exist yet.",
    "interface": "Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the icon check and the icons command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/icons/test_icon_check.py",
      "tests/harness/icons/test_icons_command.py",
      "tests/harness/icons/test_repository_pages.py",
      "tests/harness/icons/page/helpers.py",
      "tests/harness/icons/page/test_icon_check.py",
      "tests/harness/icons/page/test_icons_command.py",
      "tests/harness/icons/page/test_repository_pages.py"
    ],
    "brief": "Write the tests of IconCheck, RepositoryPages and the command .claude/scripts/docs/icons.py (interface below).\n\nThe check is the one acceptance criteria 1 and 4 name: no heading, state or listed item lacks its icon, and no icon is used against the list. plain and same_text prove criterion 2: once the icons and anchors are taken out, the text is unchanged. same runs the criterion-2 comparison on the repository.\n\nSpecifications:\n- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md (criteria 1 to 3 and 8)\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nBuild every fixture under tmp_path: a small app.yaml `document-icons` list, document-icons.json, docs/specs pages, and docs/tickets/T9.98/ and T9.99/ folders. For `same`, the tmp root is a git repository with a first commit.\n\nIconCheck:\n- It reports a bare heading, a wrong icon (📝 on Events), a heading with no entry, a bare or wrong state, and a listed item link with no kind icon or the wrong one, each with its line number.\n- A restyled page has no problem, and level-3 headings are not judged.\n- plain removes icons and a-id tags.\n- same_text is true for a page and its restyled copy, and false when a word changed.\n- An unknown kind raises SEIconPageKindUnknown.\n\nRepositoryPages:\n- spec_pages and ticket_pages are sorted, and ticket_pages only includes the IDs given.\n- linked_anchors resolves relative links, `../` links and bare #anchors.\n\nIconsCommand: run the command file as a child process with --root and --done.\n- restyle then check prints nothing and exits 0.\n- check on bare pages lists the problems and exits 1.\n- --only tickets leaves docs/specs untouched.\n- A ticket folder not in --done is never written.\n- same --ref HEAD after restyle prints nothing.\n- same after a word is changed names the page and exits 1.\n- A link to a heading that gained an icon still resolves after restyle, checked with MarkdownAnchors().anchors_of (criterion 8).\n- Running restyle twice changes nothing the second time (TKT-23).\n\nTests follow AGENT.md, \"Tests\".\n\nInterface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "done_when": "`uv run pytest tests/harness/icons/test_icon_check.py tests/harness/icons/test_icons_command.py -n 2` collects the tests and they fail only because the package and the command do not exist yet.",
    "interface": "Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: TICKET.md checked by heading words, with the list's statuses",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/check_ticket/test_check_ticket_icons.py",
      "tests/harness/check_ticket/helpers.py",
      "tests/harness/check_ticket/test_check_ticket.py"
    ],
    "brief": "Write the tests of TicketChecker (`check_ticket.py`, TKT-2) once it reads a ticket's headings by their words. A TICKET.md written from the restyled template passes, and so does a TICKET.md of an open ticket written before the icons (D47).\n\nSpecifications:\n- REQ-T07-09 (criteria 1, 2 and 9, and the state icons of the list): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nPut the new tests in tests/harness/check_ticket/test_check_ticket_icons.py. Cover these cases:\n- A ticket with \"# 🎫 T9.99: Title\", every heading with an icon (\"## 🛣️ Roadmap\", \"## 🔭 What it delivers\", ...) and **Status:** 📋 Planned passes.\n- A ticket with the same headings and no icons, and **Status:** 🟡 Planned or 🔵 In progress, still passes.\n- 🔄 In progress and ✅ Done pass.\n- An unknown status is still refused.\n- Missing, unknown and out-of-order headings are still reported, named by their words.\n- The Roadmap, Technical pages, Screens and Budgets touched, and Acceptance criteria checks still run under headings that carry an icon. For example, a broken criterion under \"## ☑️ Acceptance criteria\" is still reported.\n\nUpdate helpers.py and test_check_ticket.py only where an existing assertion pins the old status set or a heading text. Keep every existing behaviour test.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.tickets.ticket_checker (changed): class TicketChecker keeps its constructor `__init__(self, root: Path, logger: Optional[Logger] = None)` and `check_ticket(self, ticket_id: str) -> List[str]`, whose problems are each prefixed with \"docs/tickets/<ID>/TICKET.md: \".\n\nStatuses:\n- STATUSES: ClassVar[Tuple[str, ...]] = (\"📋 Planned\", \"🔄 In progress\", \"✅ Done\").\n- OLD_STATUSES: ClassVar[Tuple[str, ...]] = (\"🟡 Planned\", \"🔵 In progress\"). They are accepted and never refused (D47).\n- The unknown-status message lists STATUSES.\n\nHeadings:\n- HEADINGS and OPTIONAL_HEADING stay words only (\"Roadmap\", \"What it delivers\", ..., \"Assumptions\").\n- Each \"## \" heading is compared by MarkdownHeadingWords().words(heading) (bootstrap_harness.markdown.markdown_heading_words), so \"## 🛣️ Roadmap\" and \"## Roadmap\" both pass.\n- The missing, unknown and out-of-order messages name the words.\n- The section bodies are keyed by heading words before the Roadmap, technical, touched, front-end (TicketScreens.check_front_end) and criteria checks read them.\n\nTitle: the first line may be \"# <ID>: <title>\", \"# <icon> <ID>: <title>\" or carry an <a id> tag before them. Any other first line keeps the message \"the first line must be '# <ID>: <title>': ...\".\n\nRaises nothing new.",
    "done_when": "`uv run pytest tests/harness/check_ticket -n 2` collects the tests, and the new ones fail only on the behaviour TicketChecker does not have yet.",
    "interface": "Module bootstrap_harness.tickets.ticket_checker (changed): class TicketChecker keeps its constructor `__init__(self, root: Path, logger: Optional[Logger] = None)` and `check_ticket(self, ticket_id: str) -> List[str]`, whose problems are each prefixed with \"docs/tickets/<ID>/TICKET.md: \".\n\nStatuses:\n- STATUSES: ClassVar[Tuple[str, ...]] = (\"📋 Planned\", \"🔄 In progress\", \"✅ Done\").\n- OLD_STATUSES: ClassVar[Tuple[str, ...]] = (\"🟡 Planned\", \"🔵 In progress\"). They are accepted and never refused (D47).\n- The unknown-status message lists STATUSES.\n\nHeadings:\n- HEADINGS and OPTIONAL_HEADING stay words only (\"Roadmap\", \"What it delivers\", ..., \"Assumptions\").\n- Each \"## \" heading is compared by MarkdownHeadingWords().words(heading) (bootstrap_harness.markdown.markdown_heading_words), so \"## 🛣️ Roadmap\" and \"## Roadmap\" both pass.\n- The missing, unknown and out-of-order messages name the words.\n- The section bodies are keyed by heading words before the Roadmap, technical, touched, front-end (TicketScreens.check_front_end) and criteria checks read them.\n\nTitle: the first line may be \"# <ID>: <title>\", \"# <icon> <ID>: <title>\" or carry an <a id> tag before them. Any other first line keeps the message \"the first line must be '# <ID>: <title>': ...\".\n\nRaises nothing new.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: PROGRESS.md events written under 📆 Events, the old 📝 Events still found",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/progress/records/test_progress_events.py",
      "tests/harness/progress/records/test_progress_timings_file.py"
    ],
    "brief": "Update the tests of EventsLog (`progress.py event` and `review`, TKT-10) and of the timings file for the icon list. Events take 📆, because 📝 means a use case in the list (criterion 4 of the ticket). A PROGRESS.md of an open ticket written with \"## 📝 Events\" must keep receiving its rows under that heading, never under a second section (D47).\n\nSpecifications:\n- REQ-T07-09 (the ticket document sections: 📆 Events, ⏱️ Timings, 🔜 Follow-ups): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nThe folder tests/harness/progress/records is at the five-file limit, so add no file: change the two files listed.\n\nCover these cases:\n- A new PROGRESS.md starts with \"# 🎫 <ID>: Progress\" and gets \"## 📆 Events\".\n- Rows added to a page holding \"## 📝 Events\" go under it, with no second Events heading and the heading unchanged.\n- A page holding \"## Events\" without an icon is treated the same way.\n- The section is placed before \"## 🔜 Follow-ups\", \"<!-- timings -->\" or \"## ⏱️ Timings\", and before \"## Follow-ups\" without its icon too.\n- Adding the same rows twice changes nothing.\n- The timings writer starts a new file with \"# 🎫 <ID>: Progress\".\n\nReplace the existing assertions on \"## 📝 Events\" for new pages with \"## 📆 Events\".\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.reports.progress.events.events_log (changed): class EventsLog keeps its constructor and public methods.\n- HEADING: ClassVar[str] = \"## 📆 Events\"\n- WORDS: ClassVar[str] = \"Events\"\n- AFTER_EVENTS: ClassVar[Tuple[str, ...]] = (\"Follow-ups\", \"Timings\"): the words of the ## headings the section goes before, matched with MarkdownHeadingWords (bootstrap_harness.markdown.markdown_heading_words).\n- TIMINGS_MARKER: ClassVar[str] = \"<!-- timings -->\": the section also goes before this line.\n- An existing level-2 heading whose words are \"Events\", with any leading icon or none (the \"## 📝 Events\" of a page written before), is found with MarkdownHeadingWords().find(lines, 2, WORDS), and the rows are appended to its table. It is never renamed nor doubled.\n- When there is none, HEADING is written.\n- A PROGRESS.md made from nothing starts \"# 🎫 <ID>: Progress\\n\".\n\nModule bootstrap_harness.reports.progress.timings.timings_writer (changed): a PROGRESS.md made from nothing starts \"# 🎫 <ID>: Progress\\n\". The \"## ⏱️ Timings\" heading is unchanged.\n\nRaises nothing new.",
    "done_when": "`uv run pytest tests/harness/progress/records -n 2` collects the tests, and the changed ones fail only on the behaviour EventsLog and the timings writer do not have yet.",
    "interface": "Module bootstrap_harness.reports.progress.events.events_log (changed): class EventsLog keeps its constructor and public methods.\n- HEADING: ClassVar[str] = \"## 📆 Events\"\n- WORDS: ClassVar[str] = \"Events\"\n- AFTER_EVENTS: ClassVar[Tuple[str, ...]] = (\"Follow-ups\", \"Timings\"): the words of the ## headings the section goes before, matched with MarkdownHeadingWords (bootstrap_harness.markdown.markdown_heading_words).\n- TIMINGS_MARKER: ClassVar[str] = \"<!-- timings -->\": the section also goes before this line.\n- An existing level-2 heading whose words are \"Events\", with any leading icon or none (the \"## 📝 Events\" of a page written before), is found with MarkdownHeadingWords().find(lines, 2, WORDS), and the rows are appended to its table. It is never renamed nor doubled.\n- When there is none, HEADING is written.\n- A PROGRESS.md made from nothing starts \"# 🎫 <ID>: Progress\\n\".\n\nModule bootstrap_harness.reports.progress.timings.timings_writer (changed): a PROGRESS.md made from nothing starts \"# 🎫 <ID>: Progress\\n\". The \"## ⏱️ Timings\" heading is unchanged.\n\nRaises nothing new.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: PLAN.md headings take the list's icons, a view written before is not out of date",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/plan/test_plan_icons.py",
      "tests/harness/plan/test_plan_page.py"
    ],
    "brief": "Write the tests of the plan rendering once its headings take the list's icons (TKT-3, criterion 5 of the ticket):\n- PlanView writes 🌊 Waves, 🕸️ Dependency graph and 🔧 Tasks.\n- PlanWriter writes 🎫 on the title, and 📑 Summary, 🧐 Assumptions and 🕸️ Task graph.\n- Both read a TICKET.md title and its Assumptions with or without an icon.\n- PlanPage.same_view and `plan.py check` must not call the view of a plan written before the icons out of date (D47), since open tickets are running with such plans.\n\nSpecifications:\n- REQ-T07-09 (the ticket document sections: 🕸️ Dependency graph and task graph, 🌊 Wave, 🔧 Task, 📑 Summary, 🧐 Assumptions, 🎫 Ticket): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nPut the new tests in tests/harness/plan/test_plan_icons.py. Cover these cases:\n- render_view headings.\n- Task headings `### <a id=\"k01\"></a>K01: ...` are unchanged.\n- OLD_WAVES and TASK_GRAPH match with and without an icon.\n- PlanWriter output headings and title.\n- PlanWriter reads \"# 🎫 T9.99: Title\" and \"# T9.99: Title\", and \"## 🧐 Assumptions\" and \"## Assumptions\", from a TICKET.md.\n- same_view is true for a page whose headings lack the icons the new view writes, and false when a task line differs.\n- `python3 .claude/scripts/tickets/plan.py check --ticket <ID>`, run as a child process on a tmp repository, prints nothing for a plan whose view has the old plain headings.\n\nIn test_plan_page.py, change only the assertions that pin the old plain headings.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.plans.rendering.plan_view (changed): PlanView.render_view(self, graph: List[JsonTypes.Object]) -> str writes \"## 🌊 Waves\", \"## 🕸️ Dependency graph\" and \"## 🔧 Tasks\".\n- Task headings stay `### <a id=\"k01\"></a>K01: <title>`.\n- AGENT_ICONS, START and END are unchanged.\n\nModule bootstrap_harness.plans.rendering.plan_page (changed): class PlanPage keeps its constructor and `render(self, text: str) -> str`.\n- OLD_WAVES matches \"## Waves\" with or without a leading icon.\n- TASK_GRAPH matches \"## Task graph\" with or without a leading icon.\n- New: def same_view(self, text: str, rendered: str) -> bool. It is True when the two texts are equal once each heading line (# to ######) is reduced to its # marks, a space and MarkdownHeadingWords().words(line) (bootstrap_harness.markdown.markdown_heading_words). So a page whose headings differ from the rendered view only by their icons or anchor tags is not out of date. Raises nothing.\n\nModule bootstrap_harness.plans.rendering.plan_writer (changed): class PlanWriter.\n- It writes \"# 🎫 <ID>: <title>\", then \"## 📑 Summary\", \"## 🧐 Assumptions\" and \"## 🕸️ Task graph\". The **Plan:** line is unchanged.\n- TITLE reads \"# <ID>: <title>\" of TICKET.md with or without a leading icon or anchor tag.\n- ASSUMPTIONS reads the ## Assumptions section with or without a leading icon.\n\nModule bootstrap_harness.plans.commands.plan_command (changed): `plan.py check --ticket <ID>` reports \"the readable view is out of date\" only when not PlanPage().same_view(text, rendered).",
    "done_when": "`uv run pytest tests/harness/plan -n 2` collects the tests, and the new ones fail only on the behaviour the plan rendering does not have yet.",
    "interface": "Module bootstrap_harness.plans.rendering.plan_view (changed): PlanView.render_view(self, graph: List[JsonTypes.Object]) -> str writes \"## 🌊 Waves\", \"## 🕸️ Dependency graph\" and \"## 🔧 Tasks\".\n- Task headings stay `### <a id=\"k01\"></a>K01: <title>`.\n- AGENT_ICONS, START and END are unchanged.\n\nModule bootstrap_harness.plans.rendering.plan_page (changed): class PlanPage keeps its constructor and `render(self, text: str) -> str`.\n- OLD_WAVES matches \"## Waves\" with or without a leading icon.\n- TASK_GRAPH matches \"## Task graph\" with or without a leading icon.\n- New: def same_view(self, text: str, rendered: str) -> bool. It is True when the two texts are equal once each heading line (# to ######) is reduced to its # marks, a space and MarkdownHeadingWords().words(line) (bootstrap_harness.markdown.markdown_heading_words). So a page whose headings differ from the rendered view only by their icons or anchor tags is not out of date. Raises nothing.\n\nModule bootstrap_harness.plans.rendering.plan_writer (changed): class PlanWriter.\n- It writes \"# 🎫 <ID>: <title>\", then \"## 📑 Summary\", \"## 🧐 Assumptions\" and \"## 🕸️ Task graph\". The **Plan:** line is unchanged.\n- TITLE reads \"# <ID>: <title>\" of TICKET.md with or without a leading icon or anchor tag.\n- ASSUMPTIONS reads the ## Assumptions section with or without a leading icon.\n\nModule bootstrap_harness.plans.commands.plan_command (changed): `plan.py check --ticket <ID>` reports \"the readable view is out of date\" only when not PlanPage().same_view(text, rendered).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the efficiency readers find a section by its words",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/efficiency/parsing/test_icon_sections.py"
    ],
    "brief": "Write the tests of the efficiency report's readers once they find a section of PROGRESS.md or REVIEW.md by its words. After the restyle, merged tickets' PROGRESS.md files say \"## 📆 Events\" and open ones still say \"## 📝 Events\". `efficiency.py collect` must count the same events as before (criterion 6 of the ticket, D47).\n\nSpecifications:\n- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\ntests/harness/efficiency is at the five-file limit, so the new file goes in the sub-folder tests/harness/efficiency/parsing/.\n\nCover these cases:\n- ProgressText.section finds \"## 📆 Events\", \"## 📝 Events\" and \"## Events\" when asked for \"Events\" or \"📝 Events\".\n- It also finds \"## 🔜 Follow-ups\" and \"## Follow-ups\".\n- EventReader.events returns the same rows under each heading.\n- The follow-ups are counted under either heading.\n- DocumentReader counts the bullets of \"## 🧐 Assumptions accepted\" and of \"## Assumptions accepted\".\n- An absent section gives an empty body.\n\nWrite one TestIconSections class.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.reports.efficiency.parsing.progress_text (changed): ProgressText.section(self, text: str, heading: str) -> str returns the body of the first ## or ### section whose heading words start with the words of `heading`.\n- The words of both sides come from MarkdownHeadingWords().words (bootstrap_harness.markdown.markdown_heading_words), with leading icons and <a id> tags removed.\n- It returns \"\" when there is no such section.\n\nModule bootstrap_harness.reports.efficiency.parsing.event_reader (changed): EventReader.events(self, text: str) -> List[Dict[str, str]] reads the section \"Events\", and the follow-ups are read from the section \"Follow-ups\". Both headings are found with or without an icon.\n\nModule bootstrap_harness.reports.efficiency.parsing.document_reader (changed): the bullets of \"Assumptions accepted\" are counted under a heading with or without an icon. Its public method signatures are unchanged.\n\nRaises nothing new.",
    "done_when": "`uv run pytest tests/harness/efficiency/parsing -n 2` collects the tests, and they fail only on the behaviour the readers do not have yet.",
    "interface": "Module bootstrap_harness.reports.efficiency.parsing.progress_text (changed): ProgressText.section(self, text: str, heading: str) -> str returns the body of the first ## or ### section whose heading words start with the words of `heading`.\n- The words of both sides come from MarkdownHeadingWords().words (bootstrap_harness.markdown.markdown_heading_words), with leading icons and <a id> tags removed.\n- It returns \"\" when there is no such section.\n\nModule bootstrap_harness.reports.efficiency.parsing.event_reader (changed): EventReader.events(self, text: str) -> List[Dict[str, str]] reads the section \"Events\", and the follow-ups are read from the section \"Follow-ups\". Both headings are found with or without an icon.\n\nModule bootstrap_harness.reports.efficiency.parsing.document_reader (changed): the bullets of \"Assumptions accepted\" are counted under a heading with or without an icon. Its public method signatures are unchanged.\n\nRaises nothing new.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the bootstrap harness's ticket templates carry the list's icons",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/icons/test_ticket_templates.py"
    ],
    "brief": "Write the test of acceptance criterion 5: the bootstrap harness's ticket templates give a new ticket's documents the icons of the list. For each template in .claude/skills/ticket/templates/:\n- Templates: TICKET.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md. DRAFT_PULL_REQUEST.md is a pull request body, not a ticket document, and is left out.\n- Run IconCheck(IconList(<repository root>)).problems(text, \"ticket\") on the template with its HTML comments removed, and assert that there are none. This reads the real list of src/hscaffold/conf/app.yaml and the real document-icons.json.\n- Assert that the TICKET.md template's status line is \"**Status:** 📋 Planned\".\n- Assert that no ## heading of the four templates starts with an icon of the list that means something else: no 📝 Events and no 📝 Assumptions, 🔗 Evidence, ⚙️ How it works or 🧱 Files and lines changed.\n- Write a parametrised test per template, so that a template added to the list later is covered by adding its name.\n\nSpecifications:\n- REQ-T07-09 (criteria 1 to 3, and the ticket document sections of the list): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- T7 Templates and managed files: docs/specs/03-technical/t07-templates-and-managed-files/README.md\n\nWrite one TestTicketTemplates class.\n\nInterface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "done_when": "`uv run pytest tests/harness/icons/test_ticket_templates.py -n 2` collects the tests, and they fail only because the package or the restyled templates do not exist yet.",
    "interface": "Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "MarkdownHeadingWords: a heading read by its words",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py"
    ],
    "brief": "Create the class MarkdownHeadingWords of the bootstrap harness (interface below), so that K01's tests pass. It mirrors, for the harness, the engine's DocumentHeading.words of T5.30 (hscaffold.module.document.heading.heading), without importing it: the harness uses the standard library only.\n\nSpecifications:\n- REQ-T07-09, criteria 8 and 9 (a heading matched by its words, so that adding an icon breaks nothing): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWrite it to AGENT.md's \"Harness code\" rules and to the neighbouring markdown_anchors.py:\n- no module docstring;\n- a Google docstring on the class and every method;\n- ClassVar constants;\n- a silent class with a Notes bullet saying it runs for every heading.\n\nDetect icons without hard-coding the list: a leading run of characters whose unicodedata category is So or Sk, plus U+FE0F, U+200D and the keycap U+20E3, followed by one space.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.markdown.markdown_heading_words (.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py), standard library only.\n\nclass MarkdownHeadingWords: silent like MarkdownAnchors, no constructor arguments, no logger.\n- HEADING: ClassVar[re.Pattern[str]]: a heading line, r\"^(#{1,6}) (.*)$\".\n- ANCHOR: ClassVar[re.Pattern[str]]: an `<a id=\"...\"></a>` tag.\n- def words(self, heading: str) -> str: the heading, given as a line or as its text, without its # marks, its <a id> tags and its leading icons, stripped. Icons are emoji with their U+FE0F variation selector and zero-width joiners. Examples:\n  - \"## <a id=\\\"x\\\"></a>📆 Events\" -> \"Events\"\n  - \"⚙️ How it works\" -> \"How it works\"\n  - \"Events\" -> \"Events\"\n  - \"### <a id=\\\"k01\\\"></a>K01: Title\" -> \"K01: Title\"\n- def icon(self, heading: str) -> str: its leading icon after the # marks and the anchor tags, or \"\" when it has none. \"## 🕸️ Task graph\" -> \"🕸️\".\n- def level(self, line: str) -> int: the number of # marks of a heading line, or 0 for a line that is no heading.\n- def same(self, left: str, right: str) -> bool: words(left) == words(right), case-sensitive.\n- def find(self, lines: Sequence[str], level: int, words: str) -> Optional[int]: the index of the first line that is a heading of exactly that level with those words, or None.\n\nRaises nothing.",
    "done_when": "`uv run pytest tests/harness/markdown -n 2` passes, and `uv run ruff check .claude/scripts/bootstrap_harness/markdown` and `uv run ruff format --check .claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py` print no error.",
    "interface": "Module bootstrap_harness.markdown.markdown_heading_words (.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py), standard library only.\n\nclass MarkdownHeadingWords: silent like MarkdownAnchors, no constructor arguments, no logger.\n- HEADING: ClassVar[re.Pattern[str]]: a heading line, r\"^(#{1,6}) (.*)$\".\n- ANCHOR: ClassVar[re.Pattern[str]]: an `<a id=\"...\"></a>` tag.\n- def words(self, heading: str) -> str: the heading, given as a line or as its text, without its # marks, its <a id> tags and its leading icons, stripped. Icons are emoji with their U+FE0F variation selector and zero-width joiners. Examples:\n  - \"## <a id=\\\"x\\\"></a>📆 Events\" -> \"Events\"\n  - \"⚙️ How it works\" -> \"How it works\"\n  - \"Events\" -> \"Events\"\n  - \"### <a id=\\\"k01\\\"></a>K01: Title\" -> \"K01: Title\"\n- def icon(self, heading: str) -> str: its leading icon after the # marks and the anchor tags, or \"\" when it has none. \"## 🕸️ Task graph\" -> \"🕸️\".\n- def level(self, line: str) -> int: the number of # marks of a heading line, or 0 for a line that is no heading.\n- def same(self, left: str, right: str) -> bool: words(left) == words(right), case-sensitive.\n- def find(self, lines: Sequence[str], level: int, words: str) -> Optional[int]: the index of the first line that is a heading of exactly that level with those words, or None.\n\nRaises nothing.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The icon list of the bootstrap harness: entries, aliases and their exceptions",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/icons/__init__.py",
      ".claude/scripts/bootstrap_harness/tickets/icons/icon_list.py",
      ".claude/scripts/bootstrap_harness/tickets/icons/models/__init__.py",
      ".claude/scripts/bootstrap_harness/tickets/icons/models/icon_entry.py",
      ".claude/scripts/bootstrap_harness/tickets/icons/models/exceptions/__init__.py",
      ".claude/scripts/bootstrap_harness/tickets/icons/models/exceptions/icon_errors.py",
      ".claude/skills/ticket/templates/document-icons.json"
    ],
    "brief": "Create the package bootstrap_harness.tickets.icons with IconEntry, the SEIcon* exceptions and IconList, and the alias file document-icons.json (interface below), so that the IconList tests of K02 (tests/harness/icons/test_icon_list.py) pass.\n\nIconList reads the one list the engine reads, the `document-icons` section of src/hscaffold/conf/app.yaml from T5.30, with yaml. It writes no icon of its own (criterion 5 of REQ-T07-09). The JSON holds only names of entries of the list:\n- the heading words of this repository's pages that the list's words do not hold, such as \"What it delivers\" (🔭), \"Technical pages it builds on\" (🏗️), \"Assumptions\" (🧐), \"Events\" (📆), \"Evidence\" (🧾), \"Look at first\" (🔦), \"Follow-ups\" (🔜), \"Dependency graph\" and \"Task graph\" (🕸️), \"Files and lines changed\" (📁), \"How to test it\" (🧪);\n- the state words, such as \"In progress\" (running) and \"Planned\" (planned);\n- the ID patterns of every kind: UC, BR, FL, E, S, REQ, IF, D, Q, F, T<n>, T<n>.<nn>, NFR, P<n>, E<n>.<n>, S<n> and the others the specifications use.\n\nRead each entry name from app.yaml. Seed the headings with those of the ticket templates in .claude/skills/ticket/templates/ and of the TKT-1 documents (the run tasks add the rest). Never write an icon in the JSON or in Python.\n\nSpecifications:\n- REQ-T07-09 and its icon list: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- T7: docs/specs/03-technical/t07-templates-and-managed-files/README.md\n\nWrite the code to AGENT.md's \"Harness code\" rules (TKT-33):\n- standard library and yaml only;\n- data holders as NamedTuple;\n- exceptions in models/exceptions/icon_errors.py with a sorted __all__;\n- the logger as the last argument, logging lazily, an ERROR log before each raise;\n- open files with encoding=\"utf-8\".\n\nThe folder .claude/scripts/bootstrap_harness/tickets/ has four Python files, so add none there: everything goes in icons/.\n\nInterface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "done_when": "`uv run pytest tests/harness/icons/test_icon_list.py -n 2` passes, and `uv run ruff check .claude/scripts/bootstrap_harness/tickets/icons` prints no error.",
    "interface": "Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "PageRestyler and IconCheck: restyle a page and check it against the list",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K03",
      "K09",
      "K10"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/icons/page_restyler.py",
      ".claude/scripts/bootstrap_harness/tickets/icons/icon_check.py"
    ],
    "brief": "Create PageRestyler and IconCheck (interface below) on IconList (K10), MarkdownHeadingWords (K09) and MarkdownAnchors (bootstrap_harness.markdown.markdown_anchors), so that tests/harness/icons/test_page_restyler.py (K02) and the IconCheck tests of tests/harness/icons/test_icon_check.py (K03) pass.\n\nThe restyler changes only icons and anchors:\n- titles and ## headings (level 3 and deeper are left as they are);\n- the state values of **Status:**, **Plan:** and **Push:**;\n- the kind icon of a listed item link.\n\nThe words, the IDs and the link targets never change (criterion 2). A heading linked by its words-only anchor gets an `<a id>` tag, so every link still resolves (criteria 3 and 8). An icon of the list used with another meaning is replaced (criterion 4, e.g. 📝 on Events becomes 📆). Fenced code and HTML comments are never touched. Both classes share one way to find a heading's entry, so put it in IconCheck's use of PageRestyler, or give IconCheck a PageRestyler. Never write two copies of the rule.\n\nSpecifications:\n- REQ-T07-09 (criteria 1, 2, 3 and 8, and the icon list): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWrite the code to AGENT.md's \"Harness code\" rules (TKT-33):\n- no icon literal in Python (every icon comes from IconList);\n- ClassVar regexes;\n- a Google docstring on everything;\n- lazy logs, with an ERROR log before each raise.\n\nInterface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "done_when": "`uv run pytest tests/harness/icons/test_page_restyler.py tests/harness/icons/test_icon_check.py -n 2` passes for the PageRestyler and IconCheck tests, and `uv run ruff check .claude/scripts/bootstrap_harness/tickets/icons` prints no error.",
    "interface": "Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "TicketChecker reads headings by their words and knows the list's statuses",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/ticket_checker.py"
    ],
    "brief": "Change TicketChecker (`check_ticket.py`, TKT-2) as the interface below says, so that tests/harness/check_ticket (K04) passes. A TICKET.md from the restyled template passes, and a TICKET.md of an open ticket written before the icons passes as before (D47).\n\nSpecifications:\n- REQ-T07-09 (state icons: 📋 planned, 🔄 under way, ✅ finished): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nUse MarkdownHeadingWords of bootstrap_harness.markdown.markdown_heading_words (K09) and build a body dictionary keyed by words. Do not change MarkdownSectionParser, which other checks use. Keep every other check and message as it is. Follow AGENT.md's \"Harness code\" rules, and update the class docstring's Attributes with OLD_STATUSES.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.tickets.ticket_checker (changed): class TicketChecker keeps its constructor `__init__(self, root: Path, logger: Optional[Logger] = None)` and `check_ticket(self, ticket_id: str) -> List[str]`, whose problems are each prefixed with \"docs/tickets/<ID>/TICKET.md: \".\n\nStatuses:\n- STATUSES: ClassVar[Tuple[str, ...]] = (\"📋 Planned\", \"🔄 In progress\", \"✅ Done\").\n- OLD_STATUSES: ClassVar[Tuple[str, ...]] = (\"🟡 Planned\", \"🔵 In progress\"). They are accepted and never refused (D47).\n- The unknown-status message lists STATUSES.\n\nHeadings:\n- HEADINGS and OPTIONAL_HEADING stay words only (\"Roadmap\", \"What it delivers\", ..., \"Assumptions\").\n- Each \"## \" heading is compared by MarkdownHeadingWords().words(heading) (bootstrap_harness.markdown.markdown_heading_words), so \"## 🛣️ Roadmap\" and \"## Roadmap\" both pass.\n- The missing, unknown and out-of-order messages name the words.\n- The section bodies are keyed by heading words before the Roadmap, technical, touched, front-end (TicketScreens.check_front_end) and criteria checks read them.\n\nTitle: the first line may be \"# <ID>: <title>\", \"# <icon> <ID>: <title>\" or carry an <a id> tag before them. Any other first line keeps the message \"the first line must be '# <ID>: <title>': ...\".\n\nRaises nothing new.",
    "done_when": "`uv run pytest tests/harness/check_ticket -n 2` passes, and `python3 .claude/skills/ticket/scripts/check_ticket.py T5.30` prints nothing.",
    "interface": "Module bootstrap_harness.tickets.ticket_checker (changed): class TicketChecker keeps its constructor `__init__(self, root: Path, logger: Optional[Logger] = None)` and `check_ticket(self, ticket_id: str) -> List[str]`, whose problems are each prefixed with \"docs/tickets/<ID>/TICKET.md: \".\n\nStatuses:\n- STATUSES: ClassVar[Tuple[str, ...]] = (\"📋 Planned\", \"🔄 In progress\", \"✅ Done\").\n- OLD_STATUSES: ClassVar[Tuple[str, ...]] = (\"🟡 Planned\", \"🔵 In progress\"). They are accepted and never refused (D47).\n- The unknown-status message lists STATUSES.\n\nHeadings:\n- HEADINGS and OPTIONAL_HEADING stay words only (\"Roadmap\", \"What it delivers\", ..., \"Assumptions\").\n- Each \"## \" heading is compared by MarkdownHeadingWords().words(heading) (bootstrap_harness.markdown.markdown_heading_words), so \"## 🛣️ Roadmap\" and \"## Roadmap\" both pass.\n- The missing, unknown and out-of-order messages name the words.\n- The section bodies are keyed by heading words before the Roadmap, technical, touched, front-end (TicketScreens.check_front_end) and criteria checks read them.\n\nTitle: the first line may be \"# <ID>: <title>\", \"# <icon> <ID>: <title>\" or carry an <a id> tag before them. Any other first line keeps the message \"the first line must be '# <ID>: <title>': ...\".\n\nRaises nothing new.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "EventsLog writes 📆 Events and finds the old 📝 Events by its words",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/reports/progress/events/events_log.py",
      ".claude/scripts/bootstrap_harness/reports/progress/timings/timings_writer.py"
    ],
    "brief": "Change EventsLog and the timings writer as the interface below says, so that tests/harness/progress/records (K05) passes.\n\nEvents take 📆, because 📝 means a use case in the list (criterion 4 of the ticket). An open ticket's PROGRESS.md written with \"## 📝 Events\" keeps receiving its rows under that heading, with no second section (D47). A new PROGRESS.md starts with the ticket icon. Use MarkdownHeadingWords of bootstrap_harness.markdown.markdown_heading_words (K09).\n\nSpecifications:\n- REQ-T07-09 (ticket document sections 📆 Events, ⏱️ Timings, 🔜 Follow-ups, and 🎫 Ticket): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nAlso update the docstrings of these two files that say \"📝 Events\" to \"📆 Events\". Follow AGENT.md's \"Harness code\" rules. The class docstring Attributes list WORDS and TIMINGS_MARKER.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.reports.progress.events.events_log (changed): class EventsLog keeps its constructor and public methods.\n- HEADING: ClassVar[str] = \"## 📆 Events\"\n- WORDS: ClassVar[str] = \"Events\"\n- AFTER_EVENTS: ClassVar[Tuple[str, ...]] = (\"Follow-ups\", \"Timings\"): the words of the ## headings the section goes before, matched with MarkdownHeadingWords (bootstrap_harness.markdown.markdown_heading_words).\n- TIMINGS_MARKER: ClassVar[str] = \"<!-- timings -->\": the section also goes before this line.\n- An existing level-2 heading whose words are \"Events\", with any leading icon or none (the \"## 📝 Events\" of a page written before), is found with MarkdownHeadingWords().find(lines, 2, WORDS), and the rows are appended to its table. It is never renamed nor doubled.\n- When there is none, HEADING is written.\n- A PROGRESS.md made from nothing starts \"# 🎫 <ID>: Progress\\n\".\n\nModule bootstrap_harness.reports.progress.timings.timings_writer (changed): a PROGRESS.md made from nothing starts \"# 🎫 <ID>: Progress\\n\". The \"## ⏱️ Timings\" heading is unchanged.\n\nRaises nothing new.",
    "done_when": "`uv run pytest tests/harness/progress -n 2` passes, and `uv run ruff check .claude/scripts/bootstrap_harness/reports/progress` prints no error.",
    "interface": "Module bootstrap_harness.reports.progress.events.events_log (changed): class EventsLog keeps its constructor and public methods.\n- HEADING: ClassVar[str] = \"## 📆 Events\"\n- WORDS: ClassVar[str] = \"Events\"\n- AFTER_EVENTS: ClassVar[Tuple[str, ...]] = (\"Follow-ups\", \"Timings\"): the words of the ## headings the section goes before, matched with MarkdownHeadingWords (bootstrap_harness.markdown.markdown_heading_words).\n- TIMINGS_MARKER: ClassVar[str] = \"<!-- timings -->\": the section also goes before this line.\n- An existing level-2 heading whose words are \"Events\", with any leading icon or none (the \"## 📝 Events\" of a page written before), is found with MarkdownHeadingWords().find(lines, 2, WORDS), and the rows are appended to its table. It is never renamed nor doubled.\n- When there is none, HEADING is written.\n- A PROGRESS.md made from nothing starts \"# 🎫 <ID>: Progress\\n\".\n\nModule bootstrap_harness.reports.progress.timings.timings_writer (changed): a PROGRESS.md made from nothing starts \"# 🎫 <ID>: Progress\\n\". The \"## ⏱️ Timings\" heading is unchanged.\n\nRaises nothing new.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "The plan rendering takes the list's icons, and plan.py check ignores icons",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/plans/rendering/plan_view.py",
      ".claude/scripts/bootstrap_harness/plans/rendering/plan_page.py",
      ".claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py",
      ".claude/scripts/bootstrap_harness/plans/commands/plan_command.py",
      "tests/harness/check_plan/pages/test_page_writer.py"
    ],
    "brief": "Change the plan rendering and `plan.py check` as the interface below says, so that tests/harness/plan (K06) passes:\n- PlanView writes 🌊 Waves, 🕸️ Dependency graph and 🔧 Tasks.\n- PlanWriter writes the 🎫 title, 📑 Summary, 🧐 Assumptions and 🕸️ Task graph.\n- The readers accept a heading with or without its icon.\n- `plan.py check` uses PlanPage.same_view, so the plans of the tickets running now, rendered before the icons, are not out of date (D47).\n\nUse MarkdownHeadingWords of bootstrap_harness.markdown.markdown_heading_words (K09). Keep AGENT_ICONS: the agent labels are no heading, state or listed item of the list. Keep task headings unchanged (level 3). Rendering must still never change the task graph (TKT-3).\n\nSpecifications:\n- REQ-T07-09 (🕸️ Dependency graph and task graph, 🌊 Wave, 🔧 Task, 📑 Summary, 🧐 Assumptions, 🎫 Ticket): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nFollow AGENT.md's \"Harness code\" rules.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.plans.rendering.plan_view (changed): PlanView.render_view(self, graph: List[JsonTypes.Object]) -> str writes \"## 🌊 Waves\", \"## 🕸️ Dependency graph\" and \"## 🔧 Tasks\".\n- Task headings stay `### <a id=\"k01\"></a>K01: <title>`.\n- AGENT_ICONS, START and END are unchanged.\n\nModule bootstrap_harness.plans.rendering.plan_page (changed): class PlanPage keeps its constructor and `render(self, text: str) -> str`.\n- OLD_WAVES matches \"## Waves\" with or without a leading icon.\n- TASK_GRAPH matches \"## Task graph\" with or without a leading icon.\n- New: def same_view(self, text: str, rendered: str) -> bool. It is True when the two texts are equal once each heading line (# to ######) is reduced to its # marks, a space and MarkdownHeadingWords().words(line) (bootstrap_harness.markdown.markdown_heading_words). So a page whose headings differ from the rendered view only by their icons or anchor tags is not out of date. Raises nothing.\n\nModule bootstrap_harness.plans.rendering.plan_writer (changed): class PlanWriter.\n- It writes \"# 🎫 <ID>: <title>\", then \"## 📑 Summary\", \"## 🧐 Assumptions\" and \"## 🕸️ Task graph\". The **Plan:** line is unchanged.\n- TITLE reads \"# <ID>: <title>\" of TICKET.md with or without a leading icon or anchor tag.\n- ASSUMPTIONS reads the ## Assumptions section with or without a leading icon.\n\nModule bootstrap_harness.plans.commands.plan_command (changed): `plan.py check --ticket <ID>` reports \"the readable view is out of date\" only when not PlanPage().same_view(text, rendered).",
    "done_when": "`uv run pytest tests/harness/plan tests/harness/check_plan -n 2` passes, and `python3 .claude/scripts/tickets/plan.py check --ticket T5.30` prints nothing.",
    "interface": "Module bootstrap_harness.plans.rendering.plan_view (changed): PlanView.render_view(self, graph: List[JsonTypes.Object]) -> str writes \"## 🌊 Waves\", \"## 🕸️ Dependency graph\" and \"## 🔧 Tasks\".\n- Task headings stay `### <a id=\"k01\"></a>K01: <title>`.\n- AGENT_ICONS, START and END are unchanged.\n\nModule bootstrap_harness.plans.rendering.plan_page (changed): class PlanPage keeps its constructor and `render(self, text: str) -> str`.\n- OLD_WAVES matches \"## Waves\" with or without a leading icon.\n- TASK_GRAPH matches \"## Task graph\" with or without a leading icon.\n- New: def same_view(self, text: str, rendered: str) -> bool. It is True when the two texts are equal once each heading line (# to ######) is reduced to its # marks, a space and MarkdownHeadingWords().words(line) (bootstrap_harness.markdown.markdown_heading_words). So a page whose headings differ from the rendered view only by their icons or anchor tags is not out of date. Raises nothing.\n\nModule bootstrap_harness.plans.rendering.plan_writer (changed): class PlanWriter.\n- It writes \"# 🎫 <ID>: <title>\", then \"## 📑 Summary\", \"## 🧐 Assumptions\" and \"## 🕸️ Task graph\". The **Plan:** line is unchanged.\n- TITLE reads \"# <ID>: <title>\" of TICKET.md with or without a leading icon or anchor tag.\n- ASSUMPTIONS reads the ## Assumptions section with or without a leading icon.\n\nModule bootstrap_harness.plans.commands.plan_command (changed): `plan.py check --ticket <ID>` reports \"the readable view is out of date\" only when not PlanPage().same_view(text, rendered).",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "The efficiency readers find PROGRESS.md and REVIEW.md sections by their words",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K09"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/reports/efficiency/parsing/progress_text.py",
      ".claude/scripts/bootstrap_harness/reports/efficiency/parsing/event_reader.py",
      ".claude/scripts/bootstrap_harness/reports/efficiency/parsing/document_reader.py"
    ],
    "brief": "Change ProgressText.section, EventReader and DocumentReader as the interface below says, so that tests/harness/efficiency (K07's tests/harness/efficiency/parsing/test_icon_sections.py and the existing ones) passes.\n\nAfter the restyle, merged tickets say \"## 📆 Events\" and \"## 🧐 Assumptions accepted\", while open ones still say \"## 📝 Events\". `efficiency.py collect` must count the same events, follow-ups and assumptions as before (criterion 6 of the ticket, D47). Use MarkdownHeadingWords of bootstrap_harness.markdown.markdown_heading_words (K09), and update the docstrings that say \"📝 Events\".\n\nSpecifications:\n- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nFollow AGENT.md's \"Harness code\" rules.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.reports.efficiency.parsing.progress_text (changed): ProgressText.section(self, text: str, heading: str) -> str returns the body of the first ## or ### section whose heading words start with the words of `heading`.\n- The words of both sides come from MarkdownHeadingWords().words (bootstrap_harness.markdown.markdown_heading_words), with leading icons and <a id> tags removed.\n- It returns \"\" when there is no such section.\n\nModule bootstrap_harness.reports.efficiency.parsing.event_reader (changed): EventReader.events(self, text: str) -> List[Dict[str, str]] reads the section \"Events\", and the follow-ups are read from the section \"Follow-ups\". Both headings are found with or without an icon.\n\nModule bootstrap_harness.reports.efficiency.parsing.document_reader (changed): the bullets of \"Assumptions accepted\" are counted under a heading with or without an icon. Its public method signatures are unchanged.\n\nRaises nothing new.",
    "done_when": "`uv run pytest tests/harness/efficiency -n 2` passes, and `uv run ruff check .claude/scripts/bootstrap_harness/reports/efficiency/parsing` prints no error.",
    "interface": "Module bootstrap_harness.reports.efficiency.parsing.progress_text (changed): ProgressText.section(self, text: str, heading: str) -> str returns the body of the first ## or ### section whose heading words start with the words of `heading`.\n- The words of both sides come from MarkdownHeadingWords().words (bootstrap_harness.markdown.markdown_heading_words), with leading icons and <a id> tags removed.\n- It returns \"\" when there is no such section.\n\nModule bootstrap_harness.reports.efficiency.parsing.event_reader (changed): EventReader.events(self, text: str) -> List[Dict[str, str]] reads the section \"Events\", and the follow-ups are read from the section \"Follow-ups\". Both headings are found with or without an icon.\n\nModule bootstrap_harness.reports.efficiency.parsing.document_reader (changed): the bullets of \"Assumptions accepted\" are counted under a heading with or without an icon. Its public method signatures are unchanged.\n\nRaises nothing new.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "RepositoryPages and the icons.py command: restyle, check and compare the repository's pages",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K11"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/icons/repository_pages.py",
      ".claude/scripts/bootstrap_harness/tickets/icons/commands/__init__.py",
      ".claude/scripts/bootstrap_harness/tickets/icons/commands/icons_command.py",
      ".claude/scripts/docs/icons.py"
    ],
    "brief": "Create RepositoryPages, IconsCommand and the command file .claude/scripts/docs/icons.py (interface below), so that tests/harness/icons/test_icon_check.py (the RepositoryPages tests) and tests/harness/icons/test_icons_command.py (K03) pass.\n\nThe command:\n- restyles docs/specs/ pages and the TKT-1 documents of the done tickets;\n- checks them for criterion 1 of the ticket;\n- compares them with a git ref for criterion 2.\n\nIt can run again on the same input and does nothing twice (TKT-23), and runs anywhere (TKT-24). It touches only the ticket folders of --done, else those of DoneDefinition.done_tickets: a ticket still open is left as it is.\n\nSpecifications:\n- REQ-T07-09 (criteria 1 to 3 and 8): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md\n- D53 (only icons change, words, IDs and links stay): docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWrite it to AGENT.md's \"Harness code\" rules:\n- the command file holds only the `if __name__ == \"__main__\":` block, written like .claude/scripts/docs/readmes.py;\n- IconsCommand subclasses HarnessCommand and works in handle(argv);\n- argparse is allowed;\n- git runs through subprocess with a list of arguments.\n\nThis command is run by workers and maintainers, not by the person, so it gets no skill (TKT-34).\n\nInterface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "done_when": "`uv run pytest tests/harness/icons -n 2` passes except tests/harness/icons/test_ticket_templates.py (K17's), and `uv run ruff check .claude/scripts/bootstrap_harness/tickets/icons .claude/scripts/docs/icons.py` prints no error.",
    "interface": "Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "The bootstrap harness's ticket templates and agent instructions take the list's icons",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K10",
      "K11",
      "K13"
    ],
    "files": [
      ".claude/skills/ticket/templates/TICKET.md",
      ".claude/skills/ticket/templates/EXPLAIN.md",
      ".claude/skills/ticket/templates/IMPLEMENTATION.md",
      ".claude/skills/ticket/templates/REVIEW.md",
      ".claude/skills/ticket/templates/document-icons.json",
      ".claude/agents/ticket-writer.md",
      ".claude/agents/explainer.md"
    ],
    "brief": "Give the bootstrap harness's ticket templates the icons of the list, so that the next tickets' documents carry them (criterion 5), and so that tests/harness/icons/test_ticket_templates.py (K08) passes.\n\nThe templates are TICKET.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md of .claude/skills/ticket/templates/:\n- The title takes 🎫: \"# 🎫 {{ID}}: {{Title}}\".\n- Each ## heading takes the icon its words have in the list, for example:\n  - TICKET.md: 🛣️ Roadmap, 🔭 What it delivers, 🏗️ Technical pages it builds on, 🖥️ Screens touched, 📊 Budgets touched, ☑️ Acceptance criteria, 🚫 Out of scope, 🧐 Assumptions.\n  - EXPLAIN.md: 🏗️ How it works instead of ⚙️, 📁 Files and lines changed instead of 🧱, 🧾 Evidence instead of 🔗, 🧐 Assumptions accepted instead of 📝.\n  - REVIEW.md: 🆕 What changed, 🔦 Look at first, 🔜 Follow-ups.\n- The TICKET.md status becomes \"**Status:** 📋 Planned\".\n- Let the check decide each icon: run IconCheck on the template text with its comments removed. When a heading has no entry, add its words to the \"headings\" of document-icons.json with the entry name the list gives that section. Never add an icon of your own.\n\nLeave DRAFT_PULL_REQUEST.md plain: a pull request body is no ticket document.\n\nIn .claude/agents/ticket-writer.md, change only the status the ticket-writer writes, from `**Status:** 🟡 Planned` to `**Status:** 📋 Planned`. In .claude/agents/explainer.md, change only the section names it cites to the template's new ones (🧾 Evidence, 🧐 Assumptions accepted). The agent definitions otherwise stay plain and gain no icon (REQ-T07-09 criterion 11).\n\nKeep the words of every heading: TicketChecker (K13) reads them by their words.\n\nSpecifications:\n- REQ-T07-09 (the list, criteria 1 to 3, 5 and 11): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- T7 Templates and managed files: docs/specs/03-technical/t07-templates-and-managed-files/README.md\n\nInterface (the tests and the code meet on it): Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "done_when": "`uv run pytest tests/harness/icons/test_ticket_templates.py tests/harness/check_ticket -n 2` passes.",
    "interface": "Package bootstrap_harness.tickets.icons (.claude/scripts/bootstrap_harness/tickets/icons/): standard library and yaml only, imported with .claude/scripts on sys.path.\n\nModule bootstrap_harness.tickets.icons.models.icon_entry\n- class IconEntry(NamedTuple), fields in this order:\n  - name: str: the entry's name in the list, kebab-case (\"events\").\n  - group: str: its group, as the list writes it (\"state\", ...).\n  - icon: str: \"📆\".\n  - words: Tuple[str, ...]: its words, as written.\n\nPackage bootstrap_harness.tickets.icons.models.exceptions\n- File icon_errors.py, re-exported in a sorted __all__.\n- class SEIconError(Exception): base of the family.\n- class SEIconListUnreadable(SEIconError): app.yaml or document-icons.json is missing or unreadable, or app.yaml has no document-icons section.\n- class SEIconListUnknownEntry(SEIconError): a name that is no entry of the list. The message names it.\n- class SEIconPageKindUnknown(SEIconError): a page kind other than \"spec\" or \"ticket\".\n\nData file .claude/skills/ticket/templates/document-icons.json\n- Shape: {\"headings\": {\"<heading words>\": \"<entry name>\"}, \"states\": {\"<state words>\": \"<entry name>\"}, \"kinds\": {\"<regular expression of an ID>\": \"<entry name>\"}}.\n- Every value is an entry name of the list, never an icon.\n- kinds keys are full-matched against an ID, and the first in file order wins (e.g. \"^T\\\\d+\\\\.\\\\d{2}$\": \"ticket\", \"^T\\\\d+$\": \"technical-capability\", \"^UC-F\\\\d+-\\\\d+$\": \"use-case\", \"^D\\\\d+$\": \"decision\").\n\nModule bootstrap_harness.tickets.icons.icon_list\n- class IconList:\n  - APP_CONFIG: ClassVar[Path] = Path(\"src/hscaffold/conf/app.yaml\")\n  - SECTION: ClassVar[str] = \"document-icons\"\n  - ALIASES: ClassVar[Path] = Path(\".claude/skills/ticket/templates/document-icons.json\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None: reads nothing yet.\n  - def entries(self) -> List[IconEntry]: root/APP_CONFIG, section SECTION, key icons, in order. Raises SEIconListUnreadable.\n  - def icon_of(self, name: str) -> str: raises SEIconListUnknownEntry.\n  - def every_icon(self) -> List[str]\n  - def for_heading(self, words: str) -> Optional[IconEntry]: the entry one of whose words equals `words` (casefolded, spaces collapsed), else the \"headings\" alias, else None. Raises SEIconListUnknownEntry for an alias naming no entry.\n  - def for_state(self, words: str) -> Optional[IconEntry]: the same, among the entries of group \"state\", then the \"states\" aliases.\n  - def for_kind(self, spec_id: str) -> Optional[IconEntry]: the entry of the first \"kinds\" pattern that full-matches the ID, else None.\n\nModule bootstrap_harness.tickets.icons.page_restyler\n- class PageRestyler:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def restyle(self, text: str, kind: str, linked: Set[str]) -> str\n- kind is \"spec\" or \"ticket\". Any other kind raises SEIconPageKindUnknown.\n- Each level-1 or level-2 heading is looked up in this order:\n  - the title of a ticket page takes the \"ticket\" entry;\n  - a heading whose first token, without a trailing \":\", is an ID takes for_kind;\n  - any other heading takes for_heading of its MarkdownHeadingWords words.\n- When an entry is found:\n  - the heading is written \"<#marks> [<existing and added a-id tags>]<icon> <words>\";\n  - a right leading icon is kept, and a leading icon of every_icon() with another meaning is replaced;\n  - when the words-only slug (MarkdownAnchors().slug(words)) is in linked and the page holds no id=\"<slug>\", `<a id=\"<slug>\"></a>` is written right after the # marks and their space.\n- A heading with no entry is left as it is.\n- In a **Status:**, **Plan:** or **Push:** value, for_state of its words sets or replaces the icon before the words.\n- A \"- \" bullet or a table cell whose first content is a Markdown link with an ID-led text gets for_kind(ID)'s icon in the link text, set or replaced (\"[📝 UC-F4-10 ...](...)\").\n- Fenced code blocks, HTML comments and level-3+ headings are never changed.\n- restyle(restyle(t)) == restyle(t).\n\nModule bootstrap_harness.tickets.icons.icon_check\n- class IconCheck:\n  - def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None\n  - def problems(self, text: str, kind: str) -> List[str]\n  - def plain(self, text: str) -> str\n  - def same_text(self, before: str, after: str) -> bool\n- problems returns \"line <n>: <what>: <line>\" for:\n  - each level-1 or level-2 heading without the icon PageRestyler would give it (missing, or another);\n  - each such heading with no entry (\"no entry of the list for the heading words <words>\");\n  - each state value without its icon or with another;\n  - each listed item link without its kind icon or with another.\n  - A page PageRestyler restyled with a complete list has none. `{{...}}` placeholders count as words. Raises SEIconPageKindUnknown.\n- plain returns the text with every icon of every_icon() and the one space after it removed, and every <a id=\"...\"></a> tag removed.\n- same_text is plain(before) == plain(after).\n\nModule bootstrap_harness.tickets.icons.repository_pages\n- class RepositoryPages:\n  - SPECS: ClassVar[str] = \"docs/specs\"\n  - TICKETS: ClassVar[str] = \"docs/tickets\"\n  - DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"TICKET.md\", \"PLAN.md\", \"PROGRESS.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\", \"REVIEW.md\")\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def spec_pages(self) -> List[Path]: every *.md under root/SPECS, sorted.\n  - def ticket_pages(self, done: Iterable[str]) -> List[Path]: the DOCUMENTS that exist in root/TICKETS/<ID>/ for each ID in done, sorted.\n  - def linked_anchors(self, pages: Iterable[Path]) -> Dict[Path, Set[str]]: for each page that a link of the given pages targets with \"#anchor\", the anchors asked. Relative links are resolved, and a bare \"#anchor\" targets its own page.\n\nModule bootstrap_harness.tickets.icons.commands.icons_command\n- class IconsCommand(HarnessCommand), the base from bootstrap_harness.commands.harness_command.\n- def handle(self, argv: List[str]) -> int\n- Command file .claude/scripts/docs/icons.py runs IconsCommand().main(sys.argv[1:]), written like readmes.py.\n- `icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]` writes every restyled page and prints \"restyled <n> page(s)\". Exit 0.\n- `icons.py check [--only specs|tickets] [--root DIR] [--done ...]` prints \"<path relative to root>: <problem>\" for each problem and exits 1 when there is any. Otherwise it prints nothing and exits 0.\n- `icons.py same --ref REF [--only ...] [--root DIR] [--done ...]` prints \"<relative path>: its text changed beyond icons and anchors\" for each page whose plain text differs from `git -C ROOT show REF:<path>`, and exits 1 when there is any. A page absent at REF is skipped.\n- Pages: spec pages are of kind \"spec\". Ticket pages are of kind \"ticket\", for the IDs of --done, else DoneDefinition().done_tickets(root) of bootstrap_harness.tickets.tree.state.done_definition.\n- linked is computed from every spec page and every document of every ticket folder, open ones included, which are read only.\n- --root defaults to the repository root.\n- An SEIconError is printed as one line, with exit 1.",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "Restyle every page of docs/specs/ from the icon list",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K17"
    ],
    "files": [
      "docs/specs/**/*.md",
      ".claude/skills/ticket/templates/document-icons.json",
      "tests/module/setup/interview/catalog/coverage/coverage/test_page.py"
    ],
    "brief": "Restyle the specification pages of this repository with the tool of K12. Never edit a page by hand: only the command writes docs/specs/, and only icons and anchors change.\n\nSpecifications:\n- REQ-T07-09 (the list, criteria 1 to 3 and 8): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53 (words, IDs and links unchanged): docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nSteps, from the root of your worktree:\n1. Run `uv run hscaffold spec check` and keep its output and exit code, the \"before\".\n2. Run `python3 .claude/scripts/docs/icons.py check --only specs`. For each heading that has no entry of the list, add its words to \"headings\" of .claude/skills/ticket/templates/document-icons.json, with the entry the list gives that section or kind. The list's own rule applies: a section about a kind of item takes that kind's icon. Do the same for a missing state word (\"states\") or ID pattern (\"kinds\"). Values are entry names, never icons. If a heading fits no entry of the list at all, do not invent one: report it in your result.\n3. Run `python3 .claude/scripts/docs/icons.py restyle --only specs`.\n4. Run icons.py check --only specs, which must print nothing.\n5. Run `python3 .claude/scripts/docs/icons.py same --ref HEAD --only specs`, which must print nothing (criterion 2).\n6. Run `uv run hscaffold spec check` again. It must give the same findings and exit code as step 1 (criterion 6). Report both in your result.\n\nThe page docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-... holds the list in its tables: its table cells are no listed item links, so check that their icons stay as they are. If the code of K11 or K12 gives a wrong result, report the file in blocked_by, never work around it (TKT-19).",
    "done_when": "`python3 .claude/scripts/docs/icons.py check --only specs` and `python3 .claude/scripts/docs/icons.py same --ref HEAD --only specs` both print nothing and exit 0, and `uv run hscaffold spec check` gives the same output and exit code as before the restyle.",
    "interface": "No code: K18 runs the restyle command of K12 on docs/specs/ and adds missing entries to document-icons.json. DocumentHeading's anchor handling is K23's.",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "tests/README.md names the new harness test folders",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13",
      "K14",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "tests/README.md"
    ],
    "brief": "Update tests/README.md for this ticket's new harness test folders (TKT-29):\n- tests/harness/markdown/: the heading read by its words;\n- tests/harness/icons/: the icon list, the page restyler, the icon check, the icons.py command and the ticket templates;\n- tests/harness/efficiency/parsing/: sections found by their words.\n\nState what each one covers, in the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Change nothing else, and draw no graph: no task touches a .graphify/ folder.\n\nSpecifications:\n- REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "Restyle the documents of the merged tickets from the icon list",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K13",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "docs/tickets/T0.*/*.md",
      "docs/tickets/T1.*/*.md",
      "docs/tickets/T2.*/*.md",
      "docs/tickets/T4.*/*.md",
      "docs/tickets/T3.0*/*.md",
      "docs/tickets/T3.10/*.md",
      "docs/tickets/T3.13/*.md",
      "docs/tickets/T3.14/*.md",
      "docs/tickets/T3.15/*.md",
      "docs/tickets/T3.16/*.md",
      "docs/tickets/T3.17/*.md",
      "docs/tickets/T3.18/*.md",
      "docs/tickets/T3.19/*.md",
      "docs/tickets/T3.2*/*.md",
      "docs/tickets/T3.3*/*.md",
      "docs/tickets/T5.01/*.md",
      "docs/tickets/T5.02/*.md",
      "docs/tickets/T5.03/*.md",
      "docs/tickets/T5.04/*.md",
      "docs/tickets/T5.05/*.md",
      "docs/tickets/T5.06/*.md",
      "docs/tickets/T5.07/*.md",
      "docs/tickets/T5.08/*.md",
      "docs/tickets/T5.11/*.md",
      "docs/tickets/T5.14/*.md",
      "docs/tickets/T5.16/*.md",
      "docs/tickets/T5.22/*.md",
      "docs/tickets/T5.28/*.md",
      "docs/tickets/T5.30/*.md",
      "docs/tickets/T6.05/*.md",
      "docs/tickets/T6.06/*.md",
      "docs/tickets/T7.01/*.md",
      "docs/tickets/T7.02/*.md",
      "docs/tickets/T7.03/*.md",
      "docs/tickets/T7.04/*.md",
      "docs/tickets/T7.06/*.md",
      "docs/tickets/T8.01/*.md",
      "docs/tickets/T8.02/*.md",
      "docs/tickets/T8.03/*.md",
      "docs/tickets/T8.04/*.md",
      "docs/tickets/T9.01/*.md",
      "docs/tickets/T9.02/*.md",
      "docs/tickets/T9.09/*.md",
      "docs/tickets/T9.14/*.md",
      ".claude/skills/ticket/templates/document-icons.json",
      ".claude/scripts/bootstrap_harness/tickets/ticket_spec_references.py",
      "T1.07/PLAN.md",
      "T1.10/IMPLEMENTATION.md",
      "T5.14/PLAN.md",
      "docs/tickets/T0.05",
      ".claude/scripts/bootstrap_harness/plans/rendering/plan_view.py",
      "tests/harness/plan/test_plan_page.py",
      "src/hscaffold/conf/app.yaml",
      "tests/module/document/icon/test_list.py",
      "tests/harness/ticket_refs/test_ticket_spec_references.py"
    ],
    "brief": "Restyle the TKT-1 documents of the merged tickets with the tool of K12: TICKET.md, PLAN.md, PROGRESS.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md. Only icons and anchors change, and only the command writes. An icon of the list used with another meaning is replaced (criterion 4): 📝 Events becomes 📆 Events, 📝 Assumptions becomes 🧐, 🔗 Evidence becomes 🧾, ⚙️ How it works becomes 🏗️, and 🟡 Planned in a TICKET.md becomes 📋.\n\nTickets still open are left as they are: T3.11, T5.09, T5.12, T5.13, T5.26, T5.31, T6.01, T6.08, T7.05, T7.11, T8.05, T9.03, T9.04 and T9.06, and any other folder outside this task's files. tests-evidences/ is left as it is.\n\nSpecifications:\n- REQ-T07-09 (the ticket document sections, criteria 1 to 3 and 8): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nSteps, from the root of your worktree:\n1. Build DONE, the comma-separated IDs of the ticket folders that this task's files cover and that exist. Keep only those that DoneDefinition().done_tickets(<root>) of bootstrap_harness.tickets.tree.state.done_definition lists as done, and report any ID left out.\n2. Run `python3 .claude/scripts/docs/icons.py check --only tickets --done $DONE`. Add any missing heading, state or ID pattern to .claude/skills/ticket/templates/document-icons.json, as entry names of the list, never icons. Report a heading that fits no entry, and do not invent one.\n3. Run `python3 .claude/scripts/docs/icons.py restyle --only tickets --done $DONE`.\n4. Run icons.py check, which must print nothing.\n5. Run `icons.py same --ref HEAD --only tickets --done $DONE`, which must print nothing.\n6. For every ID of DONE, the bootstrap checks give the same result as before (criterion 6). Run each before and after, and report any difference:\n   - `python3 .claude/scripts/tickets/plan.py check --ticket <ID>`\n   - `python3 .claude/scripts/tickets/ticket_refs.py check --ticket <ID>`\n   - the repository's check_ticket command for <ID>\n   - `python3 .claude/scripts/reports/efficiency.py collect` for a phase that is done.\n\nIf the code of another task gives a wrong result, report its file in blocked_by (TKT-19).\n\nPlan change approved by the person: this task owns `.claude/scripts/bootstrap_harness/tickets/ticket_spec_references.py`, whose interface is pinned in 'interface'. Make section() write each Specifications link with its kind icon from the icon list, and the heading with its icon, so that `ticket_refs.py check --ticket <ID>` prints for each ID of DONE what it printed before the restyle. Keep its tests in tests/harness/ passing, and add one for a link that gets its kind icon and one for a link that already holds it.\n\nInterface: Module .claude/scripts/bootstrap_harness/tickets/ticket_spec_references.py, class TicketSpecReferences(root: Path, logger: Optional[Logger] = None), with its public methods unchanged: spec_kind(target: Path, text: str) -> Optional[str]; references(ticket_md: Path) -> SpecReferences; section(links: List[SpecLink]) -> str; with_section(text: str, block: str) -> str. It reads the icons through IconList(root) of bootstrap_harness.tickets.icons.icon_list (for_heading, for_kind, every_icon), built in its constructor. section() writes its heading with the icon of the Specifications heading entry, and each link as '- [<kind icon> <text>](<href>)', the kind icon being IconList.for_kind of the link's leading spec ID, and no icon when for_kind gives None. references() reads a link's text without a leading icon of the list (every_icon), so a link is never given two icons and the check compares the same way. It raises nothing new: SEIconListUnreadable of the list propagates as it is. Module .claude/scripts/bootstrap_harness/plans/rendering/plan_view.py, class PlanView: `_prose(text: str) -> str` keeps its signature: a text with a heading-like line is fenced like a text with a fence line. The list gains the entry `review` (section, 🔍, words [Review]).\n\nPlan change approved by the person on 2026-12-22, for the headings that fit no entry of the list:\n- Add one entry `review` to the `document-icons` section of `src/hscaffold/conf/app.yaml`: group `section`, icon 🔍 (no other entry uses it), words `[Review]`. Then, in `.claude/skills/ticket/templates/document-icons.json`, give it as aliases the exact review round titles of the REVIEW.md files of DONE (such as \"Review of T5.12, round 2 (confirm fixes)\", \"Review: T0.08 (round 2, confirm fixes)\" and \"What changed since round 1\") and the \"Verdict: ...\" headings, each as it is written.\n- Add these headings as aliases of entries already in the list: \"Acceptance criteria touched by the fixes\" to `acceptance-criteria` (☑️), \"What I did not check\" to `exceptions` (🚧), \"Open points\" to `follow-ups` (🔜), \"Resolved\" to `question` (❓), each \"Added by the person: ...\" heading to `decision` (📜), and \"Sync and render\" to `evidence` (🧾).\n- In `plan_view.py`, `_prose` also writes a text in a fenced block when one of its lines would read as a Markdown heading (up to three spaces, then one to six `#` and a space or the end of the line), as it already does for a fence line, so that the interface comments of T5.06's plan stop counting as headings. Add a test of it to `tests/harness/plan/test_plan_page.py`, and re-render the plans of DONE whose view changes with `plan.py render --ticket <ID>`, `plan.py check` then printing nothing for them.\n- Keep the tests of tests/harness/icons/ and tests/module/ that read the list passing. A heading that still fits no entry is reported, never given an invented one.\n\nAliases also approved by the person on 2026-12-22, each to an entry already in the list, as written in the pages: the 'What changed ...' headings of the REVIEW.md files (such as 'What changed since the last review', 'What changed since the last round', 'What changed in this round' and 'What changed (in this round)') to `review` (🔍); 'What to look at first' and 'Look first' to `look-first` (🔦); 'Files' to `files` (📁).",
    "done_when": "`python3 .claude/scripts/docs/icons.py check --only tickets --done $DONE` and `python3 .claude/scripts/docs/icons.py same --ref HEAD --only tickets --done $DONE` print nothing and exit 0. For every ID of DONE, `plan.py check --ticket <ID>` and `ticket_refs.py check --ticket <ID>` print what they printed before the restyle.",
    "interface": "Module .claude/scripts/bootstrap_harness/tickets/ticket_spec_references.py, class TicketSpecReferences(root: Path, logger: Optional[Logger] = None), with its public methods unchanged: spec_kind(target: Path, text: str) -> Optional[str]; references(ticket_md: Path) -> SpecReferences; section(links: List[SpecLink]) -> str; with_section(text: str, block: str) -> str. It reads the icons through IconList(root) of bootstrap_harness.tickets.icons.icon_list (for_heading, for_kind, every_icon), built in its constructor. section() writes its heading with the icon of the Specifications heading entry, and each link as '- [<kind icon> <text>](<href>)', the kind icon being IconList.for_kind of the link's leading spec ID, and no icon when for_kind gives None. references() reads a link's text without a leading icon of the list (every_icon), so a link is never given two icons and the check compares the same way. It raises nothing new: SEIconListUnreadable of the list propagates as it is. Module .claude/scripts/bootstrap_harness/plans/rendering/plan_view.py, class PlanView: `_prose(text: str) -> str` keeps its signature: a text with a heading-like line is fenced like a text with a fence line. The list gains the entry `review` (section, 🔍, words [Review]).",
    "wave": 6
  },
  {
    "id": "K21",
    "title": "The conf README names the review icon",
    "agent": "doc-writer",
    "depends_on": [
      "K19"
    ],
    "files": [
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Plan change approved by the person on 2026-12-22: K19 adds the entry `review` (group `section`, icon 🔍, words [Review]) to the `document-icons` section of `src/hscaffold/conf/app.yaml`. Update `src/hscaffold/conf/README.md` where it describes that section, so it stays true; change nothing else. `python3 .claude/scripts/docs/readmes.py check` prints nothing for the file.",
    "done_when": "`src/hscaffold/conf/README.md` describes the `document-icons` section with the new entry, and `python3 .claude/scripts/docs/readmes.py check` prints nothing for it.",
    "interface": "No code: the README of src/hscaffold/conf/ only.",
    "wave": 7
  },
  {
    "id": "K23",
    "title": "DocumentHeading reads a heading's words without its HTML anchor",
    "agent": "implementer",
    "depends_on": [
      "K18"
    ],
    "files": [
      "src/hscaffold/module/document/heading/heading.py",
      "tests/module/document/heading/test_heading.py"
    ],
    "brief": "Plan change approved by the person on 2026-12-23: the restyle of K18 gives every heading an `<a id=...></a>` anchor, so `DocumentHeading.words()` must drop HTML anchor tags before it reads the words. K18 was already integrated when this fix was first added to it, so it is a task of its own.\n\nSpecifications:\n- REQ-T07-09 (the list): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53 (words, IDs and links unchanged): docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n\nSteps:\n1. Add the cases to tests/module/document/heading/test_heading.py first: a heading with an anchor reads the same words as one without, with and without icons, and `same()` holds for the two. Run them and see them fail.\n2. Change `words()` as the interface says, then make every test of the file pass.\n\nInterface: `DocumentHeading` in src/hscaffold/module/document/heading/heading.py keeps its constructor `__init__(self, logger: Optional[Logger] = None) -> None` and its two public methods unchanged in name and signature: `words(self, line: str) -> str` and `same(self, left: str, right: str) -> bool`. `words()` first drops every HTML anchor tag (`<a ...>` and `</a>`) from the line, then splits it as today; the anchor pattern is a `ClassVar` of the class, listed under `Attributes:`. No new exception, no new class, no new file.",
    "done_when": "`uv run pytest tests/module/document/heading -n 2` passes with the new anchor cases, and `python3 .claude/scripts/docs/icons.py check --only specs` prints nothing.",
    "interface": "`DocumentHeading` in src/hscaffold/module/document/heading/heading.py keeps its constructor `__init__(self, logger: Optional[Logger] = None) -> None` and its two public methods unchanged in name and signature: `words(self, line: str) -> str` and `same(self, left: str, right: str) -> bool`. `words()` first drops every HTML anchor tag (`<a ...>` and `</a>`) from the line, then splits it as today; the anchor pattern is a `ClassVar` of the class, listed under `Attributes:`. No new exception, no new class, no new file.",
    "wave": 6
  },
  {
    "id": "K22",
    "title": "The document module README describes the anchor-blind heading",
    "agent": "doc-writer",
    "depends_on": [
      "K23"
    ],
    "files": [
      "src/hscaffold/module/document/README.md"
    ],
    "brief": "Plan change approved by the person on 2026-12-22: K18 makes `DocumentHeading.words()` drop HTML anchor tags (`<a ...></a>`) before it reads a heading's words. Update src/hscaffold/module/document/README.md where it describes the heading comparer, so it stays true, in the README's existing shape (the readme skill), plain British English, no em dash. Change nothing else, and draw no graph.\n\nPlan change approved by the person on 2026-12-23: this task now follows K23, which makes the change. If the README links a graph image (`.graphify/graph.svg`) that is not drawn yet, replace that link with the line `> No code graph: drawn when its phase ends (TKT-29).` so that readmes.py check passes; graphs are drawn only when a phase ends.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/document` prints nothing.",
    "interface": "No code: the README of src/hscaffold/module/document/ only.",
    "wave": 7
  },
  {
    "id": "K24",
    "title": "The tickets merged during the run take the icon list",
    "agent": "implementer",
    "depends_on": [
      "K19"
    ],
    "files": [
      "docs/tickets/T3.11/*.md",
      "docs/tickets/T5.09/*.md",
      "docs/tickets/T5.10/*.md",
      "docs/tickets/T5.12/*.md",
      "docs/tickets/T5.13/*.md",
      "docs/tickets/T5.24/*.md",
      "docs/tickets/T5.29/*.md",
      "docs/tickets/T6.01/*.md",
      "docs/tickets/T6.07/*.md",
      "docs/tickets/T6.08/*.md",
      "docs/tickets/T6.09/*.md",
      "docs/tickets/T6.11/*.md",
      "docs/tickets/T6.15/*.md",
      "docs/tickets/T7.11/*.md",
      "docs/tickets/T8.05/*.md",
      "docs/tickets/T8.06/*.md",
      "docs/tickets/T9.03/*.md",
      "docs/tickets/T9.04/*.md",
      "docs/tickets/T9.05/*.md",
      "docs/tickets/T9.06/*.md",
      "docs/tickets/T5.31/tests-evidences/icons-check.txt",
      "docs/tickets/T5.31/tests-evidences/icons-same.txt"
    ],
    "brief": "Plan change approved by the person on 2026-12-23 (review 1, finding 1): the tickets merged while T5.31 ran still carry the old styling (titles such as `# T5.29: Progress`, `**Status:** 🟡 Planned`, `## 📝 Events`), so `icons.py check --only tickets` fails on them. K19 was already integrated when this was found, so it is a task of its own, with the same rules as K19.\n\nRestyle the TKT-1 documents of these merged tickets with the tool of K12: T3.11, T5.09, T5.10, T5.12, T5.13, T5.24, T5.29, T6.01, T6.07, T6.08, T6.09, T6.11, T6.15, T7.11, T8.05, T8.06, T9.03, T9.04, T9.05, T9.06. TICKET.md, PLAN.md, PROGRESS.md, EXPLAIN.md, IMPLEMENTATION.md and REVIEW.md: only icons and anchors change, and only the command writes. The replacements are K19's: 📝 Events becomes 📆 Events, 📝 Assumptions becomes 🧐, 🔗 Evidence becomes 🧾, ⚙️ How it works becomes 🏗️, and 🟡 Planned in a TICKET.md becomes 📋. tests-evidences/ of those tickets is left as it is, and so is every folder outside this task's files, above all every ticket still open.\n\nSpecifications:\n- REQ-T07-09 (the ticket document sections, criteria 1 to 3 and 8): docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list\n- D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md\n\nSteps, from the root of your worktree:\n1. Build MINE, the IDs above that DoneDefinition().done_tickets(<root>) of bootstrap_harness.tickets.tree.state.done_definition lists as done, and report any ID left out. Build ALL, every ID that done_tickets lists and that has a folder in docs/tickets/.\n2. Record `plan.py check --ticket <ID>` and `ticket_refs.py check --ticket <ID>` for each ID of MINE.\n3. Run `python3 .claude/scripts/docs/icons.py restyle --only tickets --done $MINE`.\n4. Run `python3 .claude/scripts/docs/icons.py check --only tickets --done $ALL` and save its output and exit code in docs/tickets/T5.31/tests-evidences/icons-check.txt; run `python3 .claude/scripts/docs/icons.py same --ref HEAD --only tickets --done $MINE` and save its output and exit code in docs/tickets/T5.31/tests-evidences/icons-same.txt.\n5. Run step 2's checks again: each prints what it printed before.\n\nIf `icons.py check` still names a file outside this task's files, report it in `blocked_by`, and never change it.",
    "done_when": "`python3 .claude/scripts/docs/icons.py check --only tickets --done $ALL` and `python3 .claude/scripts/docs/icons.py same --ref HEAD --only tickets --done $MINE` print nothing and exit 0, their outputs are saved in docs/tickets/T5.31/tests-evidences/icons-check.txt and icons-same.txt, and for every ID of MINE `plan.py check` and `ticket_refs.py check` print what they printed before.",
    "interface": "No code: the TKT-1 documents of the merged tickets listed in the brief, and the two evidence files of T5.31.",
    "wave": 7
  }
]
```

</details>
