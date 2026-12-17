from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.entry.exception import (
    SEInvalidRuleEntryException,
    SERuleEntryInvalidId,
    SERuleEntryInvalidLine,
    SERuleEntryInvalidRetired,
    SERuleEntryInvalidStatement,
    SERuleEntryInvalidTitle,
)


class TestRuleEntry:
    def test_defaults(self) -> None:
        entry = RuleEntry(id="TKT-1", title="Tests come first", statement="Write them first.")

        assert entry.retired is False
        assert entry.line is None

    def test_full_valid_construction(self) -> None:
        entry = RuleEntry(
            id="TKT-12", title="Tests come first.", statement="Write them.\nRun them.", retired=True, line=7
        )

        assert entry.id == "TKT-12"
        assert entry.title == "Tests come first"
        assert entry.statement == "Write them.\nRun them."
        assert entry.retired is True
        assert entry.line == 7

    def test_none_becomes_the_default(self) -> None:
        entry = RuleEntry.model_validate({"id": "TKT-1", "title": "A", "statement": "B", "retired": None, "line": None})

        assert entry.retired is False
        assert entry.line is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "tkt-1", SERuleEntryInvalidId),
            ("id", "TKT-0", SERuleEntryInvalidId),
            ("id", "TKT-01", SERuleEntryInvalidId),
            ("id", "TKT1", SERuleEntryInvalidId),
            ("id", "1-2", SERuleEntryInvalidId),
            ("id", "", SERuleEntryInvalidId),
            ("id", "   ", SERuleEntryInvalidId),
            ("id", 5, SERuleEntryInvalidId),
            ("id", True, SERuleEntryInvalidId),
            ("id", None, SERuleEntryInvalidId),
            ("title", "", SERuleEntryInvalidTitle),
            ("title", "   ", SERuleEntryInvalidTitle),
            ("title", ".", SERuleEntryInvalidTitle),
            ("title", "Two\nlines", SERuleEntryInvalidTitle),
            ("title", 5, SERuleEntryInvalidTitle),
            ("title", True, SERuleEntryInvalidTitle),
            ("statement", "", SERuleEntryInvalidStatement),
            ("statement", " \r\n ", SERuleEntryInvalidStatement),
            ("statement", 5, SERuleEntryInvalidStatement),
            ("statement", ["a"], SERuleEntryInvalidStatement),
            ("retired", "yes", SERuleEntryInvalidRetired),
            ("retired", 1, SERuleEntryInvalidRetired),
            ("line", True, SERuleEntryInvalidLine),
            ("line", 0, SERuleEntryInvalidLine),
            ("line", -3, SERuleEntryInvalidLine),
            ("line", "4", SERuleEntryInvalidLine),
            ("line", 1.5, SERuleEntryInvalidLine),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"id": "TKT-1", "title": "A title", "statement": "A statement."}
        data[field] = value

        with pytest.raises(exception):
            RuleEntry.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SERuleEntryInvalidId,
            SERuleEntryInvalidLine,
            SERuleEntryInvalidRetired,
            SERuleEntryInvalidStatement,
            SERuleEntryInvalidTitle,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleEntryException)
        assert issubclass(SEInvalidRuleEntryException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleEntry.model_validate({"id": "TKT-1", "title": "A", "statement": "B", "colour": "red"})

    def test_a_missing_required_field_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            RuleEntry.model_validate({"id": "TKT-1", "title": "A"})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        entry = RuleEntry(id="TKT-1", title="A", statement="B")

        with pytest.raises(ValidationError):
            entry.title = "C"

    def test_round_trip(self) -> None:
        entry = RuleEntry(id="TKT-3", title="A title", statement="One.\nTwo.", retired=True, line=9)

        assert RuleEntry.model_validate(entry.model_dump()) == entry
        assert RuleEntry.model_validate_json(entry.model_dump_json()) == entry

    def test_the_title_loses_one_trailing_full_stop(self) -> None:
        assert RuleEntry(id="TKT-1", title="Tests come first.", statement="B").title == "Tests come first"

    def test_the_title_loses_only_one_trailing_full_stop(self) -> None:
        assert RuleEntry(id="TKT-1", title="Wait..", statement="B").title == "Wait."

    def test_the_id_and_title_are_stripped(self) -> None:
        entry = RuleEntry(id="  TKT-1 ", title="  A title.  ", statement="B")

        assert entry.id == "TKT-1"
        assert entry.title == "A title"

    def test_crlf_and_cr_in_a_statement_become_lf(self) -> None:
        entry = RuleEntry(id="TKT-1", title="A", statement="One.\r\nTwo.\rThree.")

        assert entry.statement == "One.\nTwo.\nThree."

    def test_each_line_of_a_statement_is_right_stripped_and_the_whole_stripped(self) -> None:
        entry = RuleEntry(id="TKT-1", title="A", statement="\n  One.   \r\n  Two.  \n\n")

        assert entry.statement == "One.\n  Two."

    def test_the_anchor_is_the_lowercase_id(self) -> None:
        assert RuleEntry(id="TKT-12", title="A", statement="B").anchor == "tkt-12"

    @pytest.mark.parametrize(
        ("identifier", "prefix", "number"),
        [("TKT-12", "TKT", 12), ("D-3", "D", 3), ("AB1-C2-45", "AB1-C2", 45)],
    )
    def test_the_prefix_and_the_number_split_the_id_at_the_last_dash(
        self, identifier: str, prefix: str, number: int
    ) -> None:
        entry = RuleEntry(id=identifier, title="A", statement="B")

        assert entry.prefix == prefix
        assert entry.number == number

    @pytest.mark.parametrize(
        ("statement", "lines"),
        [("One.", 1), ("One.\nTwo.", 2), ("One.\r\nTwo.\r\nThree.", 3)],
    )
    def test_the_statement_lines_count_the_lines_of_the_statement(self, statement: str, lines: int) -> None:
        assert RuleEntry(id="TKT-1", title="A", statement=statement).statement_lines == lines

    def test_the_properties_are_not_written_by_model_dump(self) -> None:
        dumped = RuleEntry(id="TKT-1", title="A", statement="B").model_dump()

        assert set(dumped) == {"id", "title", "statement", "retired", "line"}

    def test_a_line_of_one_is_accepted(self) -> None:
        assert RuleEntry(id="TKT-1", title="A", statement="B", line=RuleEntry.LINE_MIN).line == 1

    def test_the_id_pattern_is_pinned(self) -> None:
        assert RuleEntry.ID_PATTERN == r"^[A-Z][A-Z0-9]*-[1-9][0-9]*$"
