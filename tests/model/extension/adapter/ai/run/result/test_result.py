from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.result.exception import (
    SEAgentResultEndedBeforeStarted,
    SEAgentResultInvalidEnded,
    SEAgentResultInvalidLacks,
    SEAgentResultInvalidOutput,
    SEAgentResultInvalidStarted,
    SEAgentResultInvalidStatus,
    SEAgentResultInvalidTaskId,
    SEInvalidAgentResultException,
)
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult

STARTED = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
ENDED = STARTED + timedelta(minutes=2)


def valid_data() -> Dict[str, JsonValue]:
    return {
        "task_id": "K01",
        "status": "done",
        "output": {"text": "Done."},
        "started": STARTED.isoformat(),
        "ended": ENDED.isoformat(),
    }


class TestAgentResult:
    def test_defaults(self) -> None:
        result = AgentResult(task_id="K01", status=AgentStatus.DONE, output=AgentOutput(), started=STARTED, ended=ENDED)

        assert result.lacks == []

    def test_full_valid_construction(self) -> None:
        lack = Lack(capability=AdapterCapability.HOOKS, replacement="a check", message="No hooks.")
        result = AgentResult.model_validate(
            {
                "task_id": "  K01 ",
                "status": "blocked",
                "output": {"text": "Stuck."},
                "started": STARTED.isoformat(),
                "ended": ENDED,
                "lacks": [lack, {"capability": "skills", "replacement": "prompts", "message": "No skills."}],
            }
        )

        assert result.task_id == "K01"
        assert result.status is AgentStatus.BLOCKED
        assert result.output == AgentOutput(text="Stuck.")
        assert result.started == STARTED
        assert result.ended == ENDED
        assert [item.capability for item in result.lacks] == [AdapterCapability.HOOKS, AdapterCapability.SKILLS]

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["lacks"] = None

        assert AgentResult.model_validate(data).lacks == []

    def test_an_equal_start_and_end_are_accepted(self) -> None:
        data = valid_data()
        data["ended"] = data["started"]

        assert AgentResult.model_validate(data).ended == STARTED

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task_id", "", SEAgentResultInvalidTaskId),
            ("task_id", "   ", SEAgentResultInvalidTaskId),
            ("task_id", 5, SEAgentResultInvalidTaskId),
            ("task_id", None, SEAgentResultInvalidTaskId),
            ("status", "pending", SEAgentResultInvalidStatus),
            ("status", 1, SEAgentResultInvalidStatus),
            ("status", None, SEAgentResultInvalidStatus),
            ("output", "text", SEAgentResultInvalidOutput),
            ("output", {"colour": "red"}, SEAgentResultInvalidOutput),
            ("output", {"text": 5}, SEAgentResultInvalidOutput),
            ("output", None, SEAgentResultInvalidOutput),
            ("started", "2026-01-02T03:04:05", SEAgentResultInvalidStarted),
            ("started", "yesterday", SEAgentResultInvalidStarted),
            ("started", True, SEAgentResultInvalidStarted),
            ("started", 5, SEAgentResultInvalidStarted),
            ("started", 1.5, SEAgentResultInvalidStarted),
            ("started", None, SEAgentResultInvalidStarted),
            ("ended", "2026-01-02T03:06:05", SEAgentResultInvalidEnded),
            ("ended", "yesterday", SEAgentResultInvalidEnded),
            ("ended", False, SEAgentResultInvalidEnded),
            ("ended", 5, SEAgentResultInvalidEnded),
            ("ended", None, SEAgentResultInvalidEnded),
            ("lacks", "hooks", SEAgentResultInvalidLacks),
            ("lacks", ["hooks"], SEAgentResultInvalidLacks),
            ("lacks", [{"capability": "nope"}], SEAgentResultInvalidLacks),
            ("lacks", 5, SEAgentResultInvalidLacks),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            AgentResult.model_validate(data)

    def test_a_naive_datetime_is_refused(self) -> None:
        with pytest.raises(SEAgentResultInvalidStarted):
            AgentResult(
                task_id="K01",
                status=AgentStatus.DONE,
                output=AgentOutput(),
                started=datetime(2026, 1, 2, 3, 4, 5),
                ended=ENDED,
            )
        with pytest.raises(SEAgentResultInvalidEnded):
            AgentResult(
                task_id="K01",
                status=AgentStatus.DONE,
                output=AgentOutput(),
                started=STARTED,
                ended=datetime(2026, 1, 2, 3, 6, 5),
            )

    def test_an_end_before_the_start_is_refused(self) -> None:
        data = valid_data()
        data["ended"] = (STARTED - timedelta(seconds=1)).isoformat()

        with pytest.raises(SEAgentResultEndedBeforeStarted):
            AgentResult.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEAgentResultEndedBeforeStarted,
            SEAgentResultInvalidEnded,
            SEAgentResultInvalidLacks,
            SEAgentResultInvalidOutput,
            SEAgentResultInvalidStarted,
            SEAgentResultInvalidStatus,
            SEAgentResultInvalidTaskId,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAgentResultException)
        assert issubclass(SEInvalidAgentResultException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            AgentResult.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        result = AgentResult.model_validate(valid_data())

        with pytest.raises(ValidationError):
            result.task_id = "K02"

    def test_round_trip(self) -> None:
        data = valid_data()
        data["lacks"] = [{"capability": "hooks", "replacement": "a check", "message": "No hooks."}]
        result = AgentResult.model_validate(data)

        assert AgentResult.model_validate(result.model_dump(mode="json")) == result
