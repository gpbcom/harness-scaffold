from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.contradiction.statement.exception import (
    SEContradictionStatementInvalidIds,
    SEContradictionStatementInvalidLine,
    SEContradictionStatementInvalidPage,
    SEContradictionStatementInvalidText,
    SEContradictionStatementInvalidValues,
    SEInvalidContradictionStatementException,
)
from hscaffold.model.module.spec.contradiction.statement.statement import ContradictionStatement
from hscaffold.model.module.spec.contradiction.value.value import StatementValue

VALUE: Dict[str, JsonValue] = {"kind": "number", "unit": "second", "value": "30", "span": "30 seconds"}
VALID: Dict[str, JsonValue] = {
    "page": "docs/specs/a.md",
    "line": 12,
    "text": "The timeout is 30 seconds.",
    "ids": ["UC-F1-01", "BR-F1-02"],
    "values": [VALUE],
}


def a_statement(**changes: Union[JsonValue, List[StatementValue], List[str]]) -> ContradictionStatement:
    data: Dict[str, Union[JsonValue, List[StatementValue], List[str]]] = {**VALID}
    data.update(changes)
    return ContradictionStatement.model_validate(data)


class TestContradictionStatement:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "values"}
        assert ContradictionStatement.model_validate(values).values == []
        assert ContradictionStatement.LINE_MIN == 1

    @pytest.mark.parametrize("field", ["page", "line", "text", "ids"])
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            ContradictionStatement.model_validate(values)

    def test_full_valid_construction(self) -> None:
        statement = ContradictionStatement(
            page="a/b.md",
            line=3,
            text="Text.",
            ids=["X-1"],
            values=[StatementValue.model_validate(VALUE)],
        )
        assert (statement.page, statement.line, statement.text, statement.ids) == ("a/b.md", 3, "Text.", ["X-1"])
        assert statement.values == [StatementValue.model_validate(VALUE)]

    def test_none_becomes_the_default(self) -> None:
        assert a_statement(values=None).values == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("page", "", SEContradictionStatementInvalidPage),
            ("page", "   ", SEContradictionStatementInvalidPage),
            ("page", 3, SEContradictionStatementInvalidPage),
            ("page", "/a/b.md", SEContradictionStatementInvalidPage),
            ("page", "a\\b.md", SEContradictionStatementInvalidPage),
            ("page", "a/../b.md", SEContradictionStatementInvalidPage),
            ("page", "../b.md", SEContradictionStatementInvalidPage),
            ("line", 0, SEContradictionStatementInvalidLine),
            ("line", -1, SEContradictionStatementInvalidLine),
            ("line", True, SEContradictionStatementInvalidLine),
            ("line", "3", SEContradictionStatementInvalidLine),
            ("text", "", SEContradictionStatementInvalidText),
            ("text", "   ", SEContradictionStatementInvalidText),
            ("text", "a\nb", SEContradictionStatementInvalidText),
            ("text", 3, SEContradictionStatementInvalidText),
            ("ids", [], SEContradictionStatementInvalidIds),
            ("ids", [""], SEContradictionStatementInvalidIds),
            ("ids", ["a b"], SEContradictionStatementInvalidIds),
            ("ids", [3], SEContradictionStatementInvalidIds),
            ("ids", "X-1", SEContradictionStatementInvalidIds),
            ("values", "x", SEContradictionStatementInvalidValues),
            ("values", [3], SEContradictionStatementInvalidValues),
            ("values", ["x"], SEContradictionStatementInvalidValues),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_statement(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_statement(colour="red")

    def test_the_ids_are_stored_sorted_and_unique(self) -> None:
        assert a_statement(ids=["B-2", "A-1", "B-2"]).ids == ["A-1", "B-2"]

    def test_the_ids_are_stripped(self) -> None:
        assert a_statement(ids=[" A-1 "]).ids == ["A-1"]

    def test_the_page_and_the_text_are_stripped(self) -> None:
        statement = a_statement(page=" a/b.md ", text=" Text. ")
        assert (statement.page, statement.text) == ("a/b.md", "Text.")

    def test_a_value_is_built_from_a_mapping(self) -> None:
        assert isinstance(a_statement().values[0], StatementValue)

    def test_a_value_instance_is_kept(self) -> None:
        value = StatementValue.model_validate(VALUE)
        assert a_statement(values=[value]).values == [value]

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_statement().line = 4

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEContradictionStatementInvalidIds,
            SEContradictionStatementInvalidLine,
            SEContradictionStatementInvalidPage,
            SEContradictionStatementInvalidText,
            SEContradictionStatementInvalidValues,
        ):
            assert issubclass(exception, SEInvalidContradictionStatementException)
        assert issubclass(SEInvalidContradictionStatementException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        statement = a_statement()
        assert ContradictionStatement.model_validate(statement.model_dump(by_alias=True)) == statement
        assert ContradictionStatement.model_validate_json(statement.model_dump_json(by_alias=True)) == statement
