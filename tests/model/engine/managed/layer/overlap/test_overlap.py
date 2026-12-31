from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.layer.overlap.exception import (
    SEInvalidPackOverlapException,
    SEPackOverlapInvalidKey,
    SEPackOverlapInvalidSetting,
)
from hscaffold.model.engine.managed.layer.overlap.overlap import PackOverlap


class TestPackOverlap:
    def test_defaults(self) -> None:
        overlap = PackOverlap(key="build", setting="tier")

        assert overlap.base is None
        assert overlap.extension is None
        assert overlap.offered is None
        assert PackOverlap.model_fields["key"].is_required()
        assert PackOverlap.model_fields["setting"].is_required()

    def test_full_valid_construction(self) -> None:
        overlap = PackOverlap(
            key="build", setting="tier", base="light", extension="standard", offered={"name": "deep", "rounds": [1]}
        )

        assert overlap.key == "build"
        assert overlap.setting == "tier"
        assert overlap.base == "light"
        assert overlap.extension == "standard"
        assert overlap.offered == {"name": "deep", "rounds": [1]}

    def test_the_key_and_the_setting_are_stripped(self) -> None:
        overlap = PackOverlap(key="  build ", setting=" tier\n")

        assert overlap.key == "build"
        assert overlap.setting == "tier"

    def test_an_overlap_on_the_whole_item_is_named_by_the_whole_setting(self) -> None:
        assert PackOverlap.WHOLE == "*"
        assert PackOverlap(key="build", setting=PackOverlap.WHOLE).setting == "*"

    def test_none_becomes_the_default(self) -> None:
        overlap = PackOverlap.model_validate(
            {"key": "build", "setting": "tier", "base": None, "extension": None, "offered": None}
        )

        assert overlap == PackOverlap(key="build", setting="tier")

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", None, SEPackOverlapInvalidKey),
            ("key", "", SEPackOverlapInvalidKey),
            ("key", "   ", SEPackOverlapInvalidKey),
            ("key", 5, SEPackOverlapInvalidKey),
            ("key", True, SEPackOverlapInvalidKey),
            ("setting", None, SEPackOverlapInvalidSetting),
            ("setting", "", SEPackOverlapInvalidSetting),
            ("setting", "   ", SEPackOverlapInvalidSetting),
            ("setting", 5, SEPackOverlapInvalidSetting),
            ("setting", True, SEPackOverlapInvalidSetting),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"key": "build", "setting": "tier"}
        data[field] = value

        with pytest.raises(exception):
            PackOverlap.model_validate(data)

    @pytest.mark.parametrize("exception", [SEPackOverlapInvalidKey, SEPackOverlapInvalidSetting])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPackOverlapException)
        assert issubclass(SEInvalidPackOverlapException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackOverlap.model_validate({"key": "build", "setting": "tier", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        overlap = PackOverlap(key="build", setting="tier")

        with pytest.raises(ValidationError):
            overlap.setting = "limits"

    def test_round_trip(self) -> None:
        overlap = PackOverlap(key="build", setting="lenses", base=[], extension=["a"], offered=["b"])

        assert PackOverlap.model_validate(overlap.model_dump()) == overlap
        assert PackOverlap.model_validate_json(overlap.model_dump_json()) == overlap
