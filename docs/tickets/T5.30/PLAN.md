# 🎫 T5.30: The icons of every generated document, from one list

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list)
- [📜 D53](../../specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)
- [📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
- [📌 REQ-T07-09 Every generated document takes its icons from one list](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)
- [📌 REQ-T09-07 Colours and icons in every output](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)
- [📌 REQ-T07-03 Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D32 A colourised terminal with icons](../../specs/06-decisions/product/d32-colourised-terminal-with-icons.md)
- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T5.30 builds one icon list for every document the engine writes. The list is a new `document-icons` section of `conf/app.yaml`, validated by new models in `model/module/document/` (`DocumentIcon`, `DocumentIconCatalog`). New module classes in `module/document/` read it and apply it: `DocumentIcons` (list, placeholder fill, badge), `DocumentHeading` (match a heading by its words) and `DocumentIconLegend` (the legend table).

Templates (spec pages, spec READMEs, `ticket.md`) name list entries with `{{icon:<name>}}`, `{{badge:<name>[:<word>]}}` and `{{legend:icon}}`, so they hold no icons of their own. The Python icons outside the terminal move to the list. The ones that move are the spec page status, the navigation arrows, the PLAN.md status lines and headings, the clarification report icon and the drawn page status. PROGRESS.md and rule pages get their headings from the list. Every check that compares headings (spec sections, flowchart, Contents, TICKET.md sections, plan detection, rule page parts, PROGRESS sections) matches by words. So pages without icons pass as before (D47). The AI tool files and the rule index stay plain (BR-F7-02).

The graph has 19 tasks in 6 waves. Wave 1 is 8 test-writers, one per behaviour. Then come the models and the data, then the document module, then 5 implementers (spec pages, spec checks, ticket documents, PLAN.md, rule pages). Last, 3 doc-writers update the READMEs.

The ticket cannot start until T3.37 merges. The spec-side tasks change code under `src/hscaffold/module/spec/`, and the README task that has to follow (TKT-29, K18) needs `src/hscaffold/module/spec/README.md` and its `.graphify/`, which T3.37 holds. That file is in the plan only because `check_plan.py` requires it. If it must come out, K18 loses only that file, and the ticket needs a follow-up README task.

The relayed user request ("Yes, claim and plan all 15") was addressed to the coordinator. It asks nothing of this planner, so nothing was changed for it.

## 🧐 Assumptions

- The roadmap row's "Done when" is taken as the acceptance criteria, completed by criteria 5 to 7 of the REQ-T07-09 page, which the row's code folders cover.
- No use case or business rule is named for the icons beyond BR-F7-02, so the criteria cite REQ-T07-09, D47 and BR-F7-02.
- The `docs/technical/` folder holds no page on icons, so the technical pages are those of `docs/specs/03-technical/`.
- The relayed user request ('Yes, claim and plan all 15') was addressed to the coordinator. It asks nothing of this planner, so nothing in this plan acts on it (TKT-19).
- The models go in `src/hscaffold/model/module/document/` and their tests in `tests/model/module/document/`, not the roadmap row's `src/hscaffold/model/document/`. AGENT.md (D37) places models in `model/<layer>/<folder>/<entity>/`, and the module layer is the one that uses them.
- The icon list is one section, `document-icons`, of `src/hscaffold/conf/app.yaml`. AGENT.md puts YAML only in `conf/` with one section of `app.yaml` per catalogue.
- An entry carries several words, the first written by default. REQ-T07-09 gives one icon several words (✅ is 'specified, done, passed'), and the terminal's nine states must keep their own word as the first (REQ-T09-07). The word a document writes today for a state is kept: `⬜ to specify`, `✅ specified`, `**Plan:** 🟡 Awaiting approval`, `**Plan:** 🟢 Approved`.
- Templates name entries with `{{icon:<name>}}`, `{{badge:<name>[:<word>]}}` and `{{legend:icon}}`, filled after the template's own placeholders. These forms never match `TemplateRenderer`'s patterns, so the engine's renderer in `engine/` is unchanged.
- Spec check, the TICKET.md check, plan question detection, PROGRESS.md and rule pages read every heading by its words, through `DocumentHeading`. This is how a page without icons gives the same result (D47, criterion 4). It is why `module/spec/check/structure/page/`, `module/spec/coverage/drawing/`, `module/spec/folder/`, `module/spec/screen/` and `module/ticket/progress/` are changed. They are outside the row's code folders, but no open ticket holds them.
- `SpecDocument` (`src/hscaffold/module/spec/tree/document/document.py`) is held by T3.37 and is not changed. So `SpecPageNavigation.UP` becomes `"[Up]("`, the start of every up link, which `SpecDocument.ARROW` still finds in every footer. The flowchart check passes the page's own heading text to `document.diagrams`.
- Criterion 8 of REQ-T07-09 (anchors made from words only) is not among TICKET.md's acceptance criteria. The anchors a link check accepts are computed in `SpecDocument`, which T3.37 holds. This plan leaves it for a follow-up, and the engine writes no anchored link to a heading.
- `src/hscaffold/module/spec/README.md` and its `.graphify/` are held by T3.37. TKT-29 and `check_plan.py` make the task that changes `module/spec` code own them, so K18 owns them and runs only after T3.37 merges. The ticket waits for T3.37 under the start rule (TKT-16).
- `ClarificationReport`'s ❓ is the list's `question` entry. It is not a terminal theme icon, and REQ-T07-09 allows icons in Python only in the terminal package, so it is taken from the list.
- PLAN.md's `AWAITING` and `APPROVED` constants become `awaiting_line()` and `approved_line()`, which give the same text. The tests that used the constants are updated by K07. A PLAN.md written before T5.30 shows as stale until it is rendered again (its headings gain icons). No approval line changes.
- The planner facts file (`tests-evidences/planner-facts.md`) is an agent's input, like the files an AI coding tool loads. It stays plain, in the spirit of BR-F7-02.
- Review notes, timings and the efficiency report (T5.09, T5.12) and generated specifications (T5.13) have no writer in the engine's code yet: no module writes them. They take their icons from this list when their tickets write them, as D53's Consequences say.
- The spec kind catalogues `spec-kinds` and `spec-tree-kinds` of `app.yaml` keep their icons. They are data read by other modules, and `tests/module/spec/check/helpers.py` uses the persona icon 🧑. The persona page template's title takes the list's 👤. Bringing the catalogues onto the list is left to T5.31 or a follow-up.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 3 | [K11](#k11) | 1 of 1 |
| 4 | [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | 5 of 5 |
| 5 | [K18](#k18), [K19](#k19) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the icon list models | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of DocumentIcons, DocumentHeading and DocumentIconLegend | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K03](#k03) Tests over every template, the plain AI files and Python | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the spec page template, navigation and folder icons | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the spec checks matching headings by words | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests of TICKET.md and PROGRESS.md icons | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of PLAN.md icons and its status lines | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of rule page icons and the plain rule index | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) Icon list models | 🐍 implementer | [K01](#k01) | [K11](#k11), [K17](#k17) |
| 2 | [K10](#k10) The icon list in app.yaml and the templates' placeholders | 🐍 implementer | [K02](#k02), [K03](#k03) | [K12](#k12), [K14](#k14), [K18](#k18) |
| 3 | [K11](#k11) DocumentIcons, DocumentHeading and DocumentIconLegend | 🐍 implementer | [K02](#k02), [K09](#k09) | [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) |
| 4 | [K12](#k12) Spec page template, navigation, folder, checks, drawn pages and the clarification report take icons from the list | 🐍 implementer | [K04](#k04), [K05](#k05), [K10](#k10), [K11](#k11) | [K18](#k18) |
| 4 | [K14](#k14) TICKET.md and PROGRESS.md take icons from the list | 🐍 implementer | [K06](#k06), [K10](#k10), [K11](#k11) | [K19](#k19) |
| 4 | [K15](#k15) PLAN.md takes its icons and status lines from the list | 🐍 implementer | [K07](#k07), [K11](#k11) | [K19](#k19) |
| 4 | [K16](#k16) Rule pages take their icons from the list | 🐍 implementer | [K08](#k08), [K11](#k11) | [K19](#k19) |
| 4 | [K17](#k17) READMEs of the new document packages | 📝 doc-writer | [K09](#k09), [K11](#k11) | none |
| 5 | [K18](#k18) README updates of module/spec and conf | 📝 doc-writer | [K10](#k10), [K12](#k12) | none |
| 5 | [K19](#k19) README updates of module/ticket and module/rule | 📝 doc-writer | [K14](#k14), [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the icon list models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of DocumentIcons, DocumentHeading and DocumentIconLegend"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests over every template, the plain AI files and Python"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the spec page template, navigation and folder icons"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the spec checks matching headings by words"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of TICKET.md and PROGRESS.md icons"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of PLAN.md icons and its status lines"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of rule page icons and the plain rule index"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Icon list models"]:::implementer
    K10["K10 · 🐍 implementer<br/>The icon list in app.yaml and the templates' placeholders"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>DocumentIcons, DocumentHeading and DocumentIconLegend"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Spec page template, navigation, folder, checks, drawn pages and the clarification report take icons from the list"]:::implementer
    K14["K14 · 🐍 implementer<br/>TICKET.md and PROGRESS.md take icons from the list"]:::implementer
    K15["K15 · 🐍 implementer<br/>PLAN.md takes its icons and status lines from the list"]:::implementer
    K16["K16 · 🐍 implementer<br/>Rule pages take their icons from the list"]:::implementer
    K17["K17 · 📝 doc-writer<br/>READMEs of the new document packages"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>README updates of module/spec and conf"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>README updates of module/ticket and module/rule"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K10
  K02 --> K11
  K09 --> K11
  K04 --> K12
  K05 --> K12
  K10 --> K12
  K11 --> K12
  K06 --> K14
  K10 --> K14
  K11 --> K14
  K07 --> K15
  K11 --> K15
  K08 --> K16
  K11 --> K16
  K09 --> K17
  K11 --> K17
  K10 --> K18
  K12 --> K18
  K14 --> K19
  K15 --> K19
  K16 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the icon list models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/document/icon/test_icon.py`
- `tests/model/module/document/icon/test_enums.py`
- `tests/model/module/document/catalog/test_catalog.py`

**Done when:** `uv run pytest tests/model/module/document -n 2` collects every test and fails only because `hscaffold.model.module.document` does not exist yet; `uv run ruff check tests/model/module/document` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the Pydantic models of the document icon list, before the code (TKT-4). They hold one entry of the list and the whole list, as REQ-T07-09 states (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criterion 4 and the section 'The icon list') and D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md).

- `tests/model/module/document/icon/test_icon.py`: one `TestDocumentIcon` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Add tests that an empty or blank icon, an icon holding a letter or digit, an empty word list, a blank word, a repeated word, a name that is not kebab-case and a `bool` in place of a string are each refused with their own `SEDocumentIcon...` exception. Use `pytest.mark.parametrize`.
- `tests/model/module/document/icon/test_enums.py`: one `TestEnums` class covering `DocumentIconGroup` (its values are kebab-case and it is `@unique`).
- `tests/model/module/document/catalog/test_catalog.py`: one `TestDocumentIconCatalog` class with the six model tests. Add a test that two entries sharing an icon are refused with `SEDocumentIconCatalogDuplicateIcon`, the message naming both entries and the icon. Add a test that two entries sharing a name are refused with `SEDocumentIconCatalogDuplicateName`, naming the entry. Add a test that an empty list is refused with `SEDocumentIconCatalogInvalidIcons`.

Follow AGENT.md's Tests section: no `__init__.py`, sentence names, the specific exception asserted, real objects only. Models never log. Run `uv run ruff format` on your files.

Interface (the tests and the code meet on it): Models of the document icon list (D37: Pydantic, never dataclasses, import only `hscaffold.model` and `hscaffold.core.exception`, never log):

- `hscaffold/model/module/document/icon/enums.py`: `@unique class DocumentIconGroup(StrEnum)` with `KIND = "kind"`, `NAVIGATION = "navigation"`, `SECTION = "section"`, `STATE = "state"`.
- `hscaffold/model/module/document/icon/icon.py`: `class DocumentIcon(BaseModel)`, `model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)`. Fields, each with `Field(description=...)` and a `@field_validator(..., mode="before")` named `validate_<field>`:
  - `name: str`: stripped, kebab-case (`NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"`), else `SEDocumentIconInvalidName`.
  - `group: DocumentIconGroup`: a value of the enum, else `SEDocumentIconInvalidGroup`.
  - `icon: str`: stripped, not empty, holding no letter, no digit and no space, else `SEDocumentIconInvalidIcon`.
  - `words: List[str]`: a non-empty list of stripped, non-empty, distinct strings, else `SEDocumentIconInvalidWords`. The first word is the one written by default.
  - Every field refuses a `bool` or a value of the wrong type with its own exception. No field has a default, so `None` is refused with the field's exception.
- `hscaffold/model/module/document/icon/exception/document_icon_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.icon.exception`: `SEInvalidDocumentIconException(SEInvalidModelException)` first, then `SEDocumentIconInvalidGroup`, `SEDocumentIconInvalidIcon`, `SEDocumentIconInvalidName` and `SEDocumentIconInvalidWords`, each a subclass of `SEInvalidDocumentIconException`.
- `hscaffold/model/module/document/catalog/catalog.py`: `class DocumentIconCatalog(BaseModel)`, same `model_config`.
  - `icons: List[DocumentIcon]`: a non-empty list, else `SEDocumentIconCatalogInvalidIcons`.
  - `@model_validator(mode="after") validate_unique`: two entries with the same `name` raise `SEDocumentIconCatalogDuplicateName`, naming the name. Two entries with the same `icon` raise `SEDocumentIconCatalogDuplicateIcon`, naming the icon and both entries' names.
- `hscaffold/model/module/document/catalog/exception/document_icon_catalog_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.catalog.exception`: `SEInvalidDocumentIconCatalogException(SEInvalidModelException)` first, then `SEDocumentIconCatalogDuplicateIcon`, `SEDocumentIconCatalogDuplicateName` and `SEDocumentIconCatalogInvalidIcons`, each a subclass of `SEInvalidDocumentIconCatalogException`.
- `SEInvalidModelException` is imported from `hscaffold.core.exception`.

### <a id="k02"></a>K02: Tests of DocumentIcons, DocumentHeading and DocumentIconLegend

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/document/icon/test_list.py`
- `tests/module/document/icon/test_fill.py`
- `tests/module/document/icon/test_terminal.py`
- `tests/module/document/heading/test_heading.py`
- `tests/module/document/legend/test_legend.py`
- `tests/module/document/exception/test_document_errors.py`

**Done when:** `uv run pytest tests/module/document/icon tests/module/document/heading tests/module/document/legend tests/module/document/exception -n 2` collects every test and fails only because `hscaffold.module.document` (and the list in `conf/app.yaml`) do not exist yet; `uv run ruff check tests/module/document` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the module that reads the icon list and gives its icons to documents, before the code. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 4, 7, 9 and 10, and the section 'The icon list'), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) and NFR-ACC-08 (docs/specs/05-non-functional/accessibility.md: an icon always goes with its word).

- `test_list.py` (`TestDocumentIconList`):
  - The shipped list (`DocumentIcons()` reading `conf/app.yaml`) loads and holds every entry name of the interface.
  - A catalog given to the constructor is used as it is.
  - Using a temporary `app.yaml` through `AppConfigFile(path)`, each of these is refused with `SEDocumentIconListInvalid` and the entry named in the message (criterion 4): an icon used twice, an entry with no icon, an entry with no word.
  - A missing section is refused with `SEDocumentIconListUnreadable`.
  - `icon`, `word`, `badge` (default word and a given word), `heading` and `every_icon` work.
  - An unknown name raises `SEDocumentIconUnknown`, and an unknown word raises `SEDocumentIconWordUnknown`.
- `test_fill.py` (`TestDocumentIconFill`):
  - `fill` replaces `{{icon:x}}`, `{{badge:x}}` and `{{badge:x:word with spaces}}`.
  - `{{legend:icon}}` becomes the legend.
  - `{{ project.name }}` and `{{ticket}}` placeholders stay untouched.
  - A text without placeholders comes back unchanged.
  - An unknown entry raises.
- `test_terminal.py` (`TestTerminalAgreement`, criterion 6 of TICKET.md): for each `LineKind` of `hscaffold.core.terminal.output.theme.enums`, the list's state entry named by the kind's value has `Theme.ICONS[kind]` as its icon and `Theme.WORDS[kind]` as its first word.
- `test_heading.py` (`TestDocumentHeading`): the `words` examples of the interface, a heading with a variation-selector icon (`## ☑️ Acceptance criteria`), and `same`.
- `test_legend.py` (`TestDocumentIconLegend`): the exact shape of `render` on a small catalog, groups in order and empty groups left out. The shipped list's legend holds every icon with its words.
- `test_document_errors.py` (`TestDocumentErrors`): each error subclasses `SEDocumentError` and has `EXIT_CODE == ExitCode.FAILURE`.

No `unittest.mock`. Build catalogs from the real models.

Interface (the tests and the code meet on it): Document icon list module (`hscaffold.module.document`, on the models below):

- Models (from `hscaffold.model.module.document`):
  - `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, frozen, `extra="forbid"`.
  - `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`KIND`, `NAVIGATION`, `SECTION`, `STATE`, values `kind`, `navigation`, `section`, `state`).
  - `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`, refusing a duplicate name or icon.
- `hscaffold/module/document/exception/document_errors.py`, re-exported in a sorted `__all__` by `hscaffold.module.document.exception`:
  - `SEDocumentError(SEError)`, then `SEDocumentIconListInvalid`, `SEDocumentIconListUnreadable`, `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`, each a subclass of `SEDocumentError`.
  - Each has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`) and is raised with two arguments, the cause then the remedy.
- `hscaffold/module/document/icon/icon.py`: `class DocumentIcons`.
  - Class constants: `SECTION: ClassVar[str] = "document-icons"`, `LIST_KEY: ClassVar[str] = "icons"`, `ICON_PATTERN: ClassVar[Pattern[str]]` matching `{{icon:<kebab name>}}`, `BADGE_PATTERN: ClassVar[Pattern[str]]` matching `{{badge:<kebab name>}}` and `{{badge:<kebab name>:<word, no braces>}}`, and `LEGEND_PLACEHOLDER: ClassVar[str] = "{{legend:icon}}"`.
  - `def __init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. With no catalog, the list is read once, lazily, from `app_config.section("document-icons")["icons"]`. The `AppConfigFile` is `hscaffold.core.config.app.file.AppConfigFile`, a new one when `None`.
  - `def catalog(self) -> DocumentIconCatalog`. Raises `SEDocumentIconListUnreadable` when the section is missing or unreadable, or is not a mapping with a list under `icons`. Raises `SEDocumentIconListInvalid` when an entry is refused by `DocumentIcon` (the message names the entry by its `name`, or by its position when it has none, and the cause) or when the catalog is refused (duplicate icon or name, both named).
  - `def entry(self, name: str) -> DocumentIcon`: raises `SEDocumentIconUnknown`, naming the name.
  - `def icon(self, name: str) -> str`.
  - `def word(self, name: str) -> str`: the entry's first word.
  - `def badge(self, name: str, word: Optional[str] = None) -> str`: `"<icon> <word>"`, the first word when `None`. Raises `SEDocumentIconUnknown`, or `SEDocumentIconWordUnknown` when the word is not one of the entry's words.
  - `def heading(self, level: int, name: str, text: str) -> str`: `"<level times #> <icon> <text>"`.
  - `def every_icon(self) -> List[str]`: the icons in list order.
  - `def fill(self, text: str) -> str`: each `{{icon:<name>}}` becomes the icon, each `{{badge:<name>}}` or `{{badge:<name>:<word>}}` the badge, and `{{legend:icon}}` becomes `DocumentIconLegend().render(self.catalog())`. Every other text, `{{ name }}` and `{{ dotted.name }}` placeholders included, is left as it is. Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`.
- `hscaffold/module/document/heading/heading.py`: `class DocumentHeading`.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`.
  - `def words(self, line: str) -> str`: right-strips the line, keeps a leading run of `#` and the space after it, then drops every leading whitespace-separated token that holds no letter and no digit. Examples: `## 📑 Summary` gives `## Summary`, `## Summary` gives `## Summary`, `📑 Summary` gives `Summary`, `# 📜 D53 One list` gives `# D53 One list`, `## ☑️ Acceptance criteria` gives `## Acceptance criteria`.
  - `def same(self, left: str, right: str) -> bool`: `words(left) == words(right)`.
- `hscaffold/module/document/legend/legend.py`: `class DocumentIconLegend`.
  - `GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]] = {STATE: "States", KIND: "Kinds of item", SECTION: "Sections", NAVIGATION: "Navigation"}`.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`.
  - `def render(self, catalog: DocumentIconCatalog) -> str`: for each group, in the order state, kind, section, navigation, that has entries, writes a line `**<title>**`, a blank line, `| Icon | Meaning |`, `|---|---|`, then one row `| <icon> | <words joined by ", "> |` per entry in list order. Groups are separated by one blank line. No trailing line end.

The shipped list (`document-icons` of `conf/app.yaml`), entry name, icon, (words):
- State (`state`): not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥 (backlog); planned 📋 (planned); in-review 👀 (in review); merged 🏁 (merged); failed ❌ (failed); blocked ⛔ (blocked); waiting ⏳ (waiting); skipped ⏭️ (skipped); warning ⚠️ (warning); information ℹ️ (information); next-step 💡 (next step); refused 🔒 (refused); out-of-scope 🚫 (Out of scope, withdrawn).
- Kind (`kind`): home 🏠; specifications 📚; vision 🎯; persona 👤; team 👥; functional-capability 🧩; technical-capability ⚙️; non-functional 🎚️; use-case 📝; flow 🔀; rule 📏; entity 🗃️; screen 🖥️; requirement 📌; interface 🔌; decision 📜; question ❓; template 🧱; phase 🛣️; epic 🪜; sprint 🗓️; ticket 🎫; wave 🌊; task 🔧; interview 🎤.
- Section (`section`): summary 📑; contents 🗂️; statement 🗣️; why 💭; context 🗺️; purpose 🧭; options ⚖️; choice 🔑; decided-by 🖋️; consequences 🌱; examples 🔎; exceptions 🚧; configurable 🎛️; fields 🏷️; relations 🧬; lifecycle ♻️; format 🛂; applies-to 📍; used-by 🔗; trigger ⚡; frequency ⏰; preconditions 🛫; postconditions 🛬; main-flow 👣; alternative-flows 🛤️; errors 🚨; sequence-diagram 🎬; operations 🕹️; implementations 🪛; versioning 🔖; ai-involvement 🤖; files 📁; acceptance-criteria ☑️; measure 📊; priority 🚦; tests 🧪; mock-up 🖼️; non-interactive ⌨️; narrow-terminals 📟; accessibility ♿; pains 🩹; daily-tasks ☀️; occasional-tasks 🌙; environment 💻; skill-level 🎓; scope 🧺; dependencies ⛓️; exit-criteria 🚪; demo 📽️; risks 🎲; how-to-read 📖; icon-legend 🔣; delivers 🔭; what-changed 🆕; builds-on 🏗️; assumptions 🧐; dependency-graph 🕸️; events 📆; timings ⏱️; tokens 🪙; evidence 🧾; look-first 🔦; follow-ups 🔜; rework 🔁; levers 🧰; enforcement 🛡️.
- Navigation (`navigation`): previous ⬅️ (previous); up ⬆️ (Up); next ➡️ (next).
- The state entries named by a `LineKind` value (done, failed, warning, information, waiting, running, skipped, refused, next-step) have the terminal's icon and, as their first word, the terminal's word (`Theme.ICONS`, `Theme.WORDS`).

### <a id="k03"></a>K03: Tests over every template, the plain AI files and Python

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/document/template/test_icon.py`
- `tests/module/document/template/test_plain.py`
- `tests/module/document/template/test_change.py`
- `tests/module/document/template/test_source.py`
- `src/hscaffold/module/spec/change/page/page.py`
- `src/hscaffold/module/spec/change/readme/readme.py`

**Done when:** `uv run pytest tests/module/document/template -n 2` collects every test and fails only for missing code or data, never for a test error; `uv run ruff check tests/module/document/template` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests that hold the icon list across the whole engine, before the code. They apply REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 5, 6 and 11 and its Tests section), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). They cover acceptance criteria 1, 3 and 5 of docs/tickets/T5.30/TICKET.md.

- `test_icon.py` (`TestTemplateIcons`, criterion 1): for every `*.md` file under `src/hscaffold/conf/templates/spec/` and `src/hscaffold/conf/templates/ticket/ticket.md`, found by a glob so that a template added later is covered unchanged:
  - the first `# ` line and each `## ` line outside code fences starts, after the `#`s and one space, with a `{{icon:<name>}}` placeholder naming an entry of the shipped list;
  - each `**Status:**` line holds a `{{badge:<name>...}}` naming a state entry;
  - after `DocumentIcons().fill`, no heading lacks its icon.
- `test_plain.py` (`TestPlainTemplates`, criterion 5 and BR-F7-02): no file under `src/hscaffold/conf/templates/adapter/ai/` and none of `conf/templates/ticket/planner.md`, `ticket-writer.md`, `run/worker.md` and `run/integrator.md` holds an icon of the list (`DocumentIcons().every_icon()`) or a `{{icon:`, `{{badge:` or `{{legend:` placeholder.
- `test_source.py` (`TestNoIconInSource`, criterion 6 of REQ-T07-09): no file under `src/hscaffold/conf/templates/` holds an icon of the list. No string constant (scan with `ast`) of a Python file of `src/hscaffold/` outside `core/terminal/` holds an icon of the list. Add a self-test that the scan finds one planted icon in a `tmp_path` tree.
- `test_change.py` (`TestIconChange`, criterion 3): build a `DocumentIcons` on a `DocumentIconCatalog` equal to the shipped one but with new icons for `ticket`, `rule`, `wave`, `up`, `summary` and `not-started`. Check that the new icons appear, and the old ones are gone, in each of these:
  - every filled spec and ticket template;
  - `SpecPageTemplate(icons=...).status()`;
  - `SpecPageNavigation(icons=...).footer(None)`;
  - `TicketPlanFile(folder, icons=...).render(waves)` and `.awaiting_line()`;
  - a `PROGRESS.md` written by `TicketProgressFile(folder, icons=...)` through one of its existing public methods;
  - `RulePageFile(icons=...).render_page(page)`.

These tests pass only once every other task of the plan is done. That is expected.

Interface (the tests and the code meet on it): Placeholders a template writes. They are filled by `hscaffold.module.document.icon.icon.DocumentIcons.fill(text: str) -> str` after the template's own placeholders:
- `{{icon:<name>}}` becomes the icon of the entry.
- `{{badge:<name>}}` becomes `"<icon> <first word>"`, and `{{badge:<name>:<word>}}` becomes `"<icon> <word>"`.
- `{{legend:icon}}` becomes the legend.
- Templates name entries only. No template and no Python file outside `src/hscaffold/core/terminal/` writes an icon of the list.

`DocumentIcons`:
- `__init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`.
- `catalog() -> DocumentIconCatalog`, `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, `fill(text: str) -> str`.
- Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.

Models:
- `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`.
- `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, `group` in `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`kind`, `navigation`, `section`, `state`).

The list lives in section `document-icons`, key `icons`, of `src/hscaffold/conf/app.yaml`. Each item has the keys `name`, `group`, `icon` and `words`. Entry name, icon, (words):
- States: not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥; planned 📋; in-review 👀 (in review); merged 🏁; failed ❌; blocked ⛔; waiting ⏳; skipped ⏭️; warning ⚠️; information ℹ️; next-step 💡 (next step); refused 🔒; out-of-scope 🚫 (Out of scope, withdrawn).
- Kinds: home 🏠, specifications 📚, vision 🎯, persona 👤, team 👥, functional-capability 🧩, technical-capability ⚙️, non-functional 🎚️, use-case 📝, flow 🔀, rule 📏, entity 🗃️, screen 🖥️, requirement 📌, interface 🔌, decision 📜, question ❓, template 🧱, phase 🛣️, epic 🪜, sprint 🗓️, ticket 🎫, wave 🌊, task 🔧, interview 🎤.
- Sections: summary 📑, contents 🗂️, statement 🗣️, why 💭, context 🗺️, purpose 🧭, options ⚖️, choice 🔑, decided-by 🖋️, consequences 🌱, examples 🔎, exceptions 🚧, configurable 🎛️, fields 🏷️, relations 🧬, lifecycle ♻️, format 🛂, applies-to 📍, used-by 🔗, trigger ⚡, frequency ⏰, preconditions 🛫, postconditions 🛬, main-flow 👣, alternative-flows 🛤️, errors 🚨, sequence-diagram 🎬, operations 🕹️, implementations 🪛, versioning 🔖, ai-involvement 🤖, files 📁, acceptance-criteria ☑️, measure 📊, priority 🚦, tests 🧪, mock-up 🖼️, non-interactive ⌨️, narrow-terminals 📟, accessibility ♿, pains 🩹, daily-tasks ☀️, occasional-tasks 🌙, environment 💻, skill-level 🎓, scope 🧺, dependencies ⛓️, exit-criteria 🚪, demo 📽️, risks 🎲, how-to-read 📖, icon-legend 🔣, delivers 🔭, what-changed 🆕, builds-on 🏗️, assumptions 🧐, dependency-graph 🕸️, events 📆, timings ⏱️, tokens 🪙, evidence 🧾, look-first 🔦, follow-ups 🔜, rework 🔁, levers 🧰, enforcement 🛡️.
- Navigation: previous ⬅️, up ⬆️ (Up), next ➡️.

The renderers, each taking `icons: Optional[DocumentIcons] = None` (a new one when `None`), the logger staying last:
- `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `status() -> str` (`"⬜ to specify"`).
- `hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation(icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `footer(previous_link: Optional[str]) -> str` (`"⬆️ [Up](README.md)"`).
- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render(waves: List[List[PlanTask]]) -> str` (headings `## 🌊 Waves`, `## 🕸️ Dependency graph`, `## 🔧 Tasks`, task headings `### 🔧 <id>: <title>`), `awaiting_line() -> str` (`"**Plan:** 🟡 Awaiting approval"`), `approved_line() -> str` (`"**Plan:** 🟢 Approved"`).
- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: writes `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`. Its existing public methods keep their names and signatures.
- `hscaffold.module.rule.index.page.page.RulePageFile(text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render_page(page: RulePage) -> str` gives `# <a id="<anchor>"></a>📏 <ID>: <title>`, `## 📏 Rule`, `## 💭 Why`, `## 🛡️ Check`.

### <a id="k04"></a>K04: Tests of the spec page template, navigation and folder icons

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/page/template/test_icon.py`
- `tests/module/spec/page/template/test_template.py`
- `tests/module/spec/page/template/test_check.py`
- `tests/module/spec/page/navigation/test_icon.py`
- `tests/module/spec/page/navigation/test_link.py`
- `tests/module/spec/page/navigation/test_contents.py`
- `tests/module/spec/folder/test_legend.py`
- `tests/module/spec/folder/test_render.py`

**Done when:** `uv run pytest tests/module/spec/page tests/module/spec/folder -n 2` collects every test and fails only because the code or the templates are not changed yet; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests that the specification pages, their indexes and their templates take their icons from the list, before the code. They apply REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 9, 10 and 12), REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). They cover TICKET.md criteria 1 and 7.

New test files:
- `tests/module/spec/page/template/test_icon.py` (`TestSpecPageTemplateIcons`):
  - `status()` is `⬜ to specify`.
  - `text()` of every shipped kind holds no `{{icon:` placeholder left and has an icon on every `## ` heading.
  - An override without icons is used as it is and passes `check_sections` (criterion 12).
  - An override with icons on headings whose words are the required ones passes.
  - An override that drops a required section is still refused with `SESpecTemplateSectionRemoved`.
  - `page()` writes `**Status:** ⬜ to specify`.
- `tests/module/spec/page/navigation/test_icon.py` (`TestSpecPageNavigationIcons`):
  - `footer(None)` and `footer(link)` take ⬅️ and ⬆️ from the list.
  - `linked()` appends `➡️ <link>` to a footer with icons and to a hand-written one, replacing an existing next part.
  - `listed()` writes the ⬜ status cell.
  - `listed_ids` and `listed` find a Contents section written `## 🗂️ Contents` and one written `## Contents`.
  - A `DocumentIcons` on a changed catalog changes the arrows.
- `tests/module/spec/folder/test_legend.py` (`TestSpecFolderLegend`, criterion 7): `SpecFolder.render(config)` writes a root `README.md` that holds the legend generated from the list (each icon with its words, under `## 🔣 Icon legend`), page templates with icons on every heading and no placeholder left, and an override used as it is.

Update the existing `test_template.py`, `test_check.py`, `test_link.py`, `test_contents.py` and `test_render.py` only where they assert the old literal texts (`SpecPageTemplate.STATUS`, `SpecPageNavigation.PREVIOUS`, `NEXT`, `ROW_STATUS`, the old `UP`, headings without icons). Keep what each test checks. Reuse the fixtures and helpers those folders already have. Do not change files outside your list.

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`"<icon> <word>"`), `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, and `fill(text: str) -> str`, which replaces `{{icon:<name>}}`, `{{badge:<name>}}`, `{{badge:<name>:<word>}}` and `{{legend:icon}}` and leaves `{{ name }}` placeholders alone.
- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` drops the leading icon tokens after the `#`s (`## 🗂️ Contents` gives `## Contents`); `same(left: str, right: str) -> bool`.
- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.
- Entries used: `not-started` ⬜ (words include `to specify`), `previous` ⬅️, `up` ⬆️, `next` ➡️, `contents` 🗂️, `icon-legend` 🔣.

`hscaffold.module.spec.page.template.template.SpecPageTemplate`:
- `STATUS` is removed, as it held an icon.
- `STATUS_ENTRY: ClassVar[str] = "not-started"`, `STATUS_WORD: ClassVar[str] = "to specify"`. `STATUS_PREFIX`, `SECTION_PREFIX`, `FENCE`, `TEMPLATES_FOLDER`, `SECTION` and `TEMPLATES_OWNER` are unchanged.
- `def __init__(self, folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. Attributes `icons` (DocumentIcons) and `heading` (DocumentHeading).
- `def status(self) -> str`: `icons.badge(STATUS_ENTRY, STATUS_WORD)`, that is `"⬜ to specify"`.
- `def sections(self, text: str) -> List[str]`: unchanged, the raw `## ` lines with their icons.
- `def check_sections(self, template: SpecTemplate, text: str, source: str) -> None`: a required section, written by its words (`"## Flowchart"`), is present when a section of the text has the same words. Raises `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved` as before.
- `def text(self, root: Path, specs_folder: str, kind: SpecKind, config: HarnessConfig) -> str`: as before, then `icons.fill` on the merged text. A shipped template gets its icons. An override is used as it is, its placeholders filled.
- `def page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the status line is `f"{STATUS_PREFIX} {self.status()}"`.

`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)` keeps `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None)`.

`hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation`:
- `PREVIOUS`, `NEXT` and `ROW_STATUS` are removed.
- `UP: ClassVar[str] = "[Up]("`: the start of every up link, which `SpecDocument.ARROW` reads with `UP.split()[0]`.
- `UP_LINK: ClassVar[str] = "[Up](README.md)"`, `PREVIOUS_ENTRY: ClassVar[str] = "previous"`, `UP_ENTRY: ClassVar[str] = "up"`, `NEXT_ENTRY: ClassVar[str] = "next"`, `ROW_STATUS_ENTRY: ClassVar[str] = "not-started"`.
- `SEPARATOR`, `FOOTER_SEPARATOR`, `RULE`, `HEADING`, `CONTENTS` (`"## Contents"`), `TABLE_HEADER`, `TABLE_RULE` and `ROW_CELLS` are unchanged.
- `def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `footer(previous_link: Optional[str]) -> str`: `"⬆️ [Up](README.md)"`, or `"⬅️ <link> · ⬆️ [Up](README.md)"`, icons from the list.
- `linked(text: str, path: Path, next_link: str) -> str`: the footer is the last non-blank line after the last rule that holds `UP`. It appends `" · ➡️ <link>"`, replacing an existing next part. Raises `SESpecNavigationUnparsable` as before.
- `listed(text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the new row's status cell is `icons.icon("not-started")`.
- `listed_ids` and `listed` find the Contents section by its words.
- `breadcrumb` and `link` are unchanged.

`hscaffold.module.spec.folder.folder.SpecFolder`:
- `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `render(config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: each file's final text, after the override merge, goes through `icons.fill`. The root `README.md` template holds `## {{icon:icon-legend}} Icon legend` followed by `{{legend:icon}}`, so the written home page holds the legend. Overriding page templates are checked by words as before.

The spec templates of `src/hscaffold/conf/templates/spec/` write `# {{icon:<kind>}} <Title>`, `**Status:** {{badge:<state>:<word>}}` and `## {{icon:<section>}} <Words>`.

### <a id="k05"></a>K05: Tests of the spec checks matching headings by words

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/structure/page/test_words.py`
- `tests/module/spec/check/structure/page/test_section.py`
- `tests/module/spec/check/structure/page/test_flowchart.py`
- `tests/module/spec/check/structure/page/test_navigation.py`
- `tests/module/spec/check/test_icon.py`
- `tests/module/spec/coverage/drawing/test_drawing.py`
- `tests/module/spec/clarification/report/test_report.py`

**Done when:** `uv run pytest tests/module/spec/check tests/module/spec/coverage/drawing tests/module/spec/clarification/report -n 2` collects every test and fails only for missing code or data; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests that `hscaffold spec check` reads a heading by its words. A page written before the icons, or by hand without them, then passes as it did, and a page written with the icons passes too. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 6 and 9 and its Tests section) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). It covers TICKET.md criterion 4 (docs/tickets/T5.30/TICKET.md).

- `tests/module/spec/check/structure/page/test_words.py` (`TestSectionWords`):
  - `SpecSectionCheck` gives no finding on a page whose headings carry icons when the template's do not, and the reverse.
  - Order, repeat, extra and missing findings are judged on the words.
  - `SpecFlowchartCheck` finds the diagrams under `## 🔀 Flowchart` and `## 🎬 Sequence diagram` as under the plain headings.
  - `SpecNavigationCheck` finds a Contents section written `## 🗂️ Contents`.
- `tests/module/spec/check/test_icon.py` (`TestSpecCheckIcons`, criterion 4): build one sample specifications folder twice, once with icons on its titles and headings and once without, using the helpers of `tests/module/spec/check/helpers.py` (read only, not changed). Run the spec check (`SpecCheck.check()` or the findings) on both and assert the same exit code and the same findings, by rule and line. A page created by the engine from the shipped templates passes the section and flowchart checks.
- In `tests/module/spec/coverage/drawing/test_drawing.py`, a drawn page keeps its status line text, now built from the list, and its sections are found by words.
- In `tests/module/spec/clarification/report/test_report.py`, `ClarificationReport.ICON` is gone and the report shows the list's `question` icon ❓.

Update the existing `test_section.py`, `test_flowchart.py` and `test_navigation.py` only where they assert texts that change. Keep what they check. Do not change `tests/module/spec/check/helpers.py` or any file outside your list.

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`:
  - `words(line: str) -> str`: right-strips the line, keeps the leading `#`s and their space, and drops each leading token with no letter and no digit. `## 🔀 Flowchart` gives `## Flowchart`, `🔀 Flowchart` gives `Flowchart`.
  - `same(left: str, right: str) -> bool`.
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `fill(text: str) -> str`.
- Entries used: `question` ❓, `running` 🔄 (words include `proposed`), `not-started` ⬜ (words include `to specify`).

Unchanged in name and constructor:
- `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck(templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None)`: a page heading and a template heading are the same section when `DocumentHeading.words` gives the same text. Order, repeats, extras, blanks and missing sections are judged on the words. Messages quote the headings as before.
- `hscaffold.module.spec.check.structure.page.flowchart.SpecFlowchartCheck(logger: Optional[Logger] = None)`: `FLOWCHART = "## Flowchart"` and `SEQUENCE` keep their words-only text. The page's section with the same words is found, and its diagrams are read with `document.diagrams(<that heading as the page writes it>)`.
- `hscaffold.module.spec.check.structure.page.navigation.SpecNavigationCheck(logger: Optional[Logger] = None)`: finds a README's Contents section by its words.
- `hscaffold.module.spec.coverage.drawing.drawing.SpecPageDrawing(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`: the template status line it replaces is `f"{SpecPageTemplate.STATUS_PREFIX} {SpecPageTemplate().status()}"`. Its own `STATUS` keeps its text but is built with `DocumentIcons().badge(...)` on the state entry of the same icon, so no icon is written in Python. Headings are compared by words.
- `hscaffold.module.spec.clarification.report.report.ClarificationReport`: `ICON` is removed. `ICON_ENTRY: ClassVar[str] = "question"`. `def __init__(self, console: TerminalConsole, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. The icon is `icons.icon(ICON_ENTRY)` (❓).

From `hscaffold.module.spec.page.template.template.SpecPageTemplate`: `STATUS_PREFIX = "**Status:**"`, `STATUS_ENTRY = "not-started"`, `STATUS_WORD = "to specify"`, `status() -> str` (`"⬜ to specify"`). `sections(text: str) -> List[str]` returns the raw `## ` lines, icons kept.

`hscaffold.module.spec.check.check.SpecCheck` is unchanged.

### <a id="k06"></a>K06: Tests of TICKET.md and PROGRESS.md icons

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/opening/test_icon.py`
- `tests/module/ticket/opening/test_template.py`
- `tests/module/ticket/opening/test_opening.py`
- `tests/module/ticket/opening/helpers.py`
- `tests/module/ticket/opening/check/test_words.py`
- `tests/module/ticket/progress/test_icon.py`
- `tests/module/ticket/progress/test_file.py`
- `tests/module/ticket/plan/question/detection/test_words.py`

**Done when:** `uv run pytest tests/module/ticket/opening tests/module/ticket/progress tests/module/ticket/plan/question/detection -n 2` collects every test and fails only for missing code or template changes; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests that `TICKET.md` and `PROGRESS.md` take their icons from the list, and that a ticket document written before the icons still reads as before. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 3 and 9), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `tests/module/ticket/opening/test_icon.py` (`TestTicketPageIcons`): `TicketOpening.render(...)` on the shipped `ticket.md` writes the title and each section with its icon, as the interface lists, with no placeholder left. A `TicketOpening` given a `DocumentIcons` on a changed catalog writes the new icons.
- `tests/module/ticket/opening/check/test_words.py` (`TestTicketCheckWords`): `TicketCheck.problems` accepts a page whose sections carry icons and one whose sections do not, and still names a missing section.
- `tests/module/ticket/progress/test_icon.py` (`TestProgressIcons`):
  - A new `PROGRESS.md` gets `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`.
  - A file written before, with `# Progress of <ID>`, `## Assumptions` and `## Events`, is extended in place: its sections are found by words, its headings kept as written, and no second section is added.
- `tests/module/ticket/plan/question/detection/test_words.py` (`TestLeftOutWords`): `PlanQuestionDetection` leaves out the `Out of scope` and `Assumptions` sections whether they carry icons or not.

Update `test_template.py`, `test_opening.py`, `helpers.py` and `tests/module/ticket/progress/test_file.py` only where they assert the old literal texts. Read the existing tests first to reuse their fixtures and to find `TicketProgressFile`'s public methods. Do not change files outside your list.

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `fill(text: str) -> str` (replaces `{{icon:<name>}}`, `{{badge:<name>[:<word>]}}` and `{{legend:icon}}`, and leaves `{{name}}` placeholders alone).
- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 🧐 Assumptions` gives `## Assumptions`), `same(left: str, right: str) -> bool`.
- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.
- Entries used: `ticket` 🎫, `phase` 🛣️, `delivers` 🔭, `specifications` 📚, `acceptance-criteria` ☑️, `out-of-scope` 🚫, `assumptions` 🧐, `events` 📆.

`hscaffold.module.ticket.opening.opening.TicketOpening(TicketFlow)`:
- `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str`: `TemplateRenderer().fill(template, values)`, then `self.icons.fill(...)`.
- The shipped `conf/templates/ticket/ticket.md` writes `# {{icon:ticket}} {{ticket}}: {{title}}`, `## {{icon:phase}} Roadmap`, `## {{icon:delivers}} What it delivers`, `## {{icon:specifications}} Specifications`, `## {{icon:acceptance-criteria}} Acceptance criteria` and `## {{icon:out-of-scope}} Out of scope`. A rendered page reads `# 🎫 T5.30: <title>`, `## 🛣️ Roadmap`, `## 🔭 What it delivers`, `## 📚 Specifications`, `## ☑️ Acceptance criteria`, `## 🚫 Out of scope`.
- `open_ticket` and the other members are unchanged.

`hscaffold.module.ticket.opening.check.check.TicketCheck`: `SECTIONS` is unchanged, the words-only headings (`"## Roadmap"` ...). `problems(text: str, folder: Path, specs: bool = True) -> List[str]` counts a section present when a line has the same words (`DocumentHeading.same`). Constructor unchanged.

`hscaffold.module.ticket.progress.progress.TicketProgressFile`:
- `def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `HEADER = "# Progress of {ticket}"`, `ASSUMPTIONS = "## Assumptions"` and `EVENTS = "## Events"` are unchanged, words only.
- New constants: `TITLE_ENTRY: ClassVar[str] = "ticket"`, `ASSUMPTIONS_ENTRY: ClassVar[str] = "assumptions"`, `EVENTS_ENTRY: ClassVar[str] = "events"`.
- A new file is written with `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`.
- An existing file's sections are found by their words, so a file with `## Assumptions` is extended in place, its headings kept as written.
- Its public methods keep their names and signatures.

`hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection`: `LEFT_OUT = ("## Out of scope", "## Assumptions")` is unchanged. A `TICKET.md` line is left out when its words match one of them. Constructor unchanged.

### <a id="k07"></a>K07: Tests of PLAN.md icons and its status lines

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/document/test_icon.py`
- `tests/module/ticket/plan/document/test_file.py`
- `tests/module/ticket/plan/document/test_view.py`
- `tests/module/ticket/plan/approval/test_gate.py`
- `tests/module/ticket/plan/question/review/helpers.py`
- `tests/module/ticket/plan/question/review/test_answer.py`
- `tests/module/ticket/plan/helpers.py`
- `tests/module/ticket/run/helpers.py`
- `tests/command/ticket/test_run.py`

**Done when:** `uv run pytest tests/module/ticket/plan tests/module/ticket/run tests/command/ticket/test_run.py -n 2` collects every test and fails only for missing code; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests that `PLAN.md` takes its icons from the list: its title, its sections, its task headings and its two status lines. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 3 and 6) and D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md). The status lines keep exactly today's text (`**Plan:** 🟡 Awaiting approval`, `**Plan:** 🟢 Approved`), so the approval a person writes does not change (D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `tests/module/ticket/plan/document/test_icon.py` (`TestPlanIcons`):
  - `awaiting_line()` and `approved_line()` return those exact texts.
  - `write()` puts `awaiting_line()` first and the title `# 🎫 Plan of <ID>: <title>`.
  - `render()` writes `## 🌊 Waves`, `## 🕸️ Dependency graph`, `## 🔧 Tasks` and `### 🔧 <id>: <title>`.
  - `approved()` is true only when the first line equals `approved_line()`.
  - `void()` writes `awaiting_line()`.
  - A `TicketPlanFile` given a `DocumentIcons` on a changed catalog writes the new icons.
  - `TicketPlanFile.AWAITING` and `.APPROVED` no longer exist.
- Replace every use of `TicketPlanFile.AWAITING` and `TicketPlanFile.APPROVED` in your listed files with `TicketPlanFile(<folder>).awaiting_line()` and `.approved_line()`. Those files are `test_file.py`, `question/review/helpers.py`, `question/review/test_answer.py`, `tests/module/ticket/run/helpers.py` and `tests/command/ticket/test_run.py`.
- Update `test_view.py`, `test_gate.py` and `tests/module/ticket/plan/helpers.py` where they assert old headings or the gate's messages naming the approved line.

Keep what each test checks. Do not change files outside your list.

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`"<icon> <word>"`), `heading(level: int, name: str, text: str) -> str` (`"<#s> <icon> <text>"`). Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.
- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.
- Entries used: `awaiting` 🟡 (words `Awaiting approval`, `Awaiting code review`), `approved` 🟢 (words `Approved`, `ready`), `ticket` 🎫, `wave` 🌊, `dependency-graph` 🕸️, `task` 🔧.

`hscaffold.module.ticket.plan.document.document.TicketPlanFile`:
- `AWAITING` and `APPROVED` are removed, as they held icons.
- New constants: `PLAN_PREFIX: ClassVar[str] = "**Plan:**"`, `AWAITING_ENTRY: ClassVar[str] = "awaiting"`, `AWAITING_WORD: ClassVar[str] = "Awaiting approval"`, `APPROVED_ENTRY: ClassVar[str] = "approved"`, `APPROVED_WORD: ClassVar[str] = "Approved"`, `TITLE_ENTRY: ClassVar[str] = "ticket"`, `WAVES_ENTRY: ClassVar[str] = "wave"`, `GRAPH_ENTRY: ClassVar[str] = "dependency-graph"`, `TASKS_ENTRY: ClassVar[str] = "task"`. The other constants are unchanged.
- `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `def awaiting_line(self) -> str`: `f"{PLAN_PREFIX} {icons.badge(AWAITING_ENTRY, AWAITING_WORD)}"`, that is `"**Plan:** 🟡 Awaiting approval"`.
- `def approved_line(self) -> str`: `"**Plan:** 🟢 Approved"`.
- `write(title: str, tasks: List[PlanTask]) -> None`: first line `awaiting_line()`, title `# 🎫 Plan of <folder name>: <title>`.
- `approved() -> bool`: `lines[0] == approved_line()`.
- `void() -> None`: writes `awaiting_line()` in place of the first line.
- `render(waves: List[List[PlanTask]]) -> str`: `## 🌊 Waves`, `## 🕸️ Dependency graph` and `## 🔧 Tasks`, each task section headed `### 🔧 <id>: <title>`. Tables and Mermaid are otherwise unchanged.
- `show(...)` names `approved_line()` in its 'To approve' line.
- `tasks`, `waves`, `push`, `current`, `digest` and `exists` are unchanged.

`hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate`: constructor unchanged. Its messages name `TicketPlanFile(folder).approved_line()` instead of `TicketPlanFile.APPROVED`.

### <a id="k08"></a>K08: Tests of rule page icons and the plain rule index

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/index/page/test_icon.py`
- `tests/module/rule/index/page/test_render.py`
- `tests/module/rule/index/test_plain.py`

**Done when:** `uv run pytest tests/module/rule/index -n 2` collects every test and fails only for missing code; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests that a rule page takes its icons from the list and that the rule index, which every session loads, stays plain. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 9 and 11), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). It covers TICKET.md criterion 5.

- `tests/module/rule/index/page/test_icon.py` (`TestRulePageIcons`):
  - `render_page` writes the title `# <a id="<anchor>"></a>📏 <ID>: <title>` and the parts `## 📏 Rule`, `## 💭 Why` and `## 🛡️ Check`.
  - `missing_parts` finds nothing missing on a page with icons and on a page written before without them, and still names a missing or misplaced part.
  - A `RulePageFile` on a changed catalog writes the new icons.
- `tests/module/rule/index/test_plain.py` (`TestPlainRuleIndex`): the text `RuleIndexFile` writes for a new index and an appended entry (`HEADER`, `render_entry`, `append_text`) holds no icon of the list (`DocumentIcons().every_icon()`).

Update `test_render.py` only where it asserts the old headings. Reuse the fixtures of the existing tests of `tests/module/rule/index/`.

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`.
- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 💭 Why` gives `## Why`), `same(left: str, right: str) -> bool`.
- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.
- Entries used: `rule` 📏, `why` 💭, `enforcement` 🛡️.

`hscaffold.module.rule.index.page.page.RulePageFile`:
- `def __init__(self, text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `PARTS = ("Rule", "Why", "Check")` is unchanged, words only. New constant `PART_ENTRIES: ClassVar[Tuple[str, ...]] = ("rule", "why", "enforcement")`.
- `render_page(page: RulePage) -> str`: `# <a id="{page.anchor}"></a>{icon("rule")} {page.id}: {page.title}`, then `## 📏 Rule`, `## 💭 Why` and `## 🛡️ Check`, each followed by its text as before, ending with one line end.
- `missing_parts(text: str) -> List[str]`: a part's heading is found by its words, in order.
- `page_path`, `definition_path`, `render_definition`, `ids`, `add` and `read_definition` are unchanged.

`hscaffold.module.rule.index.index.RuleIndexFile` is unchanged and writes no icon of the list.

### <a id="k09"></a>K09: Icon list models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/document/__init__.py`
- `src/hscaffold/model/module/document/icon/__init__.py`
- `src/hscaffold/model/module/document/icon/icon.py`
- `src/hscaffold/model/module/document/icon/enums.py`
- `src/hscaffold/model/module/document/icon/exception/__init__.py`
- `src/hscaffold/model/module/document/icon/exception/document_icon_exceptions.py`
- `src/hscaffold/model/module/document/catalog/__init__.py`
- `src/hscaffold/model/module/document/catalog/catalog.py`
- `src/hscaffold/model/module/document/catalog/exception/__init__.py`
- `src/hscaffold/model/module/document/catalog/exception/document_icon_catalog_exceptions.py`

**Done when:** `uv run pytest tests/model/module/document -n 2` passes; `uv run ruff check src/hscaffold/model/module/document` and `uv run mypy src/hscaffold/model/module/document` pass; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the Pydantic models of the document icon list, which K01's tests in `tests/model/module/document/` describe. One entry is an icon of one meaning with its words. The catalogue is the whole list, an icon and a name each used once. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criterion 4 and 'The icon list'), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and NFR-ACC-08 (docs/specs/05-non-functional/accessibility.md: never an icon without its word).

Follow AGENT.md for Harness-Scaffold:
- Models (D37): `model/<layer>/<folder>/<entity>/`, import only `hscaffold.model` and `hscaffold.core.exception`, never log.
- Every field has `Field(description=...)` and a `validate_<field>` `field_validator(mode="before")` raising its own exception, with no `@classmethod`.
- Reject `bool`, strip strings, use `extra="forbid"`.
- Messages read `Invalid <field>: {value!r}.` then `Must be ...`, one sentence per line, the first ending `# noqa: E501`.
- Exceptions are grouped in `exception/<model>_exceptions.py` with a sorted `__all__` re-export.
- An `enums.py` is sorted and `@unique`, with Google docstrings and British English.

Run ruff format on your files.

Interface (the tests and the code meet on it): Models of the document icon list (D37: Pydantic, never dataclasses, import only `hscaffold.model` and `hscaffold.core.exception`, never log):

- `hscaffold/model/module/document/icon/enums.py`: `@unique class DocumentIconGroup(StrEnum)` with `KIND = "kind"`, `NAVIGATION = "navigation"`, `SECTION = "section"`, `STATE = "state"`.
- `hscaffold/model/module/document/icon/icon.py`: `class DocumentIcon(BaseModel)`, `model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)`. Fields, each with `Field(description=...)` and a `@field_validator(..., mode="before")` named `validate_<field>`:
  - `name: str`: stripped, kebab-case (`NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"`), else `SEDocumentIconInvalidName`.
  - `group: DocumentIconGroup`: a value of the enum, else `SEDocumentIconInvalidGroup`.
  - `icon: str`: stripped, not empty, holding no letter, no digit and no space, else `SEDocumentIconInvalidIcon`.
  - `words: List[str]`: a non-empty list of stripped, non-empty, distinct strings, else `SEDocumentIconInvalidWords`. The first word is the one written by default.
  - Every field refuses a `bool` or a value of the wrong type with its own exception. No field has a default, so `None` is refused with the field's exception.
- `hscaffold/model/module/document/icon/exception/document_icon_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.icon.exception`: `SEInvalidDocumentIconException(SEInvalidModelException)` first, then `SEDocumentIconInvalidGroup`, `SEDocumentIconInvalidIcon`, `SEDocumentIconInvalidName` and `SEDocumentIconInvalidWords`, each a subclass of `SEInvalidDocumentIconException`.
- `hscaffold/model/module/document/catalog/catalog.py`: `class DocumentIconCatalog(BaseModel)`, same `model_config`.
  - `icons: List[DocumentIcon]`: a non-empty list, else `SEDocumentIconCatalogInvalidIcons`.
  - `@model_validator(mode="after") validate_unique`: two entries with the same `name` raise `SEDocumentIconCatalogDuplicateName`, naming the name. Two entries with the same `icon` raise `SEDocumentIconCatalogDuplicateIcon`, naming the icon and both entries' names.
- `hscaffold/model/module/document/catalog/exception/document_icon_catalog_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.catalog.exception`: `SEInvalidDocumentIconCatalogException(SEInvalidModelException)` first, then `SEDocumentIconCatalogDuplicateIcon`, `SEDocumentIconCatalogDuplicateName` and `SEDocumentIconCatalogInvalidIcons`, each a subclass of `SEInvalidDocumentIconCatalogException`.
- `SEInvalidModelException` is imported from `hscaffold.core.exception`.

### <a id="k10"></a>K10: The icon list in app.yaml and the templates' placeholders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02), [K03](#k03) | [K12](#k12), [K14](#k14), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/conf/templates/spec/pages/business-rule.md`
- `src/hscaffold/conf/templates/spec/pages/decision.md`
- `src/hscaffold/conf/templates/spec/pages/entity.md`
- `src/hscaffold/conf/templates/spec/pages/flow.md`
- `src/hscaffold/conf/templates/spec/pages/gui-list.md`
- `src/hscaffold/conf/templates/spec/pages/gui-screen.md`
- `src/hscaffold/conf/templates/spec/pages/interface.md`
- `src/hscaffold/conf/templates/spec/pages/persona.md`
- `src/hscaffold/conf/templates/spec/pages/question.md`
- `src/hscaffold/conf/templates/spec/pages/requirement.md`
- `src/hscaffold/conf/templates/spec/pages/screen.md`
- `src/hscaffold/conf/templates/spec/pages/use-case.md`
- `src/hscaffold/conf/templates/spec/readmes/decisions.md`
- `src/hscaffold/conf/templates/spec/readmes/functional.md`
- `src/hscaffold/conf/templates/spec/readmes/questions.md`
- `src/hscaffold/conf/templates/spec/readmes/root.md`
- `src/hscaffold/conf/templates/spec/readmes/technical.md`
- `src/hscaffold/conf/templates/spec/readmes/templates.md`
- `src/hscaffold/conf/templates/spec/readmes/users.md`
- `src/hscaffold/conf/templates/spec/readmes/vision.md`
- `src/hscaffold/conf/templates/ticket/ticket.md`

**Done when:** `uv run pytest tests/module/document/icon/test_terminal.py tests/module/document/template/test_icon.py tests/module/document/template/test_plain.py -n 2` passes (the other template tests pass once the code tasks are done); `python3 -c "import yaml; yaml.safe_load(open('src/hscaffold/conf/app.yaml', encoding='utf-8'))"` succeeds; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the icon list and give the document templates their placeholders. This is data only, no Python. It applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, 'The icon list' and criteria 1, 2, 3, 6, 10 and 11), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).

1. In `src/hscaffold/conf/app.yaml`, add the section `document-icons:` with a comment line above it. It holds one key, `icons:`, a list of `{name, group, icon, words}` items, the entries of the interface in that order, the icons quoted. Each entry's `words` are the words REQ-T07-09's table gives that icon, the first being the one written by default. They are capitalised as a heading writes them for kinds and sections (for example `summary: [Summary]`, `why: [Why, Why it matters]`, `lifecycle: [Lifecycle and states, States]`). The states take exactly the words of the interface, so that the nine terminal states match `Theme.ICONS` and `Theme.WORDS`. Change no other section of `app.yaml`.
2. In every template of `conf/templates/spec/pages/` and `conf/templates/spec/readmes/`, and in `conf/templates/ticket/ticket.md`:
   - replace each icon with the placeholder of its entry;
   - give every `# ` title and every `## ` heading outside code fences a `{{icon:<name>}}` placeholder before its words, choosing the entry whose words or meaning the heading has (a section about a kind takes that kind's icon, as REQ-T07-09 says: `Personas` gives `persona`, `Business rules` gives `rule`, `Flowchart` gives `flow`, `Open questions` gives `question`, `Goal` gives `vision`, `Contents` gives `contents`, `States` gives `lifecycle`, `Related ...` gives `used-by`, `Non-functional notes` gives `non-functional`);
   - write each status line `**Status:** {{badge:<state>:<word>}}` with the word it holds today (`✅ specified` becomes `{{badge:done:specified}}`);
   - write the root README's table icons as `{{icon:<kind>}}`.
3. Add to `readmes/root.md` a section `## {{icon:icon-legend}} Icon legend` holding only `{{legend:icon}}`. Write `ticket.md`'s title and sections as the interface says.

Keep every heading's words, every section's order and every `{{ variable }}` as they are. The `required-sections` of `spec-templates` and `spec-screen-templates` stay words-only (`"## Flowchart"`), since headings are matched by words. Do not touch `conf/templates/adapter/`, `pack/`, `ticket/planner.md`, `ticket-writer.md` or `ticket/run/`, which stay plain (BR-F7-02). The shipped spec templates' version strings stay as they are unless a test of K02 or K03 requires a change.

Interface (the tests and the code meet on it): Placeholders a template writes. They are filled by `hscaffold.module.document.icon.icon.DocumentIcons.fill(text: str) -> str` after the template's own placeholders:
- `{{icon:<name>}}` becomes the icon of the entry.
- `{{badge:<name>}}` becomes `"<icon> <first word>"`, and `{{badge:<name>:<word>}}` becomes `"<icon> <word>"`.
- `{{legend:icon}}` becomes the legend.
- Templates name entries only. No template and no Python file outside `src/hscaffold/core/terminal/` writes an icon of the list.

`DocumentIcons`:
- `__init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`.
- `catalog() -> DocumentIconCatalog`, `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, `fill(text: str) -> str`.
- Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.

Models:
- `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`.
- `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, `group` in `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`kind`, `navigation`, `section`, `state`).

The list lives in section `document-icons`, key `icons`, of `src/hscaffold/conf/app.yaml`. Each item has the keys `name`, `group`, `icon` and `words`. Entry name, icon, (words):
- States: not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥; planned 📋; in-review 👀 (in review); merged 🏁; failed ❌; blocked ⛔; waiting ⏳; skipped ⏭️; warning ⚠️; information ℹ️; next-step 💡 (next step); refused 🔒; out-of-scope 🚫 (Out of scope, withdrawn).
- Kinds: home 🏠, specifications 📚, vision 🎯, persona 👤, team 👥, functional-capability 🧩, technical-capability ⚙️, non-functional 🎚️, use-case 📝, flow 🔀, rule 📏, entity 🗃️, screen 🖥️, requirement 📌, interface 🔌, decision 📜, question ❓, template 🧱, phase 🛣️, epic 🪜, sprint 🗓️, ticket 🎫, wave 🌊, task 🔧, interview 🎤.
- Sections: summary 📑, contents 🗂️, statement 🗣️, why 💭, context 🗺️, purpose 🧭, options ⚖️, choice 🔑, decided-by 🖋️, consequences 🌱, examples 🔎, exceptions 🚧, configurable 🎛️, fields 🏷️, relations 🧬, lifecycle ♻️, format 🛂, applies-to 📍, used-by 🔗, trigger ⚡, frequency ⏰, preconditions 🛫, postconditions 🛬, main-flow 👣, alternative-flows 🛤️, errors 🚨, sequence-diagram 🎬, operations 🕹️, implementations 🪛, versioning 🔖, ai-involvement 🤖, files 📁, acceptance-criteria ☑️, measure 📊, priority 🚦, tests 🧪, mock-up 🖼️, non-interactive ⌨️, narrow-terminals 📟, accessibility ♿, pains 🩹, daily-tasks ☀️, occasional-tasks 🌙, environment 💻, skill-level 🎓, scope 🧺, dependencies ⛓️, exit-criteria 🚪, demo 📽️, risks 🎲, how-to-read 📖, icon-legend 🔣, delivers 🔭, what-changed 🆕, builds-on 🏗️, assumptions 🧐, dependency-graph 🕸️, events 📆, timings ⏱️, tokens 🪙, evidence 🧾, look-first 🔦, follow-ups 🔜, rework 🔁, levers 🧰, enforcement 🛡️.
- Navigation: previous ⬅️, up ⬆️ (Up), next ➡️.

The renderers, each taking `icons: Optional[DocumentIcons] = None` (a new one when `None`), the logger staying last:
- `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `status() -> str` (`"⬜ to specify"`).
- `hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation(icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `footer(previous_link: Optional[str]) -> str` (`"⬆️ [Up](README.md)"`).
- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render(waves: List[List[PlanTask]]) -> str` (headings `## 🌊 Waves`, `## 🕸️ Dependency graph`, `## 🔧 Tasks`, task headings `### 🔧 <id>: <title>`), `awaiting_line() -> str` (`"**Plan:** 🟡 Awaiting approval"`), `approved_line() -> str` (`"**Plan:** 🟢 Approved"`).
- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: writes `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`. Its existing public methods keep their names and signatures.
- `hscaffold.module.rule.index.page.page.RulePageFile(text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render_page(page: RulePage) -> str` gives `# <a id="<anchor>"></a>📏 <ID>: <title>`, `## 📏 Rule`, `## 💭 Why`, `## 🛡️ Check`.

### <a id="k11"></a>K11: DocumentIcons, DocumentHeading and DocumentIconLegend

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/document/__init__.py`
- `src/hscaffold/module/document/exception/__init__.py`
- `src/hscaffold/module/document/exception/document_errors.py`
- `src/hscaffold/module/document/icon/__init__.py`
- `src/hscaffold/module/document/icon/icon.py`
- `src/hscaffold/module/document/heading/__init__.py`
- `src/hscaffold/module/document/heading/heading.py`
- `src/hscaffold/module/document/legend/__init__.py`
- `src/hscaffold/module/document/legend/legend.py`

**Done when:** `uv run pytest tests/module/document/icon/test_fill.py tests/module/document/heading tests/module/document/legend tests/module/document/exception -n 2` passes, and `tests/module/document/icon` passes with K10's list; `uv run ruff check src/hscaffold/module/document` and `uv run mypy src/hscaffold/module/document` pass; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the module that reads the icon list and gives its icons to every document the engine writes. K02's tests in `tests/module/document/` describe it. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 2 to 5, 7, 9, 10 and 13), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, for headings matched by words).

- The module layer may import `core`, `extension`, `engine` and `model` (D54).
- Read the list through `hscaffold.core.config.app.file.AppConfigFile.section` and validate each raw entry with `DocumentIcon.model_validate`, so a refused entry is named by its `name` (or its position) in `SEDocumentIconListInvalid`. Then build the `DocumentIconCatalog`.
- Cache the catalog on the instance.
- The terminal's personal `icons` setting is never read (criterion 13).
- Follow AGENT.md: one class per file, banners with async after sync, the logger stored by the class as its last argument, lazy log arguments, `ERROR` before each `raise`, `raise ... from error`, two-argument errors (cause, remedy), Google docstrings, `typing` generics, no `|` union, no `Any`, `encoding="utf-8"`, British English.
- If the shipped list is not written yet (K10 runs in parallel), test with catalogs and temporary `app.yaml` files. The shipped-list tests pass once K10 is integrated.

Interface (the tests and the code meet on it): Document icon list module (`hscaffold.module.document`, on the models below):

- Models (from `hscaffold.model.module.document`):
  - `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, frozen, `extra="forbid"`.
  - `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`KIND`, `NAVIGATION`, `SECTION`, `STATE`, values `kind`, `navigation`, `section`, `state`).
  - `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`, refusing a duplicate name or icon.
- `hscaffold/module/document/exception/document_errors.py`, re-exported in a sorted `__all__` by `hscaffold.module.document.exception`:
  - `SEDocumentError(SEError)`, then `SEDocumentIconListInvalid`, `SEDocumentIconListUnreadable`, `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`, each a subclass of `SEDocumentError`.
  - Each has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`) and is raised with two arguments, the cause then the remedy.
- `hscaffold/module/document/icon/icon.py`: `class DocumentIcons`.
  - Class constants: `SECTION: ClassVar[str] = "document-icons"`, `LIST_KEY: ClassVar[str] = "icons"`, `ICON_PATTERN: ClassVar[Pattern[str]]` matching `{{icon:<kebab name>}}`, `BADGE_PATTERN: ClassVar[Pattern[str]]` matching `{{badge:<kebab name>}}` and `{{badge:<kebab name>:<word, no braces>}}`, and `LEGEND_PLACEHOLDER: ClassVar[str] = "{{legend:icon}}"`.
  - `def __init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. With no catalog, the list is read once, lazily, from `app_config.section("document-icons")["icons"]`. The `AppConfigFile` is `hscaffold.core.config.app.file.AppConfigFile`, a new one when `None`.
  - `def catalog(self) -> DocumentIconCatalog`. Raises `SEDocumentIconListUnreadable` when the section is missing or unreadable, or is not a mapping with a list under `icons`. Raises `SEDocumentIconListInvalid` when an entry is refused by `DocumentIcon` (the message names the entry by its `name`, or by its position when it has none, and the cause) or when the catalog is refused (duplicate icon or name, both named).
  - `def entry(self, name: str) -> DocumentIcon`: raises `SEDocumentIconUnknown`, naming the name.
  - `def icon(self, name: str) -> str`.
  - `def word(self, name: str) -> str`: the entry's first word.
  - `def badge(self, name: str, word: Optional[str] = None) -> str`: `"<icon> <word>"`, the first word when `None`. Raises `SEDocumentIconUnknown`, or `SEDocumentIconWordUnknown` when the word is not one of the entry's words.
  - `def heading(self, level: int, name: str, text: str) -> str`: `"<level times #> <icon> <text>"`.
  - `def every_icon(self) -> List[str]`: the icons in list order.
  - `def fill(self, text: str) -> str`: each `{{icon:<name>}}` becomes the icon, each `{{badge:<name>}}` or `{{badge:<name>:<word>}}` the badge, and `{{legend:icon}}` becomes `DocumentIconLegend().render(self.catalog())`. Every other text, `{{ name }}` and `{{ dotted.name }}` placeholders included, is left as it is. Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`.
- `hscaffold/module/document/heading/heading.py`: `class DocumentHeading`.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`.
  - `def words(self, line: str) -> str`: right-strips the line, keeps a leading run of `#` and the space after it, then drops every leading whitespace-separated token that holds no letter and no digit. Examples: `## 📑 Summary` gives `## Summary`, `## Summary` gives `## Summary`, `📑 Summary` gives `Summary`, `# 📜 D53 One list` gives `# D53 One list`, `## ☑️ Acceptance criteria` gives `## Acceptance criteria`.
  - `def same(self, left: str, right: str) -> bool`: `words(left) == words(right)`.
- `hscaffold/module/document/legend/legend.py`: `class DocumentIconLegend`.
  - `GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]] = {STATE: "States", KIND: "Kinds of item", SECTION: "Sections", NAVIGATION: "Navigation"}`.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`.
  - `def render(self, catalog: DocumentIconCatalog) -> str`: for each group, in the order state, kind, section, navigation, that has entries, writes a line `**<title>**`, a blank line, `| Icon | Meaning |`, `|---|---|`, then one row `| <icon> | <words joined by ", "> |` per entry in list order. Groups are separated by one blank line. No trailing line end.

The shipped list (`document-icons` of `conf/app.yaml`), entry name, icon, (words):
- State (`state`): not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥 (backlog); planned 📋 (planned); in-review 👀 (in review); merged 🏁 (merged); failed ❌ (failed); blocked ⛔ (blocked); waiting ⏳ (waiting); skipped ⏭️ (skipped); warning ⚠️ (warning); information ℹ️ (information); next-step 💡 (next step); refused 🔒 (refused); out-of-scope 🚫 (Out of scope, withdrawn).
- Kind (`kind`): home 🏠; specifications 📚; vision 🎯; persona 👤; team 👥; functional-capability 🧩; technical-capability ⚙️; non-functional 🎚️; use-case 📝; flow 🔀; rule 📏; entity 🗃️; screen 🖥️; requirement 📌; interface 🔌; decision 📜; question ❓; template 🧱; phase 🛣️; epic 🪜; sprint 🗓️; ticket 🎫; wave 🌊; task 🔧; interview 🎤.
- Section (`section`): summary 📑; contents 🗂️; statement 🗣️; why 💭; context 🗺️; purpose 🧭; options ⚖️; choice 🔑; decided-by 🖋️; consequences 🌱; examples 🔎; exceptions 🚧; configurable 🎛️; fields 🏷️; relations 🧬; lifecycle ♻️; format 🛂; applies-to 📍; used-by 🔗; trigger ⚡; frequency ⏰; preconditions 🛫; postconditions 🛬; main-flow 👣; alternative-flows 🛤️; errors 🚨; sequence-diagram 🎬; operations 🕹️; implementations 🪛; versioning 🔖; ai-involvement 🤖; files 📁; acceptance-criteria ☑️; measure 📊; priority 🚦; tests 🧪; mock-up 🖼️; non-interactive ⌨️; narrow-terminals 📟; accessibility ♿; pains 🩹; daily-tasks ☀️; occasional-tasks 🌙; environment 💻; skill-level 🎓; scope 🧺; dependencies ⛓️; exit-criteria 🚪; demo 📽️; risks 🎲; how-to-read 📖; icon-legend 🔣; delivers 🔭; what-changed 🆕; builds-on 🏗️; assumptions 🧐; dependency-graph 🕸️; events 📆; timings ⏱️; tokens 🪙; evidence 🧾; look-first 🔦; follow-ups 🔜; rework 🔁; levers 🧰; enforcement 🛡️.
- Navigation (`navigation`): previous ⬅️ (previous); up ⬆️ (Up); next ➡️ (next).
- The state entries named by a `LineKind` value (done, failed, warning, information, waiting, running, skipped, refused, next-step) have the terminal's icon and, as their first word, the terminal's word (`Theme.ICONS`, `Theme.WORDS`).

### <a id="k12"></a>K12: Spec page template, navigation, folder, checks, drawn pages and the clarification report take icons from the list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K05](#k05), [K10](#k10), [K11](#k11) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/page/template/template.py`
- `src/hscaffold/module/spec/page/navigation/navigation.py`
- `src/hscaffold/module/spec/folder/folder.py`
- `src/hscaffold/module/spec/screen/screen.py`
- `tests/module/spec/folder/test_init.py`
- `tests/module/spec/page/creation/test_create.py`
- `tests/module/spec/page/template/test_set.py`
- `tests/module/spec/screen/test_screen.py`
- `tests/module/spec/tree/document/test_document.py`
- `tests/module/spec/screen/test_check.py`
- `tests/module/spec/screen/test_creation.py`
- `tests/module/spec/screen/test_folder.py`
- `tests/module/spec/impact/page/test_page.py`
- `src/hscaffold/module/spec/check/structure/page/section.py`
- `src/hscaffold/module/spec/check/structure/page/flowchart.py`
- `src/hscaffold/module/spec/check/structure/page/navigation.py`
- `src/hscaffold/module/spec/coverage/drawing/drawing.py`
- `src/hscaffold/module/spec/clarification/report/report.py`
- `tests/module/spec/check/helpers.py`
- `tests/command/spec/variant/test_variant.py`

**Done when:** `uv run pytest tests/module/spec -n 2` passes; `uv run ruff check` and `uv run mypy` on your files pass; `uv run mypy src/hscaffold/module/spec` reports nothing; `uv run pytest tests/convention tests/core/terminal/output/theme -n 2` passes.

**Brief:**

Make the specification pages, their templates and their indexes take every icon from the list, with no icon left in this Python. K04's tests describe it, in `tests/module/spec/page/template/`, `tests/module/spec/page/navigation/` and `tests/module/spec/folder/`. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 6, 9, 10 and 12), REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md: an override is used as it is) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `SpecPageNavigation.UP` must stay a class attribute whose `split()[0]` appears in every up link, because `SpecDocument.ARROW` of `src/hscaffold/module/spec/tree/document/document.py` reads it. That file belongs to another ticket (T3.37): do not change it.
- In `SpecFolder.render`, fill the icons after the override merge, and check an overriding page template by words.
- `SpecScreenTemplate` keeps its constructor. Change `screen.py` only if needed for the new `SpecPageTemplate` constructor.
- Every `SpecPageTemplate`, `SpecPageNavigation` and `SpecFolder` constructor call in `src/` that passes arguments by position must still work. Check `src/hscaffold/module/spec/page/creation.py` and the callers. If a caller outside your files would break, report it in `blocked_by` (TKT-19).
- Follow AGENT.md: no icon of the list in a string of your files, Google docstrings with every attribute listed, the logger last, lazy logs and British English.

DECISION (plan change approved by the person): K13 is merged into this task. Removing `SpecPageTemplate.STATUS` and matching headings by words break `drawing.py`, the page structure checker and `ClarificationReport`, which K13 owned in the next wave, so neither task could pass its checks alone. `tests/module/spec/check/helpers.py`, which no task owned, is yours too: fill the template text with `DocumentIcons().fill` before `CheckProject._sections` copies its headings.

The work of K13 follows:

Make `hscaffold spec check` read every heading by its words. A page written before the icons, or by hand without them, then gives exactly the result it gave before, and a page written with the icons passes too. Also move the last icons of `module/spec` into the list. K05's tests describe it. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 6 and 9) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), for TICKET.md criterion 4.

- Use `DocumentHeading.words` on both sides of every heading comparison.
- `SpecDocument` (`src/hscaffold/module/spec/tree/document/document.py`) belongs to T3.37: do not change it. Find the page's own heading text with `document.sections()` and pass it to `document.diagrams`.
- `ClarificationReport` prints in the terminal through `TerminalConsole`. Its ❓ becomes the list's `question` entry, so no icon of the list is written in module Python.
- Keep every message and finding text identical for pages without icons.
- If `tests/module/spec/check/helpers.py` or another file outside your list must change, report it in `blocked_by` (TKT-19).
- Follow AGENT.md: Google docstrings, the logger last, lazy logs and British English.

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`"<icon> <word>"`), `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, and `fill(text: str) -> str`, which replaces `{{icon:<name>}}`, `{{badge:<name>}}`, `{{badge:<name>:<word>}}` and `{{legend:icon}}` and leaves `{{ name }}` placeholders alone.
- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` drops the leading icon tokens after the `#`s (`## 🗂️ Contents` gives `## Contents`); `same(left: str, right: str) -> bool`.
- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.
- Entries used: `not-started` ⬜ (words include `to specify`), `previous` ⬅️, `up` ⬆️, `next` ➡️, `contents` 🗂️, `icon-legend` 🔣.

`hscaffold.module.spec.page.template.template.SpecPageTemplate`:
- `STATUS` is removed, as it held an icon.
- `STATUS_ENTRY: ClassVar[str] = "not-started"`, `STATUS_WORD: ClassVar[str] = "to specify"`. `STATUS_PREFIX`, `SECTION_PREFIX`, `FENCE`, `TEMPLATES_FOLDER`, `SECTION` and `TEMPLATES_OWNER` are unchanged.
- `def __init__(self, folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. Attributes `icons` (DocumentIcons) and `heading` (DocumentHeading).
- `def status(self) -> str`: `icons.badge(STATUS_ENTRY, STATUS_WORD)`, that is `"⬜ to specify"`.
- `def sections(self, text: str) -> List[str]`: unchanged, the raw `## ` lines with their icons.
- `def check_sections(self, template: SpecTemplate, text: str, source: str) -> None`: a required section, written by its words (`"## Flowchart"`), is present when a section of the text has the same words. Raises `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved` as before.
- `def text(self, root: Path, specs_folder: str, kind: SpecKind, config: HarnessConfig) -> str`: as before, then `icons.fill` on the merged text. A shipped template gets its icons. An override is used as it is, its placeholders filled.
- `def page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the status line is `f"{STATUS_PREFIX} {self.status()}"`.

`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)` keeps `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None)`.

`hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation`:
- `PREVIOUS`, `NEXT` and `ROW_STATUS` are removed.
- `UP: ClassVar[str] = "[Up]("`: the start of every up link, which `SpecDocument.ARROW` reads with `UP.split()[0]`.
- `UP_LINK: ClassVar[str] = "[Up](README.md)"`, `PREVIOUS_ENTRY: ClassVar[str] = "previous"`, `UP_ENTRY: ClassVar[str] = "up"`, `NEXT_ENTRY: ClassVar[str] = "next"`, `ROW_STATUS_ENTRY: ClassVar[str] = "not-started"`.
- `SEPARATOR`, `FOOTER_SEPARATOR`, `RULE`, `HEADING`, `CONTENTS` (`"## Contents"`), `TABLE_HEADER`, `TABLE_RULE` and `ROW_CELLS` are unchanged.
- `def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `footer(previous_link: Optional[str]) -> str`: `"⬆️ [Up](README.md)"`, or `"⬅️ <link> · ⬆️ [Up](README.md)"`, icons from the list.
- `linked(text: str, path: Path, next_link: str) -> str`: the footer is the last non-blank line after the last rule that holds `UP`. It appends `" · ➡️ <link>"`, replacing an existing next part. Raises `SESpecNavigationUnparsable` as before.
- `listed(text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the new row's status cell is `icons.icon("not-started")`.
- `listed_ids` and `listed` find the Contents section by its words.
- `breadcrumb` and `link` are unchanged.

`hscaffold.module.spec.folder.folder.SpecFolder`:
- `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `render(config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: each file's final text, after the override merge, goes through `icons.fill`. The root `README.md` template holds `## {{icon:icon-legend}} Icon legend` followed by `{{legend:icon}}`, so the written home page holds the legend. Overriding page templates are checked by words as before.

The spec templates of `src/hscaffold/conf/templates/spec/` write `# {{icon:<kind>}} <Title>`, `**Status:** {{badge:<state>:<word>}}` and `## {{icon:<section>}} <Words>`.

Uses the document icon list:
- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`:
  - `words(line: str) -> str`: right-strips the line, keeps the leading `#`s and their space, and drops each leading token with no letter and no digit. `## 🔀 Flowchart` gives `## Flowchart`, `🔀 Flowchart` gives `Flowchart`.
  - `same(left: str, right: str) -> bool`.
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `fill(text: str) -> str`.
- Entries used: `question` ❓, `running` 🔄 (words include `proposed`), `not-started` ⬜ (words include `to specify`).

Unchanged in name and constructor:
- `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck(templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None)`: a page heading and a template heading are the same section when `DocumentHeading.words` gives the same text. Order, repeats, extras, blanks and missing sections are judged on the words. Messages quote the headings as before.
- `hscaffold.module.spec.check.structure.page.flowchart.SpecFlowchartCheck(logger: Optional[Logger] = None)`: `FLOWCHART = "## Flowchart"` and `SEQUENCE` keep their words-only text. The page's section with the same words is found, and its diagrams are read with `document.diagrams(<that heading as the page writes it>)`.
- `hscaffold.module.spec.check.structure.page.navigation.SpecNavigationCheck(logger: Optional[Logger] = None)`: finds a README's Contents section by its words.
- `hscaffold.module.spec.coverage.drawing.drawing.SpecPageDrawing(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`: the template status line it replaces is `f"{SpecPageTemplate.STATUS_PREFIX} {SpecPageTemplate().status()}"`. Its own `STATUS` keeps its text but is built with `DocumentIcons().badge(...)` on the state entry of the same icon, so no icon is written in Python. Headings are compared by words.
- `hscaffold.module.spec.clarification.report.report.ClarificationReport`: `ICON` is removed. `ICON_ENTRY: ClassVar[str] = "question"`. `def __init__(self, console: TerminalConsole, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. The icon is `icons.icon(ICON_ENTRY)` (❓).

From `hscaffold.module.spec.page.template.template.SpecPageTemplate`: `STATUS_PREFIX = "**Status:**"`, `STATUS_ENTRY = "not-started"`, `STATUS_WORD = "to specify"`, `status() -> str` (`"⬜ to specify"`). `sections(text: str) -> List[str]` returns the raw `## ` lines, icons kept.

`hscaffold.module.spec.check.check.SpecCheck` is unchanged.

### <a id="k14"></a>K14: TICKET.md and PROGRESS.md take icons from the list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K10](#k10), [K11](#k11) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/opening.py`
- `src/hscaffold/module/ticket/opening/check/check.py`
- `src/hscaffold/module/ticket/progress/progress.py`
- `src/hscaffold/module/ticket/plan/question/detection/detection.py`

**Done when:** `uv run pytest tests/module/ticket/opening tests/module/ticket/progress tests/module/ticket/plan/question -n 2` passes; `uv run ruff check` and `uv run mypy` on your files pass; `uv run pytest tests/convention tests/core/terminal/output/theme -n 2` passes.

**Brief:**

Make `TICKET.md` and `PROGRESS.md` take their icons from the list, and read ticket documents by the words of their headings, so that a document written before still works. K06's tests describe it. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 3 and 9), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `TicketOpening.render` fills the icons after `TemplateRenderer().fill`. The shipped `ticket.md` placeholders are written by K10.
- `TicketCheck`, `TicketProgressFile` and `PlanQuestionDetection` compare headings with `DocumentHeading.words`.
- `TicketProgressFile` writes the title and both sections with their icons when it creates them, and leaves headings already written as they are.
- No icon of the list in a string of your files.
- Follow AGENT.md: the logger last, Google docstrings with every attribute listed, lazy logs and British English. Check every caller in `src/` of the constructors you change. If one outside your files breaks, report it in `blocked_by` (TKT-19).

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `fill(text: str) -> str` (replaces `{{icon:<name>}}`, `{{badge:<name>[:<word>]}}` and `{{legend:icon}}`, and leaves `{{name}}` placeholders alone).
- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 🧐 Assumptions` gives `## Assumptions`), `same(left: str, right: str) -> bool`.
- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.
- Entries used: `ticket` 🎫, `phase` 🛣️, `delivers` 🔭, `specifications` 📚, `acceptance-criteria` ☑️, `out-of-scope` 🚫, `assumptions` 🧐, `events` 📆.

`hscaffold.module.ticket.opening.opening.TicketOpening(TicketFlow)`:
- `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str`: `TemplateRenderer().fill(template, values)`, then `self.icons.fill(...)`.
- The shipped `conf/templates/ticket/ticket.md` writes `# {{icon:ticket}} {{ticket}}: {{title}}`, `## {{icon:phase}} Roadmap`, `## {{icon:delivers}} What it delivers`, `## {{icon:specifications}} Specifications`, `## {{icon:acceptance-criteria}} Acceptance criteria` and `## {{icon:out-of-scope}} Out of scope`. A rendered page reads `# 🎫 T5.30: <title>`, `## 🛣️ Roadmap`, `## 🔭 What it delivers`, `## 📚 Specifications`, `## ☑️ Acceptance criteria`, `## 🚫 Out of scope`.
- `open_ticket` and the other members are unchanged.

`hscaffold.module.ticket.opening.check.check.TicketCheck`: `SECTIONS` is unchanged, the words-only headings (`"## Roadmap"` ...). `problems(text: str, folder: Path, specs: bool = True) -> List[str]` counts a section present when a line has the same words (`DocumentHeading.same`). Constructor unchanged.

`hscaffold.module.ticket.progress.progress.TicketProgressFile`:
- `def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `HEADER = "# Progress of {ticket}"`, `ASSUMPTIONS = "## Assumptions"` and `EVENTS = "## Events"` are unchanged, words only.
- New constants: `TITLE_ENTRY: ClassVar[str] = "ticket"`, `ASSUMPTIONS_ENTRY: ClassVar[str] = "assumptions"`, `EVENTS_ENTRY: ClassVar[str] = "events"`.
- A new file is written with `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`.
- An existing file's sections are found by their words, so a file with `## Assumptions` is extended in place, its headings kept as written.
- Its public methods keep their names and signatures.

`hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection`: `LEFT_OUT = ("## Out of scope", "## Assumptions")` is unchanged. A `TICKET.md` line is left out when its words match one of them. Constructor unchanged.

### <a id="k15"></a>K15: PLAN.md takes its icons and status lines from the list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K11](#k11) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/document/document.py`
- `src/hscaffold/module/ticket/plan/approval/gate.py`
- `tests/command/ticket/helpers.py`
- `tests/module/ticket/group/helpers.py`
- `tests/module/ticket/group/planning/helpers.py`
- `tests/module/ticket/group/run/helpers.py`
- `tests/module/ticket/plan/document/test_approve.py`
- `tests/module/ticket/plan/planning/test_plan.py`
- `tests/module/ticket/start/rule/rule/helpers.py`

**Done when:** `uv run pytest tests/module/ticket/plan tests/module/ticket/run tests/command/ticket/test_run.py -n 2` passes; `uv run ruff check` and `uv run mypy` on your files pass; `uv run pytest tests/convention tests/core/terminal/output/theme -n 2` passes.

**Brief:**

Make `PLAN.md` take every icon from the list: its two status lines, its title, its three sections and each task's heading. No icon is left in this Python. The status lines keep exactly today's text, so a person's approval reads the same. K07's tests describe it, in `tests/module/ticket/plan/`, `tests/module/ticket/run/helpers.py` and `tests/command/ticket/test_run.py`. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 3 and 6), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Replace the `AWAITING` and `APPROVED` constants with `awaiting_line()` and `approved_line()`, and update `PlanApprovalGate`'s messages.
- Any other use in `src/` of `TicketPlanFile.AWAITING` or `.APPROVED` must go too. Only `gate.py` is known. Report any other file in `blocked_by` (TKT-19).
- The Mermaid labels and the json block are unchanged.
- Follow AGENT.md: the logger last, Google docstrings with every attribute, lazy logs and British English.

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`"<icon> <word>"`), `heading(level: int, name: str, text: str) -> str` (`"<#s> <icon> <text>"`). Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.
- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.
- Entries used: `awaiting` 🟡 (words `Awaiting approval`, `Awaiting code review`), `approved` 🟢 (words `Approved`, `ready`), `ticket` 🎫, `wave` 🌊, `dependency-graph` 🕸️, `task` 🔧.

