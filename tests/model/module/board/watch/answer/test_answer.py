from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.watch.answer.answer import GateAnswer
from hscaffold.model.module.board.watch.answer.exception import (
    SEGateAnswerInvalidDecision,
    SEGateAnswerInvalidNumber,
    SEInvalidGateAnswerException,
)
from hscaffold.model.module.board.watch.enums import GateDecision

VALID = {"number": 695, "decision": "approved"}


class TestGateAnswer:
    def test_defaults(self) -> None:
        answer = GateAnswer.model_validate({"number": GateAnswer.NUMBER_MIN, "decision": "waiting"})
        assert GateAnswer.NUMBER_MIN == 1
        assert answer.number == 1
        assert answer.decision == GateDecision.WAITING

    @pytest.mark.parametrize(
        ("value", "decision"),
        [
            ("approved", GateDecision.APPROVED),
            ("declined", GateDecision.DECLINED),
            ("waiting", GateDecision.WAITING),
            (GateDecision.DECLINED, GateDecision.DECLINED),
        ],
    )
    def test_full_valid_construction(self, value: str, decision: GateDecision) -> None:
        answer = GateAnswer.model_validate({"number": 695, "decision": value})
        assert answer.number == 695
        assert answer.decision is decision
        with pytest.raises(ValidationError):
            answer.number = 1

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("number", SEGateAnswerInvalidNumber), ("decision", SEGateAnswerInvalidDecision)],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        """Neither field has a default, so ``None`` is refused."""
        with pytest.raises(exception):
            GateAnswer.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("number", 0, SEGateAnswerInvalidNumber),
            ("number", -1, SEGateAnswerInvalidNumber),
            ("number", True, SEGateAnswerInvalidNumber),
            ("number", False, SEGateAnswerInvalidNumber),
            ("number", 1.5, SEGateAnswerInvalidNumber),
            ("number", "seven", SEGateAnswerInvalidNumber),
            ("decision", "maybe", SEGateAnswerInvalidDecision),
            ("decision", "APPROVED", SEGateAnswerInvalidDecision),
            ("decision", "", SEGateAnswerInvalidDecision),
            ("decision", 3, SEGateAnswerInvalidDecision),
            ("decision", True, SEGateAnswerInvalidDecision),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GateAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGateAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GateAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = GateAnswer(number=695, decision=GateDecision.DECLINED)
        assert GateAnswer.model_validate(answer.model_dump()) == answer
        assert GateAnswer.model_validate_json(answer.model_dump_json()) == answer
