from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.definition.exception import (
    SEInvalidRuleDefinitionException,
    SERuleDefinitionInvalidEnforcers,
    SERuleDefinitionInvalidExamples,
    SERuleDefinitionInvalidId,
    SERuleDefinitionInvalidScope,
    SERuleDefinitionInvalidSeverity,
)
from hscaffold.model.module.rule.enums import EnforcerKind, RuleSeverity
from hscaffold.model.module.rule.example.example import RuleExamples
from hscaffold.model.module.rule.scope.scope import RuleScope


def a_definition_data() -> Dict[str, JsonValue]:
    return {
        "id": "RULE-12",
        "scope": {"paths": ["src/**"], "languages": ["java"]},
        "severity": "warning",
        "examples": {"broken": "rules/examples/RULE-12/broken/A.java", "clean": "rules/examples/RULE-12/clean/A.java"},
        "enforcers": [
            {"kind": "command", "what": "lints the file", "command": {"line": "lint {file}", "output": "exit-code"}},
            {"kind": "pattern", "what": "forbids a call", "pattern": {"expression": "System\\.exit"}},
            {"kind": "review", "path": "docs/review.md", "what": "a person reads it"},
        ],
    }


def a_minimal_data() -> Dict[str, JsonValue]:
    return {
        "id": "RULE-1",
        "examples": {"broken": "a.py", "clean": "b.py"},
        "enforcers": [{"kind": "pattern", "what": "forbids it", "pattern": "TODO"}],
    }


class TestRuleDefinition:
    def test_defaults(self) -> None:
        definition = RuleDefinition.model_validate(a_minimal_data())

        assert definition.id == "RULE-1"
        assert definition.scope == RuleScope()
        assert definition.severity == RuleSeverity.ERROR
        assert definition.examples == RuleExamples(broken="a.py", clean="b.py")
        assert [enforcer.kind for enforcer in definition.enforcers] == [EnforcerKind.PATTERN]

    def test_full_valid_construction(self) -> None:
        data = a_definition_data()
        data["id"] = "  RULE-12  "

        definition = RuleDefinition.model_validate(data)

        assert definition.id == "RULE-12"
        assert definition.scope == RuleScope(paths=["src/**"], languages=["java"])
        assert definition.severity == RuleSeverity.WARNING
        assert definition.examples.broken == "rules/examples/RULE-12/broken/A.java"
        assert [enforcer.kind for enforcer in definition.enforcers] == [
            EnforcerKind.COMMAND,
            EnforcerKind.PATTERN,
            EnforcerKind.REVIEW,
        ]

    def test_models_are_kept_as_given(self) -> None:
        scope = RuleScope(paths=["src/**"])
        examples = RuleExamples(broken="a.py", clean="b.py")
        data = a_minimal_data()
        data["scope"] = scope  # type: ignore[assignment]
        data["examples"] = examples  # type: ignore[assignment]

        definition = RuleDefinition.model_validate(data)

        assert definition.scope == scope
        assert definition.examples == examples

    def test_none_becomes_the_default(self) -> None:
        data = a_minimal_data()
        data["scope"] = None
        data["severity"] = None

        definition = RuleDefinition.model_validate(data)

        assert definition.scope == RuleScope()
        assert definition.severity == RuleSeverity.ERROR

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", None, SERuleDefinitionInvalidId),
            ("id", 5, SERuleDefinitionInvalidId),
            ("id", "", SERuleDefinitionInvalidId),
            ("id", "rule-1", SERuleDefinitionInvalidId),
            ("id", "RULE-01", SERuleDefinitionInvalidId),
            ("id", "RULE", SERuleDefinitionInvalidId),
            ("scope", "src/**", SERuleDefinitionInvalidScope),
            ("scope", 5, SERuleDefinitionInvalidScope),
            ("scope", {"paths": ["../x"]}, SERuleDefinitionInvalidScope),
            ("severity", "fatal", SERuleDefinitionInvalidSeverity),
            ("severity", 5, SERuleDefinitionInvalidSeverity),
            ("severity", True, SERuleDefinitionInvalidSeverity),
            ("examples", None, SERuleDefinitionInvalidExamples),
            ("examples", "a.py", SERuleDefinitionInvalidExamples),
            ("examples", {"broken": "a.py"}, SERuleDefinitionInvalidExamples),
            ("examples", {"broken": "a.py", "clean": "a.py"}, SERuleDefinitionInvalidExamples),
            ("enforcers", None, SERuleDefinitionInvalidEnforcers),
            ("enforcers", "pattern", SERuleDefinitionInvalidEnforcers),
            ("enforcers", [], SERuleDefinitionInvalidEnforcers),
            ("enforcers", [5], SERuleDefinitionInvalidEnforcers),
            ("enforcers", [{"kind": "nope", "what": "x"}], SERuleDefinitionInvalidEnforcers),
            ("enforcers", [{"kind": "command", "what": "x"}], SERuleDefinitionInvalidEnforcers),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_minimal_data()
        data[field] = value

        with pytest.raises(exception):
            RuleDefinition.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SERuleDefinitionInvalidId),
            ("examples", SERuleDefinitionInvalidExamples),
            ("enforcers", SERuleDefinitionInvalidEnforcers),
        ],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = a_minimal_data()
        del data[field]

        with pytest.raises(exception):
            RuleDefinition.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SERuleDefinitionInvalidEnforcers,
            SERuleDefinitionInvalidExamples,
            SERuleDefinitionInvalidId,
            SERuleDefinitionInvalidScope,
            SERuleDefinitionInvalidSeverity,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleDefinitionException)
        assert issubclass(SEInvalidRuleDefinitionException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_minimal_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RuleDefinition.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        definition = RuleDefinition.model_validate(a_minimal_data())

        with pytest.raises(ValidationError):
            definition.id = "RULE-2"

    def test_provable_enforcers_leave_out_the_review_one(self) -> None:
        definition = RuleDefinition.model_validate(a_definition_data())

        assert [enforcer.kind for enforcer in definition.provable_enforcers] == [
            EnforcerKind.COMMAND,
            EnforcerKind.PATTERN,
        ]

    def test_a_rule_with_only_a_review_has_no_provable_enforcer(self) -> None:
        data = a_minimal_data()
        data["enforcers"] = [{"kind": "review", "path": "docs/review.md", "what": "a person reads it"}]

        assert RuleDefinition.model_validate(data).provable_enforcers == []

    def test_round_trip(self) -> None:
        definition = RuleDefinition.model_validate(a_definition_data())

        assert RuleDefinition.model_validate(definition.model_dump()) == definition
        assert RuleDefinition.model_validate_json(definition.model_dump_json()) == definition
