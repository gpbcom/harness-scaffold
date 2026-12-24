from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.repository.backlog.backlog import BacklogNode
from hscaffold.model.extension.adapter.pm.github.node.repository.backlog.exception import (
    SEBacklogNodeInvalidIssues,
    SEInvalidBacklogNodeException,
)
from tests.model.extension.adapter.pm.github.helpers import a_page, an_issue


def valid() -> Dict[str, JsonValue]:
    return {"issues": a_page([an_issue()])}


def dumped() -> Dict[str, JsonValue]:
    return {"issues": a_page([{**an_issue(), "projectItems": None}])}


class TestBacklogNode:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            BacklogNode.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = BacklogNode.model_validate(valid())
        by_name = BacklogNode(issues=by_key.issues)
        assert by_key == by_name
        assert by_key.issues.page_info.end_cursor == "1"
        assert [issue.id for issue in by_key.issues.nodes] == ["issue-1"]
        assert by_key.issues.nodes[0].number == 1
        assert by_key.issues.nodes[0].project_items is None

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEBacklogNodeInvalidIssues):
            BacklogNode.model_validate({"issues": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issues", None, SEBacklogNodeInvalidIssues),
            ("issues", "x", SEBacklogNodeInvalidIssues),
            ("issues", 3, SEBacklogNodeInvalidIssues),
            ("issues", True, SEBacklogNodeInvalidIssues),
            ("issues", [], SEBacklogNodeInvalidIssues),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            BacklogNode.model_validate({**valid(), field: value})
        assert isinstance(raised.value, SEInvalidBacklogNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BacklogNode.model_validate({**valid(), "colour": "red"})
        with pytest.raises(ValidationError):
            BacklogNode.model_validate({"issues": {**a_page([an_issue()]), "colour": "red"}})
        with pytest.raises(ValidationError):
            BacklogNode.model_validate({"issues": a_page([{**an_issue(), "colour": "red"}])})

    def test_round_trip(self) -> None:
        model = BacklogNode.model_validate(valid())
        assert model.model_dump() == dumped()
        assert BacklogNode.model_validate(model.model_dump()) == model
        assert BacklogNode.model_validate_json(model.model_dump_json()) == model
