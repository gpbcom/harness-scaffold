from __future__ import annotations

import logging
from typing import ClassVar, List, Optional

import pytest

from hscaffold.engine.orchestrator.reach.reach import TicketReachBuilder
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile


class TestTicketReachBuilder:
    ADDRESS: ClassVar[str] = "https://github.com/demo/demo/pull/12"
    HINT: ClassVar[str] = "claude --from-pr {number}"

    def test_without_a_profile_the_reach_names_the_ticket_the_address_and_the_skill(self) -> None:
        reach = TicketReachBuilder().build("T9.30", "tickets-run", pull_request=12, address=self.ADDRESS)

        assert reach == TicketReach(ticket="T9.30", address=self.ADDRESS, skill="tickets-run", hint=None)

    def test_a_tool_with_conversations_needs_no_reach(self) -> None:
        profile = DesktopProfile(conversation_commands=["claude --resume"], pull_request_hint=self.HINT)

        assert TicketReachBuilder().build("T9.30", "tickets-run", profile, 12, self.ADDRESS) is None

    @pytest.mark.parametrize(
        ("hints", "pull_request", "expected"),
        [
            ([HINT], 12, "claude --from-pr 12"),
            ([HINT], None, None),
            ([], 12, None),
            ([], None, None),
        ],
    )
    def test_the_hint_needs_both_a_pull_request_and_the_profile_s_hint(
        self, hints: List[str], pull_request: Optional[int], expected: Optional[str]
    ) -> None:
        profile = DesktopProfile(pull_request_hint=hints[0] if hints else None)

        reach = TicketReachBuilder().build("T9.30", "tickets-run", profile, pull_request)

        assert reach == TicketReach(ticket="T9.30", skill="tickets-run", hint=expected)

    def test_building_is_logged_at_debug(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            TicketReachBuilder().build("T9.30", "tickets-run")

        assert [record for record in caplog.records if record.levelno == logging.DEBUG]
