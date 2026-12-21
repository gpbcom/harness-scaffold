from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.linter.file.file import UnreadFile
from hscaffold.model.module.adoption.linter.outcome.exception import (
    SEInvalidLinterOutcomeException,
    SELinterOutcomeInvalidRules,
    SELinterOutcomeInvalidUnread,
)
from hscaffold.model.module.adoption.linter.outcome.outcome import LinterOutcome
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.source import RuleSource

SOURCE: Dict[str, JsonValue] = {"kind": "linter-config", "path": "ruff.toml", "line_start": 3, "read_by": "ruff"}
RULE: Dict[str, JsonValue] = {
    "id": "AR-01",
    "statement": "Lines are at most 120 characters.",
    "origin": "linter",
    "sources": [SOURCE],
}
UNREAD: Dict[str, JsonValue] = {
    "path": ".eslintrc.json",
    "read-by": "eslint",
    "reason": "unparsable",
    "message": ".eslintrc.json could not be parsed at line 4.",
}


class TestLinterOutcome:
    def test_defaults(self) -> None:
        outcome = LinterOutcome()

        assert outcome.rules == []
        assert outcome.unread == []

    def test_full_valid_construction(self) -> None:
        rule = ExtractedRule.model_validate(RULE)
        unread = UnreadFile.model_validate(UNREAD)

        outcome = LinterOutcome.model_validate({"rules": [rule, RULE], "unread": (unread, UNREAD)})

        assert len(outcome.rules) == 2
        assert all(isinstance(item, ExtractedRule) for item in outcome.rules)
        assert outcome.rules[0].sources[0] == RuleSource.model_validate(SOURCE)
        assert outcome.unread == [unread, unread]

    @pytest.mark.parametrize("field", ["rules", "unread"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(LinterOutcome.model_validate({field: None}), field) == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("rules", "AR-01", SELinterOutcomeInvalidRules),
            ("rules", 5, SELinterOutcomeInvalidRules),
            ("rules", {"id": "AR-01"}, SELinterOutcomeInvalidRules),
            ("rules", [5], SELinterOutcomeInvalidRules),
            ("rules", ["AR-01"], SELinterOutcomeInvalidRules),
            ("unread", ".eslintrc.json", SELinterOutcomeInvalidUnread),
            ("unread", 5, SELinterOutcomeInvalidUnread),
            ("unread", {"path": "a"}, SELinterOutcomeInvalidUnread),
            ("unread", [5], SELinterOutcomeInvalidUnread),
            ("unread", ["a.json"], SELinterOutcomeInvalidUnread),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            LinterOutcome.model_validate({field: value})

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        assert issubclass(SELinterOutcomeInvalidRules, SEInvalidLinterOutcomeException)
        assert issubclass(SELinterOutcomeInvalidUnread, SEInvalidLinterOutcomeException)
        assert issubclass(SEInvalidLinterOutcomeException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LinterOutcome.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            LinterOutcome().rules = []

    def test_round_trip(self) -> None:
        outcome = LinterOutcome.model_validate({"rules": [RULE], "unread": [UNREAD]})

        written = outcome.model_dump(by_alias=True)

        assert written["unread"][0]["read-by"] == "eslint"
        assert LinterOutcome.model_validate(written) == outcome
        assert LinterOutcome.model_validate(outcome.model_dump()) == outcome
        assert LinterOutcome.model_validate_json(outcome.model_dump_json()) == outcome
