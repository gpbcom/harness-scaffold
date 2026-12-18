from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.spec.coverage.row.exception import (
    SEInvalidSpecCoverageRowException,
    SESpecCoverageRowInvalidCoveredBy,
    SESpecCoverageRowInvalidEvidenceLine,
    SESpecCoverageRowInvalidFile,
    SESpecCoverageRowInvalidItem,
    SESpecCoverageRowInvalidKind,
    SESpecCoverageRowInvalidRowLine,
)
from hscaffold.model.module.spec.coverage.row.row import SpecCoverageRow

VALID: Dict[str, JsonValue] = {
    "kind": "class",
    "item": "Customer",
    "file": "src/app/customer.py",
    "evidence_line": 12,
    "covered_by": "docs/specs/02-functional/f01/data/e-f1-01.md",
    "row_line": 5,
}


def a_row(**changes: JsonValue) -> SpecCoverageRow:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return SpecCoverageRow.model_validate(data)


class TestSpecCoverageRow:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "covered_by"}
        row = SpecCoverageRow.model_validate(values)
        assert row.covered_by == ""
        assert SpecCoverageRow.LINE_MIN == 1

    @pytest.mark.parametrize("field", ["kind", "item", "file", "evidence_line", "row_line"])
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            SpecCoverageRow.model_validate(values)

    def test_full_valid_construction(self) -> None:
        row = SpecCoverageRow(
            kind=CodeItemKind.FUNCTION,
            item="make",
            file="a/b.py",
            evidence_line=2,
            covered_by="a.md",
            row_line=9,
        )
        assert row.kind is CodeItemKind.FUNCTION
        assert (row.item, row.file, row.evidence_line, row.covered_by, row.row_line) == ("make", "a/b.py", 2, "a.md", 9)

    def test_none_becomes_the_default(self) -> None:
        assert a_row(covered_by=None).covered_by == ""

    @pytest.mark.parametrize("field", ["kind", "item", "file", "evidence_line", "row_line"])
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidSpecCoverageRowException):
            a_row(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", "unknown", SESpecCoverageRowInvalidKind),
            ("kind", 3, SESpecCoverageRowInvalidKind),
            ("item", "", SESpecCoverageRowInvalidItem),
            ("item", "   ", SESpecCoverageRowInvalidItem),
            ("item", 3, SESpecCoverageRowInvalidItem),
            ("file", "", SESpecCoverageRowInvalidFile),
            ("file", 3, SESpecCoverageRowInvalidFile),
            ("file", "a\\b.py", SESpecCoverageRowInvalidFile),
            ("file", "/a/b.py", SESpecCoverageRowInvalidFile),
            ("evidence_line", 0, SESpecCoverageRowInvalidEvidenceLine),
            ("evidence_line", -1, SESpecCoverageRowInvalidEvidenceLine),
            ("evidence_line", True, SESpecCoverageRowInvalidEvidenceLine),
            ("evidence_line", "3", SESpecCoverageRowInvalidEvidenceLine),
            ("covered_by", 3, SESpecCoverageRowInvalidCoveredBy),
            ("covered_by", ["a.md"], SESpecCoverageRowInvalidCoveredBy),
            ("row_line", 0, SESpecCoverageRowInvalidRowLine),
            ("row_line", True, SESpecCoverageRowInvalidRowLine),
            ("row_line", "3", SESpecCoverageRowInvalidRowLine),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_row(**{field: bad})

    def test_covered_by_may_be_empty(self) -> None:
        assert a_row(covered_by="").covered_by == ""

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_row(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_row().row_line = 4

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SESpecCoverageRowInvalidCoveredBy,
            SESpecCoverageRowInvalidEvidenceLine,
            SESpecCoverageRowInvalidFile,
            SESpecCoverageRowInvalidItem,
            SESpecCoverageRowInvalidKind,
            SESpecCoverageRowInvalidRowLine,
        ):
            assert issubclass(exception, SEInvalidSpecCoverageRowException)
        assert issubclass(SEInvalidSpecCoverageRowException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        row = a_row()
        assert SpecCoverageRow.model_validate(row.model_dump(by_alias=True)) == row
        assert SpecCoverageRow.model_validate_json(row.model_dump_json(by_alias=True)) == row
