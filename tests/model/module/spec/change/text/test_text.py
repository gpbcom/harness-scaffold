from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.change.text.exception import (
    SEInvalidSpecChangeTextException,
    SESpecChangeTextInvalidPath,
    SESpecChangeTextInvalidText,
)
from hscaffold.model.module.spec.change.text.text import SpecChangeText


class TestSpecChangeText:
    def test_defaults(self, tmp_path: Path) -> None:
        item = SpecChangeText(path=tmp_path / "ids.md", text="")

        assert item.path == tmp_path / "ids.md"
        assert item.text == ""

    def test_full_valid_construction(self, tmp_path: Path) -> None:
        item = SpecChangeText.model_validate(
            {"path": f"  {tmp_path / 'ids.md'}  ", "text": "  # Title\r\n\n- BR-F4-01 \n\n"}
        )

        assert item.path == tmp_path / "ids.md"
        assert item.text == "  # Title\r\n\n- BR-F4-01 \n\n"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("path", SESpecChangeTextInvalidPath), ("text", SESpecChangeTextInvalidText)],
    )
    def test_none_becomes_the_default(self, tmp_path: Path, field: str, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"path": str(tmp_path / "ids.md"), "text": "text"}
        data[field] = None

        with pytest.raises(exception):
            SpecChangeText.model_validate(data)

    @pytest.mark.parametrize("data", [{"path": "/docs/ids.md"}, {"text": "text"}])
    def test_a_missing_required_field_is_refused(self, data: Dict[str, str]) -> None:
        with pytest.raises(ValidationError):
            SpecChangeText.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SESpecChangeTextInvalidPath),
            ("path", "   ", SESpecChangeTextInvalidPath),
            ("path", "docs/ids.md", SESpecChangeTextInvalidPath),
            ("path", Path("docs/ids.md"), SESpecChangeTextInvalidPath),
            ("path", 5, SESpecChangeTextInvalidPath),
            ("path", True, SESpecChangeTextInvalidPath),
            ("text", 5, SESpecChangeTextInvalidText),
            ("text", True, SESpecChangeTextInvalidText),
            ("text", b"text", SESpecChangeTextInvalidText),
            ("text", ["text"], SESpecChangeTextInvalidText),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[JsonValue, bytes, Path], exception: Type[Exception]
    ) -> None:
        data: Dict[str, Union[JsonValue, bytes, Path]] = {"path": "/docs/ids.md", "text": "text"}
        data[field] = value

        with pytest.raises(exception):
            SpecChangeText.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SpecChangeText.model_validate({"path": "/docs/ids.md", "text": "text", "colour": "red"})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        item = SpecChangeText(path=Path("/docs/ids.md"), text="text")

        with pytest.raises(ValidationError):
            item.text = "other"

    @pytest.mark.parametrize("exception", [SESpecChangeTextInvalidPath, SESpecChangeTextInvalidText])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSpecChangeTextException)
        assert issubclass(SEInvalidSpecChangeTextException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        item = SpecChangeText(path=Path("/docs/ids.md"), text=" # Title\n\n")

        assert SpecChangeText.model_validate(item.model_dump()) == item
        assert SpecChangeText.model_validate_json(item.model_dump_json()) == item
