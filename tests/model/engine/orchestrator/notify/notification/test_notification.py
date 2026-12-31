from __future__ import annotations

# Standard library imports
import json
from datetime import UTC, datetime
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.engine.orchestrator.notify.notification.exception import (
    SEInvalidNotificationException,
    SENotificationInvalidAddress,
    SENotificationInvalidEvent,
    SENotificationInvalidId,
    SENotificationInvalidPullRequest,
    SENotificationInvalidSummary,
    SENotificationInvalidText,
    SENotificationInvalidTime,
)
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification

TIME = datetime(2026, 12, 30, 10, 15, 0, tzinfo=UTC)
KEYS = {"id", "event", "project", "ticket", "pull-request", "address", "skill", "hint", "summary", "time"}


def _required() -> Dict[str, Union[JsonValue, datetime]]:
    return {
        "id": "0123456789abcdef",
        "event": "plan-to-approve",
        "project": "harness-scaffold",
        "summary": "The plan of T9.30 waits for your approval.",
        "time": TIME,
    }


def _full() -> Dict[str, Union[JsonValue, datetime]]:
    return {
        **_required(),
        "ticket": "T9.30",
        "pull_request": 12,
        "address": "https://example.org/pull/12",
        "skill": "tickets-approve",
        "hint": "claude --from-pr 12",
    }


class TestNotification:
    def test_defaults(self) -> None:
        notification = Notification.model_validate(_required())

        assert notification.ticket is None
        assert notification.pull_request is None
        assert notification.address is None
        assert notification.skill is None
        assert notification.hint is None
        for missing in _required():
            data = {key: value for key, value in _required().items() if key != missing}
            with pytest.raises(ValidationError):
                Notification.model_validate(data)

    def test_full_valid_construction(self) -> None:
        notification = Notification.model_validate(_full())

        assert notification.id == "0123456789abcdef"
        assert notification.event is NotifyEvent.PLAN_TO_APPROVE
        assert notification.project == "harness-scaffold"
        assert notification.ticket == "T9.30"
        assert notification.pull_request == 12
        assert notification.address == "https://example.org/pull/12"
        assert notification.skill == "tickets-approve"
        assert notification.hint == "claude --from-pr 12"
        assert notification.summary == "The plan of T9.30 waits for your approval."
        assert notification.time == TIME

    def test_the_pull_request_is_also_read_from_its_kebab_case_key(self) -> None:
        notification = Notification.model_validate({**_required(), "pull-request": 12})

        assert notification.pull_request == 12

    def test_none_becomes_the_default(self) -> None:
        data = {**_required(), "ticket": None, "pull_request": None, "address": None, "skill": None, "hint": None}

        notification = Notification.model_validate(data)

        assert notification == Notification.model_validate(_required())

    def test_texts_are_stripped(self) -> None:
        notification = Notification.model_validate({**_required(), "project": " project ", "summary": " Done. "})

        assert notification.project == "project"
        assert notification.summary == "Done."

    def test_a_summary_of_the_maximum_length_is_accepted(self) -> None:
        summary = "a" * Notification.SUMMARY_MAX

        assert Notification.SUMMARY_MAX == 200
        assert Notification.model_validate({**_required(), "summary": summary}).summary == summary

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "0123456789abcde", SENotificationInvalidId),
            ("id", "0123456789abcdef0", SENotificationInvalidId),
            ("id", "0123456789ABCDEF", SENotificationInvalidId),
            ("id", "0123456789abcdeg", SENotificationInvalidId),
            ("id", 3, SENotificationInvalidId),
            ("id", None, SENotificationInvalidId),
            ("event", "coffee-ready", SENotificationInvalidEvent),
            ("event", 3, SENotificationInvalidEvent),
            ("event", None, SENotificationInvalidEvent),
            ("project", "  ", SENotificationInvalidText),
            ("project", 3, SENotificationInvalidText),
            ("project", None, SENotificationInvalidText),
            ("ticket", "", SENotificationInvalidText),
            ("skill", 3, SENotificationInvalidText),
            ("hint", "   ", SENotificationInvalidText),
            ("pull_request", 0, SENotificationInvalidPullRequest),
            ("pull_request", -1, SENotificationInvalidPullRequest),
            ("pull_request", True, SENotificationInvalidPullRequest),
            ("pull_request", 1.5, SENotificationInvalidPullRequest),
            ("address", "ftp://example.org/x", SENotificationInvalidAddress),
            ("address", "example.org", SENotificationInvalidAddress),
            ("address", "", SENotificationInvalidAddress),
            ("address", 3, SENotificationInvalidAddress),
            ("summary", "", SENotificationInvalidSummary),
            ("summary", "a" * 201, SENotificationInvalidSummary),
            ("summary", 3, SENotificationInvalidSummary),
            ("summary", None, SENotificationInvalidSummary),
            ("time", datetime(2026, 12, 30, 10, 15, 0), SENotificationInvalidTime),
            ("time", "2026-12-30T10:15:00", SENotificationInvalidTime),
            ("time", "soon", SENotificationInvalidTime),
            ("time", None, SENotificationInvalidTime),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[JsonValue, datetime], exception: Type[Exception]
    ) -> None:
        with pytest.raises(exception) as raised:
            Notification.model_validate({**_full(), field: value})

        assert isinstance(raised.value, SEInvalidNotificationException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            Notification.model_validate({**_required(), "body": "a comment"})

    def test_round_trip(self) -> None:
        notification = Notification.model_validate(_full())

        assert Notification.model_validate(notification.model_dump()) == notification
        assert Notification.model_validate_json(notification.to_json()) == notification

    def test_the_model_is_frozen(self) -> None:
        notification = Notification.model_validate(_required())

        with pytest.raises(ValidationError):
            notification.summary = "Changed."

    def test_to_json_gives_the_kebab_case_keys_and_no_other(self) -> None:
        text = Notification.model_validate(_full()).to_json()

        data = json.loads(text)
        assert set(data) == KEYS
        assert data["pull-request"] == 12
        assert data["event"] == "plan-to-approve"
        assert datetime.fromisoformat(data["time"]) == TIME
        assert text == json.dumps(data, separators=(",", ":"))

    def test_to_json_of_the_required_fields_holds_no_other_key(self) -> None:
        data = json.loads(Notification.model_validate(_required()).to_json())

        assert {"id", "event", "project", "summary", "time"} <= set(data) <= KEYS