`hscaffold.module.ticket.plan.document.document.TicketPlanFile`:
- `AWAITING` and `APPROVED` are removed, as they held icons.
- New constants: `PLAN_PREFIX: ClassVar[str] = "**Plan:**"`, `AWAITING_ENTRY: ClassVar[str] = "awaiting"`, `AWAITING_WORD: ClassVar[str] = "Awaiting approval"`, `APPROVED_ENTRY: ClassVar[str] = "approved"`, `APPROVED_WORD: ClassVar[str] = "Approved"`, `TITLE_ENTRY: ClassVar[str] = "ticket"`, `WAVES_ENTRY: ClassVar[str] = "wave"`, `GRAPH_ENTRY: ClassVar[str] = "dependency-graph"`, `TASKS_ENTRY: ClassVar[str] = "task"`. The other constants are unchanged.
- `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `def awaiting_line(self) -> str`: `f"{PLAN_PREFIX} {icons.badge(AWAITING_ENTRY, AWAITING_WORD)}"`, that is `"**Plan:** 🟡 Awaiting approval"`.
- `def approved_line(self) -> str`: `"**Plan:** 🟢 Approved"`.
- `write(title: str, tasks: List[PlanTask]) -> None`: first line `awaiting_line()`, title `# 🎫 Plan of <folder name>: <title>`.
- `approved() -> bool`: `lines[0] == approved_line()`.
- `void() -> None`: writes `awaiting_line()` in place of the first line.
- `render(waves: List[List[PlanTask]]) -> str`: `## 🌊 Waves`, `## 🕸️ Dependency graph` and `## 🔧 Tasks`, each task section headed `### 🔧 <id>: <title>`. Tables and Mermaid are otherwise unchanged.
- `show(...)` names `approved_line()` in its 'To approve' line.
- `tasks`, `waves`, `push`, `current`, `digest` and `exists` are unchanged.

`hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate`: constructor unchanged. Its messages name `TicketPlanFile(folder).approved_line()` instead of `TicketPlanFile.APPROVED`.

### <a id="k16"></a>K16: Rule pages take their icons from the list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K11](#k11) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/index/page/page.py`
- `tests/module/rule/index/page/test_page.py`
- `tests/module/rule/index/test_creation.py`

**Done when:** `uv run pytest tests/module/rule -n 2` passes; `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/rule/index/page/page.py` pass; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Give a rule page its icons from the list: its title and its Rule, Why and Check parts. Read a page by the words of its headings, so a page written before still has all its parts. The rule index, which every session loads, stays plain and is not changed. K08's tests in `tests/module/rule/index/` describe it. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 9 and 11), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).

- Check every caller of `RulePageFile(...)` in `src/` (`module/rule/`). The new `icons` argument comes before the logger. If a caller passing the logger by position breaks, report it in `blocked_by` (TKT-19).
- Follow AGENT.md: the logger last, Google docstrings with every attribute, lazy logs and British English.

Interface (the tests and the code meet on it): Uses the document icon list:
- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`.
- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 💭 Why` gives `## Why`), `same(left: str, right: str) -> bool`.
- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.
- Entries used: `rule` 📏, `why` 💭, `enforcement` 🛡️.

