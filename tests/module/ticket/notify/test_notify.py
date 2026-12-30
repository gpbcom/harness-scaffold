from __future__ import annotations

import sys
from asyncio import run
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.module.ticket.notify.notify import TicketMomentNotifier
from tests.module.ticket.notify.stand_in_program import StandInProgram

TICKET = "T1.01"
ADDRESS = "https://github.com/demo/demo/pull/12"
HARNESS_YAML = """\
project:
  name: demo
languages: []
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
"""


class TestTicketMomentNotifier:
    def _project(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        (root / ".git").mkdir(parents=True)
        (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        return root

    def _notify(self, root: Path, event: NotifyEvent = NotifyEvent.PLAN_TO_APPROVE, moment: str = "") -> List[str]:
        return run(TicketMomentNotifier(root).notify(event, TICKET, pull_request=12, address=ADDRESS, moment=moment))

    def test_without_a_notify_section_nothing_is_sent_and_no_program_runs(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        program = StandInProgram(tmp_path / "program")

        assert self._notify(root) == []
        assert program.notifications() == []
        assert not (root / ".git" / "hscaffold").exists()

    @pytest.mark.parametrize("content", [None, "project: [", "project: 1\n"], ids=["missing", "not-yaml", "invalid"])
    def test_a_configuration_that_cannot_be_used_sends_nothing(self, tmp_path: Path, content: Optional[str]) -> None:
        root = self._project(tmp_path)
        path = root / "harness.yaml"
        if content is None:
            path.unlink()
        else:
            path.write_text(content, encoding="utf-8")

        assert self._notify(root) == []

    @pytest.mark.parametrize(
        ("event", "skill"),
        [
            (NotifyEvent.PLAN_TO_APPROVE, "tickets-approve"),
            (NotifyEvent.CODE_TO_REVIEW, "tickets-approve"),
            (NotifyEvent.RUN_FAILED, "tickets-run"),
        ],
    )
    def test_the_sink_receives_the_ticket_the_skill_and_the_address(
        self, tmp_path: Path, event: NotifyEvent, skill: str
    ) -> None:
        root = self._project(tmp_path)
        program = StandInProgram(tmp_path / "program")
        program.configure(root)

        delivered = self._notify(root, event)

        (notification,) = program.notifications()
        assert delivered == [notification["id"]]
        assert notification["event"] == event.value
        assert notification["project"] == "project"
        assert notification["ticket"] == TICKET
        assert notification["skill"] == skill
        assert notification["address"] == ADDRESS
        assert notification["pull-request"] == 12

    def test_the_same_moment_met_twice_is_sent_once(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        program = StandInProgram(tmp_path / "program")
        program.configure(root)

        first = self._notify(root)
        second = self._notify(root)

        assert len(first) == 1
        assert second == []
        assert len(program.notifications()) == 1

    def test_another_moment_of_the_same_event_is_sent_again(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        program = StandInProgram(tmp_path / "program")
        program.configure(root)

        self._notify(root, moment="first")
        self._notify(root, moment="second")

        assert len(program.notifications()) == 2

    def test_a_failing_sink_delivers_nothing_and_raises_nothing(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        StandInProgram(tmp_path / "program").configure(root, [sys.executable, "-c", "raise SystemExit(1)"])

        assert self._notify(root) == []
