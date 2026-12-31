from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.base.exception import (
    SEInvalidPackBaseException,
    SEPackBaseInvalidName,
    SEPackBaseInvalidRange,
    SEPackBaseInvalidText,
)


class TestPackBase:
    def test_defaults(self) -> None:
        assert PackBase.SEPARATOR == "@"
        assert PackBase.NAME_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*$"
        with pytest.raises(ValidationError):
            PackBase.model_validate({})

    def test_full_valid_construction(self) -> None:
        base = PackBase(name="default", range=">=1,<2")

        assert base.name == "default"
        assert base.range == ">=1,<2"
        assert base.text == "default@>=1,<2"

    @pytest.mark.parametrize(
        ("field", "error"),
        [("name", SEPackBaseInvalidName), ("range", SEPackBaseInvalidRange)],
    )
    def test_none_becomes_the_default(self, field: str, error: Type[SEInvalidPackBaseException]) -> None:
        document: Dict[str, JsonValue] = {"name": "default", "range": ">=1", field: None}

        with pytest.raises(error):
            PackBase.model_validate(document)

    @pytest.mark.parametrize(
        ("value", "error"),
        [
            ({"name": "", "range": ">=1"}, SEPackBaseInvalidName),
            ({"name": "My_Pack", "range": ">=1"}, SEPackBaseInvalidName),
            ({"name": "-default", "range": ">=1"}, SEPackBaseInvalidName),
            ({"name": 5, "range": ">=1"}, SEPackBaseInvalidName),
            ({"name": "default", "range": ""}, SEPackBaseInvalidRange),
            ({"name": "default", "range": "1"}, SEPackBaseInvalidRange),
            ({"name": "default", "range": 1}, SEPackBaseInvalidRange),
            ("@>=1", SEPackBaseInvalidName),
            ("default@", SEPackBaseInvalidRange),
            ("default@>=1@<2", SEPackBaseInvalidRange),
            ("default", SEPackBaseInvalidText),
            ("", SEPackBaseInvalidText),
            (None, SEPackBaseInvalidText),
            (5, SEPackBaseInvalidText),
            (True, SEPackBaseInvalidText),
            (["default", ">=1"], SEPackBaseInvalidText),
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue, error: Type[SEInvalidPackBaseException]) -> None:
        with pytest.raises(error):
            PackBase.model_validate(value)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackBase.model_validate({"name": "default", "range": ">=1", "colour": "red"})

    def test_round_trip(self) -> None:
        base = PackBase(name="default", range=">=1,<2")

        dumped: Dict[str, JsonValue] = base.model_dump(mode="json")

        assert PackBase.model_validate(dumped) == base
        assert PackBase.model_validate(base.text) == base

    def test_it_is_read_from_a_text(self) -> None:
        assert PackBase.model_validate("default@>=1,<2") == PackBase(name="default", range=">=1,<2")

    def test_it_is_read_from_another_base(self) -> None:
        base = PackBase(name="default", range=">=1")

        assert PackBase.model_validate(base) == base

    def test_the_name_and_the_range_are_normalised(self) -> None:
        base = PackBase(name="  team-pack ", range=">= 1 , < 2")

        assert base.text == "team-pack@>=1,<2"

    @pytest.mark.parametrize(
        ("version", "expected"),
        [("1", True), ("1.4.2", True), ("0.9", False), ("2.0", False)],
    )
    def test_contains_checks_a_version_against_the_range(self, version: str, expected: bool) -> None:
        assert PackBase(name="default", range=">=1,<2").contains(version) is expected

    def test_a_base_cannot_be_changed_after_construction(self) -> None:
        base = PackBase(name="default", range=">=1")

        with pytest.raises(ValidationError):
            base.name = "other"

    @pytest.mark.parametrize("error", [SEPackBaseInvalidName, SEPackBaseInvalidRange, SEPackBaseInvalidText])
    def test_each_exception_is_an_invalid_model_exception(self, error: Type[SEInvalidPackBaseException]) -> None:
        assert issubclass(error, SEInvalidPackBaseException)
        assert issubclass(SEInvalidPackBaseException, SEInvalidModelException)
