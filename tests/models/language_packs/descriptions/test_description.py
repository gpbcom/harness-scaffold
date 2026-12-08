from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.language_packs.descriptions.description import PackDescription
from hscaffold.models.language_packs.descriptions.exceptions import (
    SEInvalidPackDescriptionException,
    SEPackDescriptionInvalidExtensions,
    SEPackDescriptionInvalidId,
    SEPackDescriptionInvalidInterfaceVersion,
    SEPackDescriptionInvalidName,
    SEPackDescriptionInvalidToolchains,
)


class TestPackDescription:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"id": "cobol", "name": "Cobol", "extensions": [".cbl"], "interface_version": "1"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        description = PackDescription.model_validate(values)
        assert description.toolchains == ["default"]
        assert description.toolchains == PackDescription.DEFAULT_TOOLCHAINS

    def test_full_valid_construction(self) -> None:
        description = PackDescription.model_validate(
            {
                "id": "  fake-lang ",
                "name": "  Fake Language ",
                "extensions": [" .fk ", ".fake"],
                "interface_version": " 1 ",
                "toolchains": ["default", "strict-mode"],
            }
        )
        assert description.id == "fake-lang"
        assert description.name == "Fake Language"
        assert description.extensions == [".fk", ".fake"]
        assert description.interface_version == "1"
        assert description.toolchains == ["default", "strict-mode"]

    def test_none_becomes_the_default(self, values: Dict[str, JsonValue]) -> None:
        values["toolchains"] = None
        assert PackDescription.model_validate(values).toolchains == ["default"]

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
        description = PackDescription.model_validate(values)
        assert PackDescription.model_validate(description.model_dump()) == description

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
