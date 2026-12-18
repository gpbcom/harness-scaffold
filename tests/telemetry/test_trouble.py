from __future__ import annotations

from typing import List, Tuple

import pytest

from hscaffold.module.telemetry.telemetry import Telemetry
from tests.telemetry.collector.server import StandInCollector
from tests.telemetry.run.session import CommandSession


class TestTrouble:
    COMMAND: List[str] = ["spec", "check"]
    DELAY_S = 10.0
    MARGIN_S = 7.0

    def _reference(self, session: CommandSession) -> Tuple[int, str]:
        """Run the command with telemetry off, as the same command must then run with telemetry on."""
        session.write_harness()
        session.variables[Telemetry.SWITCH_VARIABLE] = "off"
        code, output, _duration = session.run(self.COMMAND)
        del session.variables[Telemetry.SWITCH_VARIABLE]
        return code, output

    def _turn_on(self, session: CommandSession, address: str) -> None:
        assert session.run(["telemetry", "on"], answers=["y"])[0] == 0
        session.variables[Telemetry.COLLECTOR_VARIABLE] = address
        session.run(self.COMMAND)
        assert len(session.queue().read().events) == 1

    def test_a_closed_port_changes_neither_the_exit_code_nor_the_output(self, session: CommandSession) -> None:
        expected = self._reference(session)
        self._turn_on(session, StandInCollector.closed_address())
        code, output, _duration = session.run(self.COMMAND)
        assert (code, output) == expected

    @pytest.mark.parametrize("status", [500, 404])
    def test_a_collector_that_refuses_changes_neither_the_exit_code_nor_the_output(
        self, status: int, session: CommandSession, collector: StandInCollector
    ) -> None:
        collector.status = status
        expected = self._reference(session)
        self._turn_on(session, collector.address)
        code, output, _duration = session.run(self.COMMAND)
        assert (code, output) == expected

    def test_a_slow_collector_changes_neither_the_exit_code_nor_the_output_and_the_command_does_not_wait(
        self, session: CommandSession
    ) -> None:
        slow = StandInCollector(delay_s=self.DELAY_S)
        address = slow.start()
        try:
            expected = self._reference(session)
            self._turn_on(session, address)
            code, output, duration_s = session.run(self.COMMAND, wait_for_delivery=False)
            assert (code, output) == expected
            assert duration_s < self.MARGIN_S, "The command waited for the collector."
        finally:
            slow.close()
