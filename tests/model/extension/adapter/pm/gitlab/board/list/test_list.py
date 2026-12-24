from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.board.list.exception import (
    SEGitLabBoardListInvalidId,
    SEGitLabBoardListInvalidLabel,
    SEGitLabBoardListInvalidPosition,
    SEInvalidGitLabBoardListException,
)
from hscaffold.model.extension.adapter.pm.gitlab.board.list.list import GitLabBoardList
from hscaffold.model.extension.adapter.pm.gitlab.label.exception import SEGitLabLabelInvalidName
from hscaffold.model.extension.adapter.pm.gitlab.label.label import GitLabLabel

VALID: Dict[str, JsonValue] = {"id": 11, "position": 2, "label": {"id": 4, "name": "todo"}}


class TestGitLabBoardList:
    def test_defaults(self) -> None:
        board_list = GitLabBoardList(id=11)
        assert board_list.position == 0
        assert board_list.label is None
        with pytest.raises(ValidationError):
            GitLabBoardList.model_validate({"position": 1})

    def test_full_valid_construction(self) -> None:
        board_list = GitLabBoardList.model_validate(VALID)
        assert board_list.id == 11
        assert board_list.position == 2
        assert board_list.label == GitLabLabel(id=4, name="todo")

    def test_a_label_is_accepted_as_an_instance(self) -> None:
        label = GitLabLabel(id=4, name="todo")
        assert GitLabBoardList(id=11, label=label).label == label

    def test_none_becomes_the_default(self) -> None:
        board_list = GitLabBoardList.model_validate({"id": 11, "position": None, "label": None})
        assert board_list.position == 0
        assert board_list.label is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 0, SEGitLabBoardListInvalidId),
            ("id", True, SEGitLabBoardListInvalidId),
            ("id", "x", SEGitLabBoardListInvalidId),
            ("id", None, SEGitLabBoardListInvalidId),
            ("position", -1, SEGitLabBoardListInvalidPosition),
            ("position", True, SEGitLabBoardListInvalidPosition),
            ("position", "x", SEGitLabBoardListInvalidPosition),
            ("label", "todo", SEGitLabBoardListInvalidLabel),
            ("label", 3, SEGitLabBoardListInvalidLabel),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabBoardList.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabBoardListException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_a_bad_label_raises_the_label_exception(self) -> None:
        with pytest.raises(SEGitLabLabelInvalidName):
            GitLabBoardList.model_validate({**VALID, "label": {"id": 4, "name": "  "}})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabBoardList.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        board_list = GitLabBoardList.model_validate(VALID)
        assert GitLabBoardList.model_validate(board_list.model_dump()) == board_list

    def test_a_gitlab_answer_with_more_keys_is_read_with_extra_ignored(self) -> None:
        answer = {
            **VALID,
            "label": {"id": 4, "name": "todo", "color": "#F0AD4E", "description": None},
            "max_issue_count": 0,
            "limit_metric": None,
        }
        board_list = GitLabBoardList.model_validate(answer, extra="ignore")
        assert board_list == GitLabBoardList.model_validate(VALID)
