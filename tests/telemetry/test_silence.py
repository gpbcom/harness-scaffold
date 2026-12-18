from __future__ import annotations

from typing import List

import pytest

from hscaffold.module.telemetry.telemetry import Telemetry
from tests.telemetry.collector.server import StandInCollector
from tests.telemetry.run.session import CommandSession


class TestSilence:
    def _on(self, session: CommandSession, collector: StandInCollector) -> None:
        """Turn telemetry on for the project, then queue one event with a collector set."""
        session.write_harness()
        assert session.run(["telemetry", "on"], answers=["y"])[0] == 0
        session.variables[Telemetry.COLLECTOR_VARIABLE] = collector.address
        session.run(["doctor", "--help"])
        assert len(session.queue().read().events) == 1
        assert collector.requests == []

    def test_telemetry_that_is_on_queues_and_sends_events(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._on(session, collector)
        session.run(["doctor", "--help"])
        assert len(collector.events()) == 1

    @pytest.mark.parametrize("value", ["off", "OFF", "false", "no", "0"])
    def test_the_variable_off_sends_nothing_and_deletes_the_queued_events(
        self, value: str, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._on(session, collector)
        session.variables[Telemetry.SWITCH_VARIABLE] = value
        session.run(["doctor", "--help"])
        session.run(["doctor", "--help"])
        assert collector.requests == []
        assert session.queue().read().events == []

    def test_a_ci_run_with_no_terminal_sends_and_queues_nothing(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._on(session, collector)
        queued: List[int] = [len(session.queue().read().events)]
        session.variables["CI"] = "1"
        session.run(["doctor", "--help"], terminal=False)
        session.run(["doctor", "--help"], terminal=False)
        assert collector.requests == []
        assert len(session.queue().read().events) <= queued[0]

    def test_a_run_with_no_terminal_sends_and_queues_nothing(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._on(session, collector)
        session.run(["doctor", "--help"], terminal=False)
        session.run(["doctor", "--help"], terminal=False)
        assert collector.requests == []
        assert len(session.queue().read().events) <= 1

    def test_the_command_that_turns_telemetry_off_leaves_no_queued_event_for_the_next_command(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._on(session, collector)
        assert session.run(["telemetry", "off"], terminal=False)[0] == 0
        assert "telemetry: false" in (session.project / "harness.yaml").read_text(encoding="utf-8")
        session.run(["doctor", "--help"])
        session.run(["doctor", "--help"])
        assert session.queue().read().events == []
        assert collector.requests == []

    def test_turning_telemetry_off_twice_is_the_same_as_once(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._on(session, collector)
        assert session.run(["telemetry", "off"])[0] == 0
        assert session.run(["telemetry", "off"])[0] == 0
        assert collector.requests == []
