from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.coverage.coverage import Coverage
from hscaffold.model.module.setup.interview.coverage.exception import (
    SECoverageDuplicateRow,
    SECoverageInvalidCheckedAgainst,
    SECoverageInvalidRows,
    SEInvalidCoverageException,
)
from hscaffold.model.module.setup.interview.coverage.row.exception import SECoverageRowInvalidGroup


def a_row(topic: str = "REQ-T01-01 A database per company", source: str = "docs/specs/a.md") -> Dict[str, JsonValue]:
    return {"topic": topic, "group": 1, "source": source, "covered-by": ["TT-29", "TT-34"]}


def a_coverage() -> Dict[str, JsonValue]:
    return {"checked-against": "2026-12-03", "rows": [a_row()]}


class TestCoverage:
    def test_defaults(self) -> None:
        coverage = Coverage.model_validate(a_coverage())

        assert coverage.checked_against == "2026-12-03"
        assert len(coverage.rows) == 1
        assert coverage.rows[0].gap is None
        assert coverage.rows[0].covered_by == ["TT-29", "TT-34"]

    def test_full_valid_construction(self) -> None:
        coverage = Coverage.model_validate(
            {
                "checked-against": "  2026-12-03  ",
                "rows": [a_row(), a_row(source="docs/specs/b.md"), a_row(topic="Another topic")],
            }
        )

        assert coverage.checked_against == "2026-12-03"
        assert [row.source for row in coverage.rows] == ["docs/specs/a.md", "docs/specs/b.md", "docs/specs/a.md"]
        assert coverage.rows[2].topic == "Another topic"

    def test_none_becomes_the_default(self) -> None:
        row = a_row()
        row["covered-by"] = None
        row["gap"] = None

        coverage = Coverage.model_validate({"checked-against": "2026-12-03", "rows": [row]})

        assert coverage.rows[0].covered_by == []
        assert coverage.rows[0].gap is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("checked-against", "", SECoverageInvalidCheckedAgainst),
            ("checked-against", "   ", SECoverageInvalidCheckedAgainst),
            ("checked-against", 5, SECoverageInvalidCheckedAgainst),
            ("checked-against", None, SECoverageInvalidCheckedAgainst),
            ("rows", [], SECoverageInvalidRows),
            ("rows", "a row", SECoverageInvalidRows),
            ("rows", 5, SECoverageInvalidRows),
            ("rows", {"topic": "a"}, SECoverageInvalidRows),
            ("rows", None, SECoverageInvalidRows),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_coverage()
        data[field] = value

        with pytest.raises(exception):
            Coverage.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = a_coverage()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            Coverage.model_validate(data)

    def test_round_trip(self) -> None:
        coverage = Coverage.model_validate(a_coverage())

        assert Coverage.model_validate(coverage.model_dump()) == coverage
        assert Coverage.model_validate(coverage.model_dump(by_alias=True)) == coverage
        assert Coverage.model_validate_json(coverage.model_dump_json(by_alias=True)) == coverage

    def test_two_rows_with_the_same_topic_and_source_are_refused(self) -> None:
        data = a_coverage()
        data["rows"] = [a_row(), a_row()]

        with pytest.raises(SECoverageDuplicateRow) as raised:
            Coverage.model_validate(data)

        assert "REQ-T01-01 A database per company" in str(raised.value)
        assert "docs/specs/a.md" in str(raised.value)

    def test_the_same_topic_in_two_sources_is_accepted(self) -> None:
        data = a_coverage()
        data["rows"] = [a_row(), a_row(source="docs/specs/b.md")]

        assert len(Coverage.model_validate(data).rows) == 2

    def test_a_bad_row_is_refused_with_the_rows_own_exception(self) -> None:
        bad = a_row()
        bad["group"] = 0
        data = a_coverage()
        data["rows"] = [bad]

        with pytest.raises(SECoverageRowInvalidGroup):
            Coverage.model_validate(data)

    def test_the_kebab_case_aliases_are_what_is_written(self) -> None:
        dumped = Coverage.model_validate(a_coverage()).model_dump(by_alias=True)

        assert dumped["checked-against"] == "2026-12-03"
        assert "checked_against" not in dumped

    def test_the_model_is_frozen(self) -> None:
        coverage = Coverage.model_validate(a_coverage())

        with pytest.raises(ValidationError):
            coverage.checked_against = "other"

    @pytest.mark.parametrize(
        "exception", [SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows]
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidCoverageException)
        assert issubclass(SEInvalidCoverageException, SEInvalidModelException)
