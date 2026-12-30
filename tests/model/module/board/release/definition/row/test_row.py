from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.definition.row.exception import (
    SEInvalidReleaseRowException,
    SEReleaseRowInvalidArtefacts,
    SEReleaseRowInvalidLine,
    SEReleaseRowInvalidName,
    SEReleaseRowInvalidReachedWhen,
    SEReleaseRowInvalidVersion,
)
from hscaffold.model.module.board.release.definition.row.row import ReleaseRow

TEXT_FIELDS = ["version", "name", "reached_when", "artefacts"]


def a_row(**changes: JsonValue) -> ReleaseRow:
    data: Dict[str, JsonValue] = {
        "line": 4,
        "version": "1.0.0",
        "name": "First release",
        "reached_when": "P1",
        "artefacts": "all",
    }
    data.update(changes)
    return ReleaseRow.model_validate(data)


class TestReleaseRow:
    def test_defaults(self) -> None:
        row = ReleaseRow(line=1)
        assert (row.line, row.version, row.name, row.reached_when, row.artefacts) == (1, "", "", "", "")
        assert ReleaseRow.LINE_MIN == 1

    def test_a_missing_line_is_refused(self) -> None:
        with pytest.raises((SEInvalidReleaseRowException, ValidationError)):
            ReleaseRow.model_validate({})

    def test_full_valid_construction(self) -> None:
        row = ReleaseRow(line=4, version="1.0.0", name="First release", reached_when="P1", artefacts="all")
        assert (row.line, row.version, row.name, row.reached_when, row.artefacts) == (
            4,
            "1.0.0",
            "First release",
            "P1",
            "all",
        )

    @pytest.mark.parametrize("field", TEXT_FIELDS)
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(a_row(**{field: None}), field) == ""

    def test_a_line_set_to_none_is_refused(self) -> None:
        with pytest.raises(SEReleaseRowInvalidLine):
            a_row(line=None)

    @pytest.mark.parametrize("field", TEXT_FIELDS)
    def test_the_cells_are_stripped(self, field: str) -> None:
        assert getattr(a_row(**{field: "  a cell  "}), field) == "a cell"

    def test_a_cell_that_is_not_a_valid_release_is_kept_as_written(self) -> None:
        row = a_row(version="v1", name="", reached_when="soon", artefacts="a, , b")
        assert (row.version, row.name, row.reached_when, row.artefacts) == ("v1", "", "soon", "a, , b")

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("line", 0, SEReleaseRowInvalidLine),
            ("line", -1, SEReleaseRowInvalidLine),
            ("line", True, SEReleaseRowInvalidLine),
            ("line", "4", SEReleaseRowInvalidLine),
            ("line", 1.5, SEReleaseRowInvalidLine),
            ("version", 1, SEReleaseRowInvalidVersion),
            ("version", True, SEReleaseRowInvalidVersion),
            ("name", 3, SEReleaseRowInvalidName),
            ("name", ["a"], SEReleaseRowInvalidName),
            ("reached_when", 3, SEReleaseRowInvalidReachedWhen),
            ("reached_when", ["P1"], SEReleaseRowInvalidReachedWhen),
            ("artefacts", 3, SEReleaseRowInvalidArtefacts),
            ("artefacts", ["all"], SEReleaseRowInvalidArtefacts),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_row(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_row(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_row().line = 5

    @pytest.mark.parametrize(
        "exception",
        [
            SEReleaseRowInvalidArtefacts,
            SEReleaseRowInvalidLine,
            SEReleaseRowInvalidName,
            SEReleaseRowInvalidReachedWhen,
            SEReleaseRowInvalidVersion,
        ],
    )
    def test_each_row_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidReleaseRowException)
        assert issubclass(SEInvalidReleaseRowException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        row = a_row()
        assert ReleaseRow.model_validate(row.model_dump(mode="json")) == row
        assert ReleaseRow.model_validate_json(row.model_dump_json()) == row
