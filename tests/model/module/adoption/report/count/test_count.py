from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.module.adoption.report.count.count import ReportCount
from hscaffold.model.module.adoption.report.count.exception import (
    SEInvalidReportCountException,
    SEReportCountInvalidByOrigin,
    SEReportCountInvalidByStatus,
)
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus


class TestReportCount:
    def valid(self) -> Dict[str, JsonValue]:
        return {"by-status": {"confirmed": 18, "rejected": 2}, "by-origin": {"linter": 15, "ci": 5}}

    def test_defaults(self) -> None:
        count = ReportCount.model_validate({})

        assert count.by_status == []
        assert count.by_origin == []
        assert count.found == 0
        assert ReportCount.COUNT_MIN == 0

    def test_full_valid_construction(self) -> None:
        by_status = {status.value: 1 for status in ExtractedRuleStatus}
        by_origin = {origin.value: 0 for origin in ExtractedRuleOrigin}

        count = ReportCount.model_validate({"by-status": by_status, "by-origin": by_origin})

        assert count.by_status == [CountEntry(key=key, count=value) for key, value in by_status.items()]
        assert count.by_origin == [CountEntry(key=key, count=value) for key, value in by_origin.items()]
        assert count.found == len(ExtractedRuleStatus)

    def test_the_rules_found_are_the_sum_by_status(self) -> None:
        assert ReportCount.model_validate(self.valid()).found == 20

    def test_python_names_are_accepted_too(self) -> None:
        count = ReportCount.model_validate({"by_status": {"confirmed": 1}, "by_origin": {"ci": 1}})

        assert count.by_status == [CountEntry(key="confirmed", count=1)]
        assert count.by_origin == [CountEntry(key="ci", count=1)]

    @pytest.mark.parametrize(
        "entries",
        [[CountEntry(key="confirmed", count=2)], [{"key": "confirmed", "count": 2}]],
    )
    def test_a_list_of_entries_or_of_their_mappings_is_accepted(self, entries: JsonValue) -> None:
        count = ReportCount.model_validate({"by-status": entries})

        assert count.by_status == [CountEntry(key="confirmed", count=2)]
        assert count.found == 2

    @pytest.mark.parametrize("field", ["by-status", "by-origin"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = self.valid()
        del data[field]
        reference = ReportCount.model_validate(data)
        data[field] = None

        assert ReportCount.model_validate(data) == reference

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("by-status", "confirmed", SEReportCountInvalidByStatus),
            ("by-status", {"": 1}, SEReportCountInvalidByStatus),
            ("by-status", {"unknown": 1}, SEReportCountInvalidByStatus),
            ("by-status", {"ci": 1}, SEReportCountInvalidByStatus),
            ("by-status", {"confirmed": -1}, SEReportCountInvalidByStatus),
            ("by-status", {"confirmed": True}, SEReportCountInvalidByStatus),
            ("by-status", {"confirmed": "many"}, SEReportCountInvalidByStatus),
            ("by-status", {"confirmed": None}, SEReportCountInvalidByStatus),
            ("by-status", {"confirmed": 1, " confirmed ": 2}, SEReportCountInvalidByStatus),
            ("by-status", [{"key": "unknown", "count": 1}], SEReportCountInvalidByStatus),
            ("by-status", [{"key": "confirmed", "count": -1}], SEReportCountInvalidByStatus),
            (
                "by-status",
                [{"key": "confirmed", "count": 1}, {"key": "confirmed", "count": 2}],
                SEReportCountInvalidByStatus,
            ),
            ("by-origin", [{"key": "linter"}], SEReportCountInvalidByOrigin),
            (
                "by-origin",
                [{"key": "linter", "count": 1}, {"key": "linter", "count": 2}],
                SEReportCountInvalidByOrigin,
            ),
            ("by-origin", ["linter"], SEReportCountInvalidByOrigin),
            ("by-origin", {"": 1}, SEReportCountInvalidByOrigin),
            ("by-origin", {"unknown": 1}, SEReportCountInvalidByOrigin),
            ("by-origin", {"confirmed": 1}, SEReportCountInvalidByOrigin),
            ("by-origin", {"linter": -1}, SEReportCountInvalidByOrigin),
            ("by-origin", {"linter": False}, SEReportCountInvalidByOrigin),
            ("by-origin", {"linter": 1.5}, SEReportCountInvalidByOrigin),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception) as caught:
            ReportCount.model_validate(data)

        assert isinstance(caught.value, SEInvalidReportCountException)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["found"] = 20

        with pytest.raises(ValidationError):
            ReportCount.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        count = ReportCount.model_validate(self.valid())

        with pytest.raises(ValidationError):
            count.by_status = []

    def test_a_report_count_of_today_is_dumped_back_unchanged_in_its_order(self) -> None:
        count = ReportCount.model_validate(
            {"by-status": {"rejected": 2, "confirmed": 18}, "by-origin": {"ci": 5, "linter": 15}}
        )

        assert count.model_dump_json(by_alias=True) == (
            '{"by-status":{"rejected":2,"confirmed":18},"by-origin":{"ci":5,"linter":15}}'
        )

    def test_round_trip(self) -> None:
        count = ReportCount.model_validate(self.valid())

        written = count.model_dump(by_alias=True)

        assert written == self.valid()
        assert ReportCount.model_validate(written) == count
        assert ReportCount.model_validate_json(count.model_dump_json(by_alias=True)) == count
