from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.scope.exception import (
    SEInvalidRuleScopeException,
    SERuleScopeInvalidLanguages,
    SERuleScopeInvalidPaths,
)
from hscaffold.model.module.rule.scope.scope import RuleScope


class TestRuleScope:
    def test_defaults(self) -> None:
        scope = RuleScope()

        assert scope.paths == ["**"]
        assert scope.languages == []

    def test_full_valid_construction(self) -> None:
        scope = RuleScope(paths=["  src/**/controllers/**  ", "tests/*.py"], languages=[" java ", "type-script"])

        assert scope.paths == ["src/**/controllers/**", "tests/*.py"]
        assert scope.languages == ["java", "type-script"]

    def test_none_becomes_the_default(self) -> None:
        scope = RuleScope.model_validate({"paths": None, "languages": None})

        assert scope.paths == ["**"]
        assert scope.languages == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("paths", "src/**", SERuleScopeInvalidPaths),
            ("paths", 5, SERuleScopeInvalidPaths),
            ("paths", [], SERuleScopeInvalidPaths),
            ("paths", [5], SERuleScopeInvalidPaths),
            ("paths", [""], SERuleScopeInvalidPaths),
            ("paths", ["   "], SERuleScopeInvalidPaths),
            ("paths", ["/src/**"], SERuleScopeInvalidPaths),
            ("paths", ["C:/src/**"], SERuleScopeInvalidPaths),
            ("paths", ["src\\**"], SERuleScopeInvalidPaths),
            ("paths", ["../src/**"], SERuleScopeInvalidPaths),
            ("paths", ["src/../**"], SERuleScopeInvalidPaths),
            ("languages", "java", SERuleScopeInvalidLanguages),
            ("languages", 5, SERuleScopeInvalidLanguages),
            ("languages", [5], SERuleScopeInvalidLanguages),
            ("languages", [""], SERuleScopeInvalidLanguages),
            ("languages", ["Java"], SERuleScopeInvalidLanguages),
            ("languages", ["1java"], SERuleScopeInvalidLanguages),
            ("languages", ["type_script"], SERuleScopeInvalidLanguages),
            ("languages", ["c++"], SERuleScopeInvalidLanguages),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {}
        data[field] = value

        with pytest.raises(exception):
            RuleScope.model_validate(data)

    @pytest.mark.parametrize("exception", [SERuleScopeInvalidLanguages, SERuleScopeInvalidPaths])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleScopeException)
        assert issubclass(SEInvalidRuleScopeException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleScope.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        scope = RuleScope()

        with pytest.raises(ValidationError):
            scope.languages = ["java"]

    def test_round_trip(self) -> None:
        scope = RuleScope(paths=["src/**"], languages=["python", "java"])

        assert RuleScope.model_validate(scope.model_dump()) == scope
        assert RuleScope.model_validate_json(scope.model_dump_json()) == scope
