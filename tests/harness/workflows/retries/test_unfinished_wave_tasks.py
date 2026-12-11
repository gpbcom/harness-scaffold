from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate

TURNS = "Error: Reached maximum number of turns (80)"


class TestUnfinishedWaveTasks:
    """REQ-T06-11: a wave's agent that ends without its result is retried once, the cause named."""

    def run(self, tmp_path: Path, answers: List[JsonValue]) -> Dict[str, JsonValue]:
        return simulate(tmp_path, RUN, gate_commands(), {"test-writer": answers})

    def labels(self, ran: Dict[str, JsonValue]) -> List[str]:
        return [str(call["label"]) for call in calls_of(ran, "test-writer")]

    def logs(self, ran: Dict[str, JsonValue]) -> List[str]:
        found = ran["logs"]
        assert isinstance(found, list)
        return [str(line) for line in found]

    def stopped(self, ran: Dict[str, JsonValue]) -> JsonValue:
        result = ran["result"]
        assert isinstance(result, dict)
        return result.get("stopped")

    def test_an_agent_that_ran_out_of_turns_is_retried_once_with_its_cause(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [TURNS, DONE])
        assert self.labels(ran) == ["K01 test-writer", "K01 test-writer (retry)"]
        assert "ended without its result (turn limit)" in str(calls_of(ran, "test-writer")[1]["prompt"])
        assert len(calls_of(ran, "implementer")) == 1
        expected = "K01 ended without its result (turn limit): retried once with its earlier work (REQ-T06-11)"
        assert any(expected in line for line in self.logs(ran))

    def test_an_agent_that_ends_twice_without_its_result_is_never_retried_a_third_time(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [None, None])
        assert len(calls_of(ran, "test-writer")) == 2
        assert self.stopped(ran) == "Wave 1: K01 not done after one retry"
        assert calls_of(ran, "implementer") == []
        assert any("K01 ended without its result twice" in line for line in self.logs(ran))

    def test_an_agent_that_returns_its_result_at_once_is_not_retried(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [DONE])
        assert self.labels(ran) == ["K01 test-writer"]
