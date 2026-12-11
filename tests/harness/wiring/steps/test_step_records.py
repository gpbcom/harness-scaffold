from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, gate_commands, simulate, step

SETTINGS: Dict[str, JsonValue] = {
    "workflows": {"ticket-run": {"max_parallel": 8, "max_fix_rounds": 2, "outline_parts": 3}},
    "agents": {
        "runner": {"tier": "light", "reasoning": "low", "max_turns": 20},
        "test-writer": {"tier": "mid", "reasoning": "medium", "max_turns": 60},
        "implementer": {"tier": "mid", "reasoning": "medium", "max_turns": 60},
        "integrator": {"tier": "mid", "reasoning": "medium", "max_turns": 40},
        "verifier": {"tier": "light", "reasoning": "low", "max_turns": 20},
        "reviewer": {"tier": "strong", "reasoning": "high", "max_turns": 60},
        "explainer": {"tier": "light", "reasoning": "low", "max_turns": 40},
        "scribe": {"tier": "light", "reasoning": "low", "max_turns": 20},
    },
    "catalogue": {
        "tiers": {"strong": "opus", "mid": "sonnet", "light": "haiku"},
        "reasoning": {"high": "high", "medium": "medium", "low": "low"},
    },
}
NOT_KNOWN = "tier not known, model not known, reasoning not known"


class TestStepRecords:
    """REQ-T06-18, D43, BR-F5-10, D47: each step of a run records its model and reasoning level."""

    def with_settings(self) -> Dict[str, Dict[str, JsonValue]]:
        return gate_commands(**{".claude/harness.json": step([json.dumps(SETTINGS)])})

    def step_lines(self, ran: Dict[str, JsonValue]) -> List[str]:
        logs = ran["logs"]
        assert isinstance(logs, list)
        return [str(line) for line in logs if str(line).startswith("Step ")]

    def calls(self, ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        calls = ran["calls"]
        assert isinstance(calls, list)
        return [call for call in calls if isinstance(call, dict)]

    def test_the_logs_hold_the_model_and_reasoning_of_each_kind_of_step(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, self.with_settings(), {})
        lines = self.step_lines(ran)
        assert "Step gate T9.99: agent runner, tier light, model haiku, reasoning low" in lines
        assert "Step K01 test-writer: agent test-writer, tier mid, model sonnet, reasoning medium" in lines
        assert "Step verifier round 1: agent verifier, tier light, model haiku, reasoning low" in lines
        assert "Step reviewer round 1: agent reviewer, tier strong, model opus, reasoning high" in lines

    def test_every_agent_call_has_exactly_one_step_line(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, self.with_settings(), {})
        lines = self.step_lines(ran)
        calls = self.calls(ran)
        assert len(lines) == len(calls)
        for call in calls:
            label = str(call["label"]) or str(call["agentType"])
            assert any(line.startswith(f"Step {label}: ") for line in lines)

    def test_without_settings_each_step_line_says_not_known(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        lines = self.step_lines(ran)
        assert lines
        assert all(line.endswith(NOT_KNOWN) for line in lines)
        result = ran["result"]
        assert isinstance(result, dict)
        assert result["awaitingReview"] is True

    def test_a_gate_runner_retried_once_gives_two_gate_steps(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, self.with_settings(), {}, replies=[{"exit_code": 0, "output": []}])
        gates = [line for line in self.step_lines(ran) if line.startswith("Step gate T9.99:")]
        assert len(gates) == 2

    def test_a_run_stopped_at_the_gate_still_logs_its_gate_step(self, tmp_path: Path) -> None:
        commands = self.with_settings()
        commands["grep -m1"] = step(["**Plan:** 🟡 Awaiting approval"], 1)
        ran = simulate(tmp_path, RUN, commands, {})
        lines = self.step_lines(ran)
        assert "Step gate T9.99: agent runner, tier light, model haiku, reasoning low" in lines

    def test_the_prompts_and_labels_are_the_same_with_and_without_settings(self, tmp_path: Path) -> None:
        plain = tmp_path / "plain"
        known = tmp_path / "known"
        plain.mkdir()
        known.mkdir()
        without = simulate(plain, RUN, gate_commands(), {})
        with_settings = simulate(known, RUN, self.with_settings(), {})
        shape = [(c["agentType"], c["label"], c["prompt"]) for c in self.calls(without)]
        assert shape
        assert shape == [(c["agentType"], c["label"], c["prompt"]) for c in self.calls(with_settings)]