`hscaffold.module.rule.index.page.page.RulePageFile`:
- `def __init__(self, text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.
- `PARTS = ("Rule", "Why", "Check")` is unchanged, words only. New constant `PART_ENTRIES: ClassVar[Tuple[str, ...]] = ("rule", "why", "enforcement")`.
- `render_page(page: RulePage) -> str`: `# <a id="{page.anchor}"></a>{icon("rule")} {page.id}: {page.title}`, then `## 📏 Rule`, `## 💭 Why` and `## 🛡️ Check`, each followed by its text as before, ending with one line end.
- `missing_parts(text: str) -> List[str]`: a part's heading is found by its words, in order.
- `page_path`, `definition_path`, `render_definition`, `ids`, `add` and `read_definition` are unchanged.

`hscaffold.module.rule.index.index.RuleIndexFile` is unchanged and writes no icon of the list.

### <a id="k17"></a>K17: READMEs of the new document packages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/document/README.md`
- `src/hscaffold/module/document/.graphify/graph.svg`
- `src/hscaffold/model/module/document/README.md`
- `src/hscaffold/model/module/document/.graphify/graph.svg`
- `src/hscaffold/model/README.md`
- `src/hscaffold/module/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/document` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/document` print nothing.

**Brief:**

Write the READMEs of the two new packages, `src/hscaffold/module/document/` and `src/hscaffold/model/module/document/`, as TKT-29 and the `readme` skill (`.claude/skills/readme/`) shape them: the root README's header, the sections in order, prose on how it works, a Mermaid diagram, and the graphify graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Say what the icon list is and why there is one (REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md; D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md):
- where it lives (section `document-icons` of `conf/app.yaml`);
- the entry groups and the refusals of the models;
- the placeholders a template writes (`{{icon:<name>}}`, `{{badge:<name>[:<word>]}}`, `{{legend:icon}}`);
- how `DocumentHeading` matches a heading by its words (D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md);
- that the files an AI coding tool loads stay plain (BR-F7-02: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).

Read the code K09 and K11 wrote. Plain British English, no em dash. The container READMEs above (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/README.md`) are not yours: the integration redraws them.

### <a id="k18"></a>K18: README updates of module/spec and conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K10](#k10), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/graph.svg`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update the READMEs of `src/hscaffold/module/spec/` and `src/hscaffold/conf/` for this ticket (TKT-29, the `readme` skill in `.claude/skills/readme/`), and redraw their graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

- In `module/spec/README.md`, describe how spec pages, their indexes, the templates the engine writes and the home page's icon legend take their icons from the list. Describe how `spec check` reads headings by their words, so pages without icons pass as before. Describe the navigation arrows, the status badge and the clarification report's icon from the list.
- In `conf/README.md`, describe the new `document-icons` section of `app.yaml` and the placeholders of the spec and ticket templates. Say that the AI tool templates stay plain.

Cite REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).

`src/hscaffold/module/spec/README.md` and its `.graphify/` are held by T3.37 when this plan is written. This task runs only once T3.37 has merged, and it edits the README as T3.37 left it. If T3.37 is still open, report the file in `blocked_by` (TKT-19) rather than working around it. Plain British English, no em dash.

