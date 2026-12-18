from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.definition.exception import (
    SEInvalidRuleDefinitionException,
    SERuleDefinitionInvalidBacklog,
)


def a_minimal_data() -> Dict[str, JsonValue]:
    return {
        "id": "RULE-1",
        "examples": {"broken": "a.py", "clean": "b.py"},
        "enforcers": [{"kind": "pattern", "what": "forbids it", "pattern": "TODO"}],
    }


class TestRuleDefinitionBacklog:
    def test_defaults(self) -> None:
        assert RuleDefinition.model_validate(a_minimal_data()).backlog == []

    def test_full_valid_construction(self) -> None:
        data = a_minimal_data()
        data["backlog"] = ["src/b.py", "src/a.py"]

        assert RuleDefinition.model_validate(data).backlog == ["src/a.py", "src/b.py"]

    def test_none_becomes_the_default(self) -> None:
        data = a_minimal_data()
        data["backlog"] = None

        assert RuleDefinition.model_validate(data).backlog == []

    @pytest.mark.parametrize(
        ("given", "expected"),
        [
            (["  src/a.py  "], ["src/a.py"]),
            (["src\\x\\a.py"], ["src/x/a.py"]),
            (["b.py", "a.py"], ["a.py", "b.py"]),
            (["a.py", "a.py", " a.py "], ["a.py"]),
            (["src\\a.py", "src/a.py"], ["src/a.py"]),
            ([], []),
        ],
    )
    def test_the_backlog_is_cleaned(self, given: List[str], expected: List[str]) -> None:
        data = a_minimal_data()
        data["backlog"] = list(given)

        assert RuleDefinition.model_validate(data).backlog == expected

    @pytest.mark.parametrize(
        "value",
        [
            "src/a.py",
            5,
            True,
            {"a.py": 1},
            [5],
            [None],
            [True],
            [""],
            ["   "],
            ["/src/a.py"],
            ["\\src\\a.py"],
            ["C:/src/a.py"],
            ["c:\\src\\a.py"],
            ["../a.py"],
            ["src/../a.py"],
            ["src\\..\\a.py"],
            ["a.py", ".."],
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        data = a_minimal_data()
        data["backlog"] = value

        with pytest.raises(SERuleDefinitionInvalidBacklog):
            RuleDefinition.model_validate(data)

    def test_the_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SERuleDefinitionInvalidBacklog, SEInvalidRuleDefinitionException)

    def test_round_trip(self) -> None:
        data = a_minimal_data()
        data["backlog"] = ["src/b.py", "src/a.py"]
        definition = RuleDefinition.model_validate(data)

        assert RuleDefinition.model_validate(definition.model_dump()) == definition
        assert RuleDefinition.model_validate_json(definition.model_dump_json()) == definition
        assert definition.model_dump()["backlog"] == ["src/a.py", "src/b.py"]

    def test_a_backlog_of_its_own_per_definition(self) -> None:
        first = RuleDefinition.model_validate(a_minimal_data())
        second = RuleDefinition.model_validate(a_minimal_data())

        assert first.backlog is not second.backlog
