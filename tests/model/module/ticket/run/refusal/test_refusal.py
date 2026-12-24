from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.run.refusal.exception import (
    SEHandoffRefusalInvalidFiles,
    SEHandoffRefusalInvalidTask,
    SEInvalidHandoffRefusalException,
)
from hscaffold.model.module.ticket.run.refusal.refusal import HandoffRefusal


def valid_data() -> Dict[str, JsonValue]:
    return {"task": "K01", "files": ["src/a.py"]}


class TestHandoffRefusal:
    def test_defaults(self) -> None:
        for name in ("task", "files"):
            assert HandoffRefusal.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        refusal = HandoffRefusal(task="K01.fix_2-b", files=["src/a.py", "src/a/.graphify/graph.svg"])

        assert refusal.task == "K01.fix_2-b"
        assert refusal.files == ["src/a.py", "src/a/.graphify/graph.svg"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("task", SEHandoffRefusalInvalidTask), ("files", SEHandoffRefusalInvalidFiles)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            HandoffRefusal.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task", "", SEHandoffRefusalInvalidTask),
            ("task", "  ", SEHandoffRefusalInvalidTask),
            ("task", 5, SEHandoffRefusalInvalidTask),
            ("task", "-K01", SEHandoffRefusalInvalidTask),
            ("task", "K 01", SEHandoffRefusalInvalidTask),
            ("task", "K01/x", SEHandoffRefusalInvalidTask),
            ("files", [], SEHandoffRefusalInvalidFiles),
            ("files", "src/a.py", SEHandoffRefusalInvalidFiles),
            ("files", 5, SEHandoffRefusalInvalidFiles),
            ("files", [""], SEHandoffRefusalInvalidFiles),
            ("files", [5], SEHandoffRefusalInvalidFiles),
            ("files", ["/abs.py"], SEHandoffRefusalInvalidFiles),
            ("files", ["../up.py"], SEHandoffRefusalInvalidFiles),
            ("files", ["src//a.py"], SEHandoffRefusalInvalidFiles),
            ("files", ["src\\a.py"], SEHandoffRefusalInvalidFiles),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            HandoffRefusal.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            HandoffRefusal.model_validate(data)

    def test_round_trip(self) -> None:
        refusal = HandoffRefusal.model_validate(valid_data())

        assert HandoffRefusal.model_validate(refusal.model_dump()) == refusal
        assert HandoffRefusal.model_validate_json(refusal.model_dump_json()) == refusal

    @pytest.mark.parametrize("exception", [SEHandoffRefusalInvalidFiles, SEHandoffRefusalInvalidTask])
    def test_every_field_exception_is_an_invalid_handoff_refusal_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidHandoffRefusalException)
        assert issubclass(SEInvalidHandoffRefusalException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        refusal = HandoffRefusal.model_validate(valid_data())

        with pytest.raises(ValidationError):
            refusal.task = "K02"
