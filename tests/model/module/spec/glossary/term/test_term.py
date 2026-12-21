from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.glossary.term.exception import (
    SEGlossaryTermInvalidAliases,
    SEGlossaryTermInvalidDefinition,
    SEGlossaryTermInvalidPages,
    SEGlossaryTermInvalidTerm,
    SEInvalidGlossaryTermException,
)
from hscaffold.model.module.spec.glossary.term.term import GlossaryTerm


def a_term(**changes: JsonValue) -> GlossaryTerm:
    data: Dict[str, JsonValue] = {"term": "ticket", "definition": "A unit of work."}
    data.update(changes)
    return GlossaryTerm.model_validate(data)


class TestGlossaryTerm:
    def test_defaults(self) -> None:
        term = a_term()
        assert (term.term, term.definition, term.aliases, term.pages) == ("ticket", "A unit of work.", [], [])

    def test_full_valid_construction(self) -> None:
        term = GlossaryTerm(
            term="ticket",
            definition="A unit of work.",
            aliases=["task", "issue"],
            pages=["UC-F4-08", "BR-F4-10"],
        )
        assert term.term == "ticket"
        assert term.definition == "A unit of work."
        assert term.aliases == ["task", "issue"]
        assert term.pages == ["UC-F4-08", "BR-F4-10"]

    def test_none_becomes_the_default(self) -> None:
        term = a_term(aliases=None, pages=None)
        assert (term.aliases, term.pages) == ([], [])

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("term", "", SEGlossaryTermInvalidTerm),
            ("term", "   ", SEGlossaryTermInvalidTerm),
            ("term", "one\ntwo", SEGlossaryTermInvalidTerm),
            ("term", "one\rtwo", SEGlossaryTermInvalidTerm),
            ("term", True, SEGlossaryTermInvalidTerm),
            ("term", 7, SEGlossaryTermInvalidTerm),
            ("definition", "", SEGlossaryTermInvalidDefinition),
            ("definition", "   ", SEGlossaryTermInvalidDefinition),
            ("aliases", "task", SEGlossaryTermInvalidAliases),
            ("aliases", [""], SEGlossaryTermInvalidAliases),
            ("aliases", ["task", "Task"], SEGlossaryTermInvalidAliases),
            ("aliases", ["Ticket"], SEGlossaryTermInvalidAliases),
            ("pages", [""], SEGlossaryTermInvalidPages),
            ("pages", ["UC-F4-08", "UC-F4-08"], SEGlossaryTermInvalidPages),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_term(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_term(colour="red")

    def test_strings_are_stripped(self) -> None:
        term = a_term(term="  ticket  ", definition="  A unit.  ", aliases=["  task  "], pages=["  UC-F4-08  "])
        assert (term.term, term.definition, term.aliases, term.pages) == ("ticket", "A unit.", ["task"], ["UC-F4-08"])

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_term().term = "other"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEGlossaryTermInvalidAliases,
            SEGlossaryTermInvalidDefinition,
            SEGlossaryTermInvalidPages,
            SEGlossaryTermInvalidTerm,
        ):
            assert issubclass(exception, SEInvalidGlossaryTermException)
        assert issubclass(SEInvalidGlossaryTermException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        term = a_term(aliases=["task"], pages=["UC-F4-08"])
        assert GlossaryTerm.model_validate(term.model_dump()) == term
