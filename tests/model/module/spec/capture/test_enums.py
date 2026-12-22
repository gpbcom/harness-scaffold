from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.capture.enums import CaptureFeature, CaptureOrigin


class TestEnums:
    def test_the_features_have_their_values_in_order(self) -> None:
        assert [feature.name for feature in CaptureFeature] == ["FULL_PAGE", "GESTURES"]
        assert [feature.value for feature in CaptureFeature] == ["full-page", "gestures"]

    def test_the_origins_have_their_values_in_order(self) -> None:
        assert [origin.name for origin in CaptureOrigin] == ["APPLICATION", "MOCK_UP"]
        assert [origin.value for origin in CaptureOrigin] == ["application", "mock-up"]

    @pytest.mark.parametrize("enum", [CaptureFeature, CaptureOrigin])
    def test_each_enum_is_a_str_enum(self, enum: Type[StrEnum]) -> None:
        assert issubclass(enum, StrEnum)

    @pytest.mark.parametrize("enum", [CaptureFeature, CaptureOrigin])
    def test_no_value_holds_an_underscore(self, enum: Type[StrEnum]) -> None:
        assert all("_" not in member.value for member in enum)

    @pytest.mark.parametrize("enum", [CaptureFeature, CaptureOrigin])
    def test_each_enum_is_unique(self, enum: Type[StrEnum]) -> None:
        values = [member.value for member in enum]
        assert len(values) == len(set(values))
        assert len(list(enum)) == len(enum.__members__)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert CaptureFeature("full-page") is CaptureFeature.FULL_PAGE
        assert CaptureOrigin("mock-up") is CaptureOrigin.MOCK_UP
        assert CaptureOrigin.APPLICATION == "application"

    def test_an_unknown_feature_is_refused(self) -> None:
        with pytest.raises(ValueError, match="video"):
            CaptureFeature("video")

    def test_an_unknown_origin_is_refused(self) -> None:
        with pytest.raises(ValueError, match="cloud"):
            CaptureOrigin("cloud")
