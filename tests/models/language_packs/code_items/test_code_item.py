from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.language_packs.code_items.code_item import CodeItem
from hscaffold.models.language_packs.code_items.exceptions import (
    SECodeItemInvalidFile,
    SECodeItemInvalidKind,
    SECodeItemInvalidLine,
    SECodeItemInvalidName,
    SEInvalidCodeItemException,
)
from hscaffold.models.language_packs.enums import CodeItemKind

VALID = {"kind": "class", "name": "Customer", "file": "src/app/customer.py", "line": 12}


class TestCodeItem:
    @pytest.mark.parametrize("field", ["kind", "name", "file", "line"])
    def test_defaults(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            CodeItem.model_validate(values)

    def test_full_valid_construction(self) -> None:
        item = CodeItem(kind=CodeItemKind.ROUTE, name="GET /orders", file="api/orders.py", line=3)
        assert item.kind is CodeItemKind.ROUTE
        assert item.name == "GET /orders"
        assert item.file == "api/orders.py"
        assert item.line == 3
        assert CodeItem.LINE_MIN == 1

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SECodeItemInvalidKind),
            ("name", SECodeItemInvalidName),
            ("file", SECodeItemInvalidFile),
            ("line", SECodeItemInvalidLine),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            CodeItem.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "unknown", SECodeItemInvalidKind),
            ("kind", 3, SECodeItemInvalidKind),
            ("name", "", SECodeItemInvalidName),
            ("name", "   ", SECodeItemInvalidName),
            ("name", 3, SECodeItemInvalidName),
            ("name", True, SECodeItemInvalidName),
            ("file", "", SECodeItemInvalidFile),
            ("file", 3, SECodeItemInvalidFile),
            ("file", True, SECodeItemInvalidFile),
            ("file", "/etc/x.py", SECodeItemInvalidFile),
            ("file", "../x.py", SECodeItemInvalidFile),
            ("file", "a\\b.py", SECodeItemInvalidFile),
            ("file", ".", SECodeItemInvalidFile),
            ("line", 0, SECodeItemInvalidLine),
            ("line", -4, SECodeItemInvalidLine),
            ("line", True, SECodeItemInvalidLine),
            ("line", "3", SECodeItemInvalidLine),
            ("line", 1.5, SECodeItemInvalidLine),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            CodeItem.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidCodeItemException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidCodeItemException, ValidationError)):
            CodeItem.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        item = CodeItem.model_validate(VALID)
        assert CodeItem.model_validate(item.model_dump()) == item
        assert CodeItem.model_validate_json(item.model_dump_json()) == item

    def test_a_gap_carries_its_reason_as_its_name(self) -> None:
        item = CodeItem.model_validate({**VALID, "kind": "gap", "name": "syntax error at line 4"})
        assert item.kind is CodeItemKind.GAP
        assert item.name == "syntax error at line 4"

    def test_strings_are_stripped(self) -> None:
        item = CodeItem.model_validate({**VALID, "name": " Customer ", "file": " a/b.py "})
        assert item.name == "Customer"
        assert item.file == "a/b.py"

    def test_the_model_is_frozen(self) -> None:
        item = CodeItem.model_validate(VALID)
        with pytest.raises(ValidationError):
            item.line = 2
