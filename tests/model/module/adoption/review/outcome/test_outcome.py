from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.adoption.review.outcome.exception import (
    SEInvalidReviewOutcomeException,
    SEReviewOutcomeInvalidAccepted,
    SEReviewOutcomeInvalidCancelled,
    SEReviewOutcomeInvalidRules,
    SEReviewOutcomeInvalidWaitingItems,
)
from hscaffold.model.module.adoption.review.outcome.outcome import ReviewOutcome
from hscaffold.model.module.adoption.rule.rule import ExtractedRule

SOURCE: Dict[str, JsonValue] = {"kind": "ci", "path": "ci.yml", "line_start": 3, "read_by": "ci"}


class TestReviewOutcome:
    def rule(self, number: int, status: str) -> Dict[str, JsonValue]:
        return {
            "id": f"AR-{number:02d}",
            "statement": "Lines are at most 120 characters.",
            "origin": "linter",
            "status": status,
            "sources": [dict(SOURCE)],
        }

    def rules(self) -> List[JsonValue]:
        return [self.rule(1, "confirmed"), self.rule(2, "edited"), self.rule(3, "rejected")]

    def valid(self) -> Dict[str, JsonValue]:
        return {"rules": self.rules(), "accepted": [self.rule(1, "confirmed"), self.rule(2, "edited")]}

    def test_defaults(self) -> None:
        outcome = ReviewOutcome.model_validate({})

        assert outcome.rules == []
        assert outcome.accepted == []
        assert outcome.waiting_items == 0
        assert outcome.cancelled is False
        assert ReviewOutcome.WAITING_ITEMS_MIN == 0

    def test_full_valid_construction(self) -> None:
        outcome = ReviewOutcome.model_validate({**self.valid(), "waiting-items": 2, "cancelled": True})

        assert [rule.id for rule in outcome.rules] == ["AR-01", "AR-02", "AR-03"]
        assert [rule.id for rule in outcome.accepted] == ["AR-01", "AR-02"]
        assert all(isinstance(rule, ExtractedRule) for rule in outcome.rules)
        assert outcome.waiting_items == 2
        assert outcome.cancelled is True

    @pytest.mark.parametrize("field", ["rules", "accepted", "waiting-items", "cancelled"])
    def test_none_becomes_the_default(self, field: str) -> None:
        reference = ReviewOutcome.model_validate({})

        assert ReviewOutcome.model_validate({field: None}) == reference

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("rules", "AR-01", SEReviewOutcomeInvalidRules),
            ("rules", {"id": "AR-01"}, SEReviewOutcomeInvalidRules),
            ("rules", [5], SEReviewOutcomeInvalidRules),
            ("rules", ["AR-01"], SEReviewOutcomeInvalidRules),
            ("accepted", "AR-01", SEReviewOutcomeInvalidAccepted),
            ("accepted", {"id": "AR-01"}, SEReviewOutcomeInvalidAccepted),
            ("accepted", [5], SEReviewOutcomeInvalidAccepted),
            ("waiting-items", True, SEReviewOutcomeInvalidWaitingItems),
            ("waiting-items", False, SEReviewOutcomeInvalidWaitingItems),
            ("waiting-items", -1, SEReviewOutcomeInvalidWaitingItems),
            ("waiting-items", "2", SEReviewOutcomeInvalidWaitingItems),
            ("waiting-items", 1.5, SEReviewOutcomeInvalidWaitingItems),
            ("cancelled", "yes", SEReviewOutcomeInvalidCancelled),
            ("cancelled", 1, SEReviewOutcomeInvalidCancelled),
            ("cancelled", 0, SEReviewOutcomeInvalidCancelled),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ReviewOutcome.model_validate({field: value})

    def test_waiting_items_true_is_refused_naming_waiting_items(self) -> None:
        with pytest.raises(SEReviewOutcomeInvalidWaitingItems, match="waiting"):
            ReviewOutcome.model_validate({"waiting-items": True})

    def test_waiting_items_minus_one_is_refused_naming_waiting_items(self) -> None:
        with pytest.raises(SEReviewOutcomeInvalidWaitingItems, match="waiting"):
            ReviewOutcome.model_validate({"waiting-items": -1})

    def test_a_waiting_items_count_of_zero_is_accepted(self) -> None:
        assert ReviewOutcome.model_validate({"waiting-items": 0}).waiting_items == 0

    def test_an_accepted_rule_that_is_rejected_is_refused(self) -> None:
        data = self.valid()
        data["accepted"] = [self.rule(3, "rejected")]

        with pytest.raises(SEReviewOutcomeInvalidAccepted, match="accepted"):
            ReviewOutcome.model_validate(data)

    @pytest.mark.parametrize("status", ["extracted", "proposed"])
    def test_an_accepted_rule_still_undecided_is_refused(self, status: str) -> None:
        data = self.valid()
        data["rules"] = [self.rule(1, status)]
        data["accepted"] = [self.rule(1, status)]

        with pytest.raises(SEReviewOutcomeInvalidAccepted):
            ReviewOutcome.model_validate(data)

    def test_an_accepted_rule_not_among_the_rules_is_refused(self) -> None:
        data = self.valid()
        data["accepted"] = [self.rule(9, "confirmed")]

        with pytest.raises(SEReviewOutcomeInvalidAccepted, match="accepted"):
            ReviewOutcome.model_validate(data)

    def test_an_accepted_rule_with_no_rules_at_all_is_refused(self) -> None:
        with pytest.raises(SEReviewOutcomeInvalidAccepted):
            ReviewOutcome.model_validate({"accepted": [self.rule(1, "confirmed")]})

    def test_every_outcome_exception_is_a_model_exception(self) -> None:
        with pytest.raises(SEInvalidReviewOutcomeException):
            ReviewOutcome.model_validate({"waiting-items": -1})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReviewOutcome.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        outcome = ReviewOutcome.model_validate({})

        with pytest.raises(ValidationError):
            outcome.waiting_items = 3

    def test_round_trip(self) -> None:
        outcome = ReviewOutcome.model_validate({**self.valid(), "waiting-items": 1, "cancelled": True})

        written = outcome.model_dump(by_alias=True)

        assert ReviewOutcome.model_validate(written) == outcome
        assert ReviewOutcome.model_validate(outcome.model_dump()) == outcome
        assert ReviewOutcome.model_validate_json(outcome.model_dump_json(by_alias=True)) == outcome
