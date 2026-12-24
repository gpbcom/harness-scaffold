from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.tool.column.column import ToolColumn
from hscaffold.model.extension.adapter.pm.tool.column.exception import (
    SEInvalidToolColumnException,
    SEToolColumnInvalidId,
    SEToolColumnInvalidName,
)

VALID = {"id": "42", "name": "In progress"}


class TestToolColumn:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                ToolColumn.model_validate(data)

    def test_full_valid_construction(self) -> None:
        column = ToolColumn(id=" 42 ", name=" In progress ")
        assert column.id == "42"
        assert column.name == "In progress"

    @pytest.mark.parametrize(("field", "exception"), [("id", SEToolColumnInvalidId), ("name", SEToolColumnInvalidName)])
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            ToolColumn.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEToolColumnInvalidId),
            ("id", "   ", SEToolColumnInvalidId),
            ("id", 3, SEToolColumnInvalidId),
            ("id", True, SEToolColumnInvalidId),
            ("name", "", SEToolColumnInvalidName),
            ("name", "   ", SEToolColumnInvalidName),
            ("name", 3, SEToolColumnInvalidName),
            ("name", True, SEToolColumnInvalidName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ToolColumn.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidToolColumnException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidToolColumnException, ValidationError)):
            ToolColumn.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        column = ToolColumn.model_validate(VALID)
        assert column.model_dump() == VALID
        assert ToolColumn.model_validate(column.model_dump()) == column
        assert ToolColumn.model_validate_json(column.model_dump_json()) == column

    def test_the_model_is_frozen(self) -> None:
        column = ToolColumn.model_validate(VALID)
        with pytest.raises(ValidationError):
            column.name = VALID["name"]
