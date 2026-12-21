from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.linter.file.enums import UnreadFileReason
from hscaffold.model.module.adoption.linter.file.exception import (
    SEInvalidUnreadFileException,
    SEUnreadFileInvalidMessage,
    SEUnreadFileInvalidPath,
    SEUnreadFileInvalidReadBy,
    SEUnreadFileInvalidReason,
)
from hscaffold.model.module.adoption.linter.file.file import UnreadFile

TOKEN = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"


class TestUnreadFile:
    def valid(self) -> Dict[str, JsonValue]:
        return {
            "path": ".eslintrc.json",
            "read-by": "eslint",
            "reason": "unparsable",
            "message": ".eslintrc.json could not be parsed at line 4.",
        }

    def test_defaults(self) -> None:
        unread = UnreadFile.model_validate(self.valid())

        assert unread.path == ".eslintrc.json"
        assert unread.read_by == "eslint"
        assert unread.reason == UnreadFileReason.UNPARSABLE
        assert unread.message == ".eslintrc.json could not be parsed at line 4."

    def test_full_valid_construction(self) -> None:
        unread = UnreadFile.model_validate(
            {
                "path": "  config/.stylelintrc  ",
                "read-by": " stylelint ",
                "reason": " no-reader ",
                "message": "  config/.stylelintrc matches a pattern and no reader reads it.  ",
            }
        )

        assert unread.path == "config/.stylelintrc"
        assert unread.read_by == "stylelint"
        assert unread.reason == UnreadFileReason.NO_READER
        assert unread.message == "config/.stylelintrc matches a pattern and no reader reads it."

    def test_python_names_and_the_enum_are_accepted_too(self) -> None:
        unread = UnreadFile(
            path="a.cfg", read_by="ruff", reason=UnreadFileReason.NO_READER, message="a.cfg has no reader."
        )

        assert unread.read_by == "ruff"
        assert unread.reason == UnreadFileReason.NO_READER

    @pytest.mark.parametrize("field", ["path", "read-by", "reason", "message"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = self.valid()
        data[field] = None

        with pytest.raises(SEInvalidUnreadFileException):
            UnreadFile.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SEUnreadFileInvalidPath),
            ("path", "   ", SEUnreadFileInvalidPath),
            ("path", "/etc/ruff.toml", SEUnreadFileInvalidPath),
            ("path", "../ruff.toml", SEUnreadFileInvalidPath),
            ("path", "src/../../ruff.toml", SEUnreadFileInvalidPath),
            ("path", "src\\ruff.toml", SEUnreadFileInvalidPath),
            ("path", 5, SEUnreadFileInvalidPath),
            ("read-by", "", SEUnreadFileInvalidReadBy),
            ("read-by", "   ", SEUnreadFileInvalidReadBy),
            ("read-by", 5, SEUnreadFileInvalidReadBy),
            ("reason", "unknown", SEUnreadFileInvalidReason),
            ("reason", "", SEUnreadFileInvalidReason),
            ("reason", 5, SEUnreadFileInvalidReason),
            ("message", "", SEUnreadFileInvalidMessage),
            ("message", "   ", SEUnreadFileInvalidMessage),
            ("message", 5, SEUnreadFileInvalidMessage),
            ("message", f"Token {TOKEN} found in the file.", SEUnreadFileInvalidMessage),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception):
            UnreadFile.model_validate(data)

    def test_a_refused_secret_is_never_quoted(self) -> None:
        data = self.valid()
        data["message"] = f"Token {TOKEN} found in the file."

        with pytest.raises(SEUnreadFileInvalidMessage) as caught:
            UnreadFile.model_validate(data)

        assert TOKEN not in str(caught.value)

    @pytest.mark.parametrize("key", ["path", "read-by", "reason", "message"])
    def test_a_missing_required_key_is_a_validation_error_naming_it(self, key: str) -> None:
        data = self.valid()
        del data[key]

        with pytest.raises(ValidationError, match=key):
            UnreadFile.model_validate(data)

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (
            SEUnreadFileInvalidMessage,
            SEUnreadFileInvalidPath,
            SEUnreadFileInvalidReadBy,
            SEUnreadFileInvalidReason,
        ):
            assert issubclass(exception, SEInvalidUnreadFileException)
        assert issubclass(SEInvalidUnreadFileException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            UnreadFile.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        unread = UnreadFile.model_validate(self.valid())

        with pytest.raises(ValidationError):
            unread.path = "other.json"

    def test_round_trip(self) -> None:
        unread = UnreadFile.model_validate(self.valid())

        written = unread.model_dump(by_alias=True)

        assert written["read-by"] == "eslint"
        assert "read_by" not in written
        assert UnreadFile.model_validate(written) == unread
        assert UnreadFile.model_validate(unread.model_dump()) == unread
        assert UnreadFile.model_validate_json(unread.model_dump_json()) == unread
        assert "read-by" in unread.model_dump_json()
