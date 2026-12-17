from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.board.item.exception import (
    SEBoardItemInvalidAssignee,
    SEBoardItemInvalidBlockedBy,
    SEBoardItemInvalidClosed,
    SEBoardItemInvalidColumn,
    SEBoardItemInvalidKind,
    SEBoardItemInvalidLabels,
    SEBoardItemInvalidMilestone,
    SEBoardItemInvalidParent,
    SEBoardItemInvalidPullRequest,
    SEBoardItemInvalidRoadmapId,
    SEBoardItemInvalidTitle,
    SEBoardItemInvalidToolId,
    SEBoardItemInvalidUrl,
    SEInvalidBoardItemException,
)
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.extension.adapter.pm.tool.account.exception import SEToolAccountInvalidDisplayName

REQUIRED = {"roadmap-id": "T4.08", "kind": "ticket", "title": "Models"}
FULL = {
    "roadmap-id": "T4.08",
    "kind": "ticket",
    "title": "Models",
    "tool-id": "12",
    "url": "https://example.com/12",
    "parent": "E4.2",
    "blocked-by": ["T4.07", "T4.06"],
    "column": "in-review",
    "closed": True,
    "assignee": {"id": "42", "display-name": "Ada", "handle": "ada"},
    "milestone": "P4",
    "pull-request": "https://example.com/pr/3",
    "labels": ["a", "b"],
}
OPTIONAL_TEXT = ("tool-id", "url", "parent", "milestone", "pull-request")


class TestBoardItem:
    def test_defaults(self) -> None:
        item = BoardItem.model_validate(REQUIRED)
        assert item.kind is BoardItemKind.TICKET
        for field in ("tool_id", "url", "parent", "column", "assignee", "milestone", "pull_request"):
            assert getattr(item, field) is None
        assert item.blocked_by == []
        assert item.labels == []
        assert item.closed is False
        for missing in REQUIRED:
            data = {key: value for key, value in REQUIRED.items() if key != missing}
            with pytest.raises((SEInvalidBoardItemException, ValidationError)):
                BoardItem.model_validate(data)

    def test_full_valid_construction(self) -> None:
        item = BoardItem.model_validate({**FULL, "title": " Models ", "blocked-by": [" T4.07 ", "T4.06"]})
        assert item.roadmap_id == "T4.08"
        assert item.title == "Models"
        assert item.tool_id == "12"
        assert item.column is TicketState.IN_REVIEW
        assert item.closed is True
        assert item.blocked_by == ["T4.07", "T4.06"]
        assert item.pull_request == "https://example.com/pr/3"
        by_name = BoardItem(
            roadmap_id="E4.2",
            kind=BoardItemKind.EPIC,
            title="Epic",
            column=TicketState.DONE,
            assignee=ToolAccount(id="1", display_name="Bob"),
        )
        assert by_name.kind is BoardItemKind.EPIC
        assert by_name.column is TicketState.DONE
        assert by_name.assignee == ToolAccount(id="1", display_name="Bob")

    def test_the_assignee_accepts_a_tool_account_and_its_dict(self) -> None:
        account = ToolAccount(id="42", display_name="Ada", handle="ada")
        from_account = BoardItem.model_validate({**REQUIRED, "assignee": account})
        from_dict = BoardItem.model_validate({**REQUIRED, "assignee": FULL["assignee"]})
        assert from_account.assignee == account
        assert from_dict.assignee == account

    def test_a_bad_assignee_dict_raises_the_tool_account_exception(self) -> None:
        with pytest.raises(SEToolAccountInvalidDisplayName):
            BoardItem.model_validate({**REQUIRED, "assignee": {"id": "42", "display-name": ""}})

    def test_none_becomes_the_default(self) -> None:
        data = {**REQUIRED, "blocked-by": None, "labels": None, "closed": None, "column": None, "assignee": None}
        for field in OPTIONAL_TEXT:
            data[field] = None
        item = BoardItem.model_validate(data)
        assert item == BoardItem.model_validate(REQUIRED)
        assert item.closed is False
        for field in REQUIRED:
            with pytest.raises(SEInvalidBoardItemException):
                BoardItem.model_validate({**REQUIRED, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("roadmap-id", "", SEBoardItemInvalidRoadmapId),
            ("roadmap-id", "  ", SEBoardItemInvalidRoadmapId),
            ("roadmap-id", 3, SEBoardItemInvalidRoadmapId),
            ("kind", "story", SEBoardItemInvalidKind),
            ("kind", 3, SEBoardItemInvalidKind),
            ("title", "", SEBoardItemInvalidTitle),
            ("title", "  ", SEBoardItemInvalidTitle),
            ("title", 3, SEBoardItemInvalidTitle),
            ("tool-id", "", SEBoardItemInvalidToolId),
            ("tool-id", "  ", SEBoardItemInvalidToolId),
            ("tool-id", 3, SEBoardItemInvalidToolId),
            ("url", "", SEBoardItemInvalidUrl),
            ("url", "  ", SEBoardItemInvalidUrl),
            ("url", 3, SEBoardItemInvalidUrl),
            ("parent", "", SEBoardItemInvalidParent),
            ("parent", "  ", SEBoardItemInvalidParent),
            ("parent", 3, SEBoardItemInvalidParent),
            ("blocked-by", "T4.07", SEBoardItemInvalidBlockedBy),
            ("blocked-by", [3], SEBoardItemInvalidBlockedBy),
            ("blocked-by", [""], SEBoardItemInvalidBlockedBy),
            ("blocked-by", ["  "], SEBoardItemInvalidBlockedBy),
            ("column", "waiting", SEBoardItemInvalidColumn),
            ("column", 3, SEBoardItemInvalidColumn),
            ("closed", 1, SEBoardItemInvalidClosed),
            ("closed", "yes", SEBoardItemInvalidClosed),
            ("closed", 0, SEBoardItemInvalidClosed),
            ("assignee", 3, SEBoardItemInvalidAssignee),
            ("assignee", "ada", SEBoardItemInvalidAssignee),
            ("assignee", ["ada"], SEBoardItemInvalidAssignee),
            ("milestone", "", SEBoardItemInvalidMilestone),
            ("milestone", "  ", SEBoardItemInvalidMilestone),
            ("milestone", 3, SEBoardItemInvalidMilestone),
            ("pull-request", "", SEBoardItemInvalidPullRequest),
            ("pull-request", "  ", SEBoardItemInvalidPullRequest),
            ("pull-request", 3, SEBoardItemInvalidPullRequest),
            ("labels", "a", SEBoardItemInvalidLabels),
            ("labels", [3], SEBoardItemInvalidLabels),
            ("labels", [""], SEBoardItemInvalidLabels),
            ("labels", ["  "], SEBoardItemInvalidLabels),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            BoardItem.model_validate({**REQUIRED, field: value})
        assert isinstance(raised.value, SEInvalidBoardItemException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidBoardItemException, ValidationError)):
            BoardItem.model_validate({**REQUIRED, "colour": "red"})

    def test_round_trip(self) -> None:
        item = BoardItem.model_validate(FULL)
        dumped = item.model_dump()
        assert {"roadmap-id", "tool-id", "blocked-by", "pull-request"} <= set(dumped)
        assert BoardItem.model_validate(dumped) == item
        assert BoardItem.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = BoardItem.model_validate(REQUIRED)
        with pytest.raises(ValidationError):
            item.title = "x"
