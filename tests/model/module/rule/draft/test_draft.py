from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.draft.draft import RuleDraft
from hscaffold.model.module.rule.draft.example.example import RuleDraftExample
from hscaffold.model.module.rule.draft.exception import (
    SEInvalidRuleDraftException,
    SERuleDraftInvalidEnforcers,
    SERuleDraftInvalidExample,
    SERuleDraftInvalidScope,
    SERuleDraftInvalidSeverity,
    SERuleDraftInvalidText,
    SERuleDraftInvalidTitle,
)
from hscaffold.model.module.rule.enums import EnforcerKind, RuleSeverity
from hscaffold.model.module.rule.scope.scope import RuleScope


def a_draft_data() -> Dict[str, JsonValue]:
    return {
        "title": "No System.exit",
        "statement": "Code never calls System.exit.\nIt returns instead.",
        "why": "It kills the whole process.",
        "check": "A pattern finds the call.",
        "scope": {"paths": ["src/**"], "languages": ["java"]},
        "severity": "warning",
        "enforcers": [
            {"kind": "pattern", "what": "forbids a call", "pattern": {"expression": "System\\.exit"}},
            {"kind": "review", "path": "docs/review.md", "what": "a person reads it"},
        ],
        "broken": {"name": "src/Main.java", "text": "System.exit(1);\n"},
        "clean": {"name": "src/Main.java", "text": "return;\n"},
    }


def a_minimal_data() -> Dict[str, JsonValue]:
    return {
        "title": "No TODO",
        "statement": "No TODO is left.",
        "why": "It is forgotten.",
        "check": "A pattern finds it.",
        "enforcers": [{"kind": "pattern", "what": "forbids it", "pattern": "TODO"}],
        "broken": {"name": "a.py", "text": "# TODO\n"},
        "clean": {"name": "b.py", "text": "pass\n"},
    }


