from __future__ import annotations

# Standard library imports
import time
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.live.run_journal import RunJournal
from bootstrap_harness.reports.progress.live.run_reader import RunReader
from bootstrap_harness.reports.progress.live.turn_limits import TurnLimits
from bootstrap_harness.reports.progress.models.report.live_run import LiveRun
from tests.harness.progress.live.helpers import a_row, a_state_run, a_tool_use, agent_limits
from tests.harness.progress.report.helpers import gate_done_verify_running, returned, started

MIN = 60


def read(
    tmp_path: Path,
    now: float,
    events: List[JsonTypes.Object],
    transcripts: Dict[str, List[JsonTypes.Object]],
    agent_types: Optional[Dict[str, str]] = None,
    limits: Optional[Dict[str, int]] = None,
) -> LiveRun:
    run = a_state_run(tmp_path / "config", tmp_path / "main", events, transcripts, agent_types)
    reader = RunReader(limits=TurnLimits(agent_limits(tmp_path, limits or {})), clock=lambda: now)
    return reader.read(run)


class TestRunReader:
    def test_a_long_tool_call_within_its_timeout_is_working(self, tmp_path: Path) -> None:
        now = time.time()
        call = a_tool_use("t1", "Bash", 30 * MIN * 1000)
        events = [started("a1", "K01 implementer", "Waves")]
        live = read(tmp_path, now, events, {"a1": [a_row(now - 25 * MIN, "m1", [call])]})
        assert live.agents[0].state == "🔄"
        assert "⏳ Bash call running for" in live.agents[0].result
        assert live.ended == ""
        assert live.waiting_until == pytest.approx(now + 5 * MIN, abs=2)

    @pytest.mark.parametrize(("quiet_min", "state"), [(21, "🔇"), (19, "🔄")])
    def test_a_working_agent_is_silent_after_twenty_minutes(self, tmp_path: Path, quiet_min: int, state: str) -> None:
        now = time.time()
        live = read(tmp_path, now, [started("a1", "K01", "Waves")], {"a1": [a_row(now - quiet_min * MIN, "m1")]})
        assert live.agents[0].state == state
        assert ("🔇 silent for" in live.agents[0].result) is (state == "🔇")

    def test_a_failed_agent_shows_its_error_and_the_run_goes_on(self, tmp_path: Path) -> None:
        now = time.time()
        events = [
            started("a1", "K01", "Waves"),
            started("a2", "K02", "Waves"),
            {"type": "error", "key": "a1", "error": "API overloaded"},
        ]
        rows = {"a1": [a_row(now - MIN, "m1")], "a2": [a_row(now - MIN, "m2")]}
        live = read(tmp_path, now, events, rows)
        assert live.agents[0].state == "❌"
        assert "❌ failed: API overloaded" in live.agents[0].result
        assert live.ended == ""
        assert live.failed is False
        assert live.agents[1].state == "🔄"

    def test_an_agent_that_returns_a_failed_status_fails_and_the_run_goes_on(self, tmp_path: Path) -> None:
        now = time.time()
        events = [
            started("a1", "K01", "Waves"),
            started("a2", "K02", "Waves"),
            returned("a1", {"status": "failed", "note": "ended without its result twice"}),
        ]
        rows = {"a1": [a_row(now - MIN, "m1")], "a2": [a_row(now - MIN, "m2")]}
        live = read(tmp_path, now, events, rows)
        assert live.agents[0].state == "❌"
        assert "❌ failed: ended without its result twice" in live.agents[0].result
        assert live.ended == ""
        assert live.failed is False
        assert live.agents[1].state == "🔄"

    def test_a_working_agent_counts_from_its_first_row_to_now(self, tmp_path: Path) -> None:
        now = time.time()
        rows = [a_row(now - 600, "m1"), a_row(now - 60, "m2")]
        live = read(tmp_path, now, [started("a1", "K01", "Waves")], {"a1": rows})
        assert live.agents[0].duration_s == pytest.approx(600.0, abs=2)

    def test_a_returned_agent_keeps_its_first_to_last_time(self, tmp_path: Path) -> None:
        now = time.time()
        rows = [a_row(now - 600, "m1"), a_row(now - 60, "m2")]
        events = [started("a1", "K01", "Waves"), returned("a1", {"status": "done"})]
        live = read(tmp_path, now, events, {"a1": rows})
        assert live.agents[0].duration_s == pytest.approx(540.0, abs=2)

    def test_a_hand_stop_ends_the_run_stopped_and_not_failed(self, tmp_path: Path) -> None:
        now = time.time()
        events = [started("a1", "K01", "Waves"), {"type": RunJournal.HAND_STOP_TYPE, "reason": "the person"}]
        live = read(tmp_path, now, events, {"a1": [a_row(now - MIN, "m1")]})
        assert live.ended == "stopped-by-hand"
        assert live.stopped is True
        assert live.failed is False
        assert live.agents[0].state == "⏹️"
        assert "⏹️ stopped by hand" in live.agents[0].result

    def test_a_run_resumed_after_a_hand_stop_reads_as_running_again(self, tmp_path: Path) -> None:
        now = time.time()
        stop = {"type": RunJournal.HAND_STOP_TYPE, "reason": "paused by the person"}
        events = [started("a1", "K01", "Waves"), stop, started("a1", "K01", "Waves"), started("a2", "K02", "Waves")]
        live = read(tmp_path, now, events, {"a1": [a_row(now - MIN, "m1")], "a2": [a_row(now - MIN, "m2")]})
        assert live.ended == ""
        assert live.stopped is False
        assert live.stop_reason == ""
        assert [agent.state for agent in live.agents] == ["🔄", "🔄"]
        assert all("stopped by hand" not in agent.result for agent in live.agents)

    def test_a_resumed_run_stopped_again_gives_its_last_reason(self, tmp_path: Path) -> None:
        now = time.time()
        events = [
            started("a1", "K01", "Waves"),
            {"type": RunJournal.HAND_STOP_TYPE, "reason": "first pause"},
            started("a1", "K01", "Waves"),
            {"type": RunJournal.HAND_STOP_TYPE, "reason": "second pause"},
        ]
        live = read(tmp_path, now, events, {"a1": [a_row(now - MIN, "m1")]})
        assert live.stopped is True
        assert live.stop_reason == "second pause"
        assert [agent.state for agent in live.agents] == ["⏹️"]

    @pytest.mark.parametrize(("turns", "capped"), [(3, True), (2, False)])
    def test_an_agent_is_capped_at_its_turn_limit(self, tmp_path: Path, turns: int, capped: bool) -> None:
        now = time.time()
        rows = [a_row(now - MIN + number, f"m{number}") for number in range(turns)]
        live = read(
            tmp_path, now, [started("a1", "K01", "Waves")], {"a1": rows}, {"a1": "implementer"}, {"implementer": 3}
        )
        agent = live.agents[0]
        assert (agent.state == "🧢") is capped
        assert agent.turns == turns
        assert agent.turn_limit == 3
        assert ("🧢 capped at 3/3 turns" in agent.result) is capped

    def test_a_blocked_agent_gives_its_task_and_its_blocking_files(self, tmp_path: Path) -> None:
        now = time.time()
        blocked = {"status": "blocked", "blocked_by": [{"file": "tests/test_a.py", "problem": "imports a.b"}]}
        events = [started("a1", "K01 implementer", "Waves"), returned("a1", blocked)]
        live = read(tmp_path, now, events, {"a1": [a_row(now - MIN, "m1")]})
        assert live.agents[0].task == "K01"
        assert live.agents[0].blocked_files == ("tests/test_a.py",)

    @pytest.mark.parametrize(("label", "task"), [("K100 implementer", "K100"), ("K115 doc-writer (fix)", "K115")])
    def test_a_task_past_k99_is_read_from_its_label(self, tmp_path: Path, label: str, task: str) -> None:
        now = time.time()
        live = read(tmp_path, now, [started("a1", label, "Waves")], {"a1": [a_row(now - MIN, "m1")]})
        assert live.agents[0].task == task

    def test_the_gate_done_and_verifier_running_run_is_unchanged(self, tmp_path: Path) -> None:
        now = time.time()
        live = read(tmp_path, now, gate_done_verify_running(), {})
        assert [agent.state for agent in live.agents] == ["✅", "🔄"]
        assert "status: done" in live.agents[0].result
        assert live.stopped is False
        assert live.waiting_until is None
