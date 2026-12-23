# 🎫 T6.01: Board created from the roadmap

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold board create` reads the phases, epics and tickets of the roadmap and creates one board item for each on the project-management tool, linked as parent and child and as blocked by.
- It records every created item in a tracked file, `.hscaffold/board.json`, so a second run creates nothing twice and a run that failed midway resumes where it stopped.
- With `project-management.tool: none` it creates nothing, says the roadmap stays in files and exits zero. With `--dry-run` it only prints how many items it would create.
- A missing roadmap, a malformed one, a refused credential and a tool that fails each give their own error with an action to take.

## 🏗️ How it works

1. **Command:** `board create` is registered in the `board` group by [`src/hscaffold/command/board/board.py:65`](../../../src/hscaffold/command/board/board.py#L65). [`CreateCommand.create`](../../../src/hscaffold/command/board/create.py#L59) holds no logic: it builds `BoardCreation` for the project root with the `--dry-run` flag and calls `create()` ([`create.py:70-72`](../../../src/hscaffold/command/board/create.py#L70-L72)).
2. **Configuration:** [`BoardCreation.create`](../../../src/hscaffold/module/board/board/creation/creation.py#L231) reads `harness.yaml`, and on `match` of the tool `none` prints the no-tool line and returns success ([`creation.py:248-252`](../../../src/hscaffold/module/board/board/creation/creation.py#L248-L252)).
3. **Access:** the adapter is looked up and `check_access` runs. A refused credential raises `SEBoardCreationToolRefused` with the action to set it ([`creation.py:260-266`](../../../src/hscaffold/module/board/board/creation/creation.py#L260-L266)); another tool error goes through `_fail` ([`creation.py:104`](../../../src/hscaffold/module/board/board/creation/creation.py#L104)), which logs and raises `SEBoardCreationToolFailed`.
4. **Outline:** [`BoardOutline.records`](../../../src/hscaffold/module/board/board/outline/outline.py#L181) checks that the phases folder holds a page ([`outline.py:54`](../../../src/hscaffold/module/board/board/outline/outline.py#L54)), reads the ticket rows ([`outline.py:69`](../../../src/hscaffold/module/board/board/outline/outline.py#L69)), lists every fault at once ([`outline.py:87`](../../../src/hscaffold/module/board/board/outline/outline.py#L87)) and builds the records, phases by number, then epics, then tickets ([`outline.py:133`](../../../src/hscaffold/module/board/board/outline/outline.py#L133)).
5. **Register:** [`BoardFile.read`](../../../src/hscaffold/module/board/board/file/file.py#L52) gives the register of items already created, empty when the file is missing, and refuses an invalid file with `SEBoardCreationFileInvalid`. The missing records are those the register does not `find` ([`creation.py:268-271`](../../../src/hscaffold/module/board/board/creation/creation.py#L268-L271)).
6. **Dry run:** with `--dry-run` the run prints the counts per kind through `_preview` and stops before any write ([`creation.py:272-274`](../../../src/hscaffold/module/board/board/creation/creation.py#L272-L274)).
7. **Create:** `ensure_project` runs ([`creation.py:276`](../../../src/hscaffold/module/board/board/creation/creation.py#L276)), then [`_create`](../../../src/hscaffold/module/board/board/creation/creation.py#L185) runs for each missing record. It creates the item, ensures the phase milestone when the tool has milestones, links the item to its parent, links it to the blockers already registered, and links every registered ticket that waits on it ([`creation.py:200-218`](../../../src/hscaffold/module/board/board/creation/creation.py#L200-L218)).
8. **Record at once:** the register gains the item with its tool id and address, and `BoardFile.write` saves it after each item ([`creation.py:222-223`](../../../src/hscaffold/module/board/board/creation/creation.py#L222-L223)). A tool failure is returned by `_create` and raised by `_fail`, so the items already created stay on disk.
9. **Address:** `board_url` is asked once, the register is written with it and the counts and the address are printed ([`creation.py:286-293`](../../../src/hscaffold/module/board/board/creation/creation.py#L286-L293)).
10. **Models:** [`BoardRecord`](../../../src/hscaffold/model/module/board/record/record.py#L27) validates each field and, in [`validate_consistency`](../../../src/hscaffold/model/module/board/record/record.py#L252), that the kind, the parent and the blockers agree with the id prefix. [`BoardRegister`](../../../src/hscaffold/model/module/board/register/register.py#L19) checks unique roadmap ids and a tool id on each item ([`register.py:81`](../../../src/hscaffold/model/module/board/register/register.py#L81)), and `added` and `located` build a new validated register ([`register.py:119`](../../../src/hscaffold/model/module/board/register/register.py#L119), [`register.py:130`](../../../src/hscaffold/model/module/board/register/register.py#L130)).

```mermaid
flowchart LR
    C[CreateCommand] --> B[BoardCreation]
    B --> O[BoardOutline]
    B --> F[BoardFile]
    B --> A[Project tool adapter]
    O --> R[Roadmap pages and graph]
    F --> J[.hscaffold/board.json]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [54-55](../../../src/hscaffold/command/README.md#L54), [59](../../../src/hscaffold/command/README.md#L59), [630-634](../../../src/hscaffold/command/README.md#L630), [717](../../../src/hscaffold/command/README.md#L717), [752](../../../src/hscaffold/command/README.md#L752), [754](../../../src/hscaffold/command/README.md#L754), [863-864](../../../src/hscaffold/command/README.md#L863), [984-988](../../../src/hscaffold/command/README.md#L984) | +18 | −2 |
| [`src/hscaffold/command/board/board.py`](../../../src/hscaffold/command/board/board.py) | Modified | [12](../../../src/hscaffold/command/board/board.py#L12), [24](../../../src/hscaffold/command/board/board.py#L24), [41](../../../src/hscaffold/command/board/board.py#L41), [65](../../../src/hscaffold/command/board/board.py#L65) | +4 | −0 |
| [`src/hscaffold/command/board/create.py`](../../../src/hscaffold/command/board/create.py) | Added | [1-72](../../../src/hscaffold/command/board/create.py#L1) | +72 | −0 |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) | Modified | [24-27](../../../src/hscaffold/model/module/board/README.md#L24), [56-57](../../../src/hscaffold/model/module/board/README.md#L56), [67](../../../src/hscaffold/model/module/board/README.md#L67), [79-83](../../../src/hscaffold/model/module/board/README.md#L79), [180-202](../../../src/hscaffold/model/module/board/README.md#L180), [225-230](../../../src/hscaffold/model/module/board/README.md#L225), [248-249](../../../src/hscaffold/model/module/board/README.md#L248), [262](../../../src/hscaffold/model/module/board/README.md#L262) | +44 | −2 |
| [`src/hscaffold/model/module/board/record/__init__.py`](../../../src/hscaffold/model/module/board/record/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/record/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/record/exception/__init__.py`](../../../src/hscaffold/model/module/board/record/exception/__init__.py) | Added | [1-31](../../../src/hscaffold/model/module/board/record/exception/__init__.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/board/record/exception/board_record_exceptions.py`](../../../src/hscaffold/model/module/board/record/exception/board_record_exceptions.py) | Added | [1-52](../../../src/hscaffold/model/module/board/record/exception/board_record_exceptions.py#L1) | +52 | −0 |
| [`src/hscaffold/model/module/board/record/record.py`](../../../src/hscaffold/model/module/board/record/record.py) | Added | [1-278](../../../src/hscaffold/model/module/board/record/record.py#L1) | +278 | −0 |
| [`src/hscaffold/model/module/board/register/__init__.py`](../../../src/hscaffold/model/module/board/register/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/register/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/register/exception/__init__.py`](../../../src/hscaffold/model/module/board/register/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/board/register/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/board/register/exception/board_register_exceptions.py`](../../../src/hscaffold/model/module/board/register/exception/board_register_exceptions.py) | Added | [1-24](../../../src/hscaffold/model/module/board/register/exception/board_register_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/model/module/board/register/register.py`](../../../src/hscaffold/model/module/board/register/register.py) | Added | [1-139](../../../src/hscaffold/model/module/board/register/register.py#L1) | +139 | −0 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [20-24](../../../src/hscaffold/module/board/README.md#L20), [47](../../../src/hscaffold/module/board/README.md#L47), [51](../../../src/hscaffold/module/board/README.md#L51), [61](../../../src/hscaffold/module/board/README.md#L61), [130-133](../../../src/hscaffold/module/board/README.md#L130), [239-256](../../../src/hscaffold/module/board/README.md#L239), [268-300](../../../src/hscaffold/module/board/README.md#L268), [386-390](../../../src/hscaffold/module/board/README.md#L386), [400-401](../../../src/hscaffold/module/board/README.md#L400) | +70 | −8 |
| [`src/hscaffold/module/board/board/__init__.py`](../../../src/hscaffold/module/board/board/__init__.py) | Added | [1](../../../src/hscaffold/module/board/board/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/board/creation/__init__.py`](../../../src/hscaffold/module/board/board/creation/__init__.py) | Added | [1](../../../src/hscaffold/module/board/board/creation/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/board/creation/creation.py`](../../../src/hscaffold/module/board/board/creation/creation.py) | Added | [1-293](../../../src/hscaffold/module/board/board/creation/creation.py#L1) | +293 | −0 |
| [`src/hscaffold/module/board/board/exception/__init__.py`](../../../src/hscaffold/module/board/board/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/module/board/board/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/module/board/board/exception/board_creation_errors.py`](../../../src/hscaffold/module/board/board/exception/board_creation_errors.py) | Added | [1-78](../../../src/hscaffold/module/board/board/exception/board_creation_errors.py#L1) | +78 | −0 |
| [`src/hscaffold/module/board/board/file/__init__.py`](../../../src/hscaffold/module/board/board/file/__init__.py) | Added | [1](../../../src/hscaffold/module/board/board/file/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/board/file/file.py`](../../../src/hscaffold/module/board/board/file/file.py) | Added | [1-98](../../../src/hscaffold/module/board/board/file/file.py#L1) | +98 | −0 |
| [`src/hscaffold/module/board/board/outline/__init__.py`](../../../src/hscaffold/module/board/board/outline/__init__.py) | Added | [1](../../../src/hscaffold/module/board/board/outline/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/board/outline/outline.py`](../../../src/hscaffold/module/board/board/outline/outline.py) | Added | [1-203](../../../src/hscaffold/module/board/board/outline/outline.py#L1) | +203 | −0 |
| [`tests/command/board/test_create.py`](../../../tests/command/board/test_create.py) | Added | [1-41](../../../tests/command/board/test_create.py#L1) | +41 | −0 |
| [`tests/model/module/board/record/test_record.py`](../../../tests/model/module/board/record/test_record.py) | Added | [1-188](../../../tests/model/module/board/record/test_record.py#L1) | +188 | −0 |
| [`tests/model/module/board/register/test_register.py`](../../../tests/model/module/board/register/test_register.py) | Added | [1-128](../../../tests/model/module/board/register/test_register.py#L1) | +128 | −0 |
| [`tests/module/board/board/creation/conftest.py`](../../../tests/module/board/board/creation/conftest.py) | Added | [1-74](../../../tests/module/board/board/creation/conftest.py#L1) | +74 | −0 |
| [`tests/module/board/board/creation/stand_in_tool.py`](../../../tests/module/board/board/creation/stand_in_tool.py) | Added | [1-178](../../../tests/module/board/board/creation/stand_in_tool.py#L1) | +178 | −0 |
| [`tests/module/board/board/creation/test_creation.py`](../../../tests/module/board/board/creation/test_creation.py) | Added | [1-70](../../../tests/module/board/board/creation/test_creation.py#L1) | +70 | −0 |
| [`tests/module/board/board/creation/test_failure.py`](../../../tests/module/board/board/creation/test_failure.py) | Added | [1-88](../../../tests/module/board/board/creation/test_failure.py#L1) | +88 | −0 |
| [`tests/module/board/board/creation/test_option.py`](../../../tests/module/board/board/creation/test_option.py) | Added | [1-45](../../../tests/module/board/board/creation/test_option.py#L1) | +45 | −0 |
| [`tests/module/board/board/creation/test_tracking.py`](../../../tests/module/board/board/creation/test_tracking.py) | Added | [1-61](../../../tests/module/board/board/creation/test_tracking.py#L1) | +61 | −0 |
| [`tests/module/board/board/exception/test_board_creation_errors.py`](../../../tests/module/board/board/exception/test_board_creation_errors.py) | Added | [1-60](../../../tests/module/board/board/exception/test_board_creation_errors.py#L1) | +60 | −0 |
| [`tests/module/board/board/file/test_file.py`](../../../tests/module/board/board/file/test_file.py) | Added | [1-111](../../../tests/module/board/board/file/test_file.py#L1) | +111 | −0 |
| [`tests/module/board/board/outline/test_outline.py`](../../../tests/module/board/board/outline/test_outline.py) | Added | [1-84](../../../tests/module/board/board/outline/test_outline.py#L1) | +84 | −0 |
| [`tests/module/board/board/sample_roadmap.py`](../../../tests/module/board/board/sample_roadmap.py) | Added | [1-115](../../../tests/module/board/board/sample_roadmap.py#L1) | +115 | −0 |
| **35 files** | | | **+2691** | **−12** |
<!-- /changes -->

- [`src/hscaffold/command/board/create.py`](../../../src/hscaffold/command/board/create.py) and [`board.py`](../../../src/hscaffold/command/board/board.py), lines [`65`](../../../src/hscaffold/command/board/board.py#L65): the new `create` command and its registration in the `board` group. It holds no logic, as the command rule says.
- [`src/hscaffold/model/module/board/record/`](../../../src/hscaffold/model/module/board/record/record.py) and [`register/`](../../../src/hscaffold/model/module/board/register/register.py): the board item record (E-F6-01) and the register of created items, each with its exceptions in a grouped file ([`board_record_exceptions.py`](../../../src/hscaffold/model/module/board/record/exception/board_record_exceptions.py), [`board_register_exceptions.py`](../../../src/hscaffold/model/module/board/register/exception/board_register_exceptions.py)).
- [`src/hscaffold/module/board/board/outline/outline.py`](../../../src/hscaffold/module/board/board/outline/outline.py): turns the roadmap into records, with the roadmap errors of [`board_creation_errors.py`](../../../src/hscaffold/module/board/board/exception/board_creation_errors.py).
- [`src/hscaffold/module/board/board/file/file.py`](../../../src/hscaffold/module/board/board/file/file.py): reads and writes `.hscaffold/board.json` with LF line ends and UTF-8, so the bytes are the same on every system.
- [`src/hscaffold/module/board/board/creation/creation.py`](../../../src/hscaffold/module/board/board/creation/creation.py), lines [`185-228`](../../../src/hscaffold/module/board/board/creation/creation.py#L185-L228) and [`231-293`](../../../src/hscaffold/module/board/board/creation/creation.py#L231-L293): the creation flow, resumable and idempotent. The two link loops at [`210-218`](../../../src/hscaffold/module/board/board/creation/creation.py#L210-L218) came from the review fix.
- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md), [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md): the mechanism and the JSON keys of `board.json`.
- Tests: [`tests/model/module/board/`](../../../tests/model/module/board/record/test_record.py) for the models, [`tests/module/board/board/`](../../../tests/module/board/board/sample_roadmap.py) for the outline, the file, the errors and the creation (a sample roadmap and a stand-in tool, [`stand_in_tool.py`](../../../tests/module/board/board/creation/stand_in_tool.py)), and [`tests/command/board/test_create.py`](../../../tests/command/board/test_create.py) for the command.

## 🧪 How to test it

```bash
uv run pytest tests/model/module/board tests/module/board/board tests/command/board/test_create.py -n 2
uv run pytest tests/convention -n 2
```

The first shows the eight acceptance criteria against a stand-in tool; the second that the new files follow the layout rules.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 28356 passed, 30 skipped.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean.
- [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): passing.
- [onto develop](tests-evidences/onto-develop.txt) and [verdict](tests-evidences/verdict.json): every check passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/board/board/creation/creation.py:286`](../../../src/hscaffold/module/board/board/creation/creation.py#L286) | `adapter.board_url()` is called outside any `SEProjectToolError` handling, so a tool failure there does not give the named-call `SEBoardCreationToolFailed` message. Wrap it as `ensure_project` is. |
| [`src/hscaffold/module/board/board/file/file.py:93`](../../../src/hscaffold/module/board/board/file/file.py#L93) | Write `board.json` through a temporary file and `os.replace`, as `ReviewFile` does, so a crash mid-write cannot leave a partial tracked file the next run refuses. |
| [`src/hscaffold/module/board/board/creation/creation.py:248-254`](../../../src/hscaffold/module/board/board/creation/creation.py#L248-L254) | The `match` has only `case _: pass` beside the `NONE` case. A `case _:` arm holding the adapter lookup would read better. |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | This ticket added lines to the command README, which T6.08's plan owns. When T6.08 merges, check that both sets of additions survive. |
| [`tests/module/board/board/creation/test_tracking.py`](../../../tests/module/board/board/creation/test_tracking.py) | The evidence shows a Linux run only. AC8 is covered by in-process byte equality and the LF check. Confirm the CI matrix runs this suite on Windows and macOS. |
| [`src/hscaffold/module/board/README.md:284`](../../../src/hscaffold/module/board/README.md#L284) | Step 6 says a ticket is linked to each ticket that blocks it. Add that when an item is created, the registered tickets that wait on it are linked to it too. The class Notes of `creation.py` already say this. |
