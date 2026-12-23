from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind
from hscaffold.model.extension.pack.code.model.exception import (
    SECodeModelInvalidFields,
    SECodeModelInvalidFile,
    SECodeModelInvalidKind,
    SECodeModelInvalidLine,
    SECodeModelInvalidName,
    SEInvalidCodeModelException,
)
from hscaffold.model.extension.pack.code.model.model import CodeModel


class TestCodeModel:
    def test_defaults(self) -> None:
        model = CodeModel(kind=CodeModelKind.MODEL, name="Order", file="src/order.py", line=3)

        assert model.kind is CodeModelKind.MODEL
        assert model.name == "Order"
        assert model.file == "src/order.py"
        assert model.line == 3
        assert model.fields == []
        assert CodeModel.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        model = CodeModel.model_validate(
            {
                "kind": "migration",
                "name": "  orders  ",
                "file": " db/0001.sql ",
                "line": 12,
                "fields": [" id ", " total "],
            }
        )

        assert model.kind is CodeModelKind.MIGRATION
        assert model.name == "orders"
        assert model.file == "db/0001.sql"
        assert model.line == 12
        assert model.fields == ["id", "total"]

    def test_none_becomes_the_default(self) -> None:
        model = CodeModel.model_validate(
            {"kind": "model", "name": "Order", "file": "src/order.py", "line": 1, "fields": None}
        )

        assert model.fields == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "table", SECodeModelInvalidKind),
            ("kind", "", SECodeModelInvalidKind),
            ("kind", 5, SECodeModelInvalidKind),
            ("kind", None, SECodeModelInvalidKind),
            ("name", "", SECodeModelInvalidName),
            ("name", "   ", SECodeModelInvalidName),
            ("name", 5, SECodeModelInvalidName),
            ("name", True, SECodeModelInvalidName),
            ("name", None, SECodeModelInvalidName),
            ("file", "", SECodeModelInvalidFile),
            ("file", "  ", SECodeModelInvalidFile),
            ("file", 5, SECodeModelInvalidFile),
            ("file", None, SECodeModelInvalidFile),
            ("line", 0, SECodeModelInvalidLine),
            ("line", -1, SECodeModelInvalidLine),
            ("line", True, SECodeModelInvalidLine),
            ("line", "3", SECodeModelInvalidLine),
            ("line", None, SECodeModelInvalidLine),
            ("fields", "id", SECodeModelInvalidFields),
            ("fields", 5, SECodeModelInvalidFields),
            ("fields", [""], SECodeModelInvalidFields),
            ("fields", ["  "], SECodeModelInvalidFields),
            ("fields", [5], SECodeModelInvalidFields),
            ("fields", [True], SECodeModelInvalidFields),
            ("fields", ["id", "id"], SECodeModelInvalidFields),
            ("fields", ["id", " id "], SECodeModelInvalidFields),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"kind": "model", "name": "Order", "file": "src/order.py", "line": 1}
        data[field] = value

        with pytest.raises(exception):
            CodeModel.model_validate(data)

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        for exception in (
            SECodeModelInvalidFields,
            SECodeModelInvalidFile,
            SECodeModelInvalidKind,
            SECodeModelInvalidLine,
            SECodeModelInvalidName,
        ):
            assert issubclass(exception, SEInvalidCodeModelException)
        assert issubclass(SEInvalidCodeModelException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CodeModel.model_validate(
                {"kind": "model", "name": "Order", "file": "src/order.py", "line": 1, "colour": "red"}
            )

    def test_the_model_is_frozen(self) -> None:
        model = CodeModel(kind=CodeModelKind.MODEL, name="Order", file="src/order.py", line=1)

        with pytest.raises(ValidationError):
            model.line = 2

    def test_round_trip(self) -> None:
        model = CodeModel(
            kind=CodeModelKind.MIGRATION, name="orders", file="db/0001.sql", line=7, fields=["id", "total"]
        )

        assert CodeModel.model_validate(model.model_dump(by_alias=True)) == model
        assert CodeModel.model_validate_json(model.model_dump_json(by_alias=True)) == model
