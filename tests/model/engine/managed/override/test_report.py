from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.entry.text.text import TextEntry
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
from hscaffold.model.engine.managed.override.target.target import OverrideTarget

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
        assert report.merged == []
        assert report.applied == []
        assert report.skipped == []
        assert report.orphans == []
        assert report.layers == []

    def test_full_valid_construction(self, values: Values) -> None:
        report = OverrideReport.model_validate(values)
        assert report.merged == [TextEntry(key="a.txt", value="A"), TextEntry(key="b.txt", value="B")]
        assert report.applied == ["a.txt"]
        assert report.skipped == [TextEntry(key="c.txt", value="boom")]
        assert report.orphans == ["z.txt"]

    @pytest.mark.parametrize("field", ["merged", "applied", "skipped", "orphans", "layers"])
    def test_none_becomes_the_default(self, field: str) -> None:
        report = OverrideReport.model_validate({field: None})
        assert getattr(report, field) == []

    def test_the_layers_of_a_target_keep_their_order(self) -> None:
        company = {"path": "company/a.txt", "hash": "sha256:" + "a" * 64}
        project = {"path": "custom/a.txt", "hash": "sha256:" + "b" * 64}
        report = OverrideReport.model_validate(
            {"merged": {"a.txt": "A"}, "applied": ["a.txt"], "layers": {"a.txt": [company, project]}}
        )
        assert report.layers == [
            OverrideTarget(
                path="a.txt",
                layers=[OverrideLayer.model_validate(company), OverrideLayer.model_validate(project)],
            )
        ]

    def test_an_override_layer_is_accepted_as_it_is(self) -> None:
        layer = OverrideLayer(path="custom/a.txt", hash="sha256:" + "a" * 64)
        report = OverrideReport.model_validate(
            {"merged": {"a.txt": "A"}, "applied": ["a.txt"], "layers": {"a.txt": [layer]}}
        )
        assert report.layers == [OverrideTarget(path="a.txt", layers=[layer])]

    @pytest.mark.parametrize("as_mappings", [False, True])
    def test_a_list_of_targets_is_taken_and_sorted_by_path(self, as_mappings: bool) -> None:
        layer = OverrideLayer(path="custom/a.txt", hash="sha256:" + "a" * 64)
        targets = [OverrideTarget(path="b.txt", layers=[layer]), OverrideTarget(path="a.txt", layers=[layer])]
        report = OverrideReport.model_validate(
            {
                "merged": {"a.txt": "A", "b.txt": "B"},
                "applied": ["a.txt", "b.txt"],
                "layers": [target.model_dump() for target in targets] if as_mappings else targets,
            }
        )
        assert report.layers == [targets[1], targets[0]]

    def test_the_mapping_of_layers_is_read_sorted_by_path(self) -> None:
        layer = {"path": "custom/a.txt", "hash": "sha256:" + "a" * 64}
        report = OverrideReport.model_validate(
            {"merged": {"a": "", "b": ""}, "applied": ["a", "b"], "layers": {"b": [layer], "a": [layer]}}
        )
        assert [target.path for target in report.layers] == ["a", "b"]

    def test_layers_for_a_path_gives_its_layers(self) -> None:
        layer = OverrideLayer(path="custom/a.txt", hash="sha256:" + "a" * 64)
        report = OverrideReport.model_validate(
            {"merged": {"a.txt": "A"}, "applied": ["a.txt"], "layers": {"a.txt": [layer]}}
        )
        assert report.layers_for("a.txt") == [layer]

    def test_layers_for_a_path_without_an_entry_is_none(self) -> None:
        assert OverrideReport.model_validate({}).layers_for("a.txt") is None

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
            [1],
            [None],
            [{}],
            [{"path": "", "layers": []}],
            [{"path": "a.txt"}, {"path": "a.txt"}],
            [OverrideTarget(path="a.txt"), OverrideTarget(path="a.txt")],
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
        assert [entry.key for entry in report.merged] == ["a", "m", "z"]

    def test_skipped_comes_back_sorted_by_key(self) -> None:
        report = OverrideReport.model_validate({"skipped": {"z": "1", "m": "2", "a": "3"}})
        assert [entry.key for entry in report.skipped] == ["a", "m", "z"]

    @pytest.mark.parametrize("field", ["merged", "skipped"])
    @pytest.mark.parametrize("as_mappings", [False, True])
    def test_a_list_of_entries_is_taken(self, field: str, as_mappings: bool) -> None:
        entries = [TextEntry(key="a.txt", value="A"), TextEntry(key="b.txt", value="B")]
        report = OverrideReport.model_validate(
            {field: [entry.model_dump() for entry in entries] if as_mappings else entries}
        )
        assert getattr(report, field) == entries

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("merged", SEOverrideReportInvalidMerged), ("skipped", SEOverrideReportInvalidSkipped)],
    )
    def test_a_key_given_twice_is_refused(self, field: str, exception: Type[SEInvalidOverrideReportException]) -> None:
        entries = [{"key": "a.txt", "value": "A"}, {"key": "a.txt", "value": "B"}]
        with pytest.raises(exception):
            OverrideReport.model_validate({field: entries})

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
            ("merged", [{"key": "", "value": "x"}], SEOverrideReportInvalidMerged),
            ("merged", [{"key": "a", "value": 1}], SEOverrideReportInvalidMerged),
            ("skipped", [{"key": "a", "value": ""}], SEOverrideReportInvalidSkipped),
            ("skipped", [{"key": "a"}], SEOverrideReportInvalidSkipped),
        ],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: JsonValue,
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

    def test_every_dump_writes_the_mappings_of_before(self) -> None:
        layer = {"path": "custom/a.txt", "hash": "sha256:" + "a" * 64}
        written = {
            "merged": {"a.txt": "A", "b.txt": "B"},
            "applied": ["a.txt"],
            "skipped": {"c.txt": "boom"},
            "orphans": ["z.txt"],
            "layers": {"a.txt": [layer]},
        }
        report = OverrideReport.model_validate(written)
        assert report.model_dump() == written
        assert report.model_dump(mode="json", by_alias=True) == written
        assert report.model_dump_json() == json.dumps(written, separators=(",", ":"))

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
