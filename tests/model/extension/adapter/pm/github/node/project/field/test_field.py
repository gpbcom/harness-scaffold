from __future__ import annotations

from typing import Dict, cast

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.project.field.exception import (
    SEInvalidStatusFieldNodeException,
    SEStatusFieldNodeInvalidId,
    SEStatusFieldNodeInvalidOptions,
)
from hscaffold.model.extension.adapter.pm.github.node.project.field.field import StatusFieldNode
from tests.model.extension.adapter.pm.github.helpers import a_project


class TestStatusFieldNode:
    def test_defaults(self) -> None:
        assert StatusFieldNode.model_validate({"id": "status-field"}).options == []
        with pytest.raises(ValidationError):
            StatusFieldNode.model_validate({"options": []})

    def test_full_valid_construction(self) -> None:
        field = StatusFieldNode.model_validate(
            {**cast(Dict[str, JsonValue], a_project()["field"]), "id": " status-field "}
        )
        assert field.id == "status-field"
        assert [(option.id, option.name) for option in field.options] == [
            ("option-0", "Backlog"),
            ("option-1", "Ready"),
        ]

    def test_none_becomes_the_default(self) -> None:
        assert StatusFieldNode.model_validate({"id": "status-field", "options": None}).options == []
        with pytest.raises(SEStatusFieldNodeInvalidId):
            StatusFieldNode.model_validate({"id": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEStatusFieldNodeInvalidId),
            ("id", "   ", SEStatusFieldNodeInvalidId),
            ("id", 3, SEStatusFieldNodeInvalidId),
            ("options", "Backlog", SEStatusFieldNodeInvalidOptions),
            ("options", {}, SEStatusFieldNodeInvalidOptions),
            ("options", ["Backlog"], SEStatusFieldNodeInvalidOptions),
            ("options", [1], SEStatusFieldNodeInvalidOptions),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            StatusFieldNode.model_validate({"id": "status-field", "options": [], field: value})
        assert isinstance(raised.value, SEInvalidStatusFieldNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "extra",
        [
            {"name": "Status"},
            {"options": [{"id": "option-0", "name": "Backlog", "color": "GRAY"}]},
        ],
    )
    def test_rejects_unknown_keys(self, extra: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            StatusFieldNode.model_validate({"id": "status-field", **extra})

    def test_round_trip(self) -> None:
        wire = a_project()["field"]
        field = StatusFieldNode.model_validate(wire)
        assert field.model_dump() == wire
        assert StatusFieldNode.model_validate(field.model_dump()) == field
        assert StatusFieldNode.model_validate_json(field.model_dump_json()) == field
