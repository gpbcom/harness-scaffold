from __future__ import annotations

from typing import Tuple

import pytest

from hscaffold.module.telemetry.telemetry import Telemetry
from tests.telemetry.collector.server import StandInCollector
from tests.telemetry.run.session import CommandSession


class TestAgreement:
    FIELDS: Tuple[str, ...] = ("command", "outcome", "version", "system")
    QUESTION = "Turn telemetry on?"
    EXAMPLE = "doctor"

    def _plan(self, session: CommandSession, collector: StandInCollector, key: bool) -> None:
        session.write_harness(telemetry=True if key else None)
        session.variables[Telemetry.COLLECTOR_VARIABLE] = collector.address

    def _assert_statement_before_question(self, screen: str) -> None:
        assert self.QUESTION in screen
        question_at = screen.index(self.QUESTION)
        for field in self.FIELDS:
            assert field in screen
            assert screen.index(field) < question_at, f"The field {field} is printed after the question."
        assert self.EXAMPLE in screen
        assert screen.index(self.EXAMPLE) < question_at

    def test_the_four_fields_and_an_example_are_printed_before_the_question(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._plan(session, collector, key=False)
        session.run(["telemetry", "on"], answers=["n"])
        self._assert_statement_before_question(session.screen)

    def test_after_no_nothing_is_written_queued_or_sent(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._plan(session, collector, key=False)
        before = (session.project / "harness.yaml").read_text(encoding="utf-8")
        session.run(["telemetry", "on"], answers=["n"])
        session.run(["doctor", "--help"])
        session.run(["doctor", "--help"])
        assert (session.project / "harness.yaml").read_text(encoding="utf-8") == before
        assert session.home_files() == []
        assert collector.requests == []

    def test_an_empty_answer_counts_as_no(self, session: CommandSession, collector: StandInCollector) -> None:
        self._plan(session, collector, key=False)
        before = (session.project / "harness.yaml").read_text(encoding="utf-8")
        session.run(["telemetry", "on"], answers=[""])
        assert (session.project / "harness.yaml").read_text(encoding="utf-8") == before
        assert session.home_files() == []

    def test_after_yes_the_key_is_on_and_nothing_is_sent_yet(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._plan(session, collector, key=False)
        session.run(["telemetry", "on"], answers=["y"])
        assert "telemetry: true" in (session.project / "harness.yaml").read_text(encoding="utf-8")
        assert session.queue().read().consent == "granted"
        assert collector.requests == []

    def test_a_key_put_on_by_hand_shows_the_statement_and_asks_before_anything_is_queued(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._plan(session, collector, key=True)
        session.run(["doctor", "--help"], answers=["n"])
        self._assert_statement_before_question(session.screen)
        assert session.queue().read().events == []
        assert collector.requests == []

    @pytest.mark.parametrize("runs", [1, 2])
    def test_a_key_put_on_by_hand_and_refused_queues_and_sends_nothing(
        self, runs: int, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._plan(session, collector, key=True)
        session.run(["doctor", "--help"], answers=["n"])
        for _ in range(runs):
            session.run(["doctor", "--help"])
            assert self.QUESTION not in session.screen
        assert session.queue().read().consent == "refused"
        assert session.queue().read().events == []
        assert collector.requests == []

    def test_a_key_put_on_by_hand_and_agreed_records_the_consent_and_sends_nothing_yet(
        self, session: CommandSession, collector: StandInCollector
    ) -> None:
        self._plan(session, collector, key=True)
        session.run(["doctor", "--help"], answers=["y"])
        assert session.queue().read().consent == "granted"
        assert collector.requests == []
