from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.managed.override.exception import (
    SEInvalidOverrideReportException,
    SEOverrideReportInvalidApplied,
    SEOverrideReportInvalidLayers,
    SEOverrideReportInvalidMerged,
    SEOverrideReportInvalidOrphans,
    SEOverrideReportInvalidSkipped,
)
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer
from hscaffold.model.engine.managed.override.report import OverrideReport

Values = Dict[str, JsonValue]


class TestOverrideReport:
    @pytest.fixture
    def values(self) -> Values:
        return {
            "merged": {"b.txt": "B", "a.txt": "A"},
            "applied": ["a.txt"],
            "skipped": {"c.txt": "boom"},
            "orphans": ["z.txt"],
        }

    def test_defaults(self) -> None:
        report = OverrideReport.model_validate({})
        assert report.merged == {}
        assert report.applied == []
        assert report.skipped == {}
        assert report.orphans == []
        assert report.layers == {}

    def test_full_valid_construction(self, values: Values) -> None:
        report = OverrideReport.model_validate(values)
        assert report.merged == {"a.txt": "A", "b.txt": "B"}
        assert report.applied == ["a.txt"]
        assert report.skipped == {"c.txt": "boom"}
        assert report.orphans == ["z.txt"]

    @pytest.mark.parametrize("field", ["merged", "applied", "skipped", "orphans", "layers"])
    def test_none_becomes_the_default(self, field: str) -> None:
        report = OverrideReport.model_validate({field: None})
        assert getattr(report, field) in ({}, [])

    def test_the_layers_of_a_target_keep_their_order(self) -> None:
        company = {"path": "company/a.txt", "hash": "sha256:" + "a" * 64}
        project = {"path": "custom/a.txt", "hash": "sha256:" + "b" * 64}
        report = OverrideReport.model_validate(
            {"merged": {"a.txt": "A"}, "applied": ["a.txt"], "layers": {"a.txt": [company, project]}}
        )
        assert report.layers == {
            "a.txt": [OverrideLayer.model_validate(company), OverrideLayer.model_validate(project)]
        }

    def test_an_override_layer_is_accepted_as_it_is(self) -> None:
        layer = OverrideLayer(path="custom/a.txt", hash="sha256:" + "a" * 64)
        report = OverrideReport.model_validate(
            {"merged": {"a.txt": "A"}, "applied": ["a.txt"], "layers": {"a.txt": [layer]}}
        )
        assert report.layers == {"a.txt": [layer]}

    def test_the_layers_survive_a_round_trip(self, values: Values) -> None:
        values["layers"] = {"a.txt": [{"path": "custom/a.txt", "hash": "sha256:" + "a" * 64}]}
        report = OverrideReport.model_validate(values)
        assert OverrideReport.model_validate(report.model_dump(mode="json")) == report
        assert report.model_dump(mode="json")["layers"] == values["layers"]

    @pytest.mark.parametrize(
        "value",
        [
            ["a.txt"],
            "a.txt",
            3,
            {1: []},
            {"": []},
            {"a.txt": "custom/a.txt"},
            {"a.txt": None},
            {"a.txt": [1]},
            {"a.txt": ["custom/a.txt"]},
        ],
    )
    def test_bad_layers_are_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEOverrideReportInvalidLayers):
            OverrideReport.model_validate({"layers": value})

    def test_layers_for_a_target_that_was_not_applied_are_refused(self) -> None:
        layer = {"path": "custom/b.txt", "hash": "sha256:" + "a" * 64}
        with pytest.raises(SEInvalidOverrideReportException):
            OverrideReport.model_validate({"merged": {"a": "A"}, "applied": ["a"], "layers": {"b": [layer]}})

    def test_merged_comes_back_sorted_by_key(self) -> None:
        report = OverrideReport.model_validate({"merged": {"z": "1", "m": "2", "a": "3"}})
        assert list(report.merged) == ["a", "m", "z"]

    def test_skipped_comes_back_sorted_by_key(self) -> None:
        report = OverrideReport.model_validate({"skipped": {"z": "1", "m": "2", "a": "3"}})
        assert list(report.skipped) == ["a", "m", "z"]

    def test_applied_comes_back_sorted_without_duplicates(self) -> None:
        report = OverrideReport.model_validate(
            {"merged": {"a": "", "b": "", "c": ""}, "applied": ["c", "a", "c", "b", "a"]}
        )
        assert report.applied == ["a", "b", "c"]

    def test_orphans_come_back_sorted_without_duplicates(self) -> None:
        report = OverrideReport.model_validate({"orphans": ["y", "x", "y"]})
        assert report.orphans == ["x", "y"]

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("merged", ["a"], SEOverrideReportInvalidMerged),
            ("merged", "a", SEOverrideReportInvalidMerged),
            ("merged", {1: "x"}, SEOverrideReportInvalidMerged),
            ("merged", {"": "x"}, SEOverrideReportInvalidMerged),
            ("merged", {"a": 1}, SEOverrideReportInvalidMerged),
            ("merged", {"a": None}, SEOverrideReportInvalidMerged),
            ("applied", {"a": "b"}, SEOverrideReportInvalidApplied),
            ("applied", "a", SEOverrideReportInvalidApplied),
            ("applied", [1], SEOverrideReportInvalidApplied),
            ("applied", [""], SEOverrideReportInvalidApplied),
            ("applied", [True], SEOverrideReportInvalidApplied),
            ("skipped", ["a"], SEOverrideReportInvalidSkipped),
            ("skipped", {1: "x"}, SEOverrideReportInvalidSkipped),
            ("skipped", {"": "x"}, SEOverrideReportInvalidSkipped),
            ("skipped", {"a": ""}, SEOverrideReportInvalidSkipped),
            ("skipped", {"a": 1}, SEOverrideReportInvalidSkipped),
            ("orphans", {"a": "b"}, SEOverrideReportInvalidOrphans),
            ("orphans", "a", SEOverrideReportInvalidOrphans),
            ("orphans", [1], SEOverrideReportInvalidOrphans),
            ("orphans", [""], SEOverrideReportInvalidOrphans),
        ],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: Union[Dict[Union[str, int], Union[str, int, None]], List[Union[str, int, bool]], str],
        exception: Type[SEInvalidOverrideReportException],
    ) -> None:
        with pytest.raises(exception):
            OverrideReport.model_validate({field: value})

    def test_an_applied_path_missing_from_merged_is_refused(self) -> None:
        with pytest.raises(SEInvalidOverrideReportException):
            OverrideReport.model_validate({"merged": {"a": "A"}, "applied": ["b"]})

    def test_a_skipped_path_that_is_also_merged_is_refused(self) -> None:
        with pytest.raises(SEInvalidOverrideReportException):
            OverrideReport.model_validate({"merged": {"a": "A"}, "skipped": {"a": "boom"}})

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            OverrideReport.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        report = OverrideReport.model_validate(values)
        assert OverrideReport.model_validate(report.model_dump()) == report

    def test_the_model_is_frozen(self, values: Values) -> None:
        report = OverrideReport.model_validate(values)
        with pytest.raises(ValidationError):
            report.orphans = []

    @pytest.mark.parametrize(
        "exception",
        [
            SEOverrideReportInvalidApplied,
            SEOverrideReportInvalidLayers,
            SEOverrideReportInvalidMerged,
            SEOverrideReportInvalidOrphans,
            SEOverrideReportInvalidSkipped,
        ],
    )
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidOverrideReportException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidOverrideReportException)
        assert error.exit_code == ExitCode.USAGE

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidOverrideReportException, SEInvalidModelException)
