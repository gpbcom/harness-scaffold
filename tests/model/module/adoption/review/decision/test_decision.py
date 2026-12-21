from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.review.decision.exception import (
    SEInvalidReviewDecisionException,
    SEReviewDecisionInvalidDecidedBy,
    SEReviewDecisionInvalidEditedStatement,
    SEReviewDecisionInvalidId,
    SEReviewDecisionInvalidStatement,
    SEReviewDecisionInvalidStatus,
)

TOKEN = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"


class TestReviewDecision:
    def valid(self) -> Dict[str, JsonValue]:
        return {"id": "AR-07", "statement": "Lines are at most 120 characters.", "status": "confirmed"}

    def test_defaults(self) -> None:
        decision = ReviewDecision.model_validate(self.valid())

        assert decision.id == "AR-07"
        assert decision.statement == "Lines are at most 120 characters."
        assert decision.status == DecisionStatus.CONFIRMED
        assert decision.edited_statement is None
        assert decision.decided_by is None
        assert ReviewDecision.ID_PATTERN == r"AR-\d{2,}"
        assert ReviewDecision.EDITED_STATEMENT_LENGTH_MAX == 200

    def test_full_valid_construction(self) -> None:
        decision = ReviewDecision.model_validate(
            {
                "id": "AR-12",
                "statement": "  Lines are at most 120 characters.  ",
                "status": " edited ",
                "edited-statement": "  Lines are at most 100 characters.  ",
                "decided-by": "  A. Maintainer  ",
            }
        )

        assert decision.id == "AR-12"
        assert decision.statement == "Lines are at most 120 characters."
        assert decision.status == DecisionStatus.EDITED
        assert decision.edited_statement == "Lines are at most 100 characters."
        assert decision.decided_by == "A. Maintainer"

    def test_python_names_are_accepted_too(self) -> None:
        data = self.valid()
        data["status"] = "edited"
        data["edited_statement"] = "Lines are short."
        data["decided_by"] = "A. Maintainer"

        decision = ReviewDecision.model_validate(data)

        assert decision.edited_statement == "Lines are short."
        assert decision.decided_by == "A. Maintainer"

    def test_a_status_member_is_accepted(self) -> None:
        data = self.valid()
        data["status"] = DecisionStatus.REJECTED.value

        assert ReviewDecision.model_validate(data).status == DecisionStatus.REJECTED

    @pytest.mark.parametrize("field", ["edited-statement", "decided-by"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = self.valid()
        reference = ReviewDecision.model_validate(data)
        data[field] = None

        assert ReviewDecision.model_validate(data) == reference

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEReviewDecisionInvalidId),
            ("id", "AR-7", SEReviewDecisionInvalidId),
            ("id", "ar-07", SEReviewDecisionInvalidId),
            ("id", "AR-07x", SEReviewDecisionInvalidId),
            ("id", 7, SEReviewDecisionInvalidId),
            ("id", True, SEReviewDecisionInvalidId),
            ("id", None, SEReviewDecisionInvalidId),
            ("statement", "", SEReviewDecisionInvalidStatement),
            ("statement", "   ", SEReviewDecisionInvalidStatement),
            ("statement", 5, SEReviewDecisionInvalidStatement),
            ("statement", True, SEReviewDecisionInvalidStatement),
            ("statement", None, SEReviewDecisionInvalidStatement),
            ("statement", f"Use {TOKEN} to publish.", SEReviewDecisionInvalidStatement),
            ("status", "unknown", SEReviewDecisionInvalidStatus),
            ("status", "", SEReviewDecisionInvalidStatus),
            ("status", "extracted", SEReviewDecisionInvalidStatus),
            ("status", 5, SEReviewDecisionInvalidStatus),
            ("status", None, SEReviewDecisionInvalidStatus),
            ("decided-by", "", SEReviewDecisionInvalidDecidedBy),
            ("decided-by", "   ", SEReviewDecisionInvalidDecidedBy),
            ("decided-by", 5, SEReviewDecisionInvalidDecidedBy),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception):
            ReviewDecision.model_validate(data)

    @pytest.mark.parametrize("value", ["", "   ", 5, True, f"Use {TOKEN} to publish.", "x" * 201])
    def test_a_bad_edited_statement_is_refused(self, value: JsonValue) -> None:
        data = self.valid()
        data["status"] = "edited"
        data["edited-statement"] = value

        with pytest.raises(SEReviewDecisionInvalidEditedStatement):
            ReviewDecision.model_validate(data)

    def test_an_edited_statement_of_the_longest_length_is_accepted(self) -> None:
        data = self.valid()
        data["status"] = "edited"
        data["edited-statement"] = "x" * 200

        assert len(ReviewDecision.model_validate(data).edited_statement or "") == 200

    @pytest.mark.parametrize("status", ["confirmed", "rejected"])
    def test_an_edited_statement_without_the_edited_status_is_refused(self, status: str) -> None:
        data = self.valid()
        data["status"] = status
        data["edited-statement"] = "Lines are short."

        with pytest.raises(SEReviewDecisionInvalidEditedStatement, match="edited-statement"):
            ReviewDecision.model_validate(data)

    def test_the_edited_status_without_an_edited_statement_is_refused(self) -> None:
        data = self.valid()
        data["status"] = "edited"

        with pytest.raises(SEReviewDecisionInvalidEditedStatement, match="edited-statement"):
            ReviewDecision.model_validate(data)

    def test_a_bad_status_names_the_three_statuses_in_its_action(self) -> None:
        data = self.valid()
        data["status"] = "unknown"

        with pytest.raises(SEReviewDecisionInvalidStatus) as caught:
            ReviewDecision.model_validate(data)

        assert "confirmed, edited, rejected" in caught.value.action

    def test_a_refused_secret_is_never_quoted(self) -> None:
        data = self.valid()
        data["statement"] = f"Use {TOKEN} to publish."

        with pytest.raises(SEReviewDecisionInvalidStatement) as caught:
            ReviewDecision.model_validate(data)

        assert TOKEN not in str(caught.value)

    def test_every_decision_exception_is_a_model_exception(self) -> None:
        data = self.valid()
        data["id"] = "nope"

        with pytest.raises(SEInvalidReviewDecisionException):
            ReviewDecision.model_validate(data)

    @pytest.mark.parametrize("key", ["id", "statement", "status"])
    def test_a_missing_required_key_is_a_validation_error_naming_it(self, key: str) -> None:
        data = self.valid()
        del data[key]

        with pytest.raises(ValidationError, match=key):
            ReviewDecision.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ReviewDecision.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        decision = ReviewDecision.model_validate(self.valid())

        with pytest.raises(ValidationError):
            decision.statement = "Another."

    def test_round_trip(self) -> None:
        decision = ReviewDecision.model_validate(
            {**self.valid(), "status": "edited", "edited-statement": "Lines are short.", "decided-by": "A. Maintainer"}
        )

        written = decision.model_dump(by_alias=True)

        assert "edited-statement" in written
        assert "decided-by" in written
        assert ReviewDecision.model_validate(written) == decision
        assert ReviewDecision.model_validate(decision.model_dump()) == decision
        assert ReviewDecision.model_validate_json(decision.model_dump_json(by_alias=True)) == decision
        assert "edited-statement" in decision.model_dump_json()
