from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.finding.exception import (
    SEInvalidScanFindingException,
    SEScanFindingInvalidHarnessKey,
    SEScanFindingInvalidSource,
    SEScanFindingInvalidValue,
)
from hscaffold.model.module.setup.interview.finding.finding import ScanFinding


class TestScanFinding:
    def test_defaults(self) -> None:
        for name, field in ScanFinding.model_fields.items():
            assert field.is_required(), name

    def test_full_valid_construction(self) -> None:
        finding = ScanFinding(harness_key="  languages ", value=" python\n", source=" pyproject.toml:12 ")

        assert finding.harness_key == "languages"
        assert finding.value == "python"
        assert finding.source == "pyproject.toml:12"

    def test_a_source_without_a_line_is_accepted(self) -> None:
        finding = ScanFinding(harness_key="languages", value="python", source="src/app/main.py")

        assert finding.source == "src/app/main.py"

    @pytest.mark.parametrize("field", ["harness_key", "value", "source"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"harness_key": "languages", "value": "python", "source": "pyproject.toml"}
        data[field] = None

        with pytest.raises(SEInvalidScanFindingException):
            ScanFinding.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("harness_key", "", SEScanFindingInvalidHarnessKey),
            ("harness_key", "   ", SEScanFindingInvalidHarnessKey),
            ("harness_key", "ai tool", SEScanFindingInvalidHarnessKey),
            ("harness_key", "ai\ttool", SEScanFindingInvalidHarnessKey),
            ("harness_key", 5, SEScanFindingInvalidHarnessKey),
            ("harness_key", True, SEScanFindingInvalidHarnessKey),
            ("value", "", SEScanFindingInvalidValue),
            ("value", "  ", SEScanFindingInvalidValue),
            ("value", 5, SEScanFindingInvalidValue),
            ("value", ["python"], SEScanFindingInvalidValue),
            ("source", "", SEScanFindingInvalidSource),
            ("source", "   ", SEScanFindingInvalidSource),
            ("source", 5, SEScanFindingInvalidSource),
            ("source", "a\\b.toml", SEScanFindingInvalidSource),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"harness_key": "languages", "value": "python", "source": "pyproject.toml"}
        data[field] = value

        with pytest.raises(exception):
            ScanFinding.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidScanFindingException)
        assert issubclass(SEInvalidScanFindingException, SEInvalidModelException)

    def test_the_kebab_case_alias_is_read_and_written(self) -> None:
        finding = ScanFinding.model_validate({"harness-key": "languages", "value": "python", "source": "a.toml"})

        assert finding.harness_key == "languages"
        assert "harness-key" in finding.model_dump()
        assert "harness_key" not in finding.model_dump()

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScanFinding.model_validate(
                {"harness_key": "languages", "value": "python", "source": "a.toml", "colour": "red"}
            )

    def test_the_model_is_frozen(self) -> None:
        finding = ScanFinding(harness_key="languages", value="python", source="a.toml")

        with pytest.raises(ValidationError):
            finding.value = "go"

    def test_round_trip(self) -> None:
        finding = ScanFinding(harness_key="languages", value="python", source="pyproject.toml:3")

        assert ScanFinding.model_validate(finding.model_dump()) == finding
        assert ScanFinding.model_validate_json(finding.model_dump_json()) == finding
