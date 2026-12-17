from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.coverage.row.exception import (
    SECoverageRowInvalidCoveredBy,
    SECoverageRowInvalidGap,
    SECoverageRowInvalidGroup,
    SECoverageRowInvalidSource,
    SECoverageRowInvalidTopic,
    SEInvalidCoverageRowException,
)
from hscaffold.model.module.setup.interview.coverage.row.row import CoverageRow


def a_row() -> Dict[str, JsonValue]:
    return {
        "topic": "REQ-T01-01 A database, bucket and vector collection per company",
        "group": 1,
        "source": "docs/specs/03-technical/t01-tenancy/requirements.md",
        "covered-by": ["TT-29", "TT-34"],
    }


class TestCoverageRow:
    def test_defaults(self) -> None:
        data = a_row()
        del data["covered-by"]

        row = CoverageRow.model_validate(data)

        assert row.covered_by == []
        assert row.gap is None
        assert row.is_gap is False

    def test_full_valid_construction(self) -> None:
        row = CoverageRow.model_validate(
            {
                "topic": "  REQ-T01-02 A topic  ",
                "group": 5,
                "source": "  docs/specs/a.md  ",
                "covered-by": ["TT-29", "FT-12", "TT-100"],
            }
        )

        assert row.topic == "REQ-T01-02 A topic"
        assert row.group == 5
        assert row.source == "docs/specs/a.md"
        assert row.covered_by == ["TT-29", "FT-12", "TT-100"]
        assert row.gap is None
        assert row.is_gap is False

    def test_none_becomes_the_default(self) -> None:
        data = a_row()
        data["covered-by"] = None
        data["gap"] = None

        row = CoverageRow.model_validate(data)

        assert row.covered_by == []
        assert row.gap is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("topic", "", SECoverageRowInvalidTopic),
            ("topic", "   ", SECoverageRowInvalidTopic),
            ("topic", 5, SECoverageRowInvalidTopic),
            ("topic", None, SECoverageRowInvalidTopic),
            ("group", 0, SECoverageRowInvalidGroup),
            ("group", 6, SECoverageRowInvalidGroup),
            ("group", -1, SECoverageRowInvalidGroup),
            ("group", True, SECoverageRowInvalidGroup),
            ("group", False, SECoverageRowInvalidGroup),
            ("group", "one", SECoverageRowInvalidGroup),
            ("group", None, SECoverageRowInvalidGroup),
            ("source", "", SECoverageRowInvalidSource),
            ("source", "   ", SECoverageRowInvalidSource),
            ("source", 5, SECoverageRowInvalidSource),
            ("source", None, SECoverageRowInvalidSource),
            ("covered-by", "TT-29", SECoverageRowInvalidCoveredBy),
            ("covered-by", 5, SECoverageRowInvalidCoveredBy),
            ("covered-by", ["TT-1"], SECoverageRowInvalidCoveredBy),
            ("covered-by", ["XX-01"], SECoverageRowInvalidCoveredBy),
            ("covered-by", ["TT-29", "TT-29"], SECoverageRowInvalidCoveredBy),
            ("covered-by", [5], SECoverageRowInvalidCoveredBy),
            ("covered-by", [None], SECoverageRowInvalidCoveredBy),
            ("gap", "", SECoverageRowInvalidGap),
            ("gap", "   ", SECoverageRowInvalidGap),
            ("gap", 5, SECoverageRowInvalidGap),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_row()
        data[field] = value

        with pytest.raises(exception):
            CoverageRow.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = a_row()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            CoverageRow.model_validate(data)

    def test_rejects_a_missing_required_key(self) -> None:
        data = a_row()
        del data["topic"]

        with pytest.raises(ValidationError):
            CoverageRow.model_validate(data)

    def test_round_trip(self) -> None:
        row = CoverageRow.model_validate(a_row())

        assert CoverageRow.model_validate(row.model_dump()) == row
        assert CoverageRow.model_validate(row.model_dump(by_alias=True)) == row
        assert CoverageRow.model_validate_json(row.model_dump_json(by_alias=True)) == row

    def test_a_gap_with_a_covered_by_is_refused(self) -> None:
        data = a_row()
        data["gap"] = "Nothing in the catalogue covers it."

        with pytest.raises(SECoverageRowInvalidGap):
            CoverageRow.model_validate(data)

    def test_a_gap_with_an_empty_covered_by_is_accepted(self) -> None:
        data = a_row()
        data["covered-by"] = []
        data["gap"] = "  Nothing in the catalogue covers it.  "

        row = CoverageRow.model_validate(data)

        assert row.gap == "Nothing in the catalogue covers it."
        assert row.is_gap is True

    def test_a_row_without_covered_by_and_without_gap_is_accepted(self) -> None:
        data = a_row()
        data["covered-by"] = []

        row = CoverageRow.model_validate(data)

        assert row.covered_by == []
        assert row.is_gap is False

    def test_the_kebab_case_aliases_are_read_and_written(self) -> None:
        row = CoverageRow.model_validate(a_row())

        dumped = row.model_dump(by_alias=True)

        assert row.covered_by == ["TT-29", "TT-34"]
        assert dumped["covered-by"] == ["TT-29", "TT-34"]
        assert "covered_by" not in dumped

    def test_the_field_names_are_read_as_well_as_the_aliases(self) -> None:
        row = CoverageRow(topic="A topic", group=2, source="docs/a.md", covered_by=["TT-01"])

        assert row.covered_by == ["TT-01"]

    def test_the_model_is_frozen(self) -> None:
        row = CoverageRow.model_validate(a_row())

        with pytest.raises(ValidationError):
            row.group = 2

    @pytest.mark.parametrize(
        "exception",
        [
            SECoverageRowInvalidCoveredBy,
            SECoverageRowInvalidGap,
            SECoverageRowInvalidGroup,
            SECoverageRowInvalidSource,
            SECoverageRowInvalidTopic,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidCoverageRowException)
        assert issubclass(SEInvalidCoverageRowException, SEInvalidModelException)
