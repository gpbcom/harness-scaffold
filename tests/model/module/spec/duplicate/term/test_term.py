from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.duplicate.term.exception import (
    SEInvalidTermAliasesException,
    SETermAliasesInvalidAliases,
    SETermAliasesInvalidTerm,
)
from hscaffold.model.module.spec.duplicate.term.term import TermAliases


def the_aliases(**changes: JsonValue) -> TermAliases:
    data: Dict[str, JsonValue] = {"term": "buyer", "aliases": ["client", "purchaser"]}
    data.update(changes)
    return TermAliases.model_validate(data)


class TestTermAliases:
    def test_defaults(self) -> None:
        assert TermAliases.model_validate({"term": "buyer"}).aliases == []
        with pytest.raises(ValidationError):
            TermAliases.model_validate({})

    def test_full_valid_construction(self) -> None:
        found = TermAliases(term="buyer", aliases=["client", "purchaser"])
        assert (found.term, found.aliases) == ("buyer", ["client", "purchaser"])

    def test_none_becomes_the_default(self) -> None:
        assert the_aliases(aliases=None).aliases == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("term", None, SETermAliasesInvalidTerm),
            ("term", "", SETermAliasesInvalidTerm),
            ("term", "   ", SETermAliasesInvalidTerm),
            ("term", 7, SETermAliasesInvalidTerm),
            ("term", True, SETermAliasesInvalidTerm),
            ("aliases", "client", SETermAliasesInvalidAliases),
            ("aliases", 7, SETermAliasesInvalidAliases),
            ("aliases", True, SETermAliasesInvalidAliases),
            ("aliases", [7], SETermAliasesInvalidAliases),
            ("aliases", [""], SETermAliasesInvalidAliases),
            ("aliases", ["   "], SETermAliasesInvalidAliases),
            ("aliases", ["purchaser", "client"], SETermAliasesInvalidAliases),
            ("aliases", ["client", "client"], SETermAliasesInvalidAliases),
            ("aliases", ["client", " client "], SETermAliasesInvalidAliases),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            the_aliases(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            the_aliases(colour="red")

    def test_round_trip(self) -> None:
        found = the_aliases()
        assert TermAliases.model_validate(found.model_dump(mode="json")) == found
        assert TermAliases.model_validate_json(found.model_dump_json()) == found

    def test_the_term_and_the_aliases_are_stripped(self) -> None:
        found = the_aliases(term=" buyer ", aliases=[" client ", " purchaser "])
        assert (found.term, found.aliases) == ("buyer", ["client", "purchaser"])

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            the_aliases().term = "seller"

    @pytest.mark.parametrize("exception", [SETermAliasesInvalidAliases, SETermAliasesInvalidTerm])
    def test_each_term_aliases_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidTermAliasesException)
        assert issubclass(SEInvalidTermAliasesException, SEInvalidModelException)
