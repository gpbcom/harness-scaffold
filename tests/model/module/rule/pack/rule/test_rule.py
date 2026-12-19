from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.pack.rule.exception import (
    SEInvalidRulePackRuleException,
    SERulePackRuleIdMismatch,
    SERulePackRuleInvalidDefinition,
    SERulePackRuleInvalidEntry,
    SERulePackRuleInvalidPage,
)
from hscaffold.model.module.rule.pack.rule.rule import RulePackRule


def an_entry(identifier: str = "RULE-1") -> RuleEntry:
    return RuleEntry(id=identifier, title="A title", statement="A statement.")


def a_definition(identifier: str = "RULE-1") -> RuleDefinition:
    return RuleDefinition.model_validate(
        {
            "id": identifier,
            "examples": {"broken": "a.py", "clean": "b.py"},
            "enforcers": [{"kind": "pattern", "what": "forbids it", "pattern": "TODO"}],
        }
    )


def a_data() -> Dict[str, JsonValue]:
    return {"entry": an_entry(), "page": "# RULE-1\n", "definition": a_definition()}  # type: ignore[dict-item]


class TestRulePackRule:
    def test_defaults(self) -> None:
        rule = RulePackRule.model_validate(a_data())

        assert rule.id == "RULE-1"
        assert rule.entry == an_entry()
        assert rule.definition == a_definition()

    def test_full_valid_construction(self) -> None:
        rule = RulePackRule(entry=an_entry("TKT-7"), page="  # TKT-7\n\nBody.\n", definition=a_definition("TKT-7"))

        assert rule.id == "TKT-7"
        assert rule.page == "  # TKT-7\n\nBody.\n"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("entry", SERulePackRuleInvalidEntry),
            ("page", SERulePackRuleInvalidPage),
            ("definition", SERulePackRuleInvalidDefinition),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = None

        with pytest.raises(exception):
            RulePackRule.model_validate(data)

    @pytest.mark.parametrize("field", ["entry", "page", "definition"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        data = a_data()
        del data[field]

        with pytest.raises(ValidationError):
            RulePackRule.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("entry", 5, SERulePackRuleInvalidEntry),
            ("entry", "RULE-1", SERulePackRuleInvalidEntry),
            ("page", "", SERulePackRuleInvalidPage),
            ("page", "  \n ", SERulePackRuleInvalidPage),
            ("page", 5, SERulePackRuleInvalidPage),
            ("page", ["a"], SERulePackRuleInvalidPage),
            ("definition", 5, SERulePackRuleInvalidDefinition),
            ("definition", "RULE-1", SERulePackRuleInvalidDefinition),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            RulePackRule.model_validate(data)

    def test_an_entry_and_a_definition_with_two_different_ids_are_refused(self) -> None:
        with pytest.raises(SERulePackRuleIdMismatch):
            RulePackRule(entry=an_entry("RULE-1"), page="# Page", definition=a_definition("RULE-2"))

    @pytest.mark.parametrize(
        "exception",
        [
            SERulePackRuleIdMismatch,
            SERulePackRuleInvalidDefinition,
            SERulePackRuleInvalidEntry,
            SERulePackRuleInvalidPage,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRulePackRuleException)
        assert issubclass(SEInvalidRulePackRuleException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RulePackRule.model_validate(data)

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        rule = RulePackRule.model_validate(a_data())

        with pytest.raises(ValidationError):
            rule.page = "other"

    def test_round_trip(self) -> None:
        rule = RulePackRule.model_validate(a_data())

        assert RulePackRule.model_validate(rule.model_dump()) == rule
        assert RulePackRule.model_validate_json(rule.model_dump_json()) == rule
