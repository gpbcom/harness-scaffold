from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.board.board import GitLabBoard
from hscaffold.model.extension.adapter.pm.gitlab.board.exception import (
    SEGitLabBoardInvalidId,
    SEGitLabBoardInvalidLists,
    SEGitLabBoardInvalidName,
    SEInvalidGitLabBoardException,
)
from hscaffold.model.extension.adapter.pm.gitlab.board.list.exception import SEGitLabBoardListInvalidId
from hscaffold.model.extension.adapter.pm.gitlab.board.list.list import GitLabBoardList

VALID: Dict[str, JsonValue] = {
    "id": 8,
    "name": "Delivery",
    "lists": [{"id": 11, "position": 0, "label": {"id": 4, "name": "todo"}}, {"id": 12, "position": 1}],
}


class TestGitLabBoard:
    def test_defaults(self) -> None:
        board = GitLabBoard(id=8, name="Delivery")
        assert board.lists == []
        for data in ({"id": 8}, {"name": "Delivery"}):
            with pytest.raises(ValidationError):
                GitLabBoard.model_validate(data)

    def test_full_valid_construction(self) -> None:
        board = GitLabBoard.model_validate({**VALID, "name": " Delivery "})
        assert board.id == 8
        assert board.name == "Delivery"
        assert [board_list.id for board_list in board.lists] == [11, 12]
        assert all(isinstance(board_list, GitLabBoardList) for board_list in board.lists)

    def test_lists_are_accepted_as_instances(self) -> None:
        board_list = GitLabBoardList(id=11)
        assert GitLabBoard(id=8, name="Delivery", lists=[board_list]).lists == [board_list]

    def test_none_becomes_the_default(self) -> None:
        assert GitLabBoard.model_validate({**VALID, "lists": None}).lists == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 0, SEGitLabBoardInvalidId),
            ("id", True, SEGitLabBoardInvalidId),
            ("id", "x", SEGitLabBoardInvalidId),
            ("id", None, SEGitLabBoardInvalidId),
            ("name", "   ", SEGitLabBoardInvalidName),
            ("name", 3, SEGitLabBoardInvalidName),
            ("name", None, SEGitLabBoardInvalidName),
            ("lists", "todo", SEGitLabBoardInvalidLists),
            ("lists", 3, SEGitLabBoardInvalidLists),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabBoard.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabBoardException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_a_bad_list_raises_the_list_exception(self) -> None:
        with pytest.raises(SEGitLabBoardListInvalidId):
            GitLabBoard.model_validate({**VALID, "lists": [{"id": 0}]})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabBoard.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        board = GitLabBoard.model_validate(VALID)
        assert GitLabBoard.model_validate(board.model_dump()) == board

    def test_a_gitlab_answer_with_more_keys_is_read_with_extra_ignored(self) -> None:
        answer: Dict[str, JsonValue] = {
            **VALID,
            "project": {"id": 3, "name": "project"},
            "hide_backlog_list": False,
            "lists": [
                {"id": 11, "position": 0, "label": {"id": 4, "name": "todo", "color": "#F0AD4E"}, "max_issue_count": 0},
                {"id": 12, "position": 1, "label": None},
            ],
        }
        board = GitLabBoard.model_validate(answer, extra="ignore")
        assert board == GitLabBoard.model_validate(VALID)
