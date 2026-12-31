from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from typing import ClassVar, Dict, Optional

import pytest

from hscaffold.engine.orchestrator.notify.notification.notification import NotificationBuilder
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile


class TestNotificationBuilder:
    MOMENT: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)
    ADDRESS: ClassVar[str] = "https://github.com/demo/demo/pull/12"
    SKILLS: ClassVar[Dict[NotifyEvent, str]] = {
        NotifyEvent.CHECKS_FAILED: "tickets-run",
        NotifyEvent.CODE_TO_REVIEW: "tickets-approve",
        NotifyEvent.COMMENTS_REPORTED: "tickets-run",
        NotifyEvent.FIX_PLAN_TO_APPROVE: "tickets-approve",
        NotifyEvent.FIX_PUSHED: "tickets-run",
        NotifyEvent.FIX_TO_REVIEW: "tickets-approve",
        NotifyEvent.PLAN_TO_APPROVE: "tickets-approve",
        NotifyEvent.RUN_CAPPED: "tickets-run",
        NotifyEvent.RUN_DEADLOCKED: "tickets-run",
        NotifyEvent.RUN_FAILED: "tickets-run",
        NotifyEvent.RUN_STOPPED: "tickets-run",
    }

    def a_builder(self) -> NotificationBuilder:
        return NotificationBuilder(clock=lambda: self.MOMENT)

    def a_profile(self) -> DesktopProfile:
        return DesktopProfile(pull_request_hint="claude --from-pr {number}")

    def test_the_tables_hold_every_event_that_needs_them(self) -> None:
        assert set(NotificationBuilder.SUMMARIES) == set(NotifyEvent)
        assert NotificationBuilder.SKILLS == self.SKILLS

    def test_the_same_inputs_give_the_same_id(self) -> None:
        later = NotificationBuilder(clock=lambda: self.MOMENT + timedelta(hours=1))

        first = self.a_builder().build(NotifyEvent.PLAN_TO_APPROVE, "demo", ticket="T9.30", moment="one")
        second = later.build(NotifyEvent.PLAN_TO_APPROVE, "demo", ticket="T9.30", moment="one")

        assert first.id == second.id
        assert re.fullmatch(Notification.ID_PATTERN, f"{first.id}")

    @pytest.mark.parametrize(
        ("ticket", "pull_request", "moment", "key"),
        [
            ("T9.30", 12, "one", "plan-to-approve|demo|T9.30|12|one"),
            (None, None, "", "plan-to-approve|demo|||"),
        ],
    )
    def test_the_id_is_the_digest_of_what_tells_a_moment_apart(
        self, ticket: Optional[str], pull_request: Optional[int], moment: str, key: str
    ) -> None:
        notification = self.a_builder().build(
            NotifyEvent.PLAN_TO_APPROVE, "demo", ticket=ticket, pull_request=pull_request, moment=moment
        )

        assert notification.id == sha256(key.encode("utf-8")).hexdigest()[:16]

    @pytest.mark.parametrize(
        ("event", "project", "ticket", "pull_request", "moment"),
        [
            (NotifyEvent.RUN_FAILED, "demo", "T9.30", 12, "one"),
            (NotifyEvent.PLAN_TO_APPROVE, "other", "T9.30", 12, "one"),
            (NotifyEvent.PLAN_TO_APPROVE, "demo", "T9.31", 12, "one"),
            (NotifyEvent.PLAN_TO_APPROVE, "demo", "T9.30", 13, "one"),
            (NotifyEvent.PLAN_TO_APPROVE, "demo", "T9.30", 12, "two"),
        ],
    )
    def test_another_moment_has_another_id(
        self, event: NotifyEvent, project: str, ticket: str, pull_request: int, moment: str
    ) -> None:
        first = self.a_builder().build(
            NotifyEvent.PLAN_TO_APPROVE, "demo", ticket="T9.30", pull_request=12, moment="one"
        )
        second = self.a_builder().build(event, project, ticket=ticket, pull_request=pull_request, moment=moment)

        assert first.id != second.id

    def test_the_notification_holds_what_it_was_built_from(self) -> None:
        notification = self.a_builder().build(
            NotifyEvent.CODE_TO_REVIEW, "demo", ticket="T9.30", pull_request=12, address=self.ADDRESS
        )

        assert notification.event is NotifyEvent.CODE_TO_REVIEW
        assert notification.project == "demo"
        assert notification.ticket == "T9.30"
        assert notification.pull_request == 12
        assert notification.address == self.ADDRESS

    @pytest.mark.parametrize("event", sorted(SKILLS))
    def test_the_skill_is_that_of_the_event(self, event: NotifyEvent) -> None:
        notification = self.a_builder().build(event, "demo", ticket="T9.30")

        assert notification.skill == self.SKILLS[event]

    def test_the_hint_is_that_of_the_reach(self) -> None:
        notification = self.a_builder().build(
            NotifyEvent.RUN_FAILED, "demo", ticket="T9.30", pull_request=12, profile=self.a_profile()
        )

        assert notification.skill == "tickets-run"
        assert notification.hint == "claude --from-pr 12"

    def test_a_tool_with_conversations_needs_no_skill_or_hint(self) -> None:
        profile = DesktopProfile(
            conversation_commands=["claude --resume"], pull_request_hint="claude --from-pr {number}"
        )

        notification = self.a_builder().build(
            NotifyEvent.RUN_FAILED, "demo", ticket="T9.30", pull_request=12, profile=profile
        )

        assert notification.skill is None
        assert notification.hint is None

    @pytest.mark.parametrize(
        ("event", "ticket"), [(NotifyEvent.RUN_FAILED, None), (NotifyEvent.TOOL_NEEDS_INPUT, "T9.30")]
    )
    def test_without_a_ticket_or_a_skill_there_is_no_reach(self, event: NotifyEvent, ticket: Optional[str]) -> None:
        notification = self.a_builder().build(event, "demo", ticket=ticket, pull_request=12, profile=self.a_profile())

        assert notification.skill is None
        assert notification.hint is None

    @pytest.mark.parametrize("event", sorted(SKILLS))
    def test_the_summary_is_the_engine_s_sentence_for_the_event(self, event: NotifyEvent) -> None:
        notification = self.a_builder().build(event, "demo", ticket="T9.30", tool="codex")

        template = NotificationBuilder.SUMMARIES[event]
        assert notification.summary == template.replace("{ticket}", "T9.30").replace("{tool}", "codex")

    def test_a_tool_waiting_for_input_has_no_placeholder_left(self) -> None:
        notification = self.a_builder().build(NotifyEvent.TOOL_NEEDS_INPUT, "demo", tool="codex")

        assert "{" not in notification.summary

    def test_no_other_input_text_reaches_the_notification(self) -> None:
        profile = DesktopProfile(unknowns=["Whether words of a profile are sent is not documented."])

        notification = self.a_builder().build(
            NotifyEvent.RUN_FAILED,
            "demo",
            ticket="T9.30",
            profile=profile,
            moment="words of a comment",
        )

        assert "words of" not in notification.to_json()

    def test_the_time_comes_from_the_clock(self) -> None:
        notification = self.a_builder().build(NotifyEvent.RUN_STOPPED, "demo", ticket="T9.30")

        assert notification.time == self.MOMENT

    def test_the_clock_defaults_to_the_current_utc_time(self) -> None:
        before = datetime.now(UTC)
        notification = NotificationBuilder().build(NotifyEvent.RUN_STOPPED, "demo", ticket="T9.30")
        after = datetime.now(UTC)

        assert before <= notification.time <= after
        assert notification.time.utcoffset() == timedelta(0)
