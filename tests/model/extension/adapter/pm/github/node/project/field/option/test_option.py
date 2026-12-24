from __future__ import annotations

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.project.field.option.exception import (
    SEInvalidStatusOptionNodeException,
    SEStatusOptionNodeInvalidId,
    SEStatusOptionNodeInvalidName,
)
from hscaffold.model.extension.adapter.pm.github.node.project.field.option.option import StatusOptionNode

VALID = {"id": "option-0", "name": "Backlog"}


class TestStatusOptionNode:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                StatusOptionNode.model_validate(data)

    def test_full_valid_construction(self) -> None:
        option = StatusOptionNode.model_validate({"id": " option-0 ", "name": " Backlog "})
        assert option.id == "option-0"
        assert option.name == "Backlog"
        assert option == StatusOptionNode(id="option-0", name="Backlog")

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("id", SEStatusOptionNodeInvalidId), ("name", SEStatusOptionNodeInvalidName)],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            StatusOptionNode.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEStatusOptionNodeInvalidId),
            ("id", "   ", SEStatusOptionNodeInvalidId),
            ("id", 3, SEStatusOptionNodeInvalidId),
            ("name", "", SEStatusOptionNodeInvalidName),
            ("name", "   ", SEStatusOptionNodeInvalidName),
            ("name", 3, SEStatusOptionNodeInvalidName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            StatusOptionNode.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidStatusOptionNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            StatusOptionNode.model_validate({**VALID, "color": "GRAY"})

    def test_round_trip(self) -> None:
        option = StatusOptionNode.model_validate(VALID)
        assert option.model_dump() == VALID
        assert StatusOptionNode.model_validate(option.model_dump()) == option
        assert StatusOptionNode.model_validate_json(option.model_dump_json()) == option
