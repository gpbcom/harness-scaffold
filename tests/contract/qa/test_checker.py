from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.contract.qa.checker import SchemaChecker

CASES: List[Dict[str, JsonValue]] = [
    {"name": "type", "schema": {"type": "string"}, "good": "a", "bad": 1},
    {"name": "type list", "schema": {"type": ["string", "null"]}, "good": None, "bad": 1},
    {"name": "enum", "schema": {"enum": ["a", "b"]}, "good": "a", "bad": "c"},
    {"name": "const", "schema": {"const": "a"}, "good": "a", "bad": "b"},
    {"name": "pattern", "schema": {"pattern": "^a+$"}, "good": "aa", "bad": "b"},
    {"name": "pattern searched", "schema": {"pattern": "b"}, "good": "abc", "bad": "xyz"},
    {"name": "minLength", "schema": {"minLength": 2}, "good": "ab", "bad": "a"},
    {"name": "minimum", "schema": {"minimum": 3}, "good": 3, "bad": 2},
    {"name": "minItems", "schema": {"minItems": 1}, "good": [1], "bad": []},
    {"name": "maxItems", "schema": {"maxItems": 1}, "good": [1], "bad": [1, 2]},
    {"name": "uniqueItems", "schema": {"uniqueItems": True}, "good": [1, 2], "bad": [1, 1]},
    {"name": "items", "schema": {"items": {"type": "string"}}, "good": ["a"], "bad": ["a", 2]},
    {"name": "propertyNames", "schema": {"propertyNames": {"pattern": "^[a-z]+$"}}, "good": {"a": 1}, "bad": {"A": 1}},
    {"name": "required", "schema": {"required": ["a"]}, "good": {"a": 1}, "bad": {}},
    {
        "name": "properties",
        "schema": {"properties": {"a": {"type": "integer"}}},
        "good": {"a": 1},
        "bad": {"a": "x"},
    },
    {"name": "additionalProperties false", "schema": {"additionalProperties": False}, "good": {}, "bad": {"a": 1}},
    {
        "name": "additionalProperties schema",
        "schema": {"additionalProperties": {"type": "integer"}},
        "good": {"a": 1},
        "bad": {"a": "x"},
    },
    {"name": "allOf", "schema": {"allOf": [{"type": "string"}, {"minLength": 2}]}, "good": "ab", "bad": "a"},
    {"name": "anyOf", "schema": {"anyOf": [{"type": "string"}, {"type": "integer"}]}, "good": 1, "bad": None},
    {"name": "not", "schema": {"not": {"const": 1}}, "good": 2, "bad": 1},
    {
        "name": "if and then",
        "schema": {"if": {"required": ["a"]}, "then": {"required": ["b"]}},
        "good": {"c": 1},
        "bad": {"a": 1},
    },
    {
        "name": "local reference",
        "schema": {"$defs": {"id": {"type": "string"}}, "properties": {"a": {"$ref": "#/$defs/id"}}},
        "good": {"a": "x"},
        "bad": {"a": 1},
    },
]


class TestSchemaChecker:
    @pytest.mark.parametrize("case", CASES, ids=[str(case["name"]) for case in CASES])
    def test_a_supported_keyword_accepts_a_good_value(self, case: Dict[str, JsonValue]) -> None:
        checker = SchemaChecker(case["schema"])  # type: ignore[arg-type]

        assert checker.unsupported() == []
        assert checker.problems(case["good"]) == []

    @pytest.mark.parametrize("case", CASES, ids=[str(case["name"]) for case in CASES])
    def test_a_supported_keyword_refuses_a_bad_value(self, case: Dict[str, JsonValue]) -> None:
        checker = SchemaChecker(case["schema"])  # type: ignore[arg-type]

        assert checker.problems(case["bad"]) != []

    def test_a_problem_starts_with_the_json_pointer_of_the_value(self) -> None:
        schema: Dict[str, JsonValue] = {"properties": {"a": {"items": {"type": "integer"}}}}

        problems = SchemaChecker(schema).problems({"a": [1, "x"]})

        assert len(problems) == 1
        assert problems[0].startswith("/a/1: ")

    def test_a_problem_of_the_root_has_the_empty_pointer(self) -> None:
        problems = SchemaChecker({"type": "object"}).problems("x")

        assert len(problems) == 1
        assert problems[0].startswith(": ")

    def test_a_missing_key_is_named_in_the_problem(self) -> None:
        problems = SchemaChecker({"required": ["run-key"]}).problems({})

        assert len(problems) == 1
        assert "run-key" in problems[0]

    def test_an_unknown_key_is_named_in_the_problem(self) -> None:
        problems = SchemaChecker({"additionalProperties": False}).problems({"extra": 1})

        assert len(problems) == 1
        assert "/extra" in problems[0]
        assert "extra" in problems[0]

    def test_a_failed_then_names_the_place_it_broke(self) -> None:
        schema: Dict[str, JsonValue] = {
            "if": {"properties": {"degraded": {"const": True}}, "required": ["degraded"]},
            "then": {"properties": {"status": {"not": {"const": "pass"}}}},
        }

        problems = SchemaChecker(schema).problems({"degraded": True, "status": "pass"})

        assert problems != []
        assert any("status" in problem for problem in problems)

    def test_an_unknown_keyword_is_reported_with_its_pointer(self) -> None:
        schema: Dict[str, JsonValue] = {"type": "object", "properties": {"a": {"type": "string", "format": "date"}}}

        assert SchemaChecker(schema).unsupported() == ["/properties/a/format"]

    def test_a_property_named_like_a_keyword_is_no_unknown_keyword(self) -> None:
        schema: Dict[str, JsonValue] = {"properties": {"format": {"type": "string"}}}

        assert SchemaChecker(schema).unsupported() == []

    def test_an_unknown_keyword_in_a_definition_is_reported(self) -> None:
        schema: Dict[str, JsonValue] = {"$defs": {"id": {"type": "string", "maxLength": 3}}}

        assert SchemaChecker(schema).unsupported() == ["/$defs/id/maxLength"]

    def test_true_is_no_integer(self) -> None:
        checker = SchemaChecker({"type": "integer"})

        assert checker.problems(True) != []
        assert checker.problems(1) == []

    def test_true_is_no_number(self) -> None:
        assert SchemaChecker({"type": "number"}).problems(True) != []

    def test_true_is_not_the_constant_one(self) -> None:
        assert SchemaChecker({"const": 1}).problems(True) != []

    def test_a_valid_instance_has_no_problem(self) -> None:
        schema: Dict[str, JsonValue] = {
            "type": "object",
            "required": ["id"],
            "additionalProperties": False,
            "properties": {"id": {"type": "string", "minLength": 1}},
        }

        assert SchemaChecker(schema).problems({"id": "x"}) == []
