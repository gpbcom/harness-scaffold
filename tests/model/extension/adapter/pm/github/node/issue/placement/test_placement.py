from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.issue.placement.exception import (
    SEInvalidPlacementNodeException,
    SEPlacementNodeInvalidFieldValueByName,
    SEPlacementNodeInvalidId,
    SEPlacementNodeInvalidProject,
)
from hscaffold.model.extension.adapter.pm.github.node.issue.placement.placement import PlacementNode
from tests.model.extension.adapter.pm.github.helpers import a_placement


class TestPlacementNode:
    def test_defaults(self) -> None:
        placement = PlacementNode.model_validate({"id": "item-1", "project": {"id": "project-1"}})
        assert placement.field_value_by_name is None
        for missing in ("id", "project"):
            data = {key: value for key, value in a_placement().items() if key != missing}
            with pytest.raises(ValidationError):
                PlacementNode.model_validate(data)

    def test_full_valid_construction(self) -> None:
        placement = PlacementNode.model_validate({**a_placement(), "id": " item-1 "})
        assert placement.id == "item-1"
        assert placement.project.id == "project-1"
        assert placement.field_value_by_name is not None
        assert placement.field_value_by_name.name == "Ready"

    def test_none_becomes_the_default(self) -> None:
        assert PlacementNode.model_validate({**a_placement(), "fieldValueByName": None}).field_value_by_name is None
        with pytest.raises(SEPlacementNodeInvalidId):
            PlacementNode.model_validate({**a_placement(), "id": None})
        with pytest.raises(SEPlacementNodeInvalidProject):
            PlacementNode.model_validate({**a_placement(), "project": None})

    def test_an_empty_status_value_becomes_none(self) -> None:
        assert PlacementNode.model_validate({**a_placement(), "fieldValueByName": {}}).field_value_by_name is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEPlacementNodeInvalidId),
            ("id", "   ", SEPlacementNodeInvalidId),
            ("id", 3, SEPlacementNodeInvalidId),
            ("project", "project-1", SEPlacementNodeInvalidProject),
            ("project", [], SEPlacementNodeInvalidProject),
            ("project", 3, SEPlacementNodeInvalidProject),
            ("fieldValueByName", "Ready", SEPlacementNodeInvalidFieldValueByName),
            ("fieldValueByName", [], SEPlacementNodeInvalidFieldValueByName),
            ("fieldValueByName", 3, SEPlacementNodeInvalidFieldValueByName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            PlacementNode.model_validate({**a_placement(), field: value})
        assert isinstance(raised.value, SEInvalidPlacementNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "extra",
        [
            {"type": "ISSUE"},
            {"project": {"id": "project-1", "title": "Roadmap"}},
            {"fieldValueByName": {"name": "Ready", "optionId": "option-1"}},
        ],
    )
    def test_rejects_unknown_keys(self, extra: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            PlacementNode.model_validate({**a_placement(), **extra})

    def test_round_trip(self) -> None:
        placement = PlacementNode.model_validate(a_placement())
        assert placement.model_dump() == a_placement()
        assert PlacementNode.model_validate(placement.model_dump()) == placement
        assert PlacementNode.model_validate_json(placement.model_dump_json()) == placement
