# 🎫 T5.29: The data model drafted from the personas and entities, and enforced

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The two storage topics of the interview (TT-34 and TT-35) wait until the personas and the entities are confirmed complete, and the person can always ask for storage at once.
- A flow confirms, has an agent draft the entities with their fields, relations, states and invariants, has the person approve, change or reject each one, and writes a page for each approved entity only.
- A data model check asks where two entity pages give a field two types, or where the code has a field its page lacks. It never changes an exit code, and a project with no entity page is not asked.
- A language pack can list the data models and migrations of a source file; only the Python pack does.
- Nothing is wired to a command yet: no command starts the flow, and the check is not among the default checks of the specifications.

## 🏗️ How it works

### The storage gate and the resume order

1. **State of the gate:** `StorageGate.state` reads the record. A latest gate answer of `ask-storage-now` means `LIFTED`; a missing `FT-06` or `FT-11` topic, or both not applicable, means `NOT_APPLICABLE`; both answered with a latest answer of `complete` means `OPEN`; anything else means `WAITING`, in [`src/hscaffold/module/spec/data/model/gate/gate.py:134`](../../../src/hscaffold/module/spec/data/model/gate/gate.py#L134).
2. **Where the confirmation is kept:** `confirm` and `lift` add one answered answer to the TT-35 topic and return a new record. FT-06, FT-11 and the topic states are not changed, in [`src/hscaffold/module/spec/data/model/gate/gate.py:94`](../../../src/hscaffold/module/spec/data/model/gate/gate.py#L94).
3. **Resume:** `next_topic` skips the topics the gate holds, and `_show_waiting` prints what they wait for, in [`src/hscaffold/module/setup/interview/mode/resume/resume.py:157`](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L157) and [`src/hscaffold/module/setup/interview/mode/resume/resume.py:140`](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L140).

### From the confirmation to the pages

4. **Start:** `DataModelFlow.run` reads `INTERVIEW.md` and sets `exit_code` when it has succeeded, in [`src/hscaffold/module/spec/data/model/model.py:207`](../../../src/hscaffold/module/spec/data/model/model.py#L207).
5. **Confirmation:** `_confirmed` asks only when the confirmation is the one thing missing. Complete is recorded and the flow goes on; ask storage now lifts the gate and stops; wait stops and writes nothing, in [`src/hscaffold/module/spec/data/model/model.py:103`](../../../src/hscaffold/module/spec/data/model/model.py#L103).
6. **Draft:** `DataModelDrafting.draft` refuses unless the gate is `OPEN`, makes one agent call, and sets each entity's `known` from the FT-11 answers, whatever the agent said, in [`src/hscaffold/module/spec/data/model/draft/draft.py:70`](../../../src/hscaffold/module/spec/data/model/draft/draft.py#L70). A lifted gate is not `OPEN`, so after "ask storage now" this draft is refused.
7. **The agent:** `HeadlessDataModelAgent.draft` builds the brief, runs one agent with no tool, and reads the last JSON object that holds `entities`, in [`src/hscaffold/module/spec/data/model/agent/headless/headless.py:198`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py#L198) and [`src/hscaffold/module/spec/data/model/agent/headless/headless.py:129`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py#L129).
8. **Review:** each entity is shown and the person answers approve, change or reject. An entity the record does not name is offered reject first, in [`src/hscaffold/module/spec/data/model/review/review.py:97`](../../../src/hscaffold/module/spec/data/model/review/review.py#L97).
9. **One redraft:** the changed entities are sent back once as the person's model and reviewed again, in [`src/hscaffold/module/spec/data/model/model.py:162`](../../../src/hscaffold/module/spec/data/model/model.py#L162). The person's change text is not asked for, so the redraft cannot act on it (see the follow-ups).
10. **Record, then pages:** the approved entities become answers of TT-35, then the pages are created. If the creation is refused, the record is put back, in [`src/hscaffold/module/spec/data/model/model.py:139`](../../../src/hscaffold/module/spec/data/model/model.py#L139).
11. **The pages:** `DataModelPages.write` creates each page with the page creation of P3, then fills the Fields, Relations and Lifecycle sections, in [`src/hscaffold/module/spec/data/model/page/page.py:185`](../../../src/hscaffold/module/spec/data/model/page/page.py#L185).

```mermaid
flowchart TD
    gate[StorageGate] -->|complete| draft[DataModelDrafting]
    gate -->|ask now or wait| stop([Stop])
    draft --> review[DataModelReview]
    review -->|change, once| draft
    review -->|approved| record[DataModelRecord]
    record --> pages[DataModelPages]
    pages -->|refused| back[Record put back]
```

### The data model check

12. **Choice of pages:** `DataModelSelection.check` picks the changed `data/e-*.md` pages below the specifications folder and returns a check limited to them, or nothing, in [`src/hscaffold/module/spec/data/model/selection/selection.py:55`](../../../src/hscaffold/module/spec/data/model/selection/selection.py#L55).
13. **Entity pages:** `questions` lists the pages of kind E and stops at once when there is none, so the code is not scanned, in [`src/hscaffold/module/spec/data/model/check/check.py:231`](../../../src/hscaffold/module/spec/data/model/check/check.py#L231).
14. **Page against page:** one question per field name and pair of types, on the later page. Field names are compared across all entity pages, in [`src/hscaffold/module/spec/data/model/check/check.py:103`](../../../src/hscaffold/module/spec/data/model/check/check.py#L103).
15. **Code against page:** `DataModelCode` walks the project and gives each file to the packs that own its extension, in [`src/hscaffold/module/spec/data/model/code/code.py:61`](../../../src/hscaffold/module/spec/data/model/code/code.py#L61). A model matches a page by name, with or without a trailing s, and each field the page lacks is one question, in [`src/hscaffold/module/spec/data/model/check/check.py:146`](../../../src/hscaffold/module/spec/data/model/check/check.py#L146).
16. **The Python pack:** `code_models` joins the models (Pydantic, SQLModel, SQLAlchemy, dataclasses) and the Alembic columns, read from the syntax tree, in [`src/hscaffold/extension/pack/python/python.py:188`](../../../src/hscaffold/extension/pack/python/python.py#L188), [`src/hscaffold/extension/pack/python/code/model/model.py:107`](../../../src/hscaffold/extension/pack/python/code/model/model.py#L107) and [`src/hscaffold/extension/pack/python/code/migration/migration.py:119`](../../../src/hscaffold/extension/pack/python/code/migration/migration.py#L119).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md) | Modified | [36-39](../../../docs/technical/interfaces/language-pack.md#L36), [53](../../../docs/technical/interfaces/language-pack.md#L53), [85](../../../docs/technical/interfaces/language-pack.md#L85) | +6 | −2 |
| [`src/hscaffold/extension/pack/README.md`](../../../src/hscaffold/extension/pack/README.md) | Modified | [165-173](../../../src/hscaffold/extension/pack/README.md#L165) | +9 | −0 |
| [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py) | Modified | [15](../../../src/hscaffold/extension/pack/pack.py#L15), [106-121](../../../src/hscaffold/extension/pack/pack.py#L106) | +17 | −0 |
| [`src/hscaffold/extension/pack/python/README.md`](../../../src/hscaffold/extension/pack/python/README.md) | Modified | [37](../../../src/hscaffold/extension/pack/python/README.md#L37), [324-342](../../../src/hscaffold/extension/pack/python/README.md#L324), [563-564](../../../src/hscaffold/extension/pack/python/README.md#L563) | +22 | −0 |
| [`src/hscaffold/extension/pack/python/code/migration/__init__.py`](../../../src/hscaffold/extension/pack/python/code/migration/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/pack/python/code/migration/migration.py`](../../../src/hscaffold/extension/pack/python/code/migration/migration.py) | Added | [1-144](../../../src/hscaffold/extension/pack/python/code/migration/migration.py#L1) | +144 | −0 |
| [`src/hscaffold/extension/pack/python/code/model/__init__.py`](../../../src/hscaffold/extension/pack/python/code/model/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/pack/python/code/model/model.py`](../../../src/hscaffold/extension/pack/python/code/model/model.py) | Added | [1-138](../../../src/hscaffold/extension/pack/python/code/model/model.py#L1) | +138 | −0 |
| [`src/hscaffold/extension/pack/python/python.py`](../../../src/hscaffold/extension/pack/python/python.py) | Modified | [15-16](../../../src/hscaffold/extension/pack/python/python.py#L15), [23](../../../src/hscaffold/extension/pack/python/python.py#L23), [188-202](../../../src/hscaffold/extension/pack/python/python.py#L188) | +18 | −0 |
| [`src/hscaffold/model/README.md`](../../../src/hscaffold/model/README.md) | Modified | [551](../../../src/hscaffold/model/README.md#L551), [621-639](../../../src/hscaffold/model/README.md#L621), [771-805](../../../src/hscaffold/model/README.md#L771), [988](../../../src/hscaffold/model/README.md#L988), [995](../../../src/hscaffold/model/README.md#L995) | +57 | −2 |
| [`src/hscaffold/model/extension/pack/code/model/__init__.py`](../../../src/hscaffold/model/extension/pack/code/model/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/pack/code/model/enums.py`](../../../src/hscaffold/model/extension/pack/code/model/enums.py) | Added | [1-17](../../../src/hscaffold/model/extension/pack/code/model/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/model/extension/pack/code/model/exception/__init__.py`](../../../src/hscaffold/model/extension/pack/code/model/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/extension/pack/code/model/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/extension/pack/code/model/exception/code_model_exceptions.py`](../../../src/hscaffold/model/extension/pack/code/model/exception/code_model_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/extension/pack/code/model/exception/code_model_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/extension/pack/code/model/model.py`](../../../src/hscaffold/model/extension/pack/code/model/model.py) | Added | [1-148](../../../src/hscaffold/model/extension/pack/code/model/model.py#L1) | +148 | −0 |
| [`src/hscaffold/model/module/spec/data/__init__.py`](../../../src/hscaffold/model/module/spec/data/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/data/model/README.md`](../../../src/hscaffold/model/module/spec/data/model/README.md) | Added | [1-143](../../../src/hscaffold/model/module/spec/data/model/README.md#L1) | +143 | −0 |
| [`src/hscaffold/model/module/spec/data/model/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/data/model/draft/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/draft/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/data/model/draft/draft.py`](../../../src/hscaffold/model/module/spec/data/model/draft/draft.py) | Added | [1-93](../../../src/hscaffold/model/module/spec/data/model/draft/draft.py#L1) | +93 | −0 |
| [`src/hscaffold/model/module/spec/data/model/draft/exception/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/draft/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/spec/data/model/draft/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/spec/data/model/draft/exception/data_model_draft_exceptions.py`](../../../src/hscaffold/model/module/spec/data/model/draft/exception/data_model_draft_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/spec/data/model/draft/exception/data_model_draft_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/spec/data/model/entity/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/entity/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/data/model/entity/entity.py`](../../../src/hscaffold/model/module/spec/data/model/entity/entity.py) | Added | [1-238](../../../src/hscaffold/model/module/spec/data/model/entity/entity.py#L1) | +238 | −0 |
| [`src/hscaffold/model/module/spec/data/model/entity/exception/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/entity/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/module/spec/data/model/entity/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/module/spec/data/model/entity/exception/data_entity_exceptions.py`](../../../src/hscaffold/model/module/spec/data/model/entity/exception/data_entity_exceptions.py) | Added | [1-39](../../../src/hscaffold/model/module/spec/data/model/entity/exception/data_entity_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/model/module/spec/data/model/enums.py`](../../../src/hscaffold/model/module/spec/data/model/enums.py) | Added | [1-36](../../../src/hscaffold/model/module/spec/data/model/enums.py#L1) | +36 | −0 |
| [`src/hscaffold/model/module/spec/data/model/field/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/field/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/data/model/field/exception/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/field/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/spec/data/model/field/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/spec/data/model/field/exception/data_field_exceptions.py`](../../../src/hscaffold/model/module/spec/data/model/field/exception/data_field_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/spec/data/model/field/exception/data_field_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/data/model/field/field.py`](../../../src/hscaffold/model/module/spec/data/model/field/field.py) | Added | [1-118](../../../src/hscaffold/model/module/spec/data/model/field/field.py#L1) | +118 | −0 |
| [`src/hscaffold/model/module/spec/data/model/relation/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/relation/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/data/model/relation/exception/__init__.py`](../../../src/hscaffold/model/module/spec/data/model/relation/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/spec/data/model/relation/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/spec/data/model/relation/exception/data_relation_exceptions.py`](../../../src/hscaffold/model/module/spec/data/model/relation/exception/data_relation_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/spec/data/model/relation/exception/data_relation_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/spec/data/model/relation/relation.py`](../../../src/hscaffold/model/module/spec/data/model/relation/relation.py) | Added | [1-77](../../../src/hscaffold/model/module/spec/data/model/relation/relation.py#L1) | +77 | −0 |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) | Modified | [760-766](../../../src/hscaffold/module/setup/README.md#L760) | +7 | −0 |
| [`src/hscaffold/module/setup/interview/mode/resume/resume.py`](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py) | Modified | [24](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L24), [40](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L40), [64-66](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L64), [140-152](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L140), [167](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L167), [170](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L170), [229](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L229) | +21 | −1 |
| [`src/hscaffold/module/spec/data/__init__.py`](../../../src/hscaffold/module/spec/data/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/README.md`](../../../src/hscaffold/module/spec/data/model/README.md) | Added | [1-140](../../../src/hscaffold/module/spec/data/model/README.md#L1) | +140 | −0 |
| [`src/hscaffold/module/spec/data/model/__init__.py`](../../../src/hscaffold/module/spec/data/model/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/agent/__init__.py`](../../../src/hscaffold/module/spec/data/model/agent/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/agent/agent.py`](../../../src/hscaffold/module/spec/data/model/agent/agent.py) | Added | [1-50](../../../src/hscaffold/module/spec/data/model/agent/agent.py#L1) | +50 | −0 |
| [`src/hscaffold/module/spec/data/model/agent/headless/__init__.py`](../../../src/hscaffold/module/spec/data/model/agent/headless/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/agent/headless/headless.py`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py) | Added | [1-232](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py#L1) | +232 | −0 |
| [`src/hscaffold/module/spec/data/model/check/__init__.py`](../../../src/hscaffold/module/spec/data/model/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/check/check.py`](../../../src/hscaffold/module/spec/data/model/check/check.py) | Added | [1-249](../../../src/hscaffold/module/spec/data/model/check/check.py#L1) | +249 | −0 |
| [`src/hscaffold/module/spec/data/model/code/__init__.py`](../../../src/hscaffold/module/spec/data/model/code/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/code/code.py`](../../../src/hscaffold/module/spec/data/model/code/code.py) | Added | [1-85](../../../src/hscaffold/module/spec/data/model/code/code.py#L1) | +85 | −0 |
| [`src/hscaffold/module/spec/data/model/draft/__init__.py`](../../../src/hscaffold/module/spec/data/model/draft/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/draft/draft.py`](../../../src/hscaffold/module/spec/data/model/draft/draft.py) | Added | [1-95](../../../src/hscaffold/module/spec/data/model/draft/draft.py#L1) | +95 | −0 |
| [`src/hscaffold/module/spec/data/model/exception/__init__.py`](../../../src/hscaffold/module/spec/data/model/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/module/spec/data/model/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/module/spec/data/model/exception/data_model_errors.py`](../../../src/hscaffold/module/spec/data/model/exception/data_model_errors.py) | Added | [1-48](../../../src/hscaffold/module/spec/data/model/exception/data_model_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/module/spec/data/model/gate/__init__.py`](../../../src/hscaffold/module/spec/data/model/gate/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/gate/gate.py`](../../../src/hscaffold/module/spec/data/model/gate/gate.py) | Added | [1-238](../../../src/hscaffold/module/spec/data/model/gate/gate.py#L1) | +238 | −0 |
| [`src/hscaffold/module/spec/data/model/model.py`](../../../src/hscaffold/module/spec/data/model/model.py) | Added | [1-231](../../../src/hscaffold/module/spec/data/model/model.py#L1) | +231 | −0 |
| [`src/hscaffold/module/spec/data/model/page/__init__.py`](../../../src/hscaffold/module/spec/data/model/page/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/page/page.py`](../../../src/hscaffold/module/spec/data/model/page/page.py) | Added | [1-210](../../../src/hscaffold/module/spec/data/model/page/page.py#L1) | +210 | −0 |
| [`src/hscaffold/module/spec/data/model/record/__init__.py`](../../../src/hscaffold/module/spec/data/model/record/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/record/record.py`](../../../src/hscaffold/module/spec/data/model/record/record.py) | Added | [1-170](../../../src/hscaffold/module/spec/data/model/record/record.py#L1) | +170 | −0 |
| [`src/hscaffold/module/spec/data/model/review/__init__.py`](../../../src/hscaffold/module/spec/data/model/review/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/review/review.py`](../../../src/hscaffold/module/spec/data/model/review/review.py) | Added | [1-143](../../../src/hscaffold/module/spec/data/model/review/review.py#L1) | +143 | −0 |
| [`src/hscaffold/module/spec/data/model/selection/__init__.py`](../../../src/hscaffold/module/spec/data/model/selection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/selection/selection.py`](../../../src/hscaffold/module/spec/data/model/selection/selection.py) | Added | [1-75](../../../src/hscaffold/module/spec/data/model/selection/selection.py#L1) | +75 | −0 |
| [`src/hscaffold/module/spec/data/model/table/__init__.py`](../../../src/hscaffold/module/spec/data/model/table/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/data/model/table/table.py`](../../../src/hscaffold/module/spec/data/model/table/table.py) | Added | [1-164](../../../src/hscaffold/module/spec/data/model/table/table.py#L1) | +164 | −0 |
| [`tests/extension/pack/python/code/migration/test_migration.py`](../../../tests/extension/pack/python/code/migration/test_migration.py) | Added | [1-45](../../../tests/extension/pack/python/code/migration/test_migration.py#L1) | +45 | −0 |
| [`tests/extension/pack/python/code/model/test_model.py`](../../../tests/extension/pack/python/code/model/test_model.py) | Added | [1-80](../../../tests/extension/pack/python/code/model/test_model.py#L1) | +80 | −0 |
| [`tests/extension/pack/python/code/test_models.py`](../../../tests/extension/pack/python/code/test_models.py) | Added | [1-24](../../../tests/extension/pack/python/code/test_models.py#L1) | +24 | −0 |
| [`tests/extension/pack/test_optional_operation.py`](../../../tests/extension/pack/test_optional_operation.py) | Modified | [13](../../../tests/extension/pack/test_optional_operation.py#L13), [22](../../../tests/extension/pack/test_optional_operation.py#L22), [107-114](../../../tests/extension/pack/test_optional_operation.py#L107) | +10 | −1 |
| [`tests/model/extension/pack/code/model/test_enums.py`](../../../tests/model/extension/pack/code/model/test_enums.py) | Added | [1-28](../../../tests/model/extension/pack/code/model/test_enums.py#L1) | +28 | −0 |
| [`tests/model/extension/pack/code/model/test_model.py`](../../../tests/model/extension/pack/code/model/test_model.py) | Added | [1-126](../../../tests/model/extension/pack/code/model/test_model.py#L1) | +126 | −0 |
| [`tests/model/module/spec/data/model/draft/test_draft.py`](../../../tests/model/module/spec/data/model/draft/test_draft.py) | Added | [1-83](../../../tests/model/module/spec/data/model/draft/test_draft.py#L1) | +83 | −0 |
| [`tests/model/module/spec/data/model/entity/test_entity.py`](../../../tests/model/module/spec/data/model/entity/test_entity.py) | Added | [1-176](../../../tests/model/module/spec/data/model/entity/test_entity.py#L1) | +176 | −0 |
| [`tests/model/module/spec/data/model/field/test_field.py`](../../../tests/model/module/spec/data/model/field/test_field.py) | Added | [1-99](../../../tests/model/module/spec/data/model/field/test_field.py#L1) | +99 | −0 |
| [`tests/model/module/spec/data/model/relation/test_relation.py`](../../../tests/model/module/spec/data/model/relation/test_relation.py) | Added | [1-78](../../../tests/model/module/spec/data/model/relation/test_relation.py#L1) | +78 | −0 |
| [`tests/model/module/spec/data/model/test_enums.py`](../../../tests/model/module/spec/data/model/test_enums.py) | Added | [1-43](../../../tests/model/module/spec/data/model/test_enums.py#L1) | +43 | −0 |
| [`tests/module/setup/interview/mode/resume/test_resume.py`](../../../tests/module/setup/interview/mode/resume/test_resume.py) | Modified | [5](../../../tests/module/setup/interview/mode/resume/test_resume.py#L5), [26](../../../tests/module/setup/interview/mode/resume/test_resume.py#L26), [298-369](../../../tests/module/setup/interview/mode/resume/test_resume.py#L298) | +74 | −1 |
| [`tests/module/spec/data/model/agent/headless/test_headless.py`](../../../tests/module/spec/data/model/agent/headless/test_headless.py) | Added | [1-169](../../../tests/module/spec/data/model/agent/headless/test_headless.py#L1) | +169 | −0 |
| [`tests/module/spec/data/model/check/helpers.py`](../../../tests/module/spec/data/model/check/helpers.py) | Added | [1-151](../../../tests/module/spec/data/model/check/helpers.py#L1) | +151 | −0 |
| [`tests/module/spec/data/model/check/test_check.py`](../../../tests/module/spec/data/model/check/test_check.py) | Added | [1-174](../../../tests/module/spec/data/model/check/test_check.py#L1) | +174 | −0 |
| [`tests/module/spec/data/model/check/test_exit.py`](../../../tests/module/spec/data/model/check/test_exit.py) | Added | [1-86](../../../tests/module/spec/data/model/check/test_exit.py#L1) | +86 | −0 |
| [`tests/module/spec/data/model/code/test_code.py`](../../../tests/module/spec/data/model/code/test_code.py) | Added | [1-97](../../../tests/module/spec/data/model/code/test_code.py#L1) | +97 | −0 |
| [`tests/module/spec/data/model/conftest.py`](../../../tests/module/spec/data/model/conftest.py) | Added | [1-13](../../../tests/module/spec/data/model/conftest.py#L1) | +13 | −0 |
| [`tests/module/spec/data/model/draft/helpers.py`](../../../tests/module/spec/data/model/draft/helpers.py) | Added | [1-163](../../../tests/module/spec/data/model/draft/helpers.py#L1) | +163 | −0 |
| [`tests/module/spec/data/model/draft/stand_in_agent.py`](../../../tests/module/spec/data/model/draft/stand_in_agent.py) | Added | [1-48](../../../tests/module/spec/data/model/draft/stand_in_agent.py#L1) | +48 | −0 |
| [`tests/module/spec/data/model/draft/test_draft.py`](../../../tests/module/spec/data/model/draft/test_draft.py) | Added | [1-110](../../../tests/module/spec/data/model/draft/test_draft.py#L1) | +110 | −0 |
| [`tests/module/spec/data/model/exception/test_data_model_errors.py`](../../../tests/module/spec/data/model/exception/test_data_model_errors.py) | Added | [1-52](../../../tests/module/spec/data/model/exception/test_data_model_errors.py#L1) | +52 | −0 |
| [`tests/module/spec/data/model/gate/helpers.py`](../../../tests/module/spec/data/model/gate/helpers.py) | Added | [1-73](../../../tests/module/spec/data/model/gate/helpers.py#L1) | +73 | −0 |
| [`tests/module/spec/data/model/gate/test_gate.py`](../../../tests/module/spec/data/model/gate/test_gate.py) | Added | [1-202](../../../tests/module/spec/data/model/gate/test_gate.py#L1) | +202 | −0 |
| [`tests/module/spec/data/model/helpers.py`](../../../tests/module/spec/data/model/helpers.py) | Added | [1-299](../../../tests/module/spec/data/model/helpers.py#L1) | +299 | −0 |
| [`tests/module/spec/data/model/page/conftest.py`](../../../tests/module/spec/data/model/page/conftest.py) | Added | [1-38](../../../tests/module/spec/data/model/page/conftest.py#L1) | +38 | −0 |
| [`tests/module/spec/data/model/page/test_page.py`](../../../tests/module/spec/data/model/page/test_page.py) | Added | [1-123](../../../tests/module/spec/data/model/page/test_page.py#L1) | +123 | −0 |
| [`tests/module/spec/data/model/record/test_record.py`](../../../tests/module/spec/data/model/record/test_record.py) | Added | [1-120](../../../tests/module/spec/data/model/record/test_record.py#L1) | +120 | −0 |
| [`tests/module/spec/data/model/review/test_review.py`](../../../tests/module/spec/data/model/review/test_review.py) | Added | [1-130](../../../tests/module/spec/data/model/review/test_review.py#L1) | +130 | −0 |
| [`tests/module/spec/data/model/selection/test_selection.py`](../../../tests/module/spec/data/model/selection/test_selection.py) | Added | [1-75](../../../tests/module/spec/data/model/selection/test_selection.py#L1) | +75 | −0 |
| [`tests/module/spec/data/model/stand_in_agent.py`](../../../tests/module/spec/data/model/stand_in_agent.py) | Added | [1-72](../../../tests/module/spec/data/model/stand_in_agent.py#L1) | +72 | −0 |
| [`tests/module/spec/data/model/table/test_table.py`](../../../tests/module/spec/data/model/table/test_table.py) | Added | [1-116](../../../tests/module/spec/data/model/table/test_table.py#L1) | +116 | −0 |
| [`tests/module/spec/data/model/test_model.py`](../../../tests/module/spec/data/model/test_model.py) | Added | [1-271](../../../tests/module/spec/data/model/test_model.py#L1) | +271 | −0 |
| **98 files** | | | **+7108** | **−7** |
<!-- /changes -->

- [`src/hscaffold/model/module/spec/data/model/draft/draft.py`](../../../src/hscaffold/model/module/spec/data/model/draft/draft.py), [`src/hscaffold/model/module/spec/data/model/entity/entity.py`](../../../src/hscaffold/model/module/spec/data/model/entity/entity.py), [`src/hscaffold/model/module/spec/data/model/field/field.py`](../../../src/hscaffold/model/module/spec/data/model/field/field.py), [`src/hscaffold/model/module/spec/data/model/relation/relation.py`](../../../src/hscaffold/model/module/spec/data/model/relation/relation.py) and [`src/hscaffold/model/module/spec/data/model/enums.py`](../../../src/hscaffold/model/module/spec/data/model/enums.py): the frozen draft models, with unique field names ([`src/hscaffold/model/module/spec/data/model/entity/entity.py:203`](../../../src/hscaffold/model/module/spec/data/model/entity/entity.py#L203)) and unique entity names ([`src/hscaffold/model/module/spec/data/model/draft/draft.py:58`](../../../src/hscaffold/model/module/spec/data/model/draft/draft.py#L58)), the review verdicts and the gate states. Each model has its exceptions beside it.
- [`src/hscaffold/model/extension/pack/code/model/model.py:20`](../../../src/hscaffold/model/extension/pack/code/model/model.py#L20) and [`src/hscaffold/model/extension/pack/code/model/enums.py:8`](../../../src/hscaffold/model/extension/pack/code/model/enums.py#L8): `CodeModel`, what a pack returns for a model or a migration.
- [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py), lines [`107-121`](../../../src/hscaffold/extension/pack/pack.py#L107-L121): the optional `code_models`, which returns an empty list.
- [`src/hscaffold/extension/pack/python/python.py`](../../../src/hscaffold/extension/pack/python/python.py), lines [`188-201`](../../../src/hscaffold/extension/pack/python/python.py#L188-L201), with the two readers [`src/hscaffold/extension/pack/python/code/model/model.py`](../../../src/hscaffold/extension/pack/python/code/model/model.py) and [`src/hscaffold/extension/pack/python/code/migration/migration.py`](../../../src/hscaffold/extension/pack/python/code/migration/migration.py).
- [`src/hscaffold/module/spec/data/model/gate/gate.py`](../../../src/hscaffold/module/spec/data/model/gate/gate.py) and [`src/hscaffold/module/spec/data/model/exception/data_model_errors.py`](../../../src/hscaffold/module/spec/data/model/exception/data_model_errors.py): the gate and the error family.
- [`src/hscaffold/module/setup/interview/mode/resume/resume.py`](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py), lines [`140-171`](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L140-L171): held storage topics are skipped and named.
- [`src/hscaffold/module/spec/data/model/agent/agent.py`](../../../src/hscaffold/module/spec/data/model/agent/agent.py), [`src/hscaffold/module/spec/data/model/agent/headless/headless.py`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py), [`src/hscaffold/module/spec/data/model/draft/draft.py`](../../../src/hscaffold/module/spec/data/model/draft/draft.py) and [`src/hscaffold/module/spec/data/model/record/record.py`](../../../src/hscaffold/module/spec/data/model/record/record.py): the agent contract, the headless agent, the drafting and the TT-35 answers.
- [`src/hscaffold/module/spec/data/model/review/review.py`](../../../src/hscaffold/module/spec/data/model/review/review.py), [`src/hscaffold/module/spec/data/model/page/page.py`](../../../src/hscaffold/module/spec/data/model/page/page.py) and [`src/hscaffold/module/spec/data/model/model.py`](../../../src/hscaffold/module/spec/data/model/model.py): the review, the pages and the flow.
- [`src/hscaffold/module/spec/data/model/check/check.py`](../../../src/hscaffold/module/spec/data/model/check/check.py), [`src/hscaffold/module/spec/data/model/table/table.py`](../../../src/hscaffold/module/spec/data/model/table/table.py), [`src/hscaffold/module/spec/data/model/code/code.py`](../../../src/hscaffold/module/spec/data/model/code/code.py) and [`src/hscaffold/module/spec/data/model/selection/selection.py`](../../../src/hscaffold/module/spec/data/model/selection/selection.py): the check, the table reader, the code walk and the page choice.
- READMEs and the interface page: [`src/hscaffold/module/spec/data/model/README.md`](../../../src/hscaffold/module/spec/data/model/README.md) and [`src/hscaffold/model/module/spec/data/model/README.md`](../../../src/hscaffold/model/module/spec/data/model/README.md) are new; [`src/hscaffold/extension/pack/README.md`](../../../src/hscaffold/extension/pack/README.md), [`src/hscaffold/extension/pack/python/README.md`](../../../src/hscaffold/extension/pack/python/README.md), [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md), [`src/hscaffold/model/README.md`](../../../src/hscaffold/model/README.md) and [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md) describe the new operation, models and gate.
- Tests: [`tests/module/spec/data/model/test_model.py`](../../../tests/module/spec/data/model/test_model.py) for the whole flow, the folders beside it for each step, [`tests/model/module/spec/data/model/test_enums.py`](../../../tests/model/module/spec/data/model/test_enums.py) and its neighbours for the models, [`tests/extension/pack/python/code/test_models.py`](../../../tests/extension/pack/python/code/test_models.py) for the readers, with additions to [`tests/extension/pack/test_optional_operation.py`](../../../tests/extension/pack/test_optional_operation.py) and [`tests/module/setup/interview/mode/resume/test_resume.py`](../../../tests/module/setup/interview/mode/resume/test_resume.py).

## 🧪 How to test it

```bash
uv run pytest tests/model/module/spec/data/model tests/model/extension/pack/code/model -n 2
uv run pytest tests/module/spec/data/model -n 2
uv run pytest tests/extension/pack tests/module/setup/interview/mode/resume -n 2
uv run pytest tests/convention -n 2
```

The first runs the models, the second the gate, drafting, review, pages, flow and check with stand-in agents, the third the pack operation and the resume order, and the last the conventions.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): passed.
- [pytest](tests-evidences/pytest.txt): 32396 passed, 58 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 4937 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 91 files already formatted.
- [Merge onto develop](tests-evidences/onto-develop.txt): the code checks ran on the ticket's changes merged onto `origin/develop`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Planner facts](tests-evidences/planner-facts.md): the interfaces the planner read.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/spec/data/model/review/review.py`](../../../src/hscaffold/module/spec/data/model/review/review.py), [`src/hscaffold/module/spec/data/model/model.py`](../../../src/hscaffold/module/spec/data/model/model.py), [`src/hscaffold/module/spec/data/model/agent/headless/headless.py`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py), [`tests/module/spec/data/model/test_model.py`](../../../tests/module/spec/data/model/test_model.py), [`tests/module/spec/data/model/review/test_review.py`](../../../tests/module/spec/data/model/review/test_review.py) | The change verdict does not record what the person wants changed. The redraft sends the changed entities as `given`, and the brief for `given` (`CHECK_ASK`) tells the agent to keep its entities as they are, so a change shows the same entity again and a second change rejects it. The approved plan pins this (K12 and K13 briefs), so fixing it needs a plan change the person approves: record the change text and send it with a redraft brief that is not `CHECK_ASK`. Owners: K12, K13. |
| [`src/hscaffold/module/spec/data/model/gate/gate.py`](../../../src/hscaffold/module/spec/data/model/gate/gate.py), [`src/hscaffold/module/spec/data/model/model.py`](../../../src/hscaffold/module/spec/data/model/model.py), [`tests/module/spec/data/model/gate/test_gate.py`](../../../tests/module/spec/data/model/gate/test_gate.py) | A record that has TT-34 but no TT-35 is stuck: `lift` returns the record unchanged, `state` stays `WAITING` and resume keeps holding TT-34, yet the flow prints "Storage is asked now". Treat a record with no gate topic as not held, or keep the lift elsewhere. Owner: K10. |
| [`src/hscaffold/module/spec/data/model/code/code.py`](../../../src/hscaffold/module/spec/data/model/code/code.py), [`tests/module/spec/data/model/code/test_code.py`](../../../tests/module/spec/data/model/code/test_code.py) | The walk covers every folder that is not hidden or skipped, including `venv/`, `build/`, `dist/` and vendored code, so third-party models can raise questions; each file is also read once per pack. Limit the walk to tracked or not-ignored files and read each file once. Owner: K14. |
| [`src/hscaffold/module/spec/data/model/table/table.py`](../../../src/hscaffold/module/spec/data/model/table/table.py), [`tests/module/spec/data/model/table/test_table.py`](../../../tests/module/spec/data/model/table/test_table.py) | The pages escape a pipe in a cell, but `_cells` splits on every pipe, so a type such as `Union[a\|b]` is read as the wrong columns. Split only on pipes that are not escaped. Owner: K14. |
| [`src/hscaffold/module/spec/data/model/gate/gate.py`](../../../src/hscaffold/module/spec/data/model/gate/gate.py), [`src/hscaffold/module/spec/data/model/record/record.py`](../../../src/hscaffold/module/spec/data/model/record/record.py) | `_next_number` and the TT-35 topic rebuild are copied in `StorageGate` and `DataModelRecord`. Move them to one shared helper. Owners: K10, K11. |
| [`src/hscaffold/module/setup/interview/mode/resume/resume.py`](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py) | `STORAGE_WAITING` says what the storage topics wait for but not how to lift the gate, and the `next_topic` docstring does not mention that held topics are skipped. Owner: K10. |
| [`src/hscaffold/model/module/spec/data/model/enums.py`](../../../src/hscaffold/model/module/spec/data/model/enums.py), [`src/hscaffold/module/spec/data/model/README.md`](../../../src/hscaffold/module/spec/data/model/README.md) | The `NOT_APPLICABLE` docstring says the project stores nothing, which is not the rule. The README repeats "D47, D47". It also says the draft "is read by" `draft/draft.py`, where `DataModelDrafting` drafts and does not read. Owners: K08, K15. |
