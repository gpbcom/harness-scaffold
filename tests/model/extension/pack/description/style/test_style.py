from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.description.style.exception import (
    SEExtensionCommentStyleInvalidExtension,
    SEExtensionCommentStyleInvalidStyle,
    SEInvalidExtensionCommentStyleException,
)
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle


class TestExtensionCommentStyle:
    DATA: Dict[str, JsonValue] = {"extension": ".cbl", "style": "slash"}

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in ExtensionCommentStyle.model_fields.values())
        with pytest.raises(ValidationError):
            ExtensionCommentStyle.model_validate({})

    @pytest.mark.parametrize("style", [CommentStyle.SLASH, "slash"])
    def test_full_valid_construction(self, style: str) -> None:
        entry = ExtensionCommentStyle.model_validate({"extension": ".cbl", "style": style})

        assert entry.extension == ".cbl"
        assert entry.style == CommentStyle.SLASH

    def test_an_extension_is_kept_as_given(self) -> None:
        assert ExtensionCommentStyle.model_validate({**self.DATA, "extension": " .CBL "}).extension == " .CBL "

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("extension", SEExtensionCommentStyleInvalidExtension),
            ("style", SEExtensionCommentStyleInvalidStyle),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ExtensionCommentStyle.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("extension", "", SEExtensionCommentStyleInvalidExtension),
            ("extension", 1, SEExtensionCommentStyleInvalidExtension),
            ("extension", True, SEExtensionCommentStyleInvalidExtension),
            ("extension", [".cbl"], SEExtensionCommentStyleInvalidExtension),
            ("style", "", SEExtensionCommentStyleInvalidStyle),
            ("style", "star", SEExtensionCommentStyleInvalidStyle),
            ("style", 1, SEExtensionCommentStyleInvalidStyle),
            ("style", True, SEExtensionCommentStyleInvalidStyle),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            ExtensionCommentStyle.model_validate({**self.DATA, field: value})

        assert isinstance(raised.value, SEInvalidExtensionCommentStyleException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            ExtensionCommentStyle.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        entry = ExtensionCommentStyle.model_validate(self.DATA)

        assert ExtensionCommentStyle.model_validate(entry.model_dump()) == entry
        assert ExtensionCommentStyle.model_validate_json(entry.model_dump_json()) == entry

    def test_the_model_is_frozen(self) -> None:
        entry = ExtensionCommentStyle.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            entry.extension = ".fk"
