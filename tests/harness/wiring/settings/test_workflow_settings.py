from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, calls_of, gate_commands, js_constant, repo_root, simulate, step

HARNESS_JSON = ".claude/harness.json"
SETTINGS: Dict[str, JsonValue] = {
    "workflows": {"ticket-run": {"max_parallel": 8, "max_fix_rounds": 2}},
    "agents": {"runner": {"tier": "light", "reasoning": "low", "max_turns": 10}},
    "catalogue": {
        "tiers": {"strong": "opus", "mid": "sonnet", "light": "haiku"},
        "reasoning": {"high": "high", "medium": "medium", "low": "low"},
    },
}
NOT_READ = "Workflow settings not read from .claude/harness.json: today's values are used (D47)"
BLOCKING: Dict[str, JsonValue] = {
    "file": "tests/a.py",
    "rule": "AGENT.md, Typing",
    "change": "Annotate run with -> None.",
    "severity": "blocking",
}
CHANGES: Dict[str, JsonValue] = {
    "verdict": "changes",
    "findings": [BLOCKING],
    "resolved": [],
    "assumptions_accepted": [],
    "note": "One blocking finding.",
}


def with_workflow(**values: int) -> Dict[str, JsonValue]:
    workflows = {"ticket-run": {"max_parallel": 8, "max_fix_rounds": 2, **values}}
    return {**SETTINGS, "workflows": workflows}


def settings_commands(settings: Dict[str, JsonValue]) -> Dict[str, Dict[str, JsonValue]]:
    return gate_commands(**{HARNESS_JSON: step([json.dumps(settings)])})


class TestWorkflowSettings:
    """D43, D47, BR-F5-13: ticket-run.js reads its constants from .claude/harness.json at the gate."""

    def runner_labels(self, ran: Dict[str, JsonValue]) -> List[str]:
        return [str(call["label"]) for call in calls_of(ran, "runner")]

    def test_the_gate_runner_call_reads_the_harness_settings(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, settings_commands(SETTINGS), {})
        gates = [call for call in calls_of(ran, "runner") if call["label"] == "gate T9.99"]
        assert len(gates) == 1
        assert HARNESS_JSON in str(gates[0]["prompt"])

    def test_an_old_outline_parts_setting_no_longer_sets_the_number_of_parts(self, tmp_path: Path) -> None:
        settings = {
            **SETTINGS,
            "workflows": {"ticket-run": {"max_parallel": 8, "max_fix_rounds": 2, "outline_parts": 3}},
        }
        ran = simulate(tmp_path, RUN, settings_commands(settings), {})
        outlines = [label for label in self.runner_labels(ran) if label.startswith("outline")]
        assert outlines == ["outline 1/1 T9.99"]
        assert ran["result"]["awaitingReview"] is True

    def test_without_settings_the_run_has_today_values_and_says_so(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        outlines = [label for label in self.runner_labels(ran) if label.startswith("outline")]
        assert outlines == ["outline 1/1 T9.99"]
        assert ran["result"]["awaitingReview"] is True
        assert [line for line in ran["logs"] if "Workflow settings" in line] == [NOT_READ]

    def test_the_fix_rounds_bound_the_review_rounds(self, tmp_path: Path) -> None:
        answers: Dict[str, JsonValue] = {"reviewer": CHANGES}
        (tmp_path / "default").mkdir()
        (tmp_path / "bounded").mkdir()
        default = simulate(tmp_path / "default", RUN, settings_commands(SETTINGS), answers)
        bounded = simulate(tmp_path / "bounded", RUN, settings_commands(with_workflow(max_fix_rounds=1)), answers)
        assert len(calls_of(bounded, "reviewer")) == len(calls_of(default, "reviewer")) - 1

    def test_the_default_workflow_holds_today_values(self) -> None:
        line = js_constant(RUN, "DEFAULT_WORKFLOW")
        assert "max_parallel: 8" in line
        assert "max_fix_rounds: 2" in line
        assert "outline_parts" not in line

    def test_the_source_no_longer_hard_codes_the_constants(self) -> None:
        lines = (repo_root() / RUN).read_text(encoding="utf-8").splitlines()
        for old in ("const MAX_PARALLEL = 8", "const MAX_FIX_ROUNDS = 2", "const OUTLINE_PARTS = 3"):
            assert old not in lines
