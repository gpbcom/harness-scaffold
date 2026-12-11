"""A fixer of a Verify round that ends without its result is retried once, then failed (REQ-T06-11, D47)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate

FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}


def labels(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(c["label"]) for c in calls if isinstance(c, dict) and c.get("agentType") != "runner"]


def runner_prompts_after_the_fix(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    last = max(
        i for i, c in enumerate(calls) if isinstance(c, dict) and str(c["label"]).startswith("K02 implementer (fix")
    )
    return [str(c["prompt"]) for c in calls[last + 1 :] if isinstance(c, dict) and c.get("agentType") == "runner"]


class TestUnfinishedFixers:
    def test_a_fixer_that_runs_out_of_context_is_retried_once_and_the_verifier_goes_on(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, "Prompt is too long", DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        ordered = labels(ran)
        fix = ordered.index("K02 implementer (fix)")
        retry = ordered.index("K02 implementer (fix retry)")
        assert fix < retry < ordered.index("verifier round 2")
        retries = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix retry)"]
        assert "ended without its result (out of context)" in str(retries[0]["prompt"])
        assert [line for line in ran["logs"] if "out of context" in line]

    def test_a_fixer_that_ends_twice_without_its_result_is_failed_and_not_integrated(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, None, None], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        fixes = [c for c in calls_of(ran, "implementer") if str(c["label"]).startswith("K02 implementer (fix")]
        assert len(fixes) == 2
        assert [line for line in ran["logs"] if "K02 ended without its result twice" in line]
        integrations = [
            p for p in runner_prompts_after_the_fix(ran) if "ticket_tree.py integrate" in p and '--task "K02"' in p
        ]
        assert integrations == []

    def test_a_fixer_that_returns_its_result_at_once_gets_no_retry(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        assert "K02 implementer (fix)" in labels(ran)
        assert "K02 implementer (fix retry)" not in labels(ran)
