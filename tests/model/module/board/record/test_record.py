from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.exception import (
    SEBoardRecordBlockedByMismatch,
    SEBoardRecordInvalidBlockedBy,
    SEBoardRecordInvalidKind,
    SEBoardRecordInvalidMilestone,
    SEBoardRecordInvalidParent,
    SEBoardRecordInvalidRoadmapId,
    SEBoardRecordInvalidTitle,
    SEBoardRecordInvalidToolId,
    SEBoardRecordInvalidUrl,
    SEBoardRecordKindMismatch,
    SEBoardRecordParentMismatch,
    SEInvalidBoardRecordException,
)
from hscaffold.model.module.board.record.record import BoardRecord

VALID = {"roadmap-id": "T6.01", "kind": "ticket", "title": "The board file"}


class TestBoardRecord:
    def test_defaults(self) -> None:
        record = BoardRecord.model_validate(VALID)
        assert record.roadmap_id == "T6.01"
        assert record.kind == BoardItemKind.TICKET
        assert record.title == "The board file"
        assert record.tool_id is None
        assert record.url is None
        assert record.parent is None
        assert record.blocked_by == []
        assert record.milestone is None
        assert BoardRecord.ROADMAP_ID_PATTERN == r"^(P\d+|E\d+\.\d+|T\d+\.\d{2})$"

    def test_full_valid_construction(self) -> None:
        record = BoardRecord(
            roadmap_id="T6.01",
            kind=BoardItemKind.TICKET,
            title=" The board file ",
            tool_id="I_1",
            url="https://example.org/1",
            parent="E6.1",
            blocked_by=["T5.01", "T5.02"],
            milestone="v1",
        )
        assert record.title == "The board file"
        assert record.tool_id == "I_1"
        assert record.url == "https://example.org/1"
        assert record.parent == "E6.1"
        assert record.blocked_by == ["T5.01", "T5.02"]
        assert record.milestone == "v1"

    @pytest.mark.parametrize(
        ("field", "default"),
        [("tool-id", None), ("url", None), ("parent", None), ("blocked-by", []), ("milestone", None)],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        record = BoardRecord.model_validate({**VALID, field: None})
        assert getattr(record, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("roadmap-id", SEBoardRecordInvalidRoadmapId),
            ("kind", SEBoardRecordInvalidKind),
            ("title", SEBoardRecordInvalidTitle),
        ],
    )
    def test_a_required_field_set_to_none_is_refused(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            BoardRecord.model_validate({**VALID, field: None})

    @pytest.mark.parametrize("field", ["roadmap-id", "kind", "title"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises((SEInvalidBoardRecordException, ValidationError)):
            BoardRecord.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("roadmap-id", "", SEBoardRecordInvalidRoadmapId),
            ("roadmap-id", "X1", SEBoardRecordInvalidRoadmapId),
            ("roadmap-id", "T6.1", SEBoardRecordInvalidRoadmapId),
            ("roadmap-id", "E6", SEBoardRecordInvalidRoadmapId),
            ("roadmap-id", 3, SEBoardRecordInvalidRoadmapId),
            ("roadmap-id", True, SEBoardRecordInvalidRoadmapId),
            ("kind", "sprint", SEBoardRecordInvalidKind),
            ("kind", 3, SEBoardRecordInvalidKind),
            ("kind", True, SEBoardRecordInvalidKind),
            ("title", "", SEBoardRecordInvalidTitle),
            ("title", "  ", SEBoardRecordInvalidTitle),
            ("title", 3, SEBoardRecordInvalidTitle),
            ("title", True, SEBoardRecordInvalidTitle),
            ("tool-id", "", SEBoardRecordInvalidToolId),
            ("tool-id", "  ", SEBoardRecordInvalidToolId),
            ("tool-id", 3, SEBoardRecordInvalidToolId),
            ("tool-id", True, SEBoardRecordInvalidToolId),
            ("url", "", SEBoardRecordInvalidUrl),
            ("url", "  ", SEBoardRecordInvalidUrl),
            ("url", 3, SEBoardRecordInvalidUrl),
            ("parent", "", SEBoardRecordInvalidParent),
            ("parent", "X1", SEBoardRecordInvalidParent),
            ("parent", 3, SEBoardRecordInvalidParent),
            ("blocked-by", "T5.01", SEBoardRecordInvalidBlockedBy),
            ("blocked-by", ["E6.1"], SEBoardRecordInvalidBlockedBy),
            ("blocked-by", ["T5.1"], SEBoardRecordInvalidBlockedBy),
            ("blocked-by", [3], SEBoardRecordInvalidBlockedBy),
            ("milestone", "", SEBoardRecordInvalidMilestone),
            ("milestone", "  ", SEBoardRecordInvalidMilestone),
            ("milestone", 3, SEBoardRecordInvalidMilestone),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            BoardRecord.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidBoardRecordException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidBoardRecordException, ValidationError)):
            BoardRecord.model_validate({**VALID, "colour": "red"})

    @pytest.mark.parametrize("field", ["column", "closed", "assignee"])
    def test_a_field_that_changes_at_a_move_is_refused(self, field: str) -> None:
        with pytest.raises((SEInvalidBoardRecordException, ValidationError)):
            BoardRecord.model_validate({**VALID, field: "x"})

    def test_round_trip(self) -> None:
        record = BoardRecord.model_validate(
            {
                **VALID,
                "tool-id": "I_1",
                "url": "https://example.org/1",
                "parent": "E6.1",
                "blocked-by": ["T5.01"],
                "milestone": "v1",
            }
        )
        dumped = record.model_dump(mode="json", by_alias=True)
        assert list(dumped) == ["roadmap-id", "kind", "title", "tool-id", "url", "parent", "blocked-by", "milestone"]
        assert dumped["roadmap-id"] == "T6.01"
        assert dumped["tool-id"] == "I_1"
        assert dumped["blocked-by"] == ["T5.01"]
        assert BoardRecord.model_validate(dumped) == record

    def test_a_kind_that_does_not_match_its_id_is_refused(self) -> None:
        with pytest.raises(SEBoardRecordKindMismatch):
            BoardRecord.model_validate({**VALID, "kind": "epic", "parent": "P6"})

    @pytest.mark.parametrize(
        ("roadmap_id", "kind"), [("P6", "ticket"), ("E6.1", "phase"), ("T6.01", "phase"), ("P6", "epic")]
    )
    def test_each_id_prefix_needs_its_kind(self, roadmap_id: str, kind: str) -> None:
        with pytest.raises(SEBoardRecordKindMismatch):
            BoardRecord.model_validate({"roadmap-id": roadmap_id, "kind": kind, "title": "x"})

    @pytest.mark.parametrize(
        ("roadmap_id", "kind", "parent"),
        [("P6", "phase", "P5"), ("E6.1", "epic", "E6.2"), ("E6.1", "epic", "T6.01"), ("T6.01", "ticket", "P6")],
    )
    def test_a_parent_of_the_wrong_kind_is_refused(self, roadmap_id: str, kind: str, parent: str) -> None:
        with pytest.raises(SEBoardRecordParentMismatch):
            BoardRecord.model_validate({"roadmap-id": roadmap_id, "kind": kind, "title": "x", "parent": parent})

    @pytest.mark.parametrize(
        ("roadmap_id", "kind", "parent"), [("P6", "phase", None), ("E6.1", "epic", "P6"), ("T6.01", "ticket", "E6.1")]
    )
    def test_a_parent_of_the_right_kind_is_accepted(self, roadmap_id: str, kind: str, parent: str) -> None:
        record = BoardRecord.model_validate({"roadmap-id": roadmap_id, "kind": kind, "title": "x", "parent": parent})
        assert record.parent == parent

    @pytest.mark.parametrize(("roadmap_id", "kind"), [("P6", "phase"), ("E6.1", "epic")])
    def test_blocked_by_on_a_non_ticket_is_refused(self, roadmap_id: str, kind: str) -> None:
        with pytest.raises(SEBoardRecordBlockedByMismatch):
            BoardRecord.model_validate({"roadmap-id": roadmap_id, "kind": kind, "title": "x", "blocked-by": ["T5.01"]})

    def test_the_model_is_frozen(self) -> None:
        record = BoardRecord.model_validate(VALID)
        with pytest.raises(ValidationError):
            record.title = "other"  # type: ignore[misc]
