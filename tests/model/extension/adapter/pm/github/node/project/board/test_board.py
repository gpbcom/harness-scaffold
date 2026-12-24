from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.project.board.board import BoardNode
from hscaffold.model.extension.adapter.pm.github.node.project.board.exception import (
    SEBoardNodeInvalidItems,
    SEInvalidBoardNodeException,
)
from tests.model.extension.adapter.pm.github.helpers import a_page, a_project_item, an_issue


def valid() -> Dict[str, JsonValue]:
    return {"items": a_page([a_project_item()])}


def dumped() -> Dict[str, JsonValue]:
    return {"items": a_page([{**a_project_item(), "content": {**an_issue(), "projectItems": None}}])}


class TestBoardNode:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            BoardNode.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = BoardNode.model_validate(valid())
        by_name = BoardNode(items=by_key.items)
        assert by_key == by_name
        assert by_key.items.page_info.has_next_page is False
        assert [item.id for item in by_key.items.nodes] == ["item-1"]
        content = by_key.items.nodes[0].content
        assert content is not None
        assert content.id == "issue-1"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEBoardNodeInvalidItems):
            BoardNode.model_validate({"items": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("items", None, SEBoardNodeInvalidItems),
            ("items", "x", SEBoardNodeInvalidItems),
            ("items", 3, SEBoardNodeInvalidItems),
            ("items", True, SEBoardNodeInvalidItems),
            ("items", [], SEBoardNodeInvalidItems),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            BoardNode.model_validate({**valid(), field: value})
        assert isinstance(raised.value, SEInvalidBoardNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BoardNode.model_validate({**valid(), "colour": "red"})
        with pytest.raises(ValidationError):
            BoardNode.model_validate({"items": {**a_page([a_project_item()]), "colour": "red"}})
        with pytest.raises(ValidationError):
            BoardNode.model_validate({"items": a_page([{**a_project_item(), "colour": "red"}])})

    def test_round_trip(self) -> None:
        model = BoardNode.model_validate(valid())
        assert model.model_dump() == dumped()
        assert BoardNode.model_validate(model.model_dump()) == model
        assert BoardNode.model_validate_json(model.model_dump_json()) == model
