from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.project.item.exception import (
    SEInvalidProjectItemNodeException,
    SEProjectItemNodeInvalidContent,
    SEProjectItemNodeInvalidFieldValueByName,
    SEProjectItemNodeInvalidId,
)
from hscaffold.model.extension.adapter.pm.github.node.project.item.item import ProjectItemNode
from tests.model.extension.adapter.pm.github.helpers import a_project_item, an_issue


class TestProjectItemNode:
    def test_defaults(self) -> None:
        item = ProjectItemNode.model_validate({"id": "item-1"})
        assert item.field_value_by_name is None
        assert item.content is None
        with pytest.raises(ValidationError):
            ProjectItemNode.model_validate({})

    def test_full_valid_construction(self) -> None:
        item = ProjectItemNode.model_validate({**a_project_item(), "id": " item-1 "})
        assert item.id == "item-1"
        assert item.field_value_by_name is not None
        assert item.field_value_by_name.name == "Ready"
        assert item.content is not None
        assert item.content.id == "issue-1"
        assert item.content.project_items is None

    def test_none_becomes_the_default(self) -> None:
        item = ProjectItemNode.model_validate({"id": "item-1", "fieldValueByName": None, "content": None})
        assert item.field_value_by_name is None
        assert item.content is None
        with pytest.raises(SEProjectItemNodeInvalidId):
            ProjectItemNode.model_validate({**a_project_item(), "id": None})

    def test_a_draft_issue_or_a_pull_request_content_becomes_none(self) -> None:
        assert ProjectItemNode.model_validate({**a_project_item(), "content": {}}).content is None

    def test_an_empty_status_value_becomes_none(self) -> None:
        item = ProjectItemNode.model_validate({**a_project_item(), "fieldValueByName": {}})
        assert item.field_value_by_name is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEProjectItemNodeInvalidId),
            ("id", "   ", SEProjectItemNodeInvalidId),
            ("id", 3, SEProjectItemNodeInvalidId),
            ("fieldValueByName", "Ready", SEProjectItemNodeInvalidFieldValueByName),
            ("fieldValueByName", [], SEProjectItemNodeInvalidFieldValueByName),
            ("fieldValueByName", 3, SEProjectItemNodeInvalidFieldValueByName),
            ("content", "issue-1", SEProjectItemNodeInvalidContent),
            ("content", [], SEProjectItemNodeInvalidContent),
            ("content", 3, SEProjectItemNodeInvalidContent),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ProjectItemNode.model_validate({**a_project_item(), field: value})
        assert isinstance(raised.value, SEInvalidProjectItemNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "extra",
        [
            {"type": "ISSUE"},
            {"fieldValueByName": {"name": "Ready", "optionId": "option-1"}},
            {"content": {**an_issue(), "state": "OPEN"}},
        ],
    )
    def test_rejects_unknown_keys(self, extra: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            ProjectItemNode.model_validate({**a_project_item(), **extra})

    def test_round_trip(self) -> None:
        item = ProjectItemNode.model_validate(a_project_item())
        assert item.model_dump() == {**a_project_item(), "content": {**an_issue(), "projectItems": None}}
        assert ProjectItemNode.model_validate(item.model_dump()) == item
        assert ProjectItemNode.model_validate_json(item.model_dump_json()) == item