class TestRuleDraft:
    def test_defaults(self) -> None:
        draft = RuleDraft.model_validate(a_minimal_data())

        assert draft.title == "No TODO"
        assert draft.scope == RuleScope()
        assert draft.severity == RuleSeverity.ERROR
        assert [enforcer.kind for enforcer in draft.enforcers] == [EnforcerKind.PATTERN]
        assert draft.broken == RuleDraftExample(name="a.py", text="# TODO\n")
        assert draft.clean == RuleDraftExample(name="b.py", text="pass\n")

    def test_full_valid_construction(self) -> None:
        data = a_draft_data()
        data["title"] = "  No System.exit  "
        data["why"] = "\n  It kills the whole process.  \n"

        draft = RuleDraft.model_validate(data)

        assert draft.title == "No System.exit"
        assert draft.statement == "Code never calls System.exit.\nIt returns instead."
        assert draft.why == "It kills the whole process."
        assert draft.check == "A pattern finds the call."
        assert draft.scope == RuleScope(paths=["src/**"], languages=["java"])
        assert draft.severity == RuleSeverity.WARNING
        assert [enforcer.kind for enforcer in draft.enforcers] == [EnforcerKind.PATTERN, EnforcerKind.REVIEW]
        assert draft.broken.text == "System.exit(1);\n"

    def test_models_are_kept_as_given(self) -> None:
        scope = RuleScope(paths=["src/**"])
        broken = RuleDraftExample(name="a.py", text="x")
        clean = RuleDraftExample(name="b.py", text="y")
        data = a_minimal_data()
        data["scope"] = scope  # type: ignore[assignment]
        data["broken"] = broken  # type: ignore[assignment]
        data["clean"] = clean  # type: ignore[assignment]

        draft = RuleDraft.model_validate(data)

        assert draft.scope == scope
        assert draft.broken == broken
        assert draft.clean == clean

    def test_none_becomes_the_default(self) -> None:
        data = a_minimal_data()
        data["scope"] = None
        data["severity"] = None

        draft = RuleDraft.model_validate(data)

        assert draft.scope == RuleScope()
        assert draft.severity == RuleSeverity.ERROR

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("title", None, SERuleDraftInvalidTitle),
            ("title", 5, SERuleDraftInvalidTitle),
            ("title", "", SERuleDraftInvalidTitle),
            ("title", "   ", SERuleDraftInvalidTitle),
            ("title", "two\nlines", SERuleDraftInvalidTitle),
            ("statement", None, SERuleDraftInvalidText),
            ("statement", 5, SERuleDraftInvalidText),
            ("statement", " \n ", SERuleDraftInvalidText),
            ("why", None, SERuleDraftInvalidText),
            ("why", True, SERuleDraftInvalidText),
            ("why", "", SERuleDraftInvalidText),
            ("check", None, SERuleDraftInvalidText),
            ("check", ["a"], SERuleDraftInvalidText),
            ("check", "", SERuleDraftInvalidText),
            ("scope", "src/**", SERuleDraftInvalidScope),
            ("scope", 5, SERuleDraftInvalidScope),
            ("scope", {"paths": ["../x"]}, SERuleDraftInvalidScope),
            ("severity", "fatal", SERuleDraftInvalidSeverity),
            ("severity", 5, SERuleDraftInvalidSeverity),
            ("severity", True, SERuleDraftInvalidSeverity),
            ("enforcers", None, SERuleDraftInvalidEnforcers),
            ("enforcers", "pattern", SERuleDraftInvalidEnforcers),
            ("enforcers", [], SERuleDraftInvalidEnforcers),
            ("enforcers", [5], SERuleDraftInvalidEnforcers),
            ("enforcers", [{"kind": "nope", "what": "x"}], SERuleDraftInvalidEnforcers),
            ("enforcers", [{"kind": "command", "what": "x"}], SERuleDraftInvalidEnforcers),
            ("broken", None, SERuleDraftInvalidExample),
            ("broken", "a.py", SERuleDraftInvalidExample),
            ("broken", {"name": "a.py"}, SERuleDraftInvalidExample),
            ("broken", {"name": "../a.py", "text": "x"}, SERuleDraftInvalidExample),
            ("broken", {"name": "a.py", "text": " "}, SERuleDraftInvalidExample),
            ("clean", None, SERuleDraftInvalidExample),
            ("clean", 5, SERuleDraftInvalidExample),
            ("clean", {"text": "x"}, SERuleDraftInvalidExample),
            ("clean", {"name": "/a.py", "text": "x"}, SERuleDraftInvalidExample),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_minimal_data()
        data[field] = value

        with pytest.raises(exception):
            RuleDraft.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("title", SERuleDraftInvalidTitle),
            ("statement", SERuleDraftInvalidText),
            ("why", SERuleDraftInvalidText),
            ("check", SERuleDraftInvalidText),
            ("enforcers", SERuleDraftInvalidEnforcers),
            ("broken", SERuleDraftInvalidExample),
            ("clean", SERuleDraftInvalidExample),
        ],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = a_minimal_data()
        del data[field]

        with pytest.raises(exception):
            RuleDraft.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SERuleDraftInvalidEnforcers,
            SERuleDraftInvalidExample,
            SERuleDraftInvalidScope,
            SERuleDraftInvalidSeverity,
            SERuleDraftInvalidText,
            SERuleDraftInvalidTitle,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleDraftException)
        assert issubclass(SEInvalidRuleDraftException, SEInvalidModelException)

    def test_the_broken_and_the_clean_example_may_have_the_same_name(self) -> None:
        data = a_minimal_data()
        data["broken"] = {"name": "src/Main.java", "text": "bad"}
        data["clean"] = {"name": "src/Main.java", "text": "good"}

        draft = RuleDraft.model_validate(data)

        assert draft.broken.name == draft.clean.name == "src/Main.java"

    def test_rejects_unknown_keys(self) -> None:
        data = a_minimal_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RuleDraft.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        draft = RuleDraft.model_validate(a_minimal_data())

        with pytest.raises(ValidationError):
            draft.title = "Other"

    def test_round_trip(self) -> None:
        draft = RuleDraft.model_validate(a_draft_data())

        assert RuleDraft.model_validate(draft.model_dump()) == draft
        assert RuleDraft.model_validate_json(draft.model_dump_json()) == draft
