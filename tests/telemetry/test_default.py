from __future__ import annotations

from typing import List, Tuple

from hscaffold.module.telemetry.telemetry import Telemetry
from tests.telemetry.run.session import CommandSession


class TestDefault:
    UNUSED_COLLECTOR = "http://127.0.0.1:9"

    def _arm(self, session: CommandSession) -> None:
        session.write_harness()
        session.variables[Telemetry.COLLECTOR_VARIABLE] = self.UNUSED_COLLECTOR

    def test_every_registered_command_with_help_opens_no_connection_and_writes_nothing(
        self,
        session: CommandSession,
        connections: List[Tuple[str, ...]],
        command_paths: List[List[str]],
    ) -> None:
        self._arm(session)
        assert command_paths
        for path in command_paths:
            session.run([*path, "--help"])
            assert connections == [], f"{' '.join(path)} --help opened a connection."
            assert session.home_files() == [], f"{' '.join(path)} --help wrote under .hscaffold."

    def test_a_real_run_of_doctor_opens_no_connection_and_writes_nothing(
        self, session: CommandSession, connections: List[Tuple[str, ...]]
    ) -> None:
        self._arm(session)
        session.run(["doctor"])
        session.run(["doctor"])
        assert connections == []
        assert session.home_files() == []

    def test_a_real_run_of_spec_check_opens_no_connection_and_writes_nothing(
        self, session: CommandSession, connections: List[Tuple[str, ...]]
    ) -> None:
        self._arm(session)
        session.run(["spec", "check"])
        session.run(["spec", "check"])
        assert connections == []
        assert session.home_files() == []

    def test_a_key_that_is_false_opens_no_connection_and_writes_nothing(
        self, session: CommandSession, connections: List[Tuple[str, ...]]
    ) -> None:
        session.write_harness(telemetry=False)
        session.variables[Telemetry.COLLECTOR_VARIABLE] = self.UNUSED_COLLECTOR
        session.run(["spec", "check"])
        session.run(["spec", "check"])
        assert connections == []
        assert session.home_files() == []
