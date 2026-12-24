from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.usage.line.exception import (
    SECitedLineInvalidLine,
    SECitedLineInvalidSpecIds,
    SEInvalidCitedLineException,
)
from hscaffold.model.module.spec.usage.line.line import CitedLine


def a_line(**changes: JsonValue) -> CitedLine:
    data: Dict[str, JsonValue] = {"line": 3, "spec_ids": ["U02", "E-F4-01"]}
    data.update(changes)
    return CitedLine.model_validate(data)


class TestCitedLine:
    @pytest.mark.parametrize("field", ["line", "spec_ids"])
    def test_defaults(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"line": 3, "spec_ids": ["U01"]}
        del data[field]
        with pytest.raises(ValidationError):
            CitedLine.model_validate(data)

    def test_full_valid_construction(self) -> None:
        cited = CitedLine(line=1, spec_ids=["U02", "E-F4-01", "U01"])
        assert (cited.line, cited.spec_ids) == (1, ["U02", "E-F4-01", "U01"])

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("line", SECitedLineInvalidLine), ("spec_ids", SECitedLineInvalidSpecIds)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_line(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("line", 0, SECitedLineInvalidLine),
            ("line", -1, SECitedLineInvalidLine),
            ("line", True, SECitedLineInvalidLine),
            ("line", "3", SECitedLineInvalidLine),
            ("line", 3.5, SECitedLineInvalidLine),
            ("spec_ids", [], SECitedLineInvalidSpecIds),
            ("spec_ids", "U01", SECitedLineInvalidSpecIds),
            ("spec_ids", 7, SECitedLineInvalidSpecIds),
            ("spec_ids", [7], SECitedLineInvalidSpecIds),
            ("spec_ids", [""], SECitedLineInvalidSpecIds),
            ("spec_ids", ["   "], SECitedLineInvalidSpecIds),
            ("spec_ids", ["U01", "U01"], SECitedLineInvalidSpecIds),
            ("spec_ids", ["U01", " U01 "], SECitedLineInvalidSpecIds),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_line(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_line(colour="red")

    def test_round_trip(self) -> None:
        cited = a_line()
        assert CitedLine.model_validate(cited.model_dump(mode="json")) == cited
        assert CitedLine.model_validate_json(cited.model_dump_json()) == cited

    def test_the_ids_are_stripped_and_kept_in_their_order(self) -> None:
        assert a_line(spec_ids=[" U02 ", "E-F4-01 ", " U01"]).spec_ids == ["U02", "E-F4-01", "U01"]

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_line().line = 4

    @pytest.mark.parametrize("exception", [SECitedLineInvalidLine, SECitedLineInvalidSpecIds])
    def test_each_cited_line_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidCitedLineException)
        assert issubclass(SEInvalidCitedLineException, SEInvalidModelException)