### <a id="k19"></a>K19: README updates of module/ticket and module/rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K14](#k14), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/ticket/.graphify/graph.svg`
- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` print nothing.

**Brief:**

Update the READMEs of `src/hscaffold/module/ticket/` and `src/hscaffold/module/rule/` for this ticket (TKT-29, the `readme` skill in `.claude/skills/readme/`), and redraw their graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

- In `module/ticket/README.md`, describe how `TICKET.md`, `PLAN.md` and `PROGRESS.md` take their icons from the list: titles, sections, task headings and the two `**Plan:**` status lines, which keep their exact text. Describe how ticket documents written before are read by the words of their headings. The PLAN.md status lines now come from `awaiting_line()` and `approved_line()`.
- In `module/rule/README.md`, describe that rule pages get their icons from the list and are read by words, while the rule index, which every session loads, stays plain.

Cite REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Plain British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the icon list models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/document/icon/test_icon.py",
      "tests/model/module/document/icon/test_enums.py",
      "tests/model/module/document/catalog/test_catalog.py"
    ],
    "brief": "Write the tests of the Pydantic models of the document icon list, before the code (TKT-4). They hold one entry of the list and the whole list, as REQ-T07-09 states (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criterion 4 and the section 'The icon list') and D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md).\n\n- `tests/model/module/document/icon/test_icon.py`: one `TestDocumentIcon` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Add tests that an empty or blank icon, an icon holding a letter or digit, an empty word list, a blank word, a repeated word, a name that is not kebab-case and a `bool` in place of a string are each refused with their own `SEDocumentIcon...` exception. Use `pytest.mark.parametrize`.\n- `tests/model/module/document/icon/test_enums.py`: one `TestEnums` class covering `DocumentIconGroup` (its values are kebab-case and it is `@unique`).\n- `tests/model/module/document/catalog/test_catalog.py`: one `TestDocumentIconCatalog` class with the six model tests. Add a test that two entries sharing an icon are refused with `SEDocumentIconCatalogDuplicateIcon`, the message naming both entries and the icon. Add a test that two entries sharing a name are refused with `SEDocumentIconCatalogDuplicateName`, naming the entry. Add a test that an empty list is refused with `SEDocumentIconCatalogInvalidIcons`.\n\nFollow AGENT.md's Tests section: no `__init__.py`, sentence names, the specific exception asserted, real objects only. Models never log. Run `uv run ruff format` on your files.\n\nInterface (the tests and the code meet on it): Models of the document icon list (D37: Pydantic, never dataclasses, import only `hscaffold.model` and `hscaffold.core.exception`, never log):\n\n- `hscaffold/model/module/document/icon/enums.py`: `@unique class DocumentIconGroup(StrEnum)` with `KIND = \"kind\"`, `NAVIGATION = \"navigation\"`, `SECTION = \"section\"`, `STATE = \"state\"`.\n- `hscaffold/model/module/document/icon/icon.py`: `class DocumentIcon(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)`. Fields, each with `Field(description=...)` and a `@field_validator(..., mode=\"before\")` named `validate_<field>`:\n  - `name: str`: stripped, kebab-case (`NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"`), else `SEDocumentIconInvalidName`.\n  - `group: DocumentIconGroup`: a value of the enum, else `SEDocumentIconInvalidGroup`.\n  - `icon: str`: stripped, not empty, holding no letter, no digit and no space, else `SEDocumentIconInvalidIcon`.\n  - `words: List[str]`: a non-empty list of stripped, non-empty, distinct strings, else `SEDocumentIconInvalidWords`. The first word is the one written by default.\n  - Every field refuses a `bool` or a value of the wrong type with its own exception. No field has a default, so `None` is refused with the field's exception.\n- `hscaffold/model/module/document/icon/exception/document_icon_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.icon.exception`: `SEInvalidDocumentIconException(SEInvalidModelException)` first, then `SEDocumentIconInvalidGroup`, `SEDocumentIconInvalidIcon`, `SEDocumentIconInvalidName` and `SEDocumentIconInvalidWords`, each a subclass of `SEInvalidDocumentIconException`.\n- `hscaffold/model/module/document/catalog/catalog.py`: `class DocumentIconCatalog(BaseModel)`, same `model_config`.\n  - `icons: List[DocumentIcon]`: a non-empty list, else `SEDocumentIconCatalogInvalidIcons`.\n  - `@model_validator(mode=\"after\") validate_unique`: two entries with the same `name` raise `SEDocumentIconCatalogDuplicateName`, naming the name. Two entries with the same `icon` raise `SEDocumentIconCatalogDuplicateIcon`, naming the icon and both entries' names.\n- `hscaffold/model/module/document/catalog/exception/document_icon_catalog_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.catalog.exception`: `SEInvalidDocumentIconCatalogException(SEInvalidModelException)` first, then `SEDocumentIconCatalogDuplicateIcon`, `SEDocumentIconCatalogDuplicateName` and `SEDocumentIconCatalogInvalidIcons`, each a subclass of `SEInvalidDocumentIconCatalogException`.\n- `SEInvalidModelException` is imported from `hscaffold.core.exception`.",
    "done_when": "`uv run pytest tests/model/module/document -n 2` collects every test and fails only because `hscaffold.model.module.document` does not exist yet; `uv run ruff check tests/model/module/document` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Models of the document icon list (D37: Pydantic, never dataclasses, import only `hscaffold.model` and `hscaffold.core.exception`, never log):\n\n- `hscaffold/model/module/document/icon/enums.py`: `@unique class DocumentIconGroup(StrEnum)` with `KIND = \"kind\"`, `NAVIGATION = \"navigation\"`, `SECTION = \"section\"`, `STATE = \"state\"`.\n- `hscaffold/model/module/document/icon/icon.py`: `class DocumentIcon(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)`. Fields, each with `Field(description=...)` and a `@field_validator(..., mode=\"before\")` named `validate_<field>`:\n  - `name: str`: stripped, kebab-case (`NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"`), else `SEDocumentIconInvalidName`.\n  - `group: DocumentIconGroup`: a value of the enum, else `SEDocumentIconInvalidGroup`.\n  - `icon: str`: stripped, not empty, holding no letter, no digit and no space, else `SEDocumentIconInvalidIcon`.\n  - `words: List[str]`: a non-empty list of stripped, non-empty, distinct strings, else `SEDocumentIconInvalidWords`. The first word is the one written by default.\n  - Every field refuses a `bool` or a value of the wrong type with its own exception. No field has a default, so `None` is refused with the field's exception.\n- `hscaffold/model/module/document/icon/exception/document_icon_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.icon.exception`: `SEInvalidDocumentIconException(SEInvalidModelException)` first, then `SEDocumentIconInvalidGroup`, `SEDocumentIconInvalidIcon`, `SEDocumentIconInvalidName` and `SEDocumentIconInvalidWords`, each a subclass of `SEInvalidDocumentIconException`.\n- `hscaffold/model/module/document/catalog/catalog.py`: `class DocumentIconCatalog(BaseModel)`, same `model_config`.\n  - `icons: List[DocumentIcon]`: a non-empty list, else `SEDocumentIconCatalogInvalidIcons`.\n  - `@model_validator(mode=\"after\") validate_unique`: two entries with the same `name` raise `SEDocumentIconCatalogDuplicateName`, naming the name. Two entries with the same `icon` raise `SEDocumentIconCatalogDuplicateIcon`, naming the icon and both entries' names.\n- `hscaffold/model/module/document/catalog/exception/document_icon_catalog_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.catalog.exception`: `SEInvalidDocumentIconCatalogException(SEInvalidModelException)` first, then `SEDocumentIconCatalogDuplicateIcon`, `SEDocumentIconCatalogDuplicateName` and `SEDocumentIconCatalogInvalidIcons`, each a subclass of `SEInvalidDocumentIconCatalogException`.\n- `SEInvalidModelException` is imported from `hscaffold.core.exception`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of DocumentIcons, DocumentHeading and DocumentIconLegend",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/document/icon/test_list.py",
      "tests/module/document/icon/test_fill.py",
      "tests/module/document/icon/test_terminal.py",
      "tests/module/document/heading/test_heading.py",
      "tests/module/document/legend/test_legend.py",
      "tests/module/document/exception/test_document_errors.py"
    ],
    "brief": "Write the tests of the module that reads the icon list and gives its icons to documents, before the code. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 4, 7, 9 and 10, and the section 'The icon list'), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) and NFR-ACC-08 (docs/specs/05-non-functional/accessibility.md: an icon always goes with its word).\n\n- `test_list.py` (`TestDocumentIconList`):\n  - The shipped list (`DocumentIcons()` reading `conf/app.yaml`) loads and holds every entry name of the interface.\n  - A catalog given to the constructor is used as it is.\n  - Using a temporary `app.yaml` through `AppConfigFile(path)`, each of these is refused with `SEDocumentIconListInvalid` and the entry named in the message (criterion 4): an icon used twice, an entry with no icon, an entry with no word.\n  - A missing section is refused with `SEDocumentIconListUnreadable`.\n  - `icon`, `word`, `badge` (default word and a given word), `heading` and `every_icon` work.\n  - An unknown name raises `SEDocumentIconUnknown`, and an unknown word raises `SEDocumentIconWordUnknown`.\n- `test_fill.py` (`TestDocumentIconFill`):\n  - `fill` replaces `{{icon:x}}`, `{{badge:x}}` and `{{badge:x:word with spaces}}`.\n  - `{{legend:icon}}` becomes the legend.\n  - `{{ project.name }}` and `{{ticket}}` placeholders stay untouched.\n  - A text without placeholders comes back unchanged.\n  - An unknown entry raises.\n- `test_terminal.py` (`TestTerminalAgreement`, criterion 6 of TICKET.md): for each `LineKind` of `hscaffold.core.terminal.output.theme.enums`, the list's state entry named by the kind's value has `Theme.ICONS[kind]` as its icon and `Theme.WORDS[kind]` as its first word.\n- `test_heading.py` (`TestDocumentHeading`): the `words` examples of the interface, a heading with a variation-selector icon (`## ☑️ Acceptance criteria`), and `same`.\n- `test_legend.py` (`TestDocumentIconLegend`): the exact shape of `render` on a small catalog, groups in order and empty groups left out. The shipped list's legend holds every icon with its words.\n- `test_document_errors.py` (`TestDocumentErrors`): each error subclasses `SEDocumentError` and has `EXIT_CODE == ExitCode.FAILURE`.\n\nNo `unittest.mock`. Build catalogs from the real models.\n\nInterface (the tests and the code meet on it): Document icon list module (`hscaffold.module.document`, on the models below):\n\n- Models (from `hscaffold.model.module.document`):\n  - `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, frozen, `extra=\"forbid\"`.\n  - `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`KIND`, `NAVIGATION`, `SECTION`, `STATE`, values `kind`, `navigation`, `section`, `state`).\n  - `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`, refusing a duplicate name or icon.\n- `hscaffold/module/document/exception/document_errors.py`, re-exported in a sorted `__all__` by `hscaffold.module.document.exception`:\n  - `SEDocumentError(SEError)`, then `SEDocumentIconListInvalid`, `SEDocumentIconListUnreadable`, `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`, each a subclass of `SEDocumentError`.\n  - Each has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`) and is raised with two arguments, the cause then the remedy.\n- `hscaffold/module/document/icon/icon.py`: `class DocumentIcons`.\n  - Class constants: `SECTION: ClassVar[str] = \"document-icons\"`, `LIST_KEY: ClassVar[str] = \"icons\"`, `ICON_PATTERN: ClassVar[Pattern[str]]` matching `{{icon:<kebab name>}}`, `BADGE_PATTERN: ClassVar[Pattern[str]]` matching `{{badge:<kebab name>}}` and `{{badge:<kebab name>:<word, no braces>}}`, and `LEGEND_PLACEHOLDER: ClassVar[str] = \"{{legend:icon}}\"`.\n  - `def __init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. With no catalog, the list is read once, lazily, from `app_config.section(\"document-icons\")[\"icons\"]`. The `AppConfigFile` is `hscaffold.core.config.app.file.AppConfigFile`, a new one when `None`.\n  - `def catalog(self) -> DocumentIconCatalog`. Raises `SEDocumentIconListUnreadable` when the section is missing or unreadable, or is not a mapping with a list under `icons`. Raises `SEDocumentIconListInvalid` when an entry is refused by `DocumentIcon` (the message names the entry by its `name`, or by its position when it has none, and the cause) or when the catalog is refused (duplicate icon or name, both named).\n  - `def entry(self, name: str) -> DocumentIcon`: raises `SEDocumentIconUnknown`, naming the name.\n  - `def icon(self, name: str) -> str`.\n  - `def word(self, name: str) -> str`: the entry's first word.\n  - `def badge(self, name: str, word: Optional[str] = None) -> str`: `\"<icon> <word>\"`, the first word when `None`. Raises `SEDocumentIconUnknown`, or `SEDocumentIconWordUnknown` when the word is not one of the entry's words.\n  - `def heading(self, level: int, name: str, text: str) -> str`: `\"<level times #> <icon> <text>\"`.\n  - `def every_icon(self) -> List[str]`: the icons in list order.\n  - `def fill(self, text: str) -> str`: each `{{icon:<name>}}` becomes the icon, each `{{badge:<name>}}` or `{{badge:<name>:<word>}}` the badge, and `{{legend:icon}}` becomes `DocumentIconLegend().render(self.catalog())`. Every other text, `{{ name }}` and `{{ dotted.name }}` placeholders included, is left as it is. Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`.\n- `hscaffold/module/document/heading/heading.py`: `class DocumentHeading`.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def words(self, line: str) -> str`: right-strips the line, keeps a leading run of `#` and the space after it, then drops every leading whitespace-separated token that holds no letter and no digit. Examples: `## 📑 Summary` gives `## Summary`, `## Summary` gives `## Summary`, `📑 Summary` gives `Summary`, `# 📜 D53 One list` gives `# D53 One list`, `## ☑️ Acceptance criteria` gives `## Acceptance criteria`.\n  - `def same(self, left: str, right: str) -> bool`: `words(left) == words(right)`.\n- `hscaffold/module/document/legend/legend.py`: `class DocumentIconLegend`.\n  - `GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]] = {STATE: \"States\", KIND: \"Kinds of item\", SECTION: \"Sections\", NAVIGATION: \"Navigation\"}`.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def render(self, catalog: DocumentIconCatalog) -> str`: for each group, in the order state, kind, section, navigation, that has entries, writes a line `**<title>**`, a blank line, `| Icon | Meaning |`, `|---|---|`, then one row `| <icon> | <words joined by \", \"> |` per entry in list order. Groups are separated by one blank line. No trailing line end.\n\nThe shipped list (`document-icons` of `conf/app.yaml`), entry name, icon, (words):\n- State (`state`): not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥 (backlog); planned 📋 (planned); in-review 👀 (in review); merged 🏁 (merged); failed ❌ (failed); blocked ⛔ (blocked); waiting ⏳ (waiting); skipped ⏭️ (skipped); warning ⚠️ (warning); information ℹ️ (information); next-step 💡 (next step); refused 🔒 (refused); out-of-scope 🚫 (Out of scope, withdrawn).\n- Kind (`kind`): home 🏠; specifications 📚; vision 🎯; persona 👤; team 👥; functional-capability 🧩; technical-capability ⚙️; non-functional 🎚️; use-case 📝; flow 🔀; rule 📏; entity 🗃️; screen 🖥️; requirement 📌; interface 🔌; decision 📜; question ❓; template 🧱; phase 🛣️; epic 🪜; sprint 🗓️; ticket 🎫; wave 🌊; task 🔧; interview 🎤.\n- Section (`section`): summary 📑; contents 🗂️; statement 🗣️; why 💭; context 🗺️; purpose 🧭; options ⚖️; choice 🔑; decided-by 🖋️; consequences 🌱; examples 🔎; exceptions 🚧; configurable 🎛️; fields 🏷️; relations 🧬; lifecycle ♻️; format 🛂; applies-to 📍; used-by 🔗; trigger ⚡; frequency ⏰; preconditions 🛫; postconditions 🛬; main-flow 👣; alternative-flows 🛤️; errors 🚨; sequence-diagram 🎬; operations 🕹️; implementations 🪛; versioning 🔖; ai-involvement 🤖; files 📁; acceptance-criteria ☑️; measure 📊; priority 🚦; tests 🧪; mock-up 🖼️; non-interactive ⌨️; narrow-terminals 📟; accessibility ♿; pains 🩹; daily-tasks ☀️; occasional-tasks 🌙; environment 💻; skill-level 🎓; scope 🧺; dependencies ⛓️; exit-criteria 🚪; demo 📽️; risks 🎲; how-to-read 📖; icon-legend 🔣; delivers 🔭; what-changed 🆕; builds-on 🏗️; assumptions 🧐; dependency-graph 🕸️; events 📆; timings ⏱️; tokens 🪙; evidence 🧾; look-first 🔦; follow-ups 🔜; rework 🔁; levers 🧰; enforcement 🛡️.\n- Navigation (`navigation`): previous ⬅️ (previous); up ⬆️ (Up); next ➡️ (next).\n- The state entries named by a `LineKind` value (done, failed, warning, information, waiting, running, skipped, refused, next-step) have the terminal's icon and, as their first word, the terminal's word (`Theme.ICONS`, `Theme.WORDS`).",
    "done_when": "`uv run pytest tests/module/document/icon tests/module/document/heading tests/module/document/legend tests/module/document/exception -n 2` collects every test and fails only because `hscaffold.module.document` (and the list in `conf/app.yaml`) do not exist yet; `uv run ruff check tests/module/document` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Document icon list module (`hscaffold.module.document`, on the models below):\n\n- Models (from `hscaffold.model.module.document`):\n  - `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, frozen, `extra=\"forbid\"`.\n  - `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`KIND`, `NAVIGATION`, `SECTION`, `STATE`, values `kind`, `navigation`, `section`, `state`).\n  - `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`, refusing a duplicate name or icon.\n- `hscaffold/module/document/exception/document_errors.py`, re-exported in a sorted `__all__` by `hscaffold.module.document.exception`:\n  - `SEDocumentError(SEError)`, then `SEDocumentIconListInvalid`, `SEDocumentIconListUnreadable`, `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`, each a subclass of `SEDocumentError`.\n  - Each has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`) and is raised with two arguments, the cause then the remedy.\n- `hscaffold/module/document/icon/icon.py`: `class DocumentIcons`.\n  - Class constants: `SECTION: ClassVar[str] = \"document-icons\"`, `LIST_KEY: ClassVar[str] = \"icons\"`, `ICON_PATTERN: ClassVar[Pattern[str]]` matching `{{icon:<kebab name>}}`, `BADGE_PATTERN: ClassVar[Pattern[str]]` matching `{{badge:<kebab name>}}` and `{{badge:<kebab name>:<word, no braces>}}`, and `LEGEND_PLACEHOLDER: ClassVar[str] = \"{{legend:icon}}\"`.\n  - `def __init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. With no catalog, the list is read once, lazily, from `app_config.section(\"document-icons\")[\"icons\"]`. The `AppConfigFile` is `hscaffold.core.config.app.file.AppConfigFile`, a new one when `None`.\n  - `def catalog(self) -> DocumentIconCatalog`. Raises `SEDocumentIconListUnreadable` when the section is missing or unreadable, or is not a mapping with a list under `icons`. Raises `SEDocumentIconListInvalid` when an entry is refused by `DocumentIcon` (the message names the entry by its `name`, or by its position when it has none, and the cause) or when the catalog is refused (duplicate icon or name, both named).\n  - `def entry(self, name: str) -> DocumentIcon`: raises `SEDocumentIconUnknown`, naming the name.\n  - `def icon(self, name: str) -> str`.\n  - `def word(self, name: str) -> str`: the entry's first word.\n  - `def badge(self, name: str, word: Optional[str] = None) -> str`: `\"<icon> <word>\"`, the first word when `None`. Raises `SEDocumentIconUnknown`, or `SEDocumentIconWordUnknown` when the word is not one of the entry's words.\n  - `def heading(self, level: int, name: str, text: str) -> str`: `\"<level times #> <icon> <text>\"`.\n  - `def every_icon(self) -> List[str]`: the icons in list order.\n  - `def fill(self, text: str) -> str`: each `{{icon:<name>}}` becomes the icon, each `{{badge:<name>}}` or `{{badge:<name>:<word>}}` the badge, and `{{legend:icon}}` becomes `DocumentIconLegend().render(self.catalog())`. Every other text, `{{ name }}` and `{{ dotted.name }}` placeholders included, is left as it is. Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`.\n- `hscaffold/module/document/heading/heading.py`: `class DocumentHeading`.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def words(self, line: str) -> str`: right-strips the line, keeps a leading run of `#` and the space after it, then drops every leading whitespace-separated token that holds no letter and no digit. Examples: `## 📑 Summary` gives `## Summary`, `## Summary` gives `## Summary`, `📑 Summary` gives `Summary`, `# 📜 D53 One list` gives `# D53 One list`, `## ☑️ Acceptance criteria` gives `## Acceptance criteria`.\n  - `def same(self, left: str, right: str) -> bool`: `words(left) == words(right)`.\n- `hscaffold/module/document/legend/legend.py`: `class DocumentIconLegend`.\n  - `GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]] = {STATE: \"States\", KIND: \"Kinds of item\", SECTION: \"Sections\", NAVIGATION: \"Navigation\"}`.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def render(self, catalog: DocumentIconCatalog) -> str`: for each group, in the order state, kind, section, navigation, that has entries, writes a line `**<title>**`, a blank line, `| Icon | Meaning |`, `|---|---|`, then one row `| <icon> | <words joined by \", \"> |` per entry in list order. Groups are separated by one blank line. No trailing line end.\n\nThe shipped list (`document-icons` of `conf/app.yaml`), entry name, icon, (words):\n- State (`state`): not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥 (backlog); planned 📋 (planned); in-review 👀 (in review); merged 🏁 (merged); failed ❌ (failed); blocked ⛔ (blocked); waiting ⏳ (waiting); skipped ⏭️ (skipped); warning ⚠️ (warning); information ℹ️ (information); next-step 💡 (next step); refused 🔒 (refused); out-of-scope 🚫 (Out of scope, withdrawn).\n- Kind (`kind`): home 🏠; specifications 📚; vision 🎯; persona 👤; team 👥; functional-capability 🧩; technical-capability ⚙️; non-functional 🎚️; use-case 📝; flow 🔀; rule 📏; entity 🗃️; screen 🖥️; requirement 📌; interface 🔌; decision 📜; question ❓; template 🧱; phase 🛣️; epic 🪜; sprint 🗓️; ticket 🎫; wave 🌊; task 🔧; interview 🎤.\n- Section (`section`): summary 📑; contents 🗂️; statement 🗣️; why 💭; context 🗺️; purpose 🧭; options ⚖️; choice 🔑; decided-by 🖋️; consequences 🌱; examples 🔎; exceptions 🚧; configurable 🎛️; fields 🏷️; relations 🧬; lifecycle ♻️; format 🛂; applies-to 📍; used-by 🔗; trigger ⚡; frequency ⏰; preconditions 🛫; postconditions 🛬; main-flow 👣; alternative-flows 🛤️; errors 🚨; sequence-diagram 🎬; operations 🕹️; implementations 🪛; versioning 🔖; ai-involvement 🤖; files 📁; acceptance-criteria ☑️; measure 📊; priority 🚦; tests 🧪; mock-up 🖼️; non-interactive ⌨️; narrow-terminals 📟; accessibility ♿; pains 🩹; daily-tasks ☀️; occasional-tasks 🌙; environment 💻; skill-level 🎓; scope 🧺; dependencies ⛓️; exit-criteria 🚪; demo 📽️; risks 🎲; how-to-read 📖; icon-legend 🔣; delivers 🔭; what-changed 🆕; builds-on 🏗️; assumptions 🧐; dependency-graph 🕸️; events 📆; timings ⏱️; tokens 🪙; evidence 🧾; look-first 🔦; follow-ups 🔜; rework 🔁; levers 🧰; enforcement 🛡️.\n- Navigation (`navigation`): previous ⬅️ (previous); up ⬆️ (Up); next ➡️ (next).\n- The state entries named by a `LineKind` value (done, failed, warning, information, waiting, running, skipped, refused, next-step) have the terminal's icon and, as their first word, the terminal's word (`Theme.ICONS`, `Theme.WORDS`).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests over every template, the plain AI files and Python",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/document/template/test_icon.py",
      "tests/module/document/template/test_plain.py",
      "tests/module/document/template/test_change.py",
      "tests/module/document/template/test_source.py",
      "src/hscaffold/module/spec/change/page/page.py",
      "src/hscaffold/module/spec/change/readme/readme.py"
    ],
    "brief": "Write the tests that hold the icon list across the whole engine, before the code. They apply REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 5, 6 and 11 and its Tests section), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). They cover acceptance criteria 1, 3 and 5 of docs/tickets/T5.30/TICKET.md.\n\n- `test_icon.py` (`TestTemplateIcons`, criterion 1): for every `*.md` file under `src/hscaffold/conf/templates/spec/` and `src/hscaffold/conf/templates/ticket/ticket.md`, found by a glob so that a template added later is covered unchanged:\n  - the first `# ` line and each `## ` line outside code fences starts, after the `#`s and one space, with a `{{icon:<name>}}` placeholder naming an entry of the shipped list;\n  - each `**Status:**` line holds a `{{badge:<name>...}}` naming a state entry;\n  - after `DocumentIcons().fill`, no heading lacks its icon.\n- `test_plain.py` (`TestPlainTemplates`, criterion 5 and BR-F7-02): no file under `src/hscaffold/conf/templates/adapter/ai/` and none of `conf/templates/ticket/planner.md`, `ticket-writer.md`, `run/worker.md` and `run/integrator.md` holds an icon of the list (`DocumentIcons().every_icon()`) or a `{{icon:`, `{{badge:` or `{{legend:` placeholder.\n- `test_source.py` (`TestNoIconInSource`, criterion 6 of REQ-T07-09): no file under `src/hscaffold/conf/templates/` holds an icon of the list. No string constant (scan with `ast`) of a Python file of `src/hscaffold/` outside `core/terminal/` holds an icon of the list. Add a self-test that the scan finds one planted icon in a `tmp_path` tree.\n- `test_change.py` (`TestIconChange`, criterion 3): build a `DocumentIcons` on a `DocumentIconCatalog` equal to the shipped one but with new icons for `ticket`, `rule`, `wave`, `up`, `summary` and `not-started`. Check that the new icons appear, and the old ones are gone, in each of these:\n  - every filled spec and ticket template;\n  - `SpecPageTemplate(icons=...).status()`;\n  - `SpecPageNavigation(icons=...).footer(None)`;\n  - `TicketPlanFile(folder, icons=...).render(waves)` and `.awaiting_line()`;\n  - a `PROGRESS.md` written by `TicketProgressFile(folder, icons=...)` through one of its existing public methods;\n  - `RulePageFile(icons=...).render_page(page)`.\n\nThese tests pass only once every other task of the plan is done. That is expected.\n\nInterface (the tests and the code meet on it): Placeholders a template writes. They are filled by `hscaffold.module.document.icon.icon.DocumentIcons.fill(text: str) -> str` after the template's own placeholders:\n- `{{icon:<name>}}` becomes the icon of the entry.\n- `{{badge:<name>}}` becomes `\"<icon> <first word>\"`, and `{{badge:<name>:<word>}}` becomes `\"<icon> <word>\"`.\n- `{{legend:icon}}` becomes the legend.\n- Templates name entries only. No template and no Python file outside `src/hscaffold/core/terminal/` writes an icon of the list.\n\n`DocumentIcons`:\n- `__init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`.\n- `catalog() -> DocumentIconCatalog`, `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, `fill(text: str) -> str`.\n- Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.\n\nModels:\n- `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`.\n- `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, `group` in `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`kind`, `navigation`, `section`, `state`).\n\nThe list lives in section `document-icons`, key `icons`, of `src/hscaffold/conf/app.yaml`. Each item has the keys `name`, `group`, `icon` and `words`. Entry name, icon, (words):\n- States: not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥; planned 📋; in-review 👀 (in review); merged 🏁; failed ❌; blocked ⛔; waiting ⏳; skipped ⏭️; warning ⚠️; information ℹ️; next-step 💡 (next step); refused 🔒; out-of-scope 🚫 (Out of scope, withdrawn).\n- Kinds: home 🏠, specifications 📚, vision 🎯, persona 👤, team 👥, functional-capability 🧩, technical-capability ⚙️, non-functional 🎚️, use-case 📝, flow 🔀, rule 📏, entity 🗃️, screen 🖥️, requirement 📌, interface 🔌, decision 📜, question ❓, template 🧱, phase 🛣️, epic 🪜, sprint 🗓️, ticket 🎫, wave 🌊, task 🔧, interview 🎤.\n- Sections: summary 📑, contents 🗂️, statement 🗣️, why 💭, context 🗺️, purpose 🧭, options ⚖️, choice 🔑, decided-by 🖋️, consequences 🌱, examples 🔎, exceptions 🚧, configurable 🎛️, fields 🏷️, relations 🧬, lifecycle ♻️, format 🛂, applies-to 📍, used-by 🔗, trigger ⚡, frequency ⏰, preconditions 🛫, postconditions 🛬, main-flow 👣, alternative-flows 🛤️, errors 🚨, sequence-diagram 🎬, operations 🕹️, implementations 🪛, versioning 🔖, ai-involvement 🤖, files 📁, acceptance-criteria ☑️, measure 📊, priority 🚦, tests 🧪, mock-up 🖼️, non-interactive ⌨️, narrow-terminals 📟, accessibility ♿, pains 🩹, daily-tasks ☀️, occasional-tasks 🌙, environment 💻, skill-level 🎓, scope 🧺, dependencies ⛓️, exit-criteria 🚪, demo 📽️, risks 🎲, how-to-read 📖, icon-legend 🔣, delivers 🔭, what-changed 🆕, builds-on 🏗️, assumptions 🧐, dependency-graph 🕸️, events 📆, timings ⏱️, tokens 🪙, evidence 🧾, look-first 🔦, follow-ups 🔜, rework 🔁, levers 🧰, enforcement 🛡️.\n- Navigation: previous ⬅️, up ⬆️ (Up), next ➡️.\n\nThe renderers, each taking `icons: Optional[DocumentIcons] = None` (a new one when `None`), the logger staying last:\n- `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `status() -> str` (`\"⬜ to specify\"`).\n- `hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation(icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `footer(previous_link: Optional[str]) -> str` (`\"⬆️ [Up](README.md)\"`).\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render(waves: List[List[PlanTask]]) -> str` (headings `## 🌊 Waves`, `## 🕸️ Dependency graph`, `## 🔧 Tasks`, task headings `### 🔧 <id>: <title>`), `awaiting_line() -> str` (`\"**Plan:** 🟡 Awaiting approval\"`), `approved_line() -> str` (`\"**Plan:** 🟢 Approved\"`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: writes `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`. Its existing public methods keep their names and signatures.\n- `hscaffold.module.rule.index.page.page.RulePageFile(text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render_page(page: RulePage) -> str` gives `# <a id=\"<anchor>\"></a>📏 <ID>: <title>`, `## 📏 Rule`, `## 💭 Why`, `## 🛡️ Check`.",
    "done_when": "`uv run pytest tests/module/document/template -n 2` collects every test and fails only for missing code or data, never for a test error; `uv run ruff check tests/module/document/template` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Placeholders a template writes. They are filled by `hscaffold.module.document.icon.icon.DocumentIcons.fill(text: str) -> str` after the template's own placeholders:\n- `{{icon:<name>}}` becomes the icon of the entry.\n- `{{badge:<name>}}` becomes `\"<icon> <first word>\"`, and `{{badge:<name>:<word>}}` becomes `\"<icon> <word>\"`.\n- `{{legend:icon}}` becomes the legend.\n- Templates name entries only. No template and no Python file outside `src/hscaffold/core/terminal/` writes an icon of the list.\n\n`DocumentIcons`:\n- `__init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`.\n- `catalog() -> DocumentIconCatalog`, `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, `fill(text: str) -> str`.\n- Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.\n\nModels:\n- `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`.\n- `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, `group` in `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`kind`, `navigation`, `section`, `state`).\n\nThe list lives in section `document-icons`, key `icons`, of `src/hscaffold/conf/app.yaml`. Each item has the keys `name`, `group`, `icon` and `words`. Entry name, icon, (words):\n- States: not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥; planned 📋; in-review 👀 (in review); merged 🏁; failed ❌; blocked ⛔; waiting ⏳; skipped ⏭️; warning ⚠️; information ℹ️; next-step 💡 (next step); refused 🔒; out-of-scope 🚫 (Out of scope, withdrawn).\n- Kinds: home 🏠, specifications 📚, vision 🎯, persona 👤, team 👥, functional-capability 🧩, technical-capability ⚙️, non-functional 🎚️, use-case 📝, flow 🔀, rule 📏, entity 🗃️, screen 🖥️, requirement 📌, interface 🔌, decision 📜, question ❓, template 🧱, phase 🛣️, epic 🪜, sprint 🗓️, ticket 🎫, wave 🌊, task 🔧, interview 🎤.\n- Sections: summary 📑, contents 🗂️, statement 🗣️, why 💭, context 🗺️, purpose 🧭, options ⚖️, choice 🔑, decided-by 🖋️, consequences 🌱, examples 🔎, exceptions 🚧, configurable 🎛️, fields 🏷️, relations 🧬, lifecycle ♻️, format 🛂, applies-to 📍, used-by 🔗, trigger ⚡, frequency ⏰, preconditions 🛫, postconditions 🛬, main-flow 👣, alternative-flows 🛤️, errors 🚨, sequence-diagram 🎬, operations 🕹️, implementations 🪛, versioning 🔖, ai-involvement 🤖, files 📁, acceptance-criteria ☑️, measure 📊, priority 🚦, tests 🧪, mock-up 🖼️, non-interactive ⌨️, narrow-terminals 📟, accessibility ♿, pains 🩹, daily-tasks ☀️, occasional-tasks 🌙, environment 💻, skill-level 🎓, scope 🧺, dependencies ⛓️, exit-criteria 🚪, demo 📽️, risks 🎲, how-to-read 📖, icon-legend 🔣, delivers 🔭, what-changed 🆕, builds-on 🏗️, assumptions 🧐, dependency-graph 🕸️, events 📆, timings ⏱️, tokens 🪙, evidence 🧾, look-first 🔦, follow-ups 🔜, rework 🔁, levers 🧰, enforcement 🛡️.\n- Navigation: previous ⬅️, up ⬆️ (Up), next ➡️.\n\nThe renderers, each taking `icons: Optional[DocumentIcons] = None` (a new one when `None`), the logger staying last:\n- `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `status() -> str` (`\"⬜ to specify\"`).\n- `hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation(icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `footer(previous_link: Optional[str]) -> str` (`\"⬆️ [Up](README.md)\"`).\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render(waves: List[List[PlanTask]]) -> str` (headings `## 🌊 Waves`, `## 🕸️ Dependency graph`, `## 🔧 Tasks`, task headings `### 🔧 <id>: <title>`), `awaiting_line() -> str` (`\"**Plan:** 🟡 Awaiting approval\"`), `approved_line() -> str` (`\"**Plan:** 🟢 Approved\"`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: writes `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`. Its existing public methods keep their names and signatures.\n- `hscaffold.module.rule.index.page.page.RulePageFile(text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render_page(page: RulePage) -> str` gives `# <a id=\"<anchor>\"></a>📏 <ID>: <title>`, `## 📏 Rule`, `## 💭 Why`, `## 🛡️ Check`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the spec page template, navigation and folder icons",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/page/template/test_icon.py",
      "tests/module/spec/page/template/test_template.py",
      "tests/module/spec/page/template/test_check.py",
      "tests/module/spec/page/navigation/test_icon.py",
      "tests/module/spec/page/navigation/test_link.py",
      "tests/module/spec/page/navigation/test_contents.py",
      "tests/module/spec/folder/test_legend.py",
      "tests/module/spec/folder/test_render.py"
    ],
    "brief": "Write the tests that the specification pages, their indexes and their templates take their icons from the list, before the code. They apply REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 9, 10 and 12), REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). They cover TICKET.md criteria 1 and 7.\n\nNew test files:\n- `tests/module/spec/page/template/test_icon.py` (`TestSpecPageTemplateIcons`):\n  - `status()` is `⬜ to specify`.\n  - `text()` of every shipped kind holds no `{{icon:` placeholder left and has an icon on every `## ` heading.\n  - An override without icons is used as it is and passes `check_sections` (criterion 12).\n  - An override with icons on headings whose words are the required ones passes.\n  - An override that drops a required section is still refused with `SESpecTemplateSectionRemoved`.\n  - `page()` writes `**Status:** ⬜ to specify`.\n- `tests/module/spec/page/navigation/test_icon.py` (`TestSpecPageNavigationIcons`):\n  - `footer(None)` and `footer(link)` take ⬅️ and ⬆️ from the list.\n  - `linked()` appends `➡️ <link>` to a footer with icons and to a hand-written one, replacing an existing next part.\n  - `listed()` writes the ⬜ status cell.\n  - `listed_ids` and `listed` find a Contents section written `## 🗂️ Contents` and one written `## Contents`.\n  - A `DocumentIcons` on a changed catalog changes the arrows.\n- `tests/module/spec/folder/test_legend.py` (`TestSpecFolderLegend`, criterion 7): `SpecFolder.render(config)` writes a root `README.md` that holds the legend generated from the list (each icon with its words, under `## 🔣 Icon legend`), page templates with icons on every heading and no placeholder left, and an override used as it is.\n\nUpdate the existing `test_template.py`, `test_check.py`, `test_link.py`, `test_contents.py` and `test_render.py` only where they assert the old literal texts (`SpecPageTemplate.STATUS`, `SpecPageNavigation.PREVIOUS`, `NEXT`, `ROW_STATUS`, the old `UP`, headings without icons). Keep what each test checks. Reuse the fixtures and helpers those folders already have. Do not change files outside your list.\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`\"<icon> <word>\"`), `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, and `fill(text: str) -> str`, which replaces `{{icon:<name>}}`, `{{badge:<name>}}`, `{{badge:<name>:<word>}}` and `{{legend:icon}}` and leaves `{{ name }}` placeholders alone.\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` drops the leading icon tokens after the `#`s (`## 🗂️ Contents` gives `## Contents`); `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `not-started` ⬜ (words include `to specify`), `previous` ⬅️, `up` ⬆️, `next` ➡️, `contents` 🗂️, `icon-legend` 🔣.\n\n`hscaffold.module.spec.page.template.template.SpecPageTemplate`:\n- `STATUS` is removed, as it held an icon.\n- `STATUS_ENTRY: ClassVar[str] = \"not-started\"`, `STATUS_WORD: ClassVar[str] = \"to specify\"`. `STATUS_PREFIX`, `SECTION_PREFIX`, `FENCE`, `TEMPLATES_FOLDER`, `SECTION` and `TEMPLATES_OWNER` are unchanged.\n- `def __init__(self, folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. Attributes `icons` (DocumentIcons) and `heading` (DocumentHeading).\n- `def status(self) -> str`: `icons.badge(STATUS_ENTRY, STATUS_WORD)`, that is `\"⬜ to specify\"`.\n- `def sections(self, text: str) -> List[str]`: unchanged, the raw `## ` lines with their icons.\n- `def check_sections(self, template: SpecTemplate, text: str, source: str) -> None`: a required section, written by its words (`\"## Flowchart\"`), is present when a section of the text has the same words. Raises `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved` as before.\n- `def text(self, root: Path, specs_folder: str, kind: SpecKind, config: HarnessConfig) -> str`: as before, then `icons.fill` on the merged text. A shipped template gets its icons. An override is used as it is, its placeholders filled.\n- `def page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the status line is `f\"{STATUS_PREFIX} {self.status()}\"`.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)` keeps `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None)`.\n\n`hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation`:\n- `PREVIOUS`, `NEXT` and `ROW_STATUS` are removed.\n- `UP: ClassVar[str] = \"[Up](\"`: the start of every up link, which `SpecDocument.ARROW` reads with `UP.split()[0]`.\n- `UP_LINK: ClassVar[str] = \"[Up](README.md)\"`, `PREVIOUS_ENTRY: ClassVar[str] = \"previous\"`, `UP_ENTRY: ClassVar[str] = \"up\"`, `NEXT_ENTRY: ClassVar[str] = \"next\"`, `ROW_STATUS_ENTRY: ClassVar[str] = \"not-started\"`.\n- `SEPARATOR`, `FOOTER_SEPARATOR`, `RULE`, `HEADING`, `CONTENTS` (`\"## Contents\"`), `TABLE_HEADER`, `TABLE_RULE` and `ROW_CELLS` are unchanged.\n- `def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `footer(previous_link: Optional[str]) -> str`: `\"⬆️ [Up](README.md)\"`, or `\"⬅️ <link> · ⬆️ [Up](README.md)\"`, icons from the list.\n- `linked(text: str, path: Path, next_link: str) -> str`: the footer is the last non-blank line after the last rule that holds `UP`. It appends `\" · ➡️ <link>\"`, replacing an existing next part. Raises `SESpecNavigationUnparsable` as before.\n- `listed(text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the new row's status cell is `icons.icon(\"not-started\")`.\n- `listed_ids` and `listed` find the Contents section by its words.\n- `breadcrumb` and `link` are unchanged.\n\n`hscaffold.module.spec.folder.folder.SpecFolder`:\n- `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `render(config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: each file's final text, after the override merge, goes through `icons.fill`. The root `README.md` template holds `## {{icon:icon-legend}} Icon legend` followed by `{{legend:icon}}`, so the written home page holds the legend. Overriding page templates are checked by words as before.\n\nThe spec templates of `src/hscaffold/conf/templates/spec/` write `# {{icon:<kind>}} <Title>`, `**Status:** {{badge:<state>:<word>}}` and `## {{icon:<section>}} <Words>`.",
    "done_when": "`uv run pytest tests/module/spec/page tests/module/spec/folder -n 2` collects every test and fails only because the code or the templates are not changed yet; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`\"<icon> <word>\"`), `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, and `fill(text: str) -> str`, which replaces `{{icon:<name>}}`, `{{badge:<name>}}`, `{{badge:<name>:<word>}}` and `{{legend:icon}}` and leaves `{{ name }}` placeholders alone.\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` drops the leading icon tokens after the `#`s (`## 🗂️ Contents` gives `## Contents`); `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `not-started` ⬜ (words include `to specify`), `previous` ⬅️, `up` ⬆️, `next` ➡️, `contents` 🗂️, `icon-legend` 🔣.\n\n`hscaffold.module.spec.page.template.template.SpecPageTemplate`:\n- `STATUS` is removed, as it held an icon.\n- `STATUS_ENTRY: ClassVar[str] = \"not-started\"`, `STATUS_WORD: ClassVar[str] = \"to specify\"`. `STATUS_PREFIX`, `SECTION_PREFIX`, `FENCE`, `TEMPLATES_FOLDER`, `SECTION` and `TEMPLATES_OWNER` are unchanged.\n- `def __init__(self, folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. Attributes `icons` (DocumentIcons) and `heading` (DocumentHeading).\n- `def status(self) -> str`: `icons.badge(STATUS_ENTRY, STATUS_WORD)`, that is `\"⬜ to specify\"`.\n- `def sections(self, text: str) -> List[str]`: unchanged, the raw `## ` lines with their icons.\n- `def check_sections(self, template: SpecTemplate, text: str, source: str) -> None`: a required section, written by its words (`\"## Flowchart\"`), is present when a section of the text has the same words. Raises `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved` as before.\n- `def text(self, root: Path, specs_folder: str, kind: SpecKind, config: HarnessConfig) -> str`: as before, then `icons.fill` on the merged text. A shipped template gets its icons. An override is used as it is, its placeholders filled.\n- `def page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the status line is `f\"{STATUS_PREFIX} {self.status()}\"`.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)` keeps `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None)`.\n\n`hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation`:\n- `PREVIOUS`, `NEXT` and `ROW_STATUS` are removed.\n- `UP: ClassVar[str] = \"[Up](\"`: the start of every up link, which `SpecDocument.ARROW` reads with `UP.split()[0]`.\n- `UP_LINK: ClassVar[str] = \"[Up](README.md)\"`, `PREVIOUS_ENTRY: ClassVar[str] = \"previous\"`, `UP_ENTRY: ClassVar[str] = \"up\"`, `NEXT_ENTRY: ClassVar[str] = \"next\"`, `ROW_STATUS_ENTRY: ClassVar[str] = \"not-started\"`.\n- `SEPARATOR`, `FOOTER_SEPARATOR`, `RULE`, `HEADING`, `CONTENTS` (`\"## Contents\"`), `TABLE_HEADER`, `TABLE_RULE` and `ROW_CELLS` are unchanged.\n- `def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `footer(previous_link: Optional[str]) -> str`: `\"⬆️ [Up](README.md)\"`, or `\"⬅️ <link> · ⬆️ [Up](README.md)\"`, icons from the list.\n- `linked(text: str, path: Path, next_link: str) -> str`: the footer is the last non-blank line after the last rule that holds `UP`. It appends `\" · ➡️ <link>\"`, replacing an existing next part. Raises `SESpecNavigationUnparsable` as before.\n- `listed(text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the new row's status cell is `icons.icon(\"not-started\")`.\n- `listed_ids` and `listed` find the Contents section by its words.\n- `breadcrumb` and `link` are unchanged.\n\n`hscaffold.module.spec.folder.folder.SpecFolder`:\n- `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `render(config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: each file's final text, after the override merge, goes through `icons.fill`. The root `README.md` template holds `## {{icon:icon-legend}} Icon legend` followed by `{{legend:icon}}`, so the written home page holds the legend. Overriding page templates are checked by words as before.\n\nThe spec templates of `src/hscaffold/conf/templates/spec/` write `# {{icon:<kind>}} <Title>`, `**Status:** {{badge:<state>:<word>}}` and `## {{icon:<section>}} <Words>`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the spec checks matching headings by words",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/structure/page/test_words.py",
      "tests/module/spec/check/structure/page/test_section.py",
      "tests/module/spec/check/structure/page/test_flowchart.py",
      "tests/module/spec/check/structure/page/test_navigation.py",
      "tests/module/spec/check/test_icon.py",
      "tests/module/spec/coverage/drawing/test_drawing.py",
      "tests/module/spec/clarification/report/test_report.py"
    ],
    "brief": "Write the tests that `hscaffold spec check` reads a heading by its words. A page written before the icons, or by hand without them, then passes as it did, and a page written with the icons passes too. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 6 and 9 and its Tests section) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). It covers TICKET.md criterion 4 (docs/tickets/T5.30/TICKET.md).\n\n- `tests/module/spec/check/structure/page/test_words.py` (`TestSectionWords`):\n  - `SpecSectionCheck` gives no finding on a page whose headings carry icons when the template's do not, and the reverse.\n  - Order, repeat, extra and missing findings are judged on the words.\n  - `SpecFlowchartCheck` finds the diagrams under `## 🔀 Flowchart` and `## 🎬 Sequence diagram` as under the plain headings.\n  - `SpecNavigationCheck` finds a Contents section written `## 🗂️ Contents`.\n- `tests/module/spec/check/test_icon.py` (`TestSpecCheckIcons`, criterion 4): build one sample specifications folder twice, once with icons on its titles and headings and once without, using the helpers of `tests/module/spec/check/helpers.py` (read only, not changed). Run the spec check (`SpecCheck.check()` or the findings) on both and assert the same exit code and the same findings, by rule and line. A page created by the engine from the shipped templates passes the section and flowchart checks.\n- In `tests/module/spec/coverage/drawing/test_drawing.py`, a drawn page keeps its status line text, now built from the list, and its sections are found by words.\n- In `tests/module/spec/clarification/report/test_report.py`, `ClarificationReport.ICON` is gone and the report shows the list's `question` icon ❓.\n\nUpdate the existing `test_section.py`, `test_flowchart.py` and `test_navigation.py` only where they assert texts that change. Keep what they check. Do not change `tests/module/spec/check/helpers.py` or any file outside your list.\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`:\n  - `words(line: str) -> str`: right-strips the line, keeps the leading `#`s and their space, and drops each leading token with no letter and no digit. `## 🔀 Flowchart` gives `## Flowchart`, `🔀 Flowchart` gives `Flowchart`.\n  - `same(left: str, right: str) -> bool`.\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `fill(text: str) -> str`.\n- Entries used: `question` ❓, `running` 🔄 (words include `proposed`), `not-started` ⬜ (words include `to specify`).\n\nUnchanged in name and constructor:\n- `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck(templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None)`: a page heading and a template heading are the same section when `DocumentHeading.words` gives the same text. Order, repeats, extras, blanks and missing sections are judged on the words. Messages quote the headings as before.\n- `hscaffold.module.spec.check.structure.page.flowchart.SpecFlowchartCheck(logger: Optional[Logger] = None)`: `FLOWCHART = \"## Flowchart\"` and `SEQUENCE` keep their words-only text. The page's section with the same words is found, and its diagrams are read with `document.diagrams(<that heading as the page writes it>)`.\n- `hscaffold.module.spec.check.structure.page.navigation.SpecNavigationCheck(logger: Optional[Logger] = None)`: finds a README's Contents section by its words.\n- `hscaffold.module.spec.coverage.drawing.drawing.SpecPageDrawing(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`: the template status line it replaces is `f\"{SpecPageTemplate.STATUS_PREFIX} {SpecPageTemplate().status()}\"`. Its own `STATUS` keeps its text but is built with `DocumentIcons().badge(...)` on the state entry of the same icon, so no icon is written in Python. Headings are compared by words.\n- `hscaffold.module.spec.clarification.report.report.ClarificationReport`: `ICON` is removed. `ICON_ENTRY: ClassVar[str] = \"question\"`. `def __init__(self, console: TerminalConsole, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. The icon is `icons.icon(ICON_ENTRY)` (❓).\n\nFrom `hscaffold.module.spec.page.template.template.SpecPageTemplate`: `STATUS_PREFIX = \"**Status:**\"`, `STATUS_ENTRY = \"not-started\"`, `STATUS_WORD = \"to specify\"`, `status() -> str` (`\"⬜ to specify\"`). `sections(text: str) -> List[str]` returns the raw `## ` lines, icons kept.\n\n`hscaffold.module.spec.check.check.SpecCheck` is unchanged.",
    "done_when": "`uv run pytest tests/module/spec/check tests/module/spec/coverage/drawing tests/module/spec/clarification/report -n 2` collects every test and fails only for missing code or data; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`:\n  - `words(line: str) -> str`: right-strips the line, keeps the leading `#`s and their space, and drops each leading token with no letter and no digit. `## 🔀 Flowchart` gives `## Flowchart`, `🔀 Flowchart` gives `Flowchart`.\n  - `same(left: str, right: str) -> bool`.\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `fill(text: str) -> str`.\n- Entries used: `question` ❓, `running` 🔄 (words include `proposed`), `not-started` ⬜ (words include `to specify`).\n\nUnchanged in name and constructor:\n- `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck(templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None)`: a page heading and a template heading are the same section when `DocumentHeading.words` gives the same text. Order, repeats, extras, blanks and missing sections are judged on the words. Messages quote the headings as before.\n- `hscaffold.module.spec.check.structure.page.flowchart.SpecFlowchartCheck(logger: Optional[Logger] = None)`: `FLOWCHART = \"## Flowchart\"` and `SEQUENCE` keep their words-only text. The page's section with the same words is found, and its diagrams are read with `document.diagrams(<that heading as the page writes it>)`.\n- `hscaffold.module.spec.check.structure.page.navigation.SpecNavigationCheck(logger: Optional[Logger] = None)`: finds a README's Contents section by its words.\n- `hscaffold.module.spec.coverage.drawing.drawing.SpecPageDrawing(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`: the template status line it replaces is `f\"{SpecPageTemplate.STATUS_PREFIX} {SpecPageTemplate().status()}\"`. Its own `STATUS` keeps its text but is built with `DocumentIcons().badge(...)` on the state entry of the same icon, so no icon is written in Python. Headings are compared by words.\n- `hscaffold.module.spec.clarification.report.report.ClarificationReport`: `ICON` is removed. `ICON_ENTRY: ClassVar[str] = \"question\"`. `def __init__(self, console: TerminalConsole, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. The icon is `icons.icon(ICON_ENTRY)` (❓).\n\nFrom `hscaffold.module.spec.page.template.template.SpecPageTemplate`: `STATUS_PREFIX = \"**Status:**\"`, `STATUS_ENTRY = \"not-started\"`, `STATUS_WORD = \"to specify\"`, `status() -> str` (`\"⬜ to specify\"`). `sections(text: str) -> List[str]` returns the raw `## ` lines, icons kept.\n\n`hscaffold.module.spec.check.check.SpecCheck` is unchanged.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of TICKET.md and PROGRESS.md icons",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/opening/test_icon.py",
      "tests/module/ticket/opening/test_template.py",
      "tests/module/ticket/opening/test_opening.py",
      "tests/module/ticket/opening/helpers.py",
      "tests/module/ticket/opening/check/test_words.py",
      "tests/module/ticket/progress/test_icon.py",
      "tests/module/ticket/progress/test_file.py",
      "tests/module/ticket/plan/question/detection/test_words.py"
    ],
    "brief": "Write the tests that `TICKET.md` and `PROGRESS.md` take their icons from the list, and that a ticket document written before the icons still reads as before. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 3 and 9), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `tests/module/ticket/opening/test_icon.py` (`TestTicketPageIcons`): `TicketOpening.render(...)` on the shipped `ticket.md` writes the title and each section with its icon, as the interface lists, with no placeholder left. A `TicketOpening` given a `DocumentIcons` on a changed catalog writes the new icons.\n- `tests/module/ticket/opening/check/test_words.py` (`TestTicketCheckWords`): `TicketCheck.problems` accepts a page whose sections carry icons and one whose sections do not, and still names a missing section.\n- `tests/module/ticket/progress/test_icon.py` (`TestProgressIcons`):\n  - A new `PROGRESS.md` gets `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`.\n  - A file written before, with `# Progress of <ID>`, `## Assumptions` and `## Events`, is extended in place: its sections are found by words, its headings kept as written, and no second section is added.\n- `tests/module/ticket/plan/question/detection/test_words.py` (`TestLeftOutWords`): `PlanQuestionDetection` leaves out the `Out of scope` and `Assumptions` sections whether they carry icons or not.\n\nUpdate `test_template.py`, `test_opening.py`, `helpers.py` and `tests/module/ticket/progress/test_file.py` only where they assert the old literal texts. Read the existing tests first to reuse their fixtures and to find `TicketProgressFile`'s public methods. Do not change files outside your list.\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `fill(text: str) -> str` (replaces `{{icon:<name>}}`, `{{badge:<name>[:<word>]}}` and `{{legend:icon}}`, and leaves `{{name}}` placeholders alone).\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 🧐 Assumptions` gives `## Assumptions`), `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `ticket` 🎫, `phase` 🛣️, `delivers` 🔭, `specifications` 📚, `acceptance-criteria` ☑️, `out-of-scope` 🚫, `assumptions` 🧐, `events` 📆.\n\n`hscaffold.module.ticket.opening.opening.TicketOpening(TicketFlow)`:\n- `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str`: `TemplateRenderer().fill(template, values)`, then `self.icons.fill(...)`.\n- The shipped `conf/templates/ticket/ticket.md` writes `# {{icon:ticket}} {{ticket}}: {{title}}`, `## {{icon:phase}} Roadmap`, `## {{icon:delivers}} What it delivers`, `## {{icon:specifications}} Specifications`, `## {{icon:acceptance-criteria}} Acceptance criteria` and `## {{icon:out-of-scope}} Out of scope`. A rendered page reads `# 🎫 T5.30: <title>`, `## 🛣️ Roadmap`, `## 🔭 What it delivers`, `## 📚 Specifications`, `## ☑️ Acceptance criteria`, `## 🚫 Out of scope`.\n- `open_ticket` and the other members are unchanged.\n\n`hscaffold.module.ticket.opening.check.check.TicketCheck`: `SECTIONS` is unchanged, the words-only headings (`\"## Roadmap\"` ...). `problems(text: str, folder: Path, specs: bool = True) -> List[str]` counts a section present when a line has the same words (`DocumentHeading.same`). Constructor unchanged.\n\n`hscaffold.module.ticket.progress.progress.TicketProgressFile`:\n- `def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `HEADER = \"# Progress of {ticket}\"`, `ASSUMPTIONS = \"## Assumptions\"` and `EVENTS = \"## Events\"` are unchanged, words only.\n- New constants: `TITLE_ENTRY: ClassVar[str] = \"ticket\"`, `ASSUMPTIONS_ENTRY: ClassVar[str] = \"assumptions\"`, `EVENTS_ENTRY: ClassVar[str] = \"events\"`.\n- A new file is written with `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`.\n- An existing file's sections are found by their words, so a file with `## Assumptions` is extended in place, its headings kept as written.\n- Its public methods keep their names and signatures.\n\n`hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection`: `LEFT_OUT = (\"## Out of scope\", \"## Assumptions\")` is unchanged. A `TICKET.md` line is left out when its words match one of them. Constructor unchanged.",
    "done_when": "`uv run pytest tests/module/ticket/opening tests/module/ticket/progress tests/module/ticket/plan/question/detection -n 2` collects every test and fails only for missing code or template changes; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `fill(text: str) -> str` (replaces `{{icon:<name>}}`, `{{badge:<name>[:<word>]}}` and `{{legend:icon}}`, and leaves `{{name}}` placeholders alone).\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 🧐 Assumptions` gives `## Assumptions`), `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `ticket` 🎫, `phase` 🛣️, `delivers` 🔭, `specifications` 📚, `acceptance-criteria` ☑️, `out-of-scope` 🚫, `assumptions` 🧐, `events` 📆.\n\n`hscaffold.module.ticket.opening.opening.TicketOpening(TicketFlow)`:\n- `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str`: `TemplateRenderer().fill(template, values)`, then `self.icons.fill(...)`.\n- The shipped `conf/templates/ticket/ticket.md` writes `# {{icon:ticket}} {{ticket}}: {{title}}`, `## {{icon:phase}} Roadmap`, `## {{icon:delivers}} What it delivers`, `## {{icon:specifications}} Specifications`, `## {{icon:acceptance-criteria}} Acceptance criteria` and `## {{icon:out-of-scope}} Out of scope`. A rendered page reads `# 🎫 T5.30: <title>`, `## 🛣️ Roadmap`, `## 🔭 What it delivers`, `## 📚 Specifications`, `## ☑️ Acceptance criteria`, `## 🚫 Out of scope`.\n- `open_ticket` and the other members are unchanged.\n\n`hscaffold.module.ticket.opening.check.check.TicketCheck`: `SECTIONS` is unchanged, the words-only headings (`\"## Roadmap\"` ...). `problems(text: str, folder: Path, specs: bool = True) -> List[str]` counts a section present when a line has the same words (`DocumentHeading.same`). Constructor unchanged.\n\n`hscaffold.module.ticket.progress.progress.TicketProgressFile`:\n- `def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `HEADER = \"# Progress of {ticket}\"`, `ASSUMPTIONS = \"## Assumptions\"` and `EVENTS = \"## Events\"` are unchanged, words only.\n- New constants: `TITLE_ENTRY: ClassVar[str] = \"ticket\"`, `ASSUMPTIONS_ENTRY: ClassVar[str] = \"assumptions\"`, `EVENTS_ENTRY: ClassVar[str] = \"events\"`.\n- A new file is written with `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`.\n- An existing file's sections are found by their words, so a file with `## Assumptions` is extended in place, its headings kept as written.\n- Its public methods keep their names and signatures.\n\n`hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection`: `LEFT_OUT = (\"## Out of scope\", \"## Assumptions\")` is unchanged. A `TICKET.md` line is left out when its words match one of them. Constructor unchanged.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of PLAN.md icons and its status lines",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/document/test_icon.py",
      "tests/module/ticket/plan/document/test_file.py",
      "tests/module/ticket/plan/document/test_view.py",
      "tests/module/ticket/plan/approval/test_gate.py",
      "tests/module/ticket/plan/question/review/helpers.py",
      "tests/module/ticket/plan/question/review/test_answer.py",
      "tests/module/ticket/plan/helpers.py",
      "tests/module/ticket/run/helpers.py",
      "tests/command/ticket/test_run.py"
    ],
    "brief": "Write the tests that `PLAN.md` takes its icons from the list: its title, its sections, its task headings and its two status lines. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 3 and 6) and D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md). The status lines keep exactly today's text (`**Plan:** 🟡 Awaiting approval`, `**Plan:** 🟢 Approved`), so the approval a person writes does not change (D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `tests/module/ticket/plan/document/test_icon.py` (`TestPlanIcons`):\n  - `awaiting_line()` and `approved_line()` return those exact texts.\n  - `write()` puts `awaiting_line()` first and the title `# 🎫 Plan of <ID>: <title>`.\n  - `render()` writes `## 🌊 Waves`, `## 🕸️ Dependency graph`, `## 🔧 Tasks` and `### 🔧 <id>: <title>`.\n  - `approved()` is true only when the first line equals `approved_line()`.\n  - `void()` writes `awaiting_line()`.\n  - A `TicketPlanFile` given a `DocumentIcons` on a changed catalog writes the new icons.\n  - `TicketPlanFile.AWAITING` and `.APPROVED` no longer exist.\n- Replace every use of `TicketPlanFile.AWAITING` and `TicketPlanFile.APPROVED` in your listed files with `TicketPlanFile(<folder>).awaiting_line()` and `.approved_line()`. Those files are `test_file.py`, `question/review/helpers.py`, `question/review/test_answer.py`, `tests/module/ticket/run/helpers.py` and `tests/command/ticket/test_run.py`.\n- Update `test_view.py`, `test_gate.py` and `tests/module/ticket/plan/helpers.py` where they assert old headings or the gate's messages naming the approved line.\n\nKeep what each test checks. Do not change files outside your list.\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`\"<icon> <word>\"`), `heading(level: int, name: str, text: str) -> str` (`\"<#s> <icon> <text>\"`). Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `awaiting` 🟡 (words `Awaiting approval`, `Awaiting code review`), `approved` 🟢 (words `Approved`, `ready`), `ticket` 🎫, `wave` 🌊, `dependency-graph` 🕸️, `task` 🔧.\n\n`hscaffold.module.ticket.plan.document.document.TicketPlanFile`:\n- `AWAITING` and `APPROVED` are removed, as they held icons.\n- New constants: `PLAN_PREFIX: ClassVar[str] = \"**Plan:**\"`, `AWAITING_ENTRY: ClassVar[str] = \"awaiting\"`, `AWAITING_WORD: ClassVar[str] = \"Awaiting approval\"`, `APPROVED_ENTRY: ClassVar[str] = \"approved\"`, `APPROVED_WORD: ClassVar[str] = \"Approved\"`, `TITLE_ENTRY: ClassVar[str] = \"ticket\"`, `WAVES_ENTRY: ClassVar[str] = \"wave\"`, `GRAPH_ENTRY: ClassVar[str] = \"dependency-graph\"`, `TASKS_ENTRY: ClassVar[str] = \"task\"`. The other constants are unchanged.\n- `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `def awaiting_line(self) -> str`: `f\"{PLAN_PREFIX} {icons.badge(AWAITING_ENTRY, AWAITING_WORD)}\"`, that is `\"**Plan:** 🟡 Awaiting approval\"`.\n- `def approved_line(self) -> str`: `\"**Plan:** 🟢 Approved\"`.\n- `write(title: str, tasks: List[PlanTask]) -> None`: first line `awaiting_line()`, title `# 🎫 Plan of <folder name>: <title>`.\n- `approved() -> bool`: `lines[0] == approved_line()`.\n- `void() -> None`: writes `awaiting_line()` in place of the first line.\n- `render(waves: List[List[PlanTask]]) -> str`: `## 🌊 Waves`, `## 🕸️ Dependency graph` and `## 🔧 Tasks`, each task section headed `### 🔧 <id>: <title>`. Tables and Mermaid are otherwise unchanged.\n- `show(...)` names `approved_line()` in its 'To approve' line.\n- `tasks`, `waves`, `push`, `current`, `digest` and `exists` are unchanged.\n\n`hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate`: constructor unchanged. Its messages name `TicketPlanFile(folder).approved_line()` instead of `TicketPlanFile.APPROVED`.",
    "done_when": "`uv run pytest tests/module/ticket/plan tests/module/ticket/run tests/command/ticket/test_run.py -n 2` collects every test and fails only for missing code; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`\"<icon> <word>\"`), `heading(level: int, name: str, text: str) -> str` (`\"<#s> <icon> <text>\"`). Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `awaiting` 🟡 (words `Awaiting approval`, `Awaiting code review`), `approved` 🟢 (words `Approved`, `ready`), `ticket` 🎫, `wave` 🌊, `dependency-graph` 🕸️, `task` 🔧.\n\n`hscaffold.module.ticket.plan.document.document.TicketPlanFile`:\n- `AWAITING` and `APPROVED` are removed, as they held icons.\n- New constants: `PLAN_PREFIX: ClassVar[str] = \"**Plan:**\"`, `AWAITING_ENTRY: ClassVar[str] = \"awaiting\"`, `AWAITING_WORD: ClassVar[str] = \"Awaiting approval\"`, `APPROVED_ENTRY: ClassVar[str] = \"approved\"`, `APPROVED_WORD: ClassVar[str] = \"Approved\"`, `TITLE_ENTRY: ClassVar[str] = \"ticket\"`, `WAVES_ENTRY: ClassVar[str] = \"wave\"`, `GRAPH_ENTRY: ClassVar[str] = \"dependency-graph\"`, `TASKS_ENTRY: ClassVar[str] = \"task\"`. The other constants are unchanged.\n- `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `def awaiting_line(self) -> str`: `f\"{PLAN_PREFIX} {icons.badge(AWAITING_ENTRY, AWAITING_WORD)}\"`, that is `\"**Plan:** 🟡 Awaiting approval\"`.\n- `def approved_line(self) -> str`: `\"**Plan:** 🟢 Approved\"`.\n- `write(title: str, tasks: List[PlanTask]) -> None`: first line `awaiting_line()`, title `# 🎫 Plan of <folder name>: <title>`.\n- `approved() -> bool`: `lines[0] == approved_line()`.\n- `void() -> None`: writes `awaiting_line()` in place of the first line.\n- `render(waves: List[List[PlanTask]]) -> str`: `## 🌊 Waves`, `## 🕸️ Dependency graph` and `## 🔧 Tasks`, each task section headed `### 🔧 <id>: <title>`. Tables and Mermaid are otherwise unchanged.\n- `show(...)` names `approved_line()` in its 'To approve' line.\n- `tasks`, `waves`, `push`, `current`, `digest` and `exists` are unchanged.\n\n`hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate`: constructor unchanged. Its messages name `TicketPlanFile(folder).approved_line()` instead of `TicketPlanFile.APPROVED`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of rule page icons and the plain rule index",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/index/page/test_icon.py",
      "tests/module/rule/index/page/test_render.py",
      "tests/module/rule/index/test_plain.py"
    ],
    "brief": "Write the tests that a rule page takes its icons from the list and that the rule index, which every session loads, stays plain. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 9 and 11), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). It covers TICKET.md criterion 5.\n\n- `tests/module/rule/index/page/test_icon.py` (`TestRulePageIcons`):\n  - `render_page` writes the title `# <a id=\"<anchor>\"></a>📏 <ID>: <title>` and the parts `## 📏 Rule`, `## 💭 Why` and `## 🛡️ Check`.\n  - `missing_parts` finds nothing missing on a page with icons and on a page written before without them, and still names a missing or misplaced part.\n  - A `RulePageFile` on a changed catalog writes the new icons.\n- `tests/module/rule/index/test_plain.py` (`TestPlainRuleIndex`): the text `RuleIndexFile` writes for a new index and an appended entry (`HEADER`, `render_entry`, `append_text`) holds no icon of the list (`DocumentIcons().every_icon()`).\n\nUpdate `test_render.py` only where it asserts the old headings. Reuse the fixtures of the existing tests of `tests/module/rule/index/`.\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`.\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 💭 Why` gives `## Why`), `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `rule` 📏, `why` 💭, `enforcement` 🛡️.\n\n`hscaffold.module.rule.index.page.page.RulePageFile`:\n- `def __init__(self, text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `PARTS = (\"Rule\", \"Why\", \"Check\")` is unchanged, words only. New constant `PART_ENTRIES: ClassVar[Tuple[str, ...]] = (\"rule\", \"why\", \"enforcement\")`.\n- `render_page(page: RulePage) -> str`: `# <a id=\"{page.anchor}\"></a>{icon(\"rule\")} {page.id}: {page.title}`, then `## 📏 Rule`, `## 💭 Why` and `## 🛡️ Check`, each followed by its text as before, ending with one line end.\n- `missing_parts(text: str) -> List[str]`: a part's heading is found by its words, in order.\n- `page_path`, `definition_path`, `render_definition`, `ids`, `add` and `read_definition` are unchanged.\n\n`hscaffold.module.rule.index.index.RuleIndexFile` is unchanged and writes no icon of the list.",
    "done_when": "`uv run pytest tests/module/rule/index -n 2` collects every test and fails only for missing code; `uv run ruff check` on your files and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`.\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 💭 Why` gives `## Why`), `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `rule` 📏, `why` 💭, `enforcement` 🛡️.\n\n`hscaffold.module.rule.index.page.page.RulePageFile`:\n- `def __init__(self, text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `PARTS = (\"Rule\", \"Why\", \"Check\")` is unchanged, words only. New constant `PART_ENTRIES: ClassVar[Tuple[str, ...]] = (\"rule\", \"why\", \"enforcement\")`.\n- `render_page(page: RulePage) -> str`: `# <a id=\"{page.anchor}\"></a>{icon(\"rule\")} {page.id}: {page.title}`, then `## 📏 Rule`, `## 💭 Why` and `## 🛡️ Check`, each followed by its text as before, ending with one line end.\n- `missing_parts(text: str) -> List[str]`: a part's heading is found by its words, in order.\n- `page_path`, `definition_path`, `render_definition`, `ids`, `add` and `read_definition` are unchanged.\n\n`hscaffold.module.rule.index.index.RuleIndexFile` is unchanged and writes no icon of the list.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Icon list models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/document/__init__.py",
      "src/hscaffold/model/module/document/icon/__init__.py",
      "src/hscaffold/model/module/document/icon/icon.py",
      "src/hscaffold/model/module/document/icon/enums.py",
      "src/hscaffold/model/module/document/icon/exception/__init__.py",
      "src/hscaffold/model/module/document/icon/exception/document_icon_exceptions.py",
      "src/hscaffold/model/module/document/catalog/__init__.py",
      "src/hscaffold/model/module/document/catalog/catalog.py",
      "src/hscaffold/model/module/document/catalog/exception/__init__.py",
      "src/hscaffold/model/module/document/catalog/exception/document_icon_catalog_exceptions.py"
    ],
    "brief": "Create the Pydantic models of the document icon list, which K01's tests in `tests/model/module/document/` describe. One entry is an icon of one meaning with its words. The catalogue is the whole list, an icon and a name each used once. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criterion 4 and 'The icon list'), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and NFR-ACC-08 (docs/specs/05-non-functional/accessibility.md: never an icon without its word).\n\nFollow AGENT.md for Harness-Scaffold:\n- Models (D37): `model/<layer>/<folder>/<entity>/`, import only `hscaffold.model` and `hscaffold.core.exception`, never log.\n- Every field has `Field(description=...)` and a `validate_<field>` `field_validator(mode=\"before\")` raising its own exception, with no `@classmethod`.\n- Reject `bool`, strip strings, use `extra=\"forbid\"`.\n- Messages read `Invalid <field>: {value!r}.` then `Must be ...`, one sentence per line, the first ending `# noqa: E501`.\n- Exceptions are grouped in `exception/<model>_exceptions.py` with a sorted `__all__` re-export.\n- An `enums.py` is sorted and `@unique`, with Google docstrings and British English.\n\nRun ruff format on your files.\n\nInterface (the tests and the code meet on it): Models of the document icon list (D37: Pydantic, never dataclasses, import only `hscaffold.model` and `hscaffold.core.exception`, never log):\n\n- `hscaffold/model/module/document/icon/enums.py`: `@unique class DocumentIconGroup(StrEnum)` with `KIND = \"kind\"`, `NAVIGATION = \"navigation\"`, `SECTION = \"section\"`, `STATE = \"state\"`.\n- `hscaffold/model/module/document/icon/icon.py`: `class DocumentIcon(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)`. Fields, each with `Field(description=...)` and a `@field_validator(..., mode=\"before\")` named `validate_<field>`:\n  - `name: str`: stripped, kebab-case (`NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"`), else `SEDocumentIconInvalidName`.\n  - `group: DocumentIconGroup`: a value of the enum, else `SEDocumentIconInvalidGroup`.\n  - `icon: str`: stripped, not empty, holding no letter, no digit and no space, else `SEDocumentIconInvalidIcon`.\n  - `words: List[str]`: a non-empty list of stripped, non-empty, distinct strings, else `SEDocumentIconInvalidWords`. The first word is the one written by default.\n  - Every field refuses a `bool` or a value of the wrong type with its own exception. No field has a default, so `None` is refused with the field's exception.\n- `hscaffold/model/module/document/icon/exception/document_icon_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.icon.exception`: `SEInvalidDocumentIconException(SEInvalidModelException)` first, then `SEDocumentIconInvalidGroup`, `SEDocumentIconInvalidIcon`, `SEDocumentIconInvalidName` and `SEDocumentIconInvalidWords`, each a subclass of `SEInvalidDocumentIconException`.\n- `hscaffold/model/module/document/catalog/catalog.py`: `class DocumentIconCatalog(BaseModel)`, same `model_config`.\n  - `icons: List[DocumentIcon]`: a non-empty list, else `SEDocumentIconCatalogInvalidIcons`.\n  - `@model_validator(mode=\"after\") validate_unique`: two entries with the same `name` raise `SEDocumentIconCatalogDuplicateName`, naming the name. Two entries with the same `icon` raise `SEDocumentIconCatalogDuplicateIcon`, naming the icon and both entries' names.\n- `hscaffold/model/module/document/catalog/exception/document_icon_catalog_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.catalog.exception`: `SEInvalidDocumentIconCatalogException(SEInvalidModelException)` first, then `SEDocumentIconCatalogDuplicateIcon`, `SEDocumentIconCatalogDuplicateName` and `SEDocumentIconCatalogInvalidIcons`, each a subclass of `SEInvalidDocumentIconCatalogException`.\n- `SEInvalidModelException` is imported from `hscaffold.core.exception`.",
    "done_when": "`uv run pytest tests/model/module/document -n 2` passes; `uv run ruff check src/hscaffold/model/module/document` and `uv run mypy src/hscaffold/model/module/document` pass; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models of the document icon list (D37: Pydantic, never dataclasses, import only `hscaffold.model` and `hscaffold.core.exception`, never log):\n\n- `hscaffold/model/module/document/icon/enums.py`: `@unique class DocumentIconGroup(StrEnum)` with `KIND = \"kind\"`, `NAVIGATION = \"navigation\"`, `SECTION = \"section\"`, `STATE = \"state\"`.\n- `hscaffold/model/module/document/icon/icon.py`: `class DocumentIcon(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)`. Fields, each with `Field(description=...)` and a `@field_validator(..., mode=\"before\")` named `validate_<field>`:\n  - `name: str`: stripped, kebab-case (`NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"`), else `SEDocumentIconInvalidName`.\n  - `group: DocumentIconGroup`: a value of the enum, else `SEDocumentIconInvalidGroup`.\n  - `icon: str`: stripped, not empty, holding no letter, no digit and no space, else `SEDocumentIconInvalidIcon`.\n  - `words: List[str]`: a non-empty list of stripped, non-empty, distinct strings, else `SEDocumentIconInvalidWords`. The first word is the one written by default.\n  - Every field refuses a `bool` or a value of the wrong type with its own exception. No field has a default, so `None` is refused with the field's exception.\n- `hscaffold/model/module/document/icon/exception/document_icon_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.icon.exception`: `SEInvalidDocumentIconException(SEInvalidModelException)` first, then `SEDocumentIconInvalidGroup`, `SEDocumentIconInvalidIcon`, `SEDocumentIconInvalidName` and `SEDocumentIconInvalidWords`, each a subclass of `SEInvalidDocumentIconException`.\n- `hscaffold/model/module/document/catalog/catalog.py`: `class DocumentIconCatalog(BaseModel)`, same `model_config`.\n  - `icons: List[DocumentIcon]`: a non-empty list, else `SEDocumentIconCatalogInvalidIcons`.\n  - `@model_validator(mode=\"after\") validate_unique`: two entries with the same `name` raise `SEDocumentIconCatalogDuplicateName`, naming the name. Two entries with the same `icon` raise `SEDocumentIconCatalogDuplicateIcon`, naming the icon and both entries' names.\n- `hscaffold/model/module/document/catalog/exception/document_icon_catalog_exceptions.py`, re-exported in a sorted `__all__` by `hscaffold.model.module.document.catalog.exception`: `SEInvalidDocumentIconCatalogException(SEInvalidModelException)` first, then `SEDocumentIconCatalogDuplicateIcon`, `SEDocumentIconCatalogDuplicateName` and `SEDocumentIconCatalogInvalidIcons`, each a subclass of `SEInvalidDocumentIconCatalogException`.\n- `SEInvalidModelException` is imported from `hscaffold.core.exception`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The icon list in app.yaml and the templates' placeholders",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K03"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/conf/templates/spec/pages/business-rule.md",
      "src/hscaffold/conf/templates/spec/pages/decision.md",
      "src/hscaffold/conf/templates/spec/pages/entity.md",
      "src/hscaffold/conf/templates/spec/pages/flow.md",
      "src/hscaffold/conf/templates/spec/pages/gui-list.md",
      "src/hscaffold/conf/templates/spec/pages/gui-screen.md",
      "src/hscaffold/conf/templates/spec/pages/interface.md",
      "src/hscaffold/conf/templates/spec/pages/persona.md",
      "src/hscaffold/conf/templates/spec/pages/question.md",
      "src/hscaffold/conf/templates/spec/pages/requirement.md",
      "src/hscaffold/conf/templates/spec/pages/screen.md",
      "src/hscaffold/conf/templates/spec/pages/use-case.md",
      "src/hscaffold/conf/templates/spec/readmes/decisions.md",
      "src/hscaffold/conf/templates/spec/readmes/functional.md",
      "src/hscaffold/conf/templates/spec/readmes/questions.md",
      "src/hscaffold/conf/templates/spec/readmes/root.md",
      "src/hscaffold/conf/templates/spec/readmes/technical.md",
      "src/hscaffold/conf/templates/spec/readmes/templates.md",
      "src/hscaffold/conf/templates/spec/readmes/users.md",
      "src/hscaffold/conf/templates/spec/readmes/vision.md",
      "src/hscaffold/conf/templates/ticket/ticket.md"
    ],
    "brief": "Write the icon list and give the document templates their placeholders. This is data only, no Python. It applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, 'The icon list' and criteria 1, 2, 3, 6, 10 and 11), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).\n\n1. In `src/hscaffold/conf/app.yaml`, add the section `document-icons:` with a comment line above it. It holds one key, `icons:`, a list of `{name, group, icon, words}` items, the entries of the interface in that order, the icons quoted. Each entry's `words` are the words REQ-T07-09's table gives that icon, the first being the one written by default. They are capitalised as a heading writes them for kinds and sections (for example `summary: [Summary]`, `why: [Why, Why it matters]`, `lifecycle: [Lifecycle and states, States]`). The states take exactly the words of the interface, so that the nine terminal states match `Theme.ICONS` and `Theme.WORDS`. Change no other section of `app.yaml`.\n2. In every template of `conf/templates/spec/pages/` and `conf/templates/spec/readmes/`, and in `conf/templates/ticket/ticket.md`:\n   - replace each icon with the placeholder of its entry;\n   - give every `# ` title and every `## ` heading outside code fences a `{{icon:<name>}}` placeholder before its words, choosing the entry whose words or meaning the heading has (a section about a kind takes that kind's icon, as REQ-T07-09 says: `Personas` gives `persona`, `Business rules` gives `rule`, `Flowchart` gives `flow`, `Open questions` gives `question`, `Goal` gives `vision`, `Contents` gives `contents`, `States` gives `lifecycle`, `Related ...` gives `used-by`, `Non-functional notes` gives `non-functional`);\n   - write each status line `**Status:** {{badge:<state>:<word>}}` with the word it holds today (`✅ specified` becomes `{{badge:done:specified}}`);\n   - write the root README's table icons as `{{icon:<kind>}}`.\n3. Add to `readmes/root.md` a section `## {{icon:icon-legend}} Icon legend` holding only `{{legend:icon}}`. Write `ticket.md`'s title and sections as the interface says.\n\nKeep every heading's words, every section's order and every `{{ variable }}` as they are. The `required-sections` of `spec-templates` and `spec-screen-templates` stay words-only (`\"## Flowchart\"`), since headings are matched by words. Do not touch `conf/templates/adapter/`, `pack/`, `ticket/planner.md`, `ticket-writer.md` or `ticket/run/`, which stay plain (BR-F7-02). The shipped spec templates' version strings stay as they are unless a test of K02 or K03 requires a change.\n\nInterface (the tests and the code meet on it): Placeholders a template writes. They are filled by `hscaffold.module.document.icon.icon.DocumentIcons.fill(text: str) -> str` after the template's own placeholders:\n- `{{icon:<name>}}` becomes the icon of the entry.\n- `{{badge:<name>}}` becomes `\"<icon> <first word>\"`, and `{{badge:<name>:<word>}}` becomes `\"<icon> <word>\"`.\n- `{{legend:icon}}` becomes the legend.\n- Templates name entries only. No template and no Python file outside `src/hscaffold/core/terminal/` writes an icon of the list.\n\n`DocumentIcons`:\n- `__init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`.\n- `catalog() -> DocumentIconCatalog`, `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, `fill(text: str) -> str`.\n- Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.\n\nModels:\n- `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`.\n- `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, `group` in `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`kind`, `navigation`, `section`, `state`).\n\nThe list lives in section `document-icons`, key `icons`, of `src/hscaffold/conf/app.yaml`. Each item has the keys `name`, `group`, `icon` and `words`. Entry name, icon, (words):\n- States: not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥; planned 📋; in-review 👀 (in review); merged 🏁; failed ❌; blocked ⛔; waiting ⏳; skipped ⏭️; warning ⚠️; information ℹ️; next-step 💡 (next step); refused 🔒; out-of-scope 🚫 (Out of scope, withdrawn).\n- Kinds: home 🏠, specifications 📚, vision 🎯, persona 👤, team 👥, functional-capability 🧩, technical-capability ⚙️, non-functional 🎚️, use-case 📝, flow 🔀, rule 📏, entity 🗃️, screen 🖥️, requirement 📌, interface 🔌, decision 📜, question ❓, template 🧱, phase 🛣️, epic 🪜, sprint 🗓️, ticket 🎫, wave 🌊, task 🔧, interview 🎤.\n- Sections: summary 📑, contents 🗂️, statement 🗣️, why 💭, context 🗺️, purpose 🧭, options ⚖️, choice 🔑, decided-by 🖋️, consequences 🌱, examples 🔎, exceptions 🚧, configurable 🎛️, fields 🏷️, relations 🧬, lifecycle ♻️, format 🛂, applies-to 📍, used-by 🔗, trigger ⚡, frequency ⏰, preconditions 🛫, postconditions 🛬, main-flow 👣, alternative-flows 🛤️, errors 🚨, sequence-diagram 🎬, operations 🕹️, implementations 🪛, versioning 🔖, ai-involvement 🤖, files 📁, acceptance-criteria ☑️, measure 📊, priority 🚦, tests 🧪, mock-up 🖼️, non-interactive ⌨️, narrow-terminals 📟, accessibility ♿, pains 🩹, daily-tasks ☀️, occasional-tasks 🌙, environment 💻, skill-level 🎓, scope 🧺, dependencies ⛓️, exit-criteria 🚪, demo 📽️, risks 🎲, how-to-read 📖, icon-legend 🔣, delivers 🔭, what-changed 🆕, builds-on 🏗️, assumptions 🧐, dependency-graph 🕸️, events 📆, timings ⏱️, tokens 🪙, evidence 🧾, look-first 🔦, follow-ups 🔜, rework 🔁, levers 🧰, enforcement 🛡️.\n- Navigation: previous ⬅️, up ⬆️ (Up), next ➡️.\n\nThe renderers, each taking `icons: Optional[DocumentIcons] = None` (a new one when `None`), the logger staying last:\n- `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `status() -> str` (`\"⬜ to specify\"`).\n- `hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation(icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `footer(previous_link: Optional[str]) -> str` (`\"⬆️ [Up](README.md)\"`).\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render(waves: List[List[PlanTask]]) -> str` (headings `## 🌊 Waves`, `## 🕸️ Dependency graph`, `## 🔧 Tasks`, task headings `### 🔧 <id>: <title>`), `awaiting_line() -> str` (`\"**Plan:** 🟡 Awaiting approval\"`), `approved_line() -> str` (`\"**Plan:** 🟢 Approved\"`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: writes `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`. Its existing public methods keep their names and signatures.\n- `hscaffold.module.rule.index.page.page.RulePageFile(text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render_page(page: RulePage) -> str` gives `# <a id=\"<anchor>\"></a>📏 <ID>: <title>`, `## 📏 Rule`, `## 💭 Why`, `## 🛡️ Check`.",
    "done_when": "`uv run pytest tests/module/document/icon/test_terminal.py tests/module/document/template/test_icon.py tests/module/document/template/test_plain.py -n 2` passes (the other template tests pass once the code tasks are done); `python3 -c \"import yaml; yaml.safe_load(open('src/hscaffold/conf/app.yaml', encoding='utf-8'))\"` succeeds; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Placeholders a template writes. They are filled by `hscaffold.module.document.icon.icon.DocumentIcons.fill(text: str) -> str` after the template's own placeholders:\n- `{{icon:<name>}}` becomes the icon of the entry.\n- `{{badge:<name>}}` becomes `\"<icon> <first word>\"`, and `{{badge:<name>:<word>}}` becomes `\"<icon> <word>\"`.\n- `{{legend:icon}}` becomes the legend.\n- Templates name entries only. No template and no Python file outside `src/hscaffold/core/terminal/` writes an icon of the list.\n\n`DocumentIcons`:\n- `__init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`.\n- `catalog() -> DocumentIconCatalog`, `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, `fill(text: str) -> str`.\n- Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.\n\nModels:\n- `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`.\n- `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, `group` in `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`kind`, `navigation`, `section`, `state`).\n\nThe list lives in section `document-icons`, key `icons`, of `src/hscaffold/conf/app.yaml`. Each item has the keys `name`, `group`, `icon` and `words`. Entry name, icon, (words):\n- States: not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥; planned 📋; in-review 👀 (in review); merged 🏁; failed ❌; blocked ⛔; waiting ⏳; skipped ⏭️; warning ⚠️; information ℹ️; next-step 💡 (next step); refused 🔒; out-of-scope 🚫 (Out of scope, withdrawn).\n- Kinds: home 🏠, specifications 📚, vision 🎯, persona 👤, team 👥, functional-capability 🧩, technical-capability ⚙️, non-functional 🎚️, use-case 📝, flow 🔀, rule 📏, entity 🗃️, screen 🖥️, requirement 📌, interface 🔌, decision 📜, question ❓, template 🧱, phase 🛣️, epic 🪜, sprint 🗓️, ticket 🎫, wave 🌊, task 🔧, interview 🎤.\n- Sections: summary 📑, contents 🗂️, statement 🗣️, why 💭, context 🗺️, purpose 🧭, options ⚖️, choice 🔑, decided-by 🖋️, consequences 🌱, examples 🔎, exceptions 🚧, configurable 🎛️, fields 🏷️, relations 🧬, lifecycle ♻️, format 🛂, applies-to 📍, used-by 🔗, trigger ⚡, frequency ⏰, preconditions 🛫, postconditions 🛬, main-flow 👣, alternative-flows 🛤️, errors 🚨, sequence-diagram 🎬, operations 🕹️, implementations 🪛, versioning 🔖, ai-involvement 🤖, files 📁, acceptance-criteria ☑️, measure 📊, priority 🚦, tests 🧪, mock-up 🖼️, non-interactive ⌨️, narrow-terminals 📟, accessibility ♿, pains 🩹, daily-tasks ☀️, occasional-tasks 🌙, environment 💻, skill-level 🎓, scope 🧺, dependencies ⛓️, exit-criteria 🚪, demo 📽️, risks 🎲, how-to-read 📖, icon-legend 🔣, delivers 🔭, what-changed 🆕, builds-on 🏗️, assumptions 🧐, dependency-graph 🕸️, events 📆, timings ⏱️, tokens 🪙, evidence 🧾, look-first 🔦, follow-ups 🔜, rework 🔁, levers 🧰, enforcement 🛡️.\n- Navigation: previous ⬅️, up ⬆️ (Up), next ➡️.\n\nThe renderers, each taking `icons: Optional[DocumentIcons] = None` (a new one when `None`), the logger staying last:\n- `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `status() -> str` (`\"⬜ to specify\"`).\n- `hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation(icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `footer(previous_link: Optional[str]) -> str` (`\"⬆️ [Up](README.md)\"`).\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render(waves: List[List[PlanTask]]) -> str` (headings `## 🌊 Waves`, `## 🕸️ Dependency graph`, `## 🔧 Tasks`, task headings `### 🔧 <id>: <title>`), `awaiting_line() -> str` (`\"**Plan:** 🟡 Awaiting approval\"`), `approved_line() -> str` (`\"**Plan:** 🟢 Approved\"`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: writes `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`. Its existing public methods keep their names and signatures.\n- `hscaffold.module.rule.index.page.page.RulePageFile(text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None)`: `render_page(page: RulePage) -> str` gives `# <a id=\"<anchor>\"></a>📏 <ID>: <title>`, `## 📏 Rule`, `## 💭 Why`, `## 🛡️ Check`.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "DocumentIcons, DocumentHeading and DocumentIconLegend",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/document/__init__.py",
      "src/hscaffold/module/document/exception/__init__.py",
      "src/hscaffold/module/document/exception/document_errors.py",
      "src/hscaffold/module/document/icon/__init__.py",
      "src/hscaffold/module/document/icon/icon.py",
      "src/hscaffold/module/document/heading/__init__.py",
      "src/hscaffold/module/document/heading/heading.py",
      "src/hscaffold/module/document/legend/__init__.py",
      "src/hscaffold/module/document/legend/legend.py"
    ],
    "brief": "Create the module that reads the icon list and gives its icons to every document the engine writes. K02's tests in `tests/module/document/` describe it. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 2 to 5, 7, 9, 10 and 13), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), REQ-T09-07 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, for headings matched by words).\n\n- The module layer may import `core`, `extension`, `engine` and `model` (D54).\n- Read the list through `hscaffold.core.config.app.file.AppConfigFile.section` and validate each raw entry with `DocumentIcon.model_validate`, so a refused entry is named by its `name` (or its position) in `SEDocumentIconListInvalid`. Then build the `DocumentIconCatalog`.\n- Cache the catalog on the instance.\n- The terminal's personal `icons` setting is never read (criterion 13).\n- Follow AGENT.md: one class per file, banners with async after sync, the logger stored by the class as its last argument, lazy log arguments, `ERROR` before each `raise`, `raise ... from error`, two-argument errors (cause, remedy), Google docstrings, `typing` generics, no `|` union, no `Any`, `encoding=\"utf-8\"`, British English.\n- If the shipped list is not written yet (K10 runs in parallel), test with catalogs and temporary `app.yaml` files. The shipped-list tests pass once K10 is integrated.\n\nInterface (the tests and the code meet on it): Document icon list module (`hscaffold.module.document`, on the models below):\n\n- Models (from `hscaffold.model.module.document`):\n  - `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, frozen, `extra=\"forbid\"`.\n  - `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`KIND`, `NAVIGATION`, `SECTION`, `STATE`, values `kind`, `navigation`, `section`, `state`).\n  - `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`, refusing a duplicate name or icon.\n- `hscaffold/module/document/exception/document_errors.py`, re-exported in a sorted `__all__` by `hscaffold.module.document.exception`:\n  - `SEDocumentError(SEError)`, then `SEDocumentIconListInvalid`, `SEDocumentIconListUnreadable`, `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`, each a subclass of `SEDocumentError`.\n  - Each has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`) and is raised with two arguments, the cause then the remedy.\n- `hscaffold/module/document/icon/icon.py`: `class DocumentIcons`.\n  - Class constants: `SECTION: ClassVar[str] = \"document-icons\"`, `LIST_KEY: ClassVar[str] = \"icons\"`, `ICON_PATTERN: ClassVar[Pattern[str]]` matching `{{icon:<kebab name>}}`, `BADGE_PATTERN: ClassVar[Pattern[str]]` matching `{{badge:<kebab name>}}` and `{{badge:<kebab name>:<word, no braces>}}`, and `LEGEND_PLACEHOLDER: ClassVar[str] = \"{{legend:icon}}\"`.\n  - `def __init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. With no catalog, the list is read once, lazily, from `app_config.section(\"document-icons\")[\"icons\"]`. The `AppConfigFile` is `hscaffold.core.config.app.file.AppConfigFile`, a new one when `None`.\n  - `def catalog(self) -> DocumentIconCatalog`. Raises `SEDocumentIconListUnreadable` when the section is missing or unreadable, or is not a mapping with a list under `icons`. Raises `SEDocumentIconListInvalid` when an entry is refused by `DocumentIcon` (the message names the entry by its `name`, or by its position when it has none, and the cause) or when the catalog is refused (duplicate icon or name, both named).\n  - `def entry(self, name: str) -> DocumentIcon`: raises `SEDocumentIconUnknown`, naming the name.\n  - `def icon(self, name: str) -> str`.\n  - `def word(self, name: str) -> str`: the entry's first word.\n  - `def badge(self, name: str, word: Optional[str] = None) -> str`: `\"<icon> <word>\"`, the first word when `None`. Raises `SEDocumentIconUnknown`, or `SEDocumentIconWordUnknown` when the word is not one of the entry's words.\n  - `def heading(self, level: int, name: str, text: str) -> str`: `\"<level times #> <icon> <text>\"`.\n  - `def every_icon(self) -> List[str]`: the icons in list order.\n  - `def fill(self, text: str) -> str`: each `{{icon:<name>}}` becomes the icon, each `{{badge:<name>}}` or `{{badge:<name>:<word>}}` the badge, and `{{legend:icon}}` becomes `DocumentIconLegend().render(self.catalog())`. Every other text, `{{ name }}` and `{{ dotted.name }}` placeholders included, is left as it is. Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`.\n- `hscaffold/module/document/heading/heading.py`: `class DocumentHeading`.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def words(self, line: str) -> str`: right-strips the line, keeps a leading run of `#` and the space after it, then drops every leading whitespace-separated token that holds no letter and no digit. Examples: `## 📑 Summary` gives `## Summary`, `## Summary` gives `## Summary`, `📑 Summary` gives `Summary`, `# 📜 D53 One list` gives `# D53 One list`, `## ☑️ Acceptance criteria` gives `## Acceptance criteria`.\n  - `def same(self, left: str, right: str) -> bool`: `words(left) == words(right)`.\n- `hscaffold/module/document/legend/legend.py`: `class DocumentIconLegend`.\n  - `GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]] = {STATE: \"States\", KIND: \"Kinds of item\", SECTION: \"Sections\", NAVIGATION: \"Navigation\"}`.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def render(self, catalog: DocumentIconCatalog) -> str`: for each group, in the order state, kind, section, navigation, that has entries, writes a line `**<title>**`, a blank line, `| Icon | Meaning |`, `|---|---|`, then one row `| <icon> | <words joined by \", \"> |` per entry in list order. Groups are separated by one blank line. No trailing line end.\n\nThe shipped list (`document-icons` of `conf/app.yaml`), entry name, icon, (words):\n- State (`state`): not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥 (backlog); planned 📋 (planned); in-review 👀 (in review); merged 🏁 (merged); failed ❌ (failed); blocked ⛔ (blocked); waiting ⏳ (waiting); skipped ⏭️ (skipped); warning ⚠️ (warning); information ℹ️ (information); next-step 💡 (next step); refused 🔒 (refused); out-of-scope 🚫 (Out of scope, withdrawn).\n- Kind (`kind`): home 🏠; specifications 📚; vision 🎯; persona 👤; team 👥; functional-capability 🧩; technical-capability ⚙️; non-functional 🎚️; use-case 📝; flow 🔀; rule 📏; entity 🗃️; screen 🖥️; requirement 📌; interface 🔌; decision 📜; question ❓; template 🧱; phase 🛣️; epic 🪜; sprint 🗓️; ticket 🎫; wave 🌊; task 🔧; interview 🎤.\n- Section (`section`): summary 📑; contents 🗂️; statement 🗣️; why 💭; context 🗺️; purpose 🧭; options ⚖️; choice 🔑; decided-by 🖋️; consequences 🌱; examples 🔎; exceptions 🚧; configurable 🎛️; fields 🏷️; relations 🧬; lifecycle ♻️; format 🛂; applies-to 📍; used-by 🔗; trigger ⚡; frequency ⏰; preconditions 🛫; postconditions 🛬; main-flow 👣; alternative-flows 🛤️; errors 🚨; sequence-diagram 🎬; operations 🕹️; implementations 🪛; versioning 🔖; ai-involvement 🤖; files 📁; acceptance-criteria ☑️; measure 📊; priority 🚦; tests 🧪; mock-up 🖼️; non-interactive ⌨️; narrow-terminals 📟; accessibility ♿; pains 🩹; daily-tasks ☀️; occasional-tasks 🌙; environment 💻; skill-level 🎓; scope 🧺; dependencies ⛓️; exit-criteria 🚪; demo 📽️; risks 🎲; how-to-read 📖; icon-legend 🔣; delivers 🔭; what-changed 🆕; builds-on 🏗️; assumptions 🧐; dependency-graph 🕸️; events 📆; timings ⏱️; tokens 🪙; evidence 🧾; look-first 🔦; follow-ups 🔜; rework 🔁; levers 🧰; enforcement 🛡️.\n- Navigation (`navigation`): previous ⬅️ (previous); up ⬆️ (Up); next ➡️ (next).\n- The state entries named by a `LineKind` value (done, failed, warning, information, waiting, running, skipped, refused, next-step) have the terminal's icon and, as their first word, the terminal's word (`Theme.ICONS`, `Theme.WORDS`).",
    "done_when": "`uv run pytest tests/module/document/icon/test_fill.py tests/module/document/heading tests/module/document/legend tests/module/document/exception -n 2` passes, and `tests/module/document/icon` passes with K10's list; `uv run ruff check src/hscaffold/module/document` and `uv run mypy src/hscaffold/module/document` pass; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Document icon list module (`hscaffold.module.document`, on the models below):\n\n- Models (from `hscaffold.model.module.document`):\n  - `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`, frozen, `extra=\"forbid\"`.\n  - `hscaffold.model.module.document.icon.enums.DocumentIconGroup` (`KIND`, `NAVIGATION`, `SECTION`, `STATE`, values `kind`, `navigation`, `section`, `state`).\n  - `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])`, refusing a duplicate name or icon.\n- `hscaffold/module/document/exception/document_errors.py`, re-exported in a sorted `__all__` by `hscaffold.module.document.exception`:\n  - `SEDocumentError(SEError)`, then `SEDocumentIconListInvalid`, `SEDocumentIconListUnreadable`, `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`, each a subclass of `SEDocumentError`.\n  - Each has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`) and is raised with two arguments, the cause then the remedy.\n- `hscaffold/module/document/icon/icon.py`: `class DocumentIcons`.\n  - Class constants: `SECTION: ClassVar[str] = \"document-icons\"`, `LIST_KEY: ClassVar[str] = \"icons\"`, `ICON_PATTERN: ClassVar[Pattern[str]]` matching `{{icon:<kebab name>}}`, `BADGE_PATTERN: ClassVar[Pattern[str]]` matching `{{badge:<kebab name>}}` and `{{badge:<kebab name>:<word, no braces>}}`, and `LEGEND_PLACEHOLDER: ClassVar[str] = \"{{legend:icon}}\"`.\n  - `def __init__(self, catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. With no catalog, the list is read once, lazily, from `app_config.section(\"document-icons\")[\"icons\"]`. The `AppConfigFile` is `hscaffold.core.config.app.file.AppConfigFile`, a new one when `None`.\n  - `def catalog(self) -> DocumentIconCatalog`. Raises `SEDocumentIconListUnreadable` when the section is missing or unreadable, or is not a mapping with a list under `icons`. Raises `SEDocumentIconListInvalid` when an entry is refused by `DocumentIcon` (the message names the entry by its `name`, or by its position when it has none, and the cause) or when the catalog is refused (duplicate icon or name, both named).\n  - `def entry(self, name: str) -> DocumentIcon`: raises `SEDocumentIconUnknown`, naming the name.\n  - `def icon(self, name: str) -> str`.\n  - `def word(self, name: str) -> str`: the entry's first word.\n  - `def badge(self, name: str, word: Optional[str] = None) -> str`: `\"<icon> <word>\"`, the first word when `None`. Raises `SEDocumentIconUnknown`, or `SEDocumentIconWordUnknown` when the word is not one of the entry's words.\n  - `def heading(self, level: int, name: str, text: str) -> str`: `\"<level times #> <icon> <text>\"`.\n  - `def every_icon(self) -> List[str]`: the icons in list order.\n  - `def fill(self, text: str) -> str`: each `{{icon:<name>}}` becomes the icon, each `{{badge:<name>}}` or `{{badge:<name>:<word>}}` the badge, and `{{legend:icon}}` becomes `DocumentIconLegend().render(self.catalog())`. Every other text, `{{ name }}` and `{{ dotted.name }}` placeholders included, is left as it is. Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown`.\n- `hscaffold/module/document/heading/heading.py`: `class DocumentHeading`.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def words(self, line: str) -> str`: right-strips the line, keeps a leading run of `#` and the space after it, then drops every leading whitespace-separated token that holds no letter and no digit. Examples: `## 📑 Summary` gives `## Summary`, `## Summary` gives `## Summary`, `📑 Summary` gives `Summary`, `# 📜 D53 One list` gives `# D53 One list`, `## ☑️ Acceptance criteria` gives `## Acceptance criteria`.\n  - `def same(self, left: str, right: str) -> bool`: `words(left) == words(right)`.\n- `hscaffold/module/document/legend/legend.py`: `class DocumentIconLegend`.\n  - `GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]] = {STATE: \"States\", KIND: \"Kinds of item\", SECTION: \"Sections\", NAVIGATION: \"Navigation\"}`.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def render(self, catalog: DocumentIconCatalog) -> str`: for each group, in the order state, kind, section, navigation, that has entries, writes a line `**<title>**`, a blank line, `| Icon | Meaning |`, `|---|---|`, then one row `| <icon> | <words joined by \", \"> |` per entry in list order. Groups are separated by one blank line. No trailing line end.\n\nThe shipped list (`document-icons` of `conf/app.yaml`), entry name, icon, (words):\n- State (`state`): not-started ⬜ (not started, to specify, no plan); running 🔄 (running, under way, proposed); done ✅ (done, specified, passed, finished); awaiting 🟡 (Awaiting approval, Awaiting code review); approved 🟢 (Approved, ready); backlog 📥 (backlog); planned 📋 (planned); in-review 👀 (in review); merged 🏁 (merged); failed ❌ (failed); blocked ⛔ (blocked); waiting ⏳ (waiting); skipped ⏭️ (skipped); warning ⚠️ (warning); information ℹ️ (information); next-step 💡 (next step); refused 🔒 (refused); out-of-scope 🚫 (Out of scope, withdrawn).\n- Kind (`kind`): home 🏠; specifications 📚; vision 🎯; persona 👤; team 👥; functional-capability 🧩; technical-capability ⚙️; non-functional 🎚️; use-case 📝; flow 🔀; rule 📏; entity 🗃️; screen 🖥️; requirement 📌; interface 🔌; decision 📜; question ❓; template 🧱; phase 🛣️; epic 🪜; sprint 🗓️; ticket 🎫; wave 🌊; task 🔧; interview 🎤.\n- Section (`section`): summary 📑; contents 🗂️; statement 🗣️; why 💭; context 🗺️; purpose 🧭; options ⚖️; choice 🔑; decided-by 🖋️; consequences 🌱; examples 🔎; exceptions 🚧; configurable 🎛️; fields 🏷️; relations 🧬; lifecycle ♻️; format 🛂; applies-to 📍; used-by 🔗; trigger ⚡; frequency ⏰; preconditions 🛫; postconditions 🛬; main-flow 👣; alternative-flows 🛤️; errors 🚨; sequence-diagram 🎬; operations 🕹️; implementations 🪛; versioning 🔖; ai-involvement 🤖; files 📁; acceptance-criteria ☑️; measure 📊; priority 🚦; tests 🧪; mock-up 🖼️; non-interactive ⌨️; narrow-terminals 📟; accessibility ♿; pains 🩹; daily-tasks ☀️; occasional-tasks 🌙; environment 💻; skill-level 🎓; scope 🧺; dependencies ⛓️; exit-criteria 🚪; demo 📽️; risks 🎲; how-to-read 📖; icon-legend 🔣; delivers 🔭; what-changed 🆕; builds-on 🏗️; assumptions 🧐; dependency-graph 🕸️; events 📆; timings ⏱️; tokens 🪙; evidence 🧾; look-first 🔦; follow-ups 🔜; rework 🔁; levers 🧰; enforcement 🛡️.\n- Navigation (`navigation`): previous ⬅️ (previous); up ⬆️ (Up); next ➡️ (next).\n- The state entries named by a `LineKind` value (done, failed, warning, information, waiting, running, skipped, refused, next-step) have the terminal's icon and, as their first word, the terminal's word (`Theme.ICONS`, `Theme.WORDS`).",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Spec page template, navigation, folder, checks, drawn pages and the clarification report take icons from the list",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K05",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/spec/page/template/template.py",
      "src/hscaffold/module/spec/page/navigation/navigation.py",
      "src/hscaffold/module/spec/folder/folder.py",
      "src/hscaffold/module/spec/screen/screen.py",
      "tests/module/spec/folder/test_init.py",
      "tests/module/spec/page/creation/test_create.py",
      "tests/module/spec/page/template/test_set.py",
      "tests/module/spec/screen/test_screen.py",
      "tests/module/spec/tree/document/test_document.py",
      "tests/module/spec/screen/test_check.py",
      "tests/module/spec/screen/test_creation.py",
      "tests/module/spec/screen/test_folder.py",
      "tests/module/spec/impact/page/test_page.py",
      "src/hscaffold/module/spec/check/structure/page/section.py",
      "src/hscaffold/module/spec/check/structure/page/flowchart.py",
      "src/hscaffold/module/spec/check/structure/page/navigation.py",
      "src/hscaffold/module/spec/coverage/drawing/drawing.py",
      "src/hscaffold/module/spec/clarification/report/report.py",
      "tests/module/spec/check/helpers.py",
      "tests/command/spec/variant/test_variant.py"
    ],
    "brief": "Make the specification pages, their templates and their indexes take every icon from the list, with no icon left in this Python. K04's tests describe it, in `tests/module/spec/page/template/`, `tests/module/spec/page/navigation/` and `tests/module/spec/folder/`. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 6, 9, 10 and 12), REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md: an override is used as it is) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `SpecPageNavigation.UP` must stay a class attribute whose `split()[0]` appears in every up link, because `SpecDocument.ARROW` of `src/hscaffold/module/spec/tree/document/document.py` reads it. That file belongs to another ticket (T3.37): do not change it.\n- In `SpecFolder.render`, fill the icons after the override merge, and check an overriding page template by words.\n- `SpecScreenTemplate` keeps its constructor. Change `screen.py` only if needed for the new `SpecPageTemplate` constructor.\n- Every `SpecPageTemplate`, `SpecPageNavigation` and `SpecFolder` constructor call in `src/` that passes arguments by position must still work. Check `src/hscaffold/module/spec/page/creation.py` and the callers. If a caller outside your files would break, report it in `blocked_by` (TKT-19).\n- Follow AGENT.md: no icon of the list in a string of your files, Google docstrings with every attribute listed, the logger last, lazy logs and British English.\n\nDECISION (plan change approved by the person): K13 is merged into this task. Removing `SpecPageTemplate.STATUS` and matching headings by words break `drawing.py`, the page structure checker and `ClarificationReport`, which K13 owned in the next wave, so neither task could pass its checks alone. `tests/module/spec/check/helpers.py`, which no task owned, is yours too: fill the template text with `DocumentIcons().fill` before `CheckProject._sections` copies its headings.\n\nThe work of K13 follows:\n\nMake `hscaffold spec check` read every heading by its words. A page written before the icons, or by hand without them, then gives exactly the result it gave before, and a page written with the icons passes too. Also move the last icons of `module/spec` into the list. K05's tests describe it. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 6 and 9) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), for TICKET.md criterion 4.\n\n- Use `DocumentHeading.words` on both sides of every heading comparison.\n- `SpecDocument` (`src/hscaffold/module/spec/tree/document/document.py`) belongs to T3.37: do not change it. Find the page's own heading text with `document.sections()` and pass it to `document.diagrams`.\n- `ClarificationReport` prints in the terminal through `TerminalConsole`. Its ❓ becomes the list's `question` entry, so no icon of the list is written in module Python.\n- Keep every message and finding text identical for pages without icons.\n- If `tests/module/spec/check/helpers.py` or another file outside your list must change, report it in `blocked_by` (TKT-19).\n- Follow AGENT.md: Google docstrings, the logger last, lazy logs and British English.\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`\"<icon> <word>\"`), `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, and `fill(text: str) -> str`, which replaces `{{icon:<name>}}`, `{{badge:<name>}}`, `{{badge:<name>:<word>}}` and `{{legend:icon}}` and leaves `{{ name }}` placeholders alone.\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` drops the leading icon tokens after the `#`s (`## 🗂️ Contents` gives `## Contents`); `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `not-started` ⬜ (words include `to specify`), `previous` ⬅️, `up` ⬆️, `next` ➡️, `contents` 🗂️, `icon-legend` 🔣.\n\n`hscaffold.module.spec.page.template.template.SpecPageTemplate`:\n- `STATUS` is removed, as it held an icon.\n- `STATUS_ENTRY: ClassVar[str] = \"not-started\"`, `STATUS_WORD: ClassVar[str] = \"to specify\"`. `STATUS_PREFIX`, `SECTION_PREFIX`, `FENCE`, `TEMPLATES_FOLDER`, `SECTION` and `TEMPLATES_OWNER` are unchanged.\n- `def __init__(self, folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. Attributes `icons` (DocumentIcons) and `heading` (DocumentHeading).\n- `def status(self) -> str`: `icons.badge(STATUS_ENTRY, STATUS_WORD)`, that is `\"⬜ to specify\"`.\n- `def sections(self, text: str) -> List[str]`: unchanged, the raw `## ` lines with their icons.\n- `def check_sections(self, template: SpecTemplate, text: str, source: str) -> None`: a required section, written by its words (`\"## Flowchart\"`), is present when a section of the text has the same words. Raises `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved` as before.\n- `def text(self, root: Path, specs_folder: str, kind: SpecKind, config: HarnessConfig) -> str`: as before, then `icons.fill` on the merged text. A shipped template gets its icons. An override is used as it is, its placeholders filled.\n- `def page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the status line is `f\"{STATUS_PREFIX} {self.status()}\"`.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)` keeps `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None)`.\n\n`hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation`:\n- `PREVIOUS`, `NEXT` and `ROW_STATUS` are removed.\n- `UP: ClassVar[str] = \"[Up](\"`: the start of every up link, which `SpecDocument.ARROW` reads with `UP.split()[0]`.\n- `UP_LINK: ClassVar[str] = \"[Up](README.md)\"`, `PREVIOUS_ENTRY: ClassVar[str] = \"previous\"`, `UP_ENTRY: ClassVar[str] = \"up\"`, `NEXT_ENTRY: ClassVar[str] = \"next\"`, `ROW_STATUS_ENTRY: ClassVar[str] = \"not-started\"`.\n- `SEPARATOR`, `FOOTER_SEPARATOR`, `RULE`, `HEADING`, `CONTENTS` (`\"## Contents\"`), `TABLE_HEADER`, `TABLE_RULE` and `ROW_CELLS` are unchanged.\n- `def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `footer(previous_link: Optional[str]) -> str`: `\"⬆️ [Up](README.md)\"`, or `\"⬅️ <link> · ⬆️ [Up](README.md)\"`, icons from the list.\n- `linked(text: str, path: Path, next_link: str) -> str`: the footer is the last non-blank line after the last rule that holds `UP`. It appends `\" · ➡️ <link>\"`, replacing an existing next part. Raises `SESpecNavigationUnparsable` as before.\n- `listed(text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the new row's status cell is `icons.icon(\"not-started\")`.\n- `listed_ids` and `listed` find the Contents section by its words.\n- `breadcrumb` and `link` are unchanged.\n\n`hscaffold.module.spec.folder.folder.SpecFolder`:\n- `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `render(config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: each file's final text, after the override merge, goes through `icons.fill`. The root `README.md` template holds `## {{icon:icon-legend}} Icon legend` followed by `{{legend:icon}}`, so the written home page holds the legend. Overriding page templates are checked by words as before.\n\nThe spec templates of `src/hscaffold/conf/templates/spec/` write `# {{icon:<kind>}} <Title>`, `**Status:** {{badge:<state>:<word>}}` and `## {{icon:<section>}} <Words>`.\n\nUses the document icon list:\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`:\n  - `words(line: str) -> str`: right-strips the line, keeps the leading `#`s and their space, and drops each leading token with no letter and no digit. `## 🔀 Flowchart` gives `## Flowchart`, `🔀 Flowchart` gives `Flowchart`.\n  - `same(left: str, right: str) -> bool`.\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `fill(text: str) -> str`.\n- Entries used: `question` ❓, `running` 🔄 (words include `proposed`), `not-started` ⬜ (words include `to specify`).\n\nUnchanged in name and constructor:\n- `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck(templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None)`: a page heading and a template heading are the same section when `DocumentHeading.words` gives the same text. Order, repeats, extras, blanks and missing sections are judged on the words. Messages quote the headings as before.\n- `hscaffold.module.spec.check.structure.page.flowchart.SpecFlowchartCheck(logger: Optional[Logger] = None)`: `FLOWCHART = \"## Flowchart\"` and `SEQUENCE` keep their words-only text. The page's section with the same words is found, and its diagrams are read with `document.diagrams(<that heading as the page writes it>)`.\n- `hscaffold.module.spec.check.structure.page.navigation.SpecNavigationCheck(logger: Optional[Logger] = None)`: finds a README's Contents section by its words.\n- `hscaffold.module.spec.coverage.drawing.drawing.SpecPageDrawing(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`: the template status line it replaces is `f\"{SpecPageTemplate.STATUS_PREFIX} {SpecPageTemplate().status()}\"`. Its own `STATUS` keeps its text but is built with `DocumentIcons().badge(...)` on the state entry of the same icon, so no icon is written in Python. Headings are compared by words.\n- `hscaffold.module.spec.clarification.report.report.ClarificationReport`: `ICON` is removed. `ICON_ENTRY: ClassVar[str] = \"question\"`. `def __init__(self, console: TerminalConsole, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. The icon is `icons.icon(ICON_ENTRY)` (❓).\n\nFrom `hscaffold.module.spec.page.template.template.SpecPageTemplate`: `STATUS_PREFIX = \"**Status:**\"`, `STATUS_ENTRY = \"not-started\"`, `STATUS_WORD = \"to specify\"`, `status() -> str` (`\"⬜ to specify\"`). `sections(text: str) -> List[str]` returns the raw `## ` lines, icons kept.\n\n`hscaffold.module.spec.check.check.SpecCheck` is unchanged.",
    "done_when": "`uv run pytest tests/module/spec -n 2` passes; `uv run ruff check` and `uv run mypy` on your files pass; `uv run mypy src/hscaffold/module/spec` reports nothing; `uv run pytest tests/convention tests/core/terminal/output/theme -n 2` passes.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `word(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`\"<icon> <word>\"`), `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`, and `fill(text: str) -> str`, which replaces `{{icon:<name>}}`, `{{badge:<name>}}`, `{{badge:<name>:<word>}}` and `{{legend:icon}}` and leaves `{{ name }}` placeholders alone.\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` drops the leading icon tokens after the `#`s (`## 🗂️ Contents` gives `## Contents`); `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `not-started` ⬜ (words include `to specify`), `previous` ⬅️, `up` ⬆️, `next` ➡️, `contents` 🗂️, `icon-legend` 🔣.\n\n`hscaffold.module.spec.page.template.template.SpecPageTemplate`:\n- `STATUS` is removed, as it held an icon.\n- `STATUS_ENTRY: ClassVar[str] = \"not-started\"`, `STATUS_WORD: ClassVar[str] = \"to specify\"`. `STATUS_PREFIX`, `SECTION_PREFIX`, `FENCE`, `TEMPLATES_FOLDER`, `SECTION` and `TEMPLATES_OWNER` are unchanged.\n- `def __init__(self, folder: Optional[Path] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. Attributes `icons` (DocumentIcons) and `heading` (DocumentHeading).\n- `def status(self) -> str`: `icons.badge(STATUS_ENTRY, STATUS_WORD)`, that is `\"⬜ to specify\"`.\n- `def sections(self, text: str) -> List[str]`: unchanged, the raw `## ` lines with their icons.\n- `def check_sections(self, template: SpecTemplate, text: str, source: str) -> None`: a required section, written by its words (`\"## Flowchart\"`), is present when a section of the text has the same words. Raises `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved` as before.\n- `def text(self, root: Path, specs_folder: str, kind: SpecKind, config: HarnessConfig) -> str`: as before, then `icons.fill` on the merged text. A shipped template gets its icons. An override is used as it is, its placeholders filled.\n- `def page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the status line is `f\"{STATUS_PREFIX} {self.status()}\"`.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)` keeps `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None)`.\n\n`hscaffold.module.spec.page.navigation.navigation.SpecPageNavigation`:\n- `PREVIOUS`, `NEXT` and `ROW_STATUS` are removed.\n- `UP: ClassVar[str] = \"[Up](\"`: the start of every up link, which `SpecDocument.ARROW` reads with `UP.split()[0]`.\n- `UP_LINK: ClassVar[str] = \"[Up](README.md)\"`, `PREVIOUS_ENTRY: ClassVar[str] = \"previous\"`, `UP_ENTRY: ClassVar[str] = \"up\"`, `NEXT_ENTRY: ClassVar[str] = \"next\"`, `ROW_STATUS_ENTRY: ClassVar[str] = \"not-started\"`.\n- `SEPARATOR`, `FOOTER_SEPARATOR`, `RULE`, `HEADING`, `CONTENTS` (`\"## Contents\"`), `TABLE_HEADER`, `TABLE_RULE` and `ROW_CELLS` are unchanged.\n- `def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `footer(previous_link: Optional[str]) -> str`: `\"⬆️ [Up](README.md)\"`, or `\"⬅️ <link> · ⬆️ [Up](README.md)\"`, icons from the list.\n- `linked(text: str, path: Path, next_link: str) -> str`: the footer is the last non-blank line after the last rule that holds `UP`. It appends `\" · ➡️ <link>\"`, replacing an existing next part. Raises `SESpecNavigationUnparsable` as before.\n- `listed(text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the new row's status cell is `icons.icon(\"not-started\")`.\n- `listed_ids` and `listed` find the Contents section by its words.\n- `breadcrumb` and `link` are unchanged.\n\n`hscaffold.module.spec.folder.folder.SpecFolder`:\n- `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `render(config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: each file's final text, after the override merge, goes through `icons.fill`. The root `README.md` template holds `## {{icon:icon-legend}} Icon legend` followed by `{{legend:icon}}`, so the written home page holds the legend. Overriding page templates are checked by words as before.\n\nThe spec templates of `src/hscaffold/conf/templates/spec/` write `# {{icon:<kind>}} <Title>`, `**Status:** {{badge:<state>:<word>}}` and `## {{icon:<section>}} <Words>`.\n\nUses the document icon list:\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`:\n  - `words(line: str) -> str`: right-strips the line, keeps the leading `#`s and their space, and drops each leading token with no letter and no digit. `## 🔀 Flowchart` gives `## Flowchart`, `🔀 Flowchart` gives `Flowchart`.\n  - `same(left: str, right: str) -> bool`.\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str`, `fill(text: str) -> str`.\n- Entries used: `question` ❓, `running` 🔄 (words include `proposed`), `not-started` ⬜ (words include `to specify`).\n\nUnchanged in name and constructor:\n- `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck(templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None)`: a page heading and a template heading are the same section when `DocumentHeading.words` gives the same text. Order, repeats, extras, blanks and missing sections are judged on the words. Messages quote the headings as before.\n- `hscaffold.module.spec.check.structure.page.flowchart.SpecFlowchartCheck(logger: Optional[Logger] = None)`: `FLOWCHART = \"## Flowchart\"` and `SEQUENCE` keep their words-only text. The page's section with the same words is found, and its diagrams are read with `document.diagrams(<that heading as the page writes it>)`.\n- `hscaffold.module.spec.check.structure.page.navigation.SpecNavigationCheck(logger: Optional[Logger] = None)`: finds a README's Contents section by its words.\n- `hscaffold.module.spec.coverage.drawing.drawing.SpecPageDrawing(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`: the template status line it replaces is `f\"{SpecPageTemplate.STATUS_PREFIX} {SpecPageTemplate().status()}\"`. Its own `STATUS` keeps its text but is built with `DocumentIcons().badge(...)` on the state entry of the same icon, so no icon is written in Python. Headings are compared by words.\n- `hscaffold.module.spec.clarification.report.report.ClarificationReport`: `ICON` is removed. `ICON_ENTRY: ClassVar[str] = \"question\"`. `def __init__(self, console: TerminalConsole, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`. The icon is `icons.icon(ICON_ENTRY)` (❓).\n\nFrom `hscaffold.module.spec.page.template.template.SpecPageTemplate`: `STATUS_PREFIX = \"**Status:**\"`, `STATUS_ENTRY = \"not-started\"`, `STATUS_WORD = \"to specify\"`, `status() -> str` (`\"⬜ to specify\"`). `sections(text: str) -> List[str]` returns the raw `## ` lines, icons kept.\n\n`hscaffold.module.spec.check.check.SpecCheck` is unchanged.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "TICKET.md and PROGRESS.md take icons from the list",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/opening.py",
      "src/hscaffold/module/ticket/opening/check/check.py",
      "src/hscaffold/module/ticket/progress/progress.py",
      "src/hscaffold/module/ticket/plan/question/detection/detection.py"
    ],
    "brief": "Make `TICKET.md` and `PROGRESS.md` take their icons from the list, and read ticket documents by the words of their headings, so that a document written before still works. K06's tests describe it. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 3 and 9), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `TicketOpening.render` fills the icons after `TemplateRenderer().fill`. The shipped `ticket.md` placeholders are written by K10.\n- `TicketCheck`, `TicketProgressFile` and `PlanQuestionDetection` compare headings with `DocumentHeading.words`.\n- `TicketProgressFile` writes the title and both sections with their icons when it creates them, and leaves headings already written as they are.\n- No icon of the list in a string of your files.\n- Follow AGENT.md: the logger last, Google docstrings with every attribute listed, lazy logs and British English. Check every caller in `src/` of the constructors you change. If one outside your files breaks, report it in `blocked_by` (TKT-19).\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `fill(text: str) -> str` (replaces `{{icon:<name>}}`, `{{badge:<name>[:<word>]}}` and `{{legend:icon}}`, and leaves `{{name}}` placeholders alone).\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 🧐 Assumptions` gives `## Assumptions`), `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `ticket` 🎫, `phase` 🛣️, `delivers` 🔭, `specifications` 📚, `acceptance-criteria` ☑️, `out-of-scope` 🚫, `assumptions` 🧐, `events` 📆.\n\n`hscaffold.module.ticket.opening.opening.TicketOpening(TicketFlow)`:\n- `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str`: `TemplateRenderer().fill(template, values)`, then `self.icons.fill(...)`.\n- The shipped `conf/templates/ticket/ticket.md` writes `# {{icon:ticket}} {{ticket}}: {{title}}`, `## {{icon:phase}} Roadmap`, `## {{icon:delivers}} What it delivers`, `## {{icon:specifications}} Specifications`, `## {{icon:acceptance-criteria}} Acceptance criteria` and `## {{icon:out-of-scope}} Out of scope`. A rendered page reads `# 🎫 T5.30: <title>`, `## 🛣️ Roadmap`, `## 🔭 What it delivers`, `## 📚 Specifications`, `## ☑️ Acceptance criteria`, `## 🚫 Out of scope`.\n- `open_ticket` and the other members are unchanged.\n\n`hscaffold.module.ticket.opening.check.check.TicketCheck`: `SECTIONS` is unchanged, the words-only headings (`\"## Roadmap\"` ...). `problems(text: str, folder: Path, specs: bool = True) -> List[str]` counts a section present when a line has the same words (`DocumentHeading.same`). Constructor unchanged.\n\n`hscaffold.module.ticket.progress.progress.TicketProgressFile`:\n- `def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `HEADER = \"# Progress of {ticket}\"`, `ASSUMPTIONS = \"## Assumptions\"` and `EVENTS = \"## Events\"` are unchanged, words only.\n- New constants: `TITLE_ENTRY: ClassVar[str] = \"ticket\"`, `ASSUMPTIONS_ENTRY: ClassVar[str] = \"assumptions\"`, `EVENTS_ENTRY: ClassVar[str] = \"events\"`.\n- A new file is written with `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`.\n- An existing file's sections are found by their words, so a file with `## Assumptions` is extended in place, its headings kept as written.\n- Its public methods keep their names and signatures.\n\n`hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection`: `LEFT_OUT = (\"## Out of scope\", \"## Assumptions\")` is unchanged. A `TICKET.md` line is left out when its words match one of them. Constructor unchanged.",
    "done_when": "`uv run pytest tests/module/ticket/opening tests/module/ticket/progress tests/module/ticket/plan/question -n 2` passes; `uv run ruff check` and `uv run mypy` on your files pass; `uv run pytest tests/convention tests/core/terminal/output/theme -n 2` passes.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `fill(text: str) -> str` (replaces `{{icon:<name>}}`, `{{badge:<name>[:<word>]}}` and `{{legend:icon}}`, and leaves `{{name}}` placeholders alone).\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 🧐 Assumptions` gives `## Assumptions`), `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `ticket` 🎫, `phase` 🛣️, `delivers` 🔭, `specifications` 📚, `acceptance-criteria` ☑️, `out-of-scope` 🚫, `assumptions` 🧐, `events` 📆.\n\n`hscaffold.module.ticket.opening.opening.TicketOpening(TicketFlow)`:\n- `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str`: `TemplateRenderer().fill(template, values)`, then `self.icons.fill(...)`.\n- The shipped `conf/templates/ticket/ticket.md` writes `# {{icon:ticket}} {{ticket}}: {{title}}`, `## {{icon:phase}} Roadmap`, `## {{icon:delivers}} What it delivers`, `## {{icon:specifications}} Specifications`, `## {{icon:acceptance-criteria}} Acceptance criteria` and `## {{icon:out-of-scope}} Out of scope`. A rendered page reads `# 🎫 T5.30: <title>`, `## 🛣️ Roadmap`, `## 🔭 What it delivers`, `## 📚 Specifications`, `## ☑️ Acceptance criteria`, `## 🚫 Out of scope`.\n- `open_ticket` and the other members are unchanged.\n\n`hscaffold.module.ticket.opening.check.check.TicketCheck`: `SECTIONS` is unchanged, the words-only headings (`\"## Roadmap\"` ...). `problems(text: str, folder: Path, specs: bool = True) -> List[str]` counts a section present when a line has the same words (`DocumentHeading.same`). Constructor unchanged.\n\n`hscaffold.module.ticket.progress.progress.TicketProgressFile`:\n- `def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `HEADER = \"# Progress of {ticket}\"`, `ASSUMPTIONS = \"## Assumptions\"` and `EVENTS = \"## Events\"` are unchanged, words only.\n- New constants: `TITLE_ENTRY: ClassVar[str] = \"ticket\"`, `ASSUMPTIONS_ENTRY: ClassVar[str] = \"assumptions\"`, `EVENTS_ENTRY: ClassVar[str] = \"events\"`.\n- A new file is written with `# 🎫 Progress of <ID>`, `## 🧐 Assumptions` and `## 📆 Events`.\n- An existing file's sections are found by their words, so a file with `## Assumptions` is extended in place, its headings kept as written.\n- Its public methods keep their names and signatures.\n\n`hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection`: `LEFT_OUT = (\"## Out of scope\", \"## Assumptions\")` is unchanged. A `TICKET.md` line is left out when its words match one of them. Constructor unchanged.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "PLAN.md takes its icons and status lines from the list",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/document/document.py",
      "src/hscaffold/module/ticket/plan/approval/gate.py",
      "tests/command/ticket/helpers.py",
      "tests/module/ticket/group/helpers.py",
      "tests/module/ticket/group/planning/helpers.py",
      "tests/module/ticket/group/run/helpers.py",
      "tests/module/ticket/plan/document/test_approve.py",
      "tests/module/ticket/plan/planning/test_plan.py",
      "tests/module/ticket/start/rule/rule/helpers.py"
    ],
    "brief": "Make `PLAN.md` take every icon from the list: its two status lines, its title, its three sections and each task's heading. No icon is left in this Python. The status lines keep exactly today's text, so a person's approval reads the same. K07's tests describe it, in `tests/module/ticket/plan/`, `tests/module/ticket/run/helpers.py` and `tests/command/ticket/test_run.py`. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 2, 3 and 6), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Replace the `AWAITING` and `APPROVED` constants with `awaiting_line()` and `approved_line()`, and update `PlanApprovalGate`'s messages.\n- Any other use in `src/` of `TicketPlanFile.AWAITING` or `.APPROVED` must go too. Only `gate.py` is known. Report any other file in `blocked_by` (TKT-19).\n- The Mermaid labels and the json block are unchanged.\n- Follow AGENT.md: the logger last, Google docstrings with every attribute, lazy logs and British English.\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`\"<icon> <word>\"`), `heading(level: int, name: str, text: str) -> str` (`\"<#s> <icon> <text>\"`). Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `awaiting` 🟡 (words `Awaiting approval`, `Awaiting code review`), `approved` 🟢 (words `Approved`, `ready`), `ticket` 🎫, `wave` 🌊, `dependency-graph` 🕸️, `task` 🔧.\n\n`hscaffold.module.ticket.plan.document.document.TicketPlanFile`:\n- `AWAITING` and `APPROVED` are removed, as they held icons.\n- New constants: `PLAN_PREFIX: ClassVar[str] = \"**Plan:**\"`, `AWAITING_ENTRY: ClassVar[str] = \"awaiting\"`, `AWAITING_WORD: ClassVar[str] = \"Awaiting approval\"`, `APPROVED_ENTRY: ClassVar[str] = \"approved\"`, `APPROVED_WORD: ClassVar[str] = \"Approved\"`, `TITLE_ENTRY: ClassVar[str] = \"ticket\"`, `WAVES_ENTRY: ClassVar[str] = \"wave\"`, `GRAPH_ENTRY: ClassVar[str] = \"dependency-graph\"`, `TASKS_ENTRY: ClassVar[str] = \"task\"`. The other constants are unchanged.\n- `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `def awaiting_line(self) -> str`: `f\"{PLAN_PREFIX} {icons.badge(AWAITING_ENTRY, AWAITING_WORD)}\"`, that is `\"**Plan:** 🟡 Awaiting approval\"`.\n- `def approved_line(self) -> str`: `\"**Plan:** 🟢 Approved\"`.\n- `write(title: str, tasks: List[PlanTask]) -> None`: first line `awaiting_line()`, title `# 🎫 Plan of <folder name>: <title>`.\n- `approved() -> bool`: `lines[0] == approved_line()`.\n- `void() -> None`: writes `awaiting_line()` in place of the first line.\n- `render(waves: List[List[PlanTask]]) -> str`: `## 🌊 Waves`, `## 🕸️ Dependency graph` and `## 🔧 Tasks`, each task section headed `### 🔧 <id>: <title>`. Tables and Mermaid are otherwise unchanged.\n- `show(...)` names `approved_line()` in its 'To approve' line.\n- `tasks`, `waves`, `push`, `current`, `digest` and `exists` are unchanged.\n\n`hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate`: constructor unchanged. Its messages name `TicketPlanFile(folder).approved_line()` instead of `TicketPlanFile.APPROVED`.",
    "done_when": "`uv run pytest tests/module/ticket/plan tests/module/ticket/run tests/command/ticket/test_run.py -n 2` passes; `uv run ruff check` and `uv run mypy` on your files pass; `uv run pytest tests/convention tests/core/terminal/output/theme -n 2` passes.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `badge(name: str, word: Optional[str] = None) -> str` (`\"<icon> <word>\"`), `heading(level: int, name: str, text: str) -> str` (`\"<#s> <icon> <text>\"`). Raises `SEDocumentIconUnknown` and `SEDocumentIconWordUnknown` of `hscaffold.module.document.exception`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `awaiting` 🟡 (words `Awaiting approval`, `Awaiting code review`), `approved` 🟢 (words `Approved`, `ready`), `ticket` 🎫, `wave` 🌊, `dependency-graph` 🕸️, `task` 🔧.\n\n`hscaffold.module.ticket.plan.document.document.TicketPlanFile`:\n- `AWAITING` and `APPROVED` are removed, as they held icons.\n- New constants: `PLAN_PREFIX: ClassVar[str] = \"**Plan:**\"`, `AWAITING_ENTRY: ClassVar[str] = \"awaiting\"`, `AWAITING_WORD: ClassVar[str] = \"Awaiting approval\"`, `APPROVED_ENTRY: ClassVar[str] = \"approved\"`, `APPROVED_WORD: ClassVar[str] = \"Approved\"`, `TITLE_ENTRY: ClassVar[str] = \"ticket\"`, `WAVES_ENTRY: ClassVar[str] = \"wave\"`, `GRAPH_ENTRY: ClassVar[str] = \"dependency-graph\"`, `TASKS_ENTRY: ClassVar[str] = \"task\"`. The other constants are unchanged.\n- `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `def awaiting_line(self) -> str`: `f\"{PLAN_PREFIX} {icons.badge(AWAITING_ENTRY, AWAITING_WORD)}\"`, that is `\"**Plan:** 🟡 Awaiting approval\"`.\n- `def approved_line(self) -> str`: `\"**Plan:** 🟢 Approved\"`.\n- `write(title: str, tasks: List[PlanTask]) -> None`: first line `awaiting_line()`, title `# 🎫 Plan of <folder name>: <title>`.\n- `approved() -> bool`: `lines[0] == approved_line()`.\n- `void() -> None`: writes `awaiting_line()` in place of the first line.\n- `render(waves: List[List[PlanTask]]) -> str`: `## 🌊 Waves`, `## 🕸️ Dependency graph` and `## 🔧 Tasks`, each task section headed `### 🔧 <id>: <title>`. Tables and Mermaid are otherwise unchanged.\n- `show(...)` names `approved_line()` in its 'To approve' line.\n- `tasks`, `waves`, `push`, `current`, `digest` and `exists` are unchanged.\n\n`hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate`: constructor unchanged. Its messages name `TicketPlanFile(folder).approved_line()` instead of `TicketPlanFile.APPROVED`.",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "Rule pages take their icons from the list",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/rule/index/page/page.py",
      "tests/module/rule/index/page/test_page.py",
      "tests/module/rule/index/test_creation.py"
    ],
    "brief": "Give a rule page its icons from the list: its title and its Rule, Why and Check parts. Read a page by the words of its headings, so a page written before still has all its parts. The rule index, which every session loads, stays plain and is not changed. K08's tests in `tests/module/rule/index/` describe it. This applies REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md, criteria 1, 9 and 11), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).\n\n- Check every caller of `RulePageFile(...)` in `src/` (`module/rule/`). The new `icons` argument comes before the logger. If a caller passing the logger by position breaks, report it in `blocked_by` (TKT-19).\n- Follow AGENT.md: the logger last, Google docstrings with every attribute, lazy logs and British English.\n\nInterface (the tests and the code meet on it): Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`.\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 💭 Why` gives `## Why`), `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `rule` 📏, `why` 💭, `enforcement` 🛡️.\n\n`hscaffold.module.rule.index.page.page.RulePageFile`:\n- `def __init__(self, text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `PARTS = (\"Rule\", \"Why\", \"Check\")` is unchanged, words only. New constant `PART_ENTRIES: ClassVar[Tuple[str, ...]] = (\"rule\", \"why\", \"enforcement\")`.\n- `render_page(page: RulePage) -> str`: `# <a id=\"{page.anchor}\"></a>{icon(\"rule\")} {page.id}: {page.title}`, then `## 📏 Rule`, `## 💭 Why` and `## 🛡️ Check`, each followed by its text as before, ending with one line end.\n- `missing_parts(text: str) -> List[str]`: a part's heading is found by its words, in order.\n- `page_path`, `definition_path`, `render_definition`, `ids`, `add` and `read_definition` are unchanged.\n\n`hscaffold.module.rule.index.index.RuleIndexFile` is unchanged and writes no icon of the list.",
    "done_when": "`uv run pytest tests/module/rule -n 2` passes; `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/rule/index/page/page.py` pass; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Uses the document icon list:\n- `hscaffold.module.document.icon.icon.DocumentIcons(catalog: Optional[DocumentIconCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None)`: `icon(name: str) -> str`, `heading(level: int, name: str, text: str) -> str`, `every_icon() -> List[str]`.\n- `hscaffold.module.document.heading.heading.DocumentHeading(logger: Optional[Logger] = None)`: `words(line: str) -> str` (`## 💭 Why` gives `## Why`), `same(left: str, right: str) -> bool`.\n- Models: `hscaffold.model.module.document.catalog.catalog.DocumentIconCatalog(icons: List[DocumentIcon])` and `hscaffold.model.module.document.icon.icon.DocumentIcon(name: str, group: DocumentIconGroup, icon: str, words: List[str])`.\n- Entries used: `rule` 📏, `why` 💭, `enforcement` 🛡️.\n\n`hscaffold.module.rule.index.page.page.RulePageFile`:\n- `def __init__(self, text: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None`.\n- `PARTS = (\"Rule\", \"Why\", \"Check\")` is unchanged, words only. New constant `PART_ENTRIES: ClassVar[Tuple[str, ...]] = (\"rule\", \"why\", \"enforcement\")`.\n- `render_page(page: RulePage) -> str`: `# <a id=\"{page.anchor}\"></a>{icon(\"rule\")} {page.id}: {page.title}`, then `## 📏 Rule`, `## 💭 Why` and `## 🛡️ Check`, each followed by its text as before, ending with one line end.\n- `missing_parts(text: str) -> List[str]`: a part's heading is found by its words, in order.\n- `page_path`, `definition_path`, `render_definition`, `ids`, `add` and `read_definition` are unchanged.\n\n`hscaffold.module.rule.index.index.RuleIndexFile` is unchanged and writes no icon of the list.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "READMEs of the new document packages",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/document/README.md",
      "src/hscaffold/module/document/.graphify/graph.svg",
      "src/hscaffold/model/module/document/README.md",
      "src/hscaffold/model/module/document/.graphify/graph.svg",
      "src/hscaffold/model/README.md",
      "src/hscaffold/module/README.md"
    ],
    "brief": "Write the READMEs of the two new packages, `src/hscaffold/module/document/` and `src/hscaffold/model/module/document/`, as TKT-29 and the `readme` skill (`.claude/skills/readme/`) shape them: the root README's header, the sections in order, prose on how it works, a Mermaid diagram, and the graphify graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nSay what the icon list is and why there is one (REQ-T07-09: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md; D53: docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md):\n- where it lives (section `document-icons` of `conf/app.yaml`);\n- the entry groups and the refusals of the models;\n- the placeholders a template writes (`{{icon:<name>}}`, `{{badge:<name>[:<word>]}}`, `{{legend:icon}}`);\n- how `DocumentHeading` matches a heading by its words (D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md);\n- that the files an AI coding tool loads stay plain (BR-F7-02: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).\n\nRead the code K09 and K11 wrote. Plain British English, no em dash. The container READMEs above (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/README.md`) are not yours: the integration redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/document` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/document` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "README updates of module/spec and conf",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/graph.svg",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/graph.svg"
    ],
    "brief": "Update the READMEs of `src/hscaffold/module/spec/` and `src/hscaffold/conf/` for this ticket (TKT-29, the `readme` skill in `.claude/skills/readme/`), and redraw their graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\n- In `module/spec/README.md`, describe how spec pages, their indexes, the templates the engine writes and the home page's icon legend take their icons from the list. Describe how `spec check` reads headings by their words, so pages without icons pass as before. Describe the navigation arrows, the status badge and the clarification report's icon from the list.\n- In `conf/README.md`, describe the new `document-icons` section of `app.yaml` and the placeholders of the spec and ticket templates. Say that the AI tool templates stay plain.\n\nCite REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).\n\n`src/hscaffold/module/spec/README.md` and its `.graphify/` are held by T3.37 when this plan is written. This task runs only once T3.37 has merged, and it edits the README as T3.37 left it. If T3.37 is still open, report the file in `blocked_by` (TKT-19) rather than working around it. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "README updates of module/ticket and module/rule",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/ticket/.graphify/graph.svg",
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/graph.svg"
    ],
    "brief": "Update the READMEs of `src/hscaffold/module/ticket/` and `src/hscaffold/module/rule/` for this ticket (TKT-29, the `readme` skill in `.claude/skills/readme/`), and redraw their graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\n- In `module/ticket/README.md`, describe how `TICKET.md`, `PLAN.md` and `PROGRESS.md` take their icons from the list: titles, sections, task headings and the two `**Plan:**` status lines, which keep their exact text. Describe how ticket documents written before are read by the words of their headings. The PLAN.md status lines now come from `awaiting_line()` and `approved_line()`.\n- In `module/rule/README.md`, describe that rule pages get their icons from the list and are read by words, while the rule index, which every session loads, stays plain.\n\nCite REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md), D53 (docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
