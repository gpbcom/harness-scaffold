from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.adoption.report.scan.exception import (
    SEInvalidReportScanException,
    SEReportScanInvalidAiTools,
    SEReportScanInvalidCiFiles,
    SEReportScanInvalidFrontEnds,
    SEReportScanInvalidGitHost,
    SEReportScanInvalidLanguages,
    SEReportScanInvalidPackageManagers,
    SEReportScanInvalidSpecifications,
)
from hscaffold.model.module.adoption.report.scan.scan import ReportScan


class TestReportScan:
    def valid(self) -> Dict[str, JsonValue]:
        return {
            "languages": ["python"],
            "package-managers": ["uv"],
            "git-host": "github",
            "ci-files": [".github/workflows/ci.yml"],
            "ai-tools": ["claude-code"],
            "specifications": ["docs/specs"],
            "front-ends": ["frontend/backoffice"],
        }

    def test_defaults(self) -> None:
        scan = ReportScan.model_validate({})

        assert scan.languages == []
        assert scan.package_managers == []
        assert scan.git_host is None
        assert scan.ci_files == []
        assert scan.ai_tools == []
        assert scan.specifications == []
        assert scan.front_ends == []

    def test_full_valid_construction(self) -> None:
        data = self.valid()
        data["languages"] = ["  python  ", "typescript"]
        data["git-host"] = " github "

        scan = ReportScan.model_validate(data)

        assert scan.languages == ["python", "typescript"]
        assert scan.package_managers == ["uv"]
        assert scan.git_host == "github"
        assert scan.ci_files == [".github/workflows/ci.yml"]
        assert scan.ai_tools == ["claude-code"]
        assert scan.specifications == ["docs/specs"]
        assert scan.front_ends == ["frontend/backoffice"]

    def test_python_names_are_accepted_too(self) -> None:
        scan = ReportScan.model_validate({"package_managers": ["uv"], "git_host": "github"})

        assert scan.package_managers == ["uv"]
        assert scan.git_host == "github"

    @pytest.mark.parametrize(
        "field",
        ["languages", "package-managers", "git-host", "ci-files", "ai-tools", "specifications", "front-ends"],
    )
    def test_none_becomes_the_default(self, field: str) -> None:
        data = self.valid()
        del data[field]
        reference = ReportScan.model_validate(data)
        data[field] = None

        assert ReportScan.model_validate(data) == reference

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("languages", "python", SEReportScanInvalidLanguages),
            ("languages", [""], SEReportScanInvalidLanguages),
            ("languages", [5], SEReportScanInvalidLanguages),
            ("package-managers", "uv", SEReportScanInvalidPackageManagers),
            ("package-managers", ["   "], SEReportScanInvalidPackageManagers),
            ("git-host", "", SEReportScanInvalidGitHost),
            ("git-host", "   ", SEReportScanInvalidGitHost),
            ("git-host", 5, SEReportScanInvalidGitHost),
            ("ci-files", "ci.yml", SEReportScanInvalidCiFiles),
            ("ci-files", [""], SEReportScanInvalidCiFiles),
            ("ci-files", [".github\\workflows\\ci.yml"], SEReportScanInvalidCiFiles),
            ("ai-tools", [""], SEReportScanInvalidAiTools),
            ("ai-tools", [True], SEReportScanInvalidAiTools),
            ("specifications", [""], SEReportScanInvalidSpecifications),
            ("specifications", ["docs\\specs"], SEReportScanInvalidSpecifications),
            ("front-ends", [""], SEReportScanInvalidFrontEnds),
            ("front-ends", {"web": "frontend"}, SEReportScanInvalidFrontEnds),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception) as caught:
            ReportScan.model_validate(data)

        assert isinstance(caught.value, SEInvalidReportScanException)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ReportScan.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        scan = ReportScan.model_validate(self.valid())

        with pytest.raises(ValidationError):
            scan.git_host = "gitlab"

    def test_round_trip(self) -> None:
        scan = ReportScan.model_validate(self.valid())

        written = scan.model_dump(by_alias=True)

        assert written == self.valid()
        assert ReportScan.model_validate(written) == scan
        assert ReportScan.model_validate_json(scan.model_dump_json(by_alias=True)) == scan
