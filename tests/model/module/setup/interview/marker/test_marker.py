from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.marker.exception import (
    SEInvalidScanMarkerException,
    SEScanMarkerInvalidFile,
    SEScanMarkerInvalidHarnessKey,
    SEScanMarkerInvalidValue,
)
from hscaffold.model.module.setup.interview.marker.marker import ScanMarker


class TestScanMarker:
    def test_defaults(self) -> None:
        for name, field in ScanMarker.model_fields.items():
            assert field.is_required(), name

    def test_full_valid_construction(self) -> None:
        marker = ScanMarker(file=" pyproject.toml ", harness_key=" languages ", value=" python ")

        assert marker.file == "pyproject.toml"
        assert marker.harness_key == "languages"
        assert marker.value == "python"

    def test_a_nested_relative_file_is_accepted(self) -> None:
        assert ScanMarker(file="a/b/c.yaml", harness_key="k", value="v").file == "a/b/c.yaml"

    @pytest.mark.parametrize("field", ["file", "harness_key", "value"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"file": "pyproject.toml", "harness_key": "languages", "value": "python"}
        data[field] = None

        with pytest.raises(SEInvalidScanMarkerException):
            ScanMarker.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("file", "", SEScanMarkerInvalidFile),
            ("file", "  ", SEScanMarkerInvalidFile),
            ("file", "/etc/passwd", SEScanMarkerInvalidFile),
            ("file", "../outside.toml", SEScanMarkerInvalidFile),
            ("file", "a/../../b.toml", SEScanMarkerInvalidFile),
            ("file", "a/..", SEScanMarkerInvalidFile),
            ("file", 5, SEScanMarkerInvalidFile),
            ("harness_key", "", SEScanMarkerInvalidHarnessKey),
            ("harness_key", "ai tool", SEScanMarkerInvalidHarnessKey),
            ("harness_key", "ai\ttool", SEScanMarkerInvalidHarnessKey),
            ("harness_key", 5, SEScanMarkerInvalidHarnessKey),
            ("value", "", SEScanMarkerInvalidValue),
            ("value", "  ", SEScanMarkerInvalidValue),
            ("value", 5, SEScanMarkerInvalidValue),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"file": "pyproject.toml", "harness_key": "languages", "value": "python"}
        data[field] = value

        with pytest.raises(exception):
            ScanMarker.model_validate(data)

    @pytest.mark.parametrize("file", ["/abs/path.toml", "../up.toml", "a/../../b.toml"])
    def test_a_file_that_is_absolute_or_climbs_out_is_refused(self, file: str) -> None:
        with pytest.raises(SEScanMarkerInvalidFile):
            ScanMarker(file=file, harness_key="languages", value="python")

    def test_a_harness_key_with_whitespace_is_refused(self) -> None:
        with pytest.raises(SEScanMarkerInvalidHarnessKey):
            ScanMarker(file="a.toml", harness_key="ai tool", value="python")

    @pytest.mark.parametrize(
        "exception",
        [SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidScanMarkerException)
        assert issubclass(SEInvalidScanMarkerException, SEInvalidModelException)

    def test_the_kebab_case_alias_is_read_and_written(self) -> None:
        marker = ScanMarker.model_validate({"file": "a.toml", "harness-key": "languages", "value": "python"})

        assert marker.harness_key == "languages"
        assert "harness-key" in marker.model_dump()
        assert "harness_key" not in marker.model_dump()

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScanMarker.model_validate({"file": "a.toml", "harness_key": "k", "value": "v", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        marker = ScanMarker(file="a.toml", harness_key="k", value="v")

        with pytest.raises(ValidationError):
            marker.value = "w"

    def test_round_trip(self) -> None:
        marker = ScanMarker(file="a/b.toml", harness_key="languages", value="python")

        assert ScanMarker.model_validate(marker.model_dump()) == marker
        assert ScanMarker.model_validate_json(marker.model_dump_json()) == marker
