from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.record.exception import SEBoardRecordInvalidKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.exception import (
    SEBoardRegisterDuplicateItem,
    SEBoardRegisterInvalidItems,
    SEBoardRegisterInvalidUrl,
    SEBoardRegisterItemWithoutToolId,
    SEInvalidBoardRegisterException,
)
from hscaffold.model.module.board.register.register import BoardRegister

PHASE = {"roadmap-id": "P6", "kind": "phase", "title": "Phase 6", "tool-id": "I_P6"}
TICKET = {"roadmap-id": "T6.01", "kind": "ticket", "title": "Ticket", "tool-id": "I_T601", "parent": "E6.1"}
EPIC = {"roadmap-id": "E6.1", "kind": "epic", "title": "Epic", "tool-id": "I_E61", "parent": "P6"}


class TestBoardRegister:
    def test_defaults(self) -> None:
        register = BoardRegister()
        assert register.url is None
        assert register.items == []

    def test_full_valid_construction(self) -> None:
        register = BoardRegister.model_validate({"url": " https://example.org/board ", "items": [PHASE, TICKET]})
        assert register.url == "https://example.org/board"
        assert [item.roadmap_id for item in register.items] == ["P6", "T6.01"]
        assert all(isinstance(item, BoardRecord) for item in register.items)

    def test_the_items_may_be_records(self) -> None:
        record = BoardRecord.model_validate(PHASE)
        assert BoardRegister(items=[record]).items == [record]

    @pytest.mark.parametrize(("field", "default"), [("url", None), ("items", [])])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        assert getattr(BoardRegister.model_validate({field: None}), field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("url", "", SEBoardRegisterInvalidUrl),
            ("url", "  ", SEBoardRegisterInvalidUrl),
            ("url", 3, SEBoardRegisterInvalidUrl),
            ("url", True, SEBoardRegisterInvalidUrl),
            ("items", "P6", SEBoardRegisterInvalidItems),
            ("items", 3, SEBoardRegisterInvalidItems),
            ("items", [3], SEBoardRegisterInvalidItems),
            ("items", ["P6"], SEBoardRegisterInvalidItems),
            ("items", [{**PHASE, "kind": "sprint"}], SEBoardRecordInvalidKind),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            BoardRegister.model_validate({field: value})
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidBoardRegisterException, ValidationError)):
            BoardRegister.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        register = BoardRegister.model_validate({"url": "https://example.org/board", "items": [PHASE, TICKET]})
        dumped = register.model_dump(mode="json", by_alias=True)
        assert list(dumped) == ["url", "items"]
        assert dumped["items"][1]["roadmap-id"] == "T6.01"
        assert dumped["items"][1]["tool-id"] == "I_T601"
        assert dumped["items"][1]["blocked-by"] == []
        assert BoardRegister.model_validate(dumped) == register
        assert BoardRegister.model_validate_json(register.model_dump_json(by_alias=True)) == register

    def test_a_duplicate_roadmap_id_is_refused(self) -> None:
        with pytest.raises(SEBoardRegisterDuplicateItem):
            BoardRegister.model_validate({"items": [PHASE, PHASE]})

    def test_an_item_without_tool_id_is_refused(self) -> None:
        item = {key: value for key, value in PHASE.items() if key != "tool-id"}
        with pytest.raises(SEBoardRegisterItemWithoutToolId):
            BoardRegister.model_validate({"items": [item]})

    def test_find_returns_the_item_or_none(self) -> None:
        register = BoardRegister.model_validate({"items": [PHASE, TICKET]})
        found = register.find("T6.01")
        assert found is not None
        assert found.title == "Ticket"
        assert register.find("T9.99") is None

    def test_added_returns_a_new_register_and_leaves_the_original_unchanged(self) -> None:
        original = BoardRegister.model_validate({"items": [PHASE]})
        grown = original.added(BoardRecord.model_validate(TICKET))
        assert grown is not original
        assert [item.roadmap_id for item in grown.items] == ["P6", "T6.01"]
        assert [item.roadmap_id for item in original.items] == ["P6"]

    def test_added_refuses_a_duplicate_roadmap_id(self) -> None:
        register = BoardRegister.model_validate({"items": [PHASE]})
        with pytest.raises(SEBoardRegisterDuplicateItem):
            register.added(BoardRecord.model_validate(PHASE))

    def test_added_refuses_an_item_without_tool_id(self) -> None:
        register = BoardRegister()
        with pytest.raises(SEBoardRegisterItemWithoutToolId):
            register.added(BoardRecord.model_validate({**PHASE, "tool-id": None}))

    def test_located_returns_a_new_register_and_leaves_the_original_unchanged(self) -> None:
        original = BoardRegister.model_validate({"url": "https://example.org/old", "items": [PHASE]})
        moved = original.located("https://example.org/new")
        assert moved is not original
        assert moved.url == "https://example.org/new"
        assert moved.items == original.items
        assert original.url == "https://example.org/old"

    def test_located_with_none_clears_the_url(self) -> None:
        assert BoardRegister(url="https://example.org/old").located(None).url is None

    def test_located_refuses_an_empty_url(self) -> None:
        with pytest.raises(SEBoardRegisterInvalidUrl):
            BoardRegister().located("")

    def test_replaced_swaps_the_item_at_the_same_position_and_keeps_the_url(self) -> None:
        original = BoardRegister.model_validate({"url": "https://example.org/board", "items": [PHASE, TICKET, EPIC]})
        renamed = BoardRecord.model_validate({**TICKET, "title": "Renamed"})
        replaced = original.replaced(renamed)
        assert [item.roadmap_id for item in replaced.items] == ["P6", "T6.01", "E6.1"]
        assert replaced.items[1] == renamed
        assert replaced.items[0] == original.items[0]
        assert replaced.items[2] == original.items[2]
        assert replaced.url == "https://example.org/board"

    def test_replaced_with_an_unknown_roadmap_id_gives_an_equal_register(self) -> None:
        original = BoardRegister.model_validate({"url": "https://example.org/board", "items": [PHASE]})
        assert original.replaced(BoardRecord.model_validate(TICKET)) == original

    def test_replaced_leaves_the_original_unchanged(self) -> None:
        original = BoardRegister.model_validate({"items": [PHASE, TICKET]})
        replaced = original.replaced(BoardRecord.model_validate({**TICKET, "title": "Renamed"}))
        assert replaced is not original
        assert original.items[1].title == "Ticket"

    def test_replaced_refuses_an_item_without_tool_id(self) -> None:
        register = BoardRegister.model_validate({"items": [PHASE]})
        with pytest.raises(SEBoardRegisterItemWithoutToolId):
            register.replaced(BoardRecord.model_validate({**PHASE, "tool-id": None}))

    def test_the_model_is_frozen(self) -> None:
        register = BoardRegister()
        with pytest.raises(ValidationError):
            register.url = "https://example.org"  # type: ignore[misc]
