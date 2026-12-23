from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence import AgentEvidence
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception import (
    SEAgentEvidenceInvalidBlockedBy,
    SEAgentEvidenceInvalidCallStartedAt,
    SEAgentEvidenceInvalidCallTimeoutS,
    SEAgentEvidenceInvalidFailed,
    SEAgentEvidenceInvalidLastRowAt,
    SEAgentEvidenceInvalidTaskId,
    SEAgentEvidenceInvalidTurnLimit,
    SEAgentEvidenceInvalidTurns,
    SEInvalidAgentEvidenceException,
)


def full_data() -> Dict[str, Union[JsonValue, datetime]]:
    return {
        "task_id": "K01",
        "last_row_at": datetime(2026, 12, 23, 10, 5, tzinfo=UTC),
        "call_started_at": datetime(2026, 12, 23, 11, 0, tzinfo=timezone(timedelta(hours=1))),
        "call_timeout_s": 600,
        "turns": 12,
        "turn_limit": 80,
        "failed": True,
        "blocked_by": ["K02", "K03"],
    }


class TestAgentEvidence:
    def test_defaults(self) -> None:
        evidence = AgentEvidence(task_id="K01")

        assert evidence.task_id == "K01"
        assert evidence.last_row_at is None
        assert evidence.call_started_at is None
        assert evidence.call_timeout_s is None
        assert evidence.turns is None
        assert evidence.turn_limit is None
        assert evidence.failed is False
        assert evidence.blocked_by == []

    def test_full_valid_construction(self) -> None:
        data = full_data()
        data["task_id"] = " K01 "
        data["blocked_by"] = [" K02 ", "K03"]

        evidence = AgentEvidence.model_validate(data)

        assert evidence.task_id == "K01"
        assert evidence.last_row_at == data["last_row_at"]
        assert evidence.call_started_at == data["call_started_at"]
        assert evidence.call_timeout_s == 600
        assert evidence.turns == 12
        assert evidence.turn_limit == 80
        assert evidence.failed is True
        assert evidence.blocked_by == ["K02", "K03"]

    def test_the_lowest_counts_are_accepted(self) -> None:
        evidence = AgentEvidence(task_id="K01", call_timeout_s=1, turns=0, turn_limit=1)

        assert evidence.call_timeout_s == 1
        assert evidence.turns == 0
        assert evidence.turn_limit == 1

    def test_none_becomes_the_default(self) -> None:
        data = full_data()
        for field in data:
            if field != "task_id":
                data[field] = None

        evidence = AgentEvidence.model_validate(data)

        assert evidence == AgentEvidence(task_id="K01")
        assert evidence.failed is False
        assert evidence.blocked_by == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task_id", "", SEAgentEvidenceInvalidTaskId),
            ("task_id", "  ", SEAgentEvidenceInvalidTaskId),
            ("task_id", 5, SEAgentEvidenceInvalidTaskId),
            ("task_id", None, SEAgentEvidenceInvalidTaskId),
            ("last_row_at", datetime(2026, 12, 23, 10, 5), SEAgentEvidenceInvalidLastRowAt),
            ("last_row_at", "yesterday", SEAgentEvidenceInvalidLastRowAt),
            ("last_row_at", 5, SEAgentEvidenceInvalidLastRowAt),
            ("call_started_at", datetime(2026, 12, 23, 10, 5), SEAgentEvidenceInvalidCallStartedAt),
            ("call_started_at", "yesterday", SEAgentEvidenceInvalidCallStartedAt),
            ("call_started_at", 5, SEAgentEvidenceInvalidCallStartedAt),
            ("call_timeout_s", 0, SEAgentEvidenceInvalidCallTimeoutS),
            ("call_timeout_s", True, SEAgentEvidenceInvalidCallTimeoutS),
            ("call_timeout_s", 1.5, SEAgentEvidenceInvalidCallTimeoutS),
            ("call_timeout_s", "600", SEAgentEvidenceInvalidCallTimeoutS),
            ("turns", -1, SEAgentEvidenceInvalidTurns),
            ("turns", True, SEAgentEvidenceInvalidTurns),
            ("turns", 1.5, SEAgentEvidenceInvalidTurns),
            ("turns", "3", SEAgentEvidenceInvalidTurns),
            ("turn_limit", 0, SEAgentEvidenceInvalidTurnLimit),
            ("turn_limit", True, SEAgentEvidenceInvalidTurnLimit),
            ("turn_limit", 1.5, SEAgentEvidenceInvalidTurnLimit),
            ("turn_limit", "80", SEAgentEvidenceInvalidTurnLimit),
            ("failed", 0, SEAgentEvidenceInvalidFailed),
            ("failed", 1, SEAgentEvidenceInvalidFailed),
            ("failed", "true", SEAgentEvidenceInvalidFailed),
            ("blocked_by", "K02", SEAgentEvidenceInvalidBlockedBy),
            ("blocked_by", 5, SEAgentEvidenceInvalidBlockedBy),
            ("blocked_by", [""], SEAgentEvidenceInvalidBlockedBy),
            ("blocked_by", ["K02", "  "], SEAgentEvidenceInvalidBlockedBy),
            ("blocked_by", [5], SEAgentEvidenceInvalidBlockedBy),
            ("blocked_by", [None], SEAgentEvidenceInvalidBlockedBy),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[JsonValue, datetime], exception: Type[Exception]
    ) -> None:
        data = full_data()
        data[field] = value

        with pytest.raises(exception):
            AgentEvidence.model_validate(data)

    def test_an_agent_without_a_task_id_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            AgentEvidence.model_validate({})

    @pytest.mark.parametrize(
        "exception",
        [
            SEAgentEvidenceInvalidBlockedBy,
            SEAgentEvidenceInvalidCallStartedAt,
            SEAgentEvidenceInvalidCallTimeoutS,
            SEAgentEvidenceInvalidFailed,
            SEAgentEvidenceInvalidLastRowAt,
            SEAgentEvidenceInvalidTaskId,
            SEAgentEvidenceInvalidTurnLimit,
            SEAgentEvidenceInvalidTurns,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAgentEvidenceException)
        assert issubclass(SEInvalidAgentEvidenceException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = full_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            AgentEvidence.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        evidence = AgentEvidence(task_id="K01")

        with pytest.raises(ValidationError):
            evidence.failed = True

    def test_round_trip(self) -> None:
        evidence = AgentEvidence.model_validate(full_data())

        assert AgentEvidence.model_validate(evidence.model_dump()) == evidence
