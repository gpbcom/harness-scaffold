from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.example.example import RuleExamples
from hscaffold.model.module.rule.example.exception import (
    SEInvalidRuleExamplesException,
    SERuleExamplesInvalidBroken,
    SERuleExamplesInvalidClean,
    SERuleExamplesSamePath,
)


class TestRuleExamples:
    def test_defaults(self) -> None:
        examples = RuleExamples(broken="rules/broken/A.java", clean="rules/clean/A.java")

        assert examples.broken == "rules/broken/A.java"
        assert examples.clean == "rules/clean/A.java"

    def test_full_valid_construction(self) -> None:
        examples = RuleExamples(broken="  rules\\broken\\A.java  ", clean="  rules/clean/A.java ")

        assert examples.broken == "rules/broken/A.java"
        assert examples.clean == "rules/clean/A.java"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("broken", SERuleExamplesInvalidBroken), ("clean", SERuleExamplesInvalidClean)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"broken": "a.py", "clean": "b.py"}
        data[field] = None

        with pytest.raises(exception):
            RuleExamples.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("broken", SERuleExamplesInvalidBroken), ("clean", SERuleExamplesInvalidClean)],
    )
    @pytest.mark.parametrize("value", [None, 5, True, ["a.py"], "", "   ", "/a.py", "C:/a.py", "../a.py", "x/../a.py"])
    def test_rejects_bad_values(self, field: str, exception: Type[Exception], value: JsonValue) -> None:
        data: Dict[str, JsonValue] = {"broken": "a.py", "clean": "b.py"}
        data[field] = value

        with pytest.raises(exception):
            RuleExamples.model_validate(data)

    @pytest.mark.parametrize(
        ("data", "exception"),
        [
            ({"clean": "b.py"}, SERuleExamplesInvalidBroken),
            ({"broken": "a.py"}, SERuleExamplesInvalidClean),
        ],
    )
    def test_both_paths_are_required(self, data: Dict[str, JsonValue], exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            RuleExamples.model_validate(data)

    def test_the_same_path_for_both_is_refused(self) -> None:
        with pytest.raises(SERuleExamplesSamePath):
            RuleExamples(broken="a/x.py", clean="a/x.py")

    def test_the_same_path_written_two_ways_is_refused(self) -> None:
        with pytest.raises(SERuleExamplesSamePath):
            RuleExamples(broken="a\\x.py", clean="a/x.py")

    @pytest.mark.parametrize(
        "exception",
        [SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean, SERuleExamplesSamePath],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleExamplesException)
        assert issubclass(SEInvalidRuleExamplesException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleExamples.model_validate({"broken": "a.py", "clean": "b.py", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        examples = RuleExamples(broken="a.py", clean="b.py")

        with pytest.raises(ValidationError):
            examples.clean = "c.py"

    def test_round_trip(self) -> None:
        examples = RuleExamples(broken="a/broken.py", clean="a/clean.py")

        assert RuleExamples.model_validate(examples.model_dump()) == examples
        assert RuleExamples.model_validate_json(examples.model_dump_json()) == examples
