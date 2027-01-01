from __future__ import annotations

import json
from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.description.exception import (
    SEInvalidPackDescriptionException,
    SEPackDescriptionInvalidCommentStyles,
    SEPackDescriptionInvalidExtensions,
    SEPackDescriptionInvalidId,
    SEPackDescriptionInvalidInterfaceVersion,
    SEPackDescriptionInvalidName,
    SEPackDescriptionInvalidToolchains,
)
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle


class TestPackDescription:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"id": "cobol", "name": "Cobol", "extensions": [".cbl"], "interface_version": "1"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        description = PackDescription.model_validate(values)
        assert description.toolchains == ["default"]
        assert description.toolchains == PackDescription.DEFAULT_TOOLCHAINS
        assert description.comment_styles == []

    def test_full_valid_construction(self) -> None:
        description = PackDescription.model_validate(
            {
                "id": "  fake-lang ",
                "name": "  Fake Language ",
                "extensions": [" .fk ", ".fake"],
                "interface_version": " 1 ",
                "toolchains": ["default", "strict-mode"],
                "comment_styles": {" .fk ": "slash", ".fake": "markup"},
            }
        )
        assert description.id == "fake-lang"
        assert description.name == "Fake Language"
        assert description.extensions == [".fk", ".fake"]
        assert description.interface_version == "1"
        assert description.toolchains == ["default", "strict-mode"]
        assert description.comment_styles == [
            ExtensionCommentStyle(extension=".fk", style=CommentStyle.SLASH),
            ExtensionCommentStyle(extension=".fake", style=CommentStyle.MARKUP),
        ]

    def test_none_becomes_the_default(self, values: Dict[str, JsonValue]) -> None:
        values["toolchains"] = None
        values["comment_styles"] = None
        assert PackDescription.model_validate(values).toolchains == ["default"]
        assert PackDescription.model_validate(values).comment_styles == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "Fake", SEPackDescriptionInvalidId),
            ("id", "fake_lang", SEPackDescriptionInvalidId),
            ("id", "-x", SEPackDescriptionInvalidId),
            ("id", "x-", SEPackDescriptionInvalidId),
            ("id", "a--b", SEPackDescriptionInvalidId),
            ("id", "", SEPackDescriptionInvalidId),
            ("id", "   ", SEPackDescriptionInvalidId),
            ("id", None, SEPackDescriptionInvalidId),
            ("id", True, SEPackDescriptionInvalidId),
            ("id", 7, SEPackDescriptionInvalidId),
            ("name", "", SEPackDescriptionInvalidName),
            ("name", "   ", SEPackDescriptionInvalidName),
            ("name", None, SEPackDescriptionInvalidName),
            ("name", True, SEPackDescriptionInvalidName),
            ("name", 7, SEPackDescriptionInvalidName),
            ("extensions", [], SEPackDescriptionInvalidExtensions),
            ("extensions", None, SEPackDescriptionInvalidExtensions),
            ("extensions", ".cbl", SEPackDescriptionInvalidExtensions),
            ("extensions", ["cbl"], SEPackDescriptionInvalidExtensions),
            ("extensions", ["."], SEPackDescriptionInvalidExtensions),
            ("extensions", [""], SEPackDescriptionInvalidExtensions),
            ("extensions", [".cbl", ".cbl"], SEPackDescriptionInvalidExtensions),
            ("extensions", [".cbl", " .cbl "], SEPackDescriptionInvalidExtensions),
            ("extensions", [True], SEPackDescriptionInvalidExtensions),
            ("extensions", [3], SEPackDescriptionInvalidExtensions),
            ("interface_version", "", SEPackDescriptionInvalidInterfaceVersion),
            ("interface_version", "   ", SEPackDescriptionInvalidInterfaceVersion),
            ("interface_version", None, SEPackDescriptionInvalidInterfaceVersion),
            ("interface_version", True, SEPackDescriptionInvalidInterfaceVersion),
            ("interface_version", 1, SEPackDescriptionInvalidInterfaceVersion),
            ("toolchains", [], SEPackDescriptionInvalidToolchains),
            ("toolchains", "default", SEPackDescriptionInvalidToolchains),
            ("toolchains", ["default", "default"], SEPackDescriptionInvalidToolchains),
            ("toolchains", ["Strict"], SEPackDescriptionInvalidToolchains),
            ("toolchains", ["a_b"], SEPackDescriptionInvalidToolchains),
            ("toolchains", [""], SEPackDescriptionInvalidToolchains),
            ("toolchains", [True], SEPackDescriptionInvalidToolchains),
            ("toolchains", [3], SEPackDescriptionInvalidToolchains),
            ("comment_styles", [".cbl"], SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", "hash", SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", {"cbl": "hash"}, SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", {".": "hash"}, SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", {".CBL": "hash"}, SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", {".cbl": "star"}, SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", {".cbl": None}, SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", {".cbl": 1}, SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", 5, SEPackDescriptionInvalidCommentStyles),
            ("comment_styles", [5], SEPackDescriptionInvalidCommentStyles),
            (
                "comment_styles",
                [ExtensionCommentStyle(extension="cbl", style=CommentStyle.HASH)],
                SEPackDescriptionInvalidCommentStyles,
            ),
            (
                "comment_styles",
                [
                    ExtensionCommentStyle(extension=".cbl", style=CommentStyle.HASH),
                    ExtensionCommentStyle(extension=".cbl", style=CommentStyle.SLASH),
                ],
                SEPackDescriptionInvalidCommentStyles,
            ),
            (
                "comment_styles",
                [{"extension": ".cbl", "style": "hash"}, {"extension": ".cbl", "style": "slash"}],
                SEPackDescriptionInvalidCommentStyles,
            ),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PackDescription.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PackDescription.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        values["toolchains"] = ["default", "strict"]
        values["comment_styles"] = {".cbl": "slash"}
        description = PackDescription.model_validate(values)
        assert PackDescription.model_validate(description.model_dump()) == description

    @pytest.mark.parametrize(
        "comment_styles",
        [
            [ExtensionCommentStyle(extension=".cbl", style=CommentStyle.SLASH)],
            [{"extension": ".cbl", "style": "slash"}],
        ],
    )
    def test_comment_styles_are_read_from_entries(
        self, values: Dict[str, JsonValue], comment_styles: JsonValue
    ) -> None:
        values["comment_styles"] = comment_styles

        description = PackDescription.model_validate(values)

        assert description.comment_styles == [ExtensionCommentStyle(extension=".cbl", style=CommentStyle.SLASH)]

    def test_the_comment_styles_of_today_are_read_and_dumped_back(self, values: Dict[str, JsonValue]) -> None:
        data: Dict[str, JsonValue] = {
            **values,
            "toolchains": ["default"],
            "comment_styles": {".fk": "slash", ".cbl": "hash", ".md": "markup"},
        }

        description = PackDescription.model_validate(data)

        assert json.dumps(description.model_dump()) == json.dumps(data)
        assert json.dumps(description.model_dump(mode="json", by_alias=True)) == json.dumps(data)
        assert description.model_dump_json() == json.dumps(data, separators=(",", ":"))

    @pytest.mark.parametrize("missing", ["id", "name", "extensions", "interface_version"])
    def test_a_missing_required_field_is_refused(self, values: Dict[str, JsonValue], missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            PackDescription.model_validate(values)

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        description = PackDescription.model_validate(values)
        with pytest.raises(ValidationError):
            description.name = "other"

    @pytest.mark.parametrize(
        "exception",
        [
            SEPackDescriptionInvalidCommentStyles,
            SEPackDescriptionInvalidExtensions,
            SEPackDescriptionInvalidId,
            SEPackDescriptionInvalidInterfaceVersion,
            SEPackDescriptionInvalidName,
            SEPackDescriptionInvalidToolchains,
        ],
    )
    def test_each_exception_is_an_invalid_model_exception(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidPackDescriptionException)
        assert issubclass(SEInvalidPackDescriptionException, SEInvalidModelException)
