from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent, NotifySinkKind


class TestEnums:
    def test_the_notify_events_are_the_moments_that_need_the_person(self) -> None:
        assert [(event.name, event.value) for event in NotifyEvent] == [
            ("CHECKS_FAILED", "checks-failed"),
            ("CODE_TO_REVIEW", "code-to-review"),
            ("COMMENTS_REPORTED", "comments-reported"),
            ("FIX_PLAN_TO_APPROVE", "fix-plan-to-approve"),
            ("FIX_PUSHED", "fix-pushed"),
            ("FIX_TO_REVIEW", "fix-to-review"),
            ("PLAN_TO_APPROVE", "plan-to-approve"),
            ("RUN_CAPPED", "run-capped"),
            ("RUN_DEADLOCKED", "run-deadlocked"),
            ("RUN_FAILED", "run-failed"),
            ("RUN_STOPPED", "run-stopped"),
            ("TOOL_NEEDS_INPUT", "tool-needs-input"),
        ]

    def test_the_sink_kinds_are_a_command_and_a_webhook(self) -> None:
        assert [(kind.name, kind.value) for kind in NotifySinkKind] == [("COMMAND", "command"), ("WEBHOOK", "webhook")]

    @pytest.mark.parametrize("value", ["plan_to_approve", "PLAN_TO_APPROVE", "unknown"])
    def test_an_unknown_value_is_no_notify_event(self, value: str) -> None:
        with pytest.raises(ValueError, match="is not a valid NotifyEvent"):
            NotifyEvent(value)
