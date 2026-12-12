from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import PLAN, RUN, calls_of, gate_commands, repo_root, simulate, step

STOPPED = "No verified assignee: nothing was started (TKT-36)"
LINE = "❓ T9.99 will be assigned to you (@me). Say yes to claim it."
PLAN_BODY: Dict[str, JsonValue] = {
    "summary": "One task.",
    "assumptions": [],
    "tasks": [
        {
            "id": "K01",
            "title": "Tests",
            "agent": "test-writer",
            "depends_on": [],
            "files": ["tests/test_a.py"],
            "brief": "Write the tests.",
            "done_when": "They fail.",
            "interface": "erp_demo.a.A: def make(self) -> str.",
        }
    ],
}
PLAN_ANSWERS: Dict[str, JsonValue] = {
    "ticket-writer": {"id": "T9.99", "title": "Demo", "criteria": 1, "specs": ["D438"], "assumptions": []},
    "planner": [PLAN_BODY],
    "scribe": {"written": ["PLAN.md"], "problems": []},
}


def plan_commands(claim: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
    return {
        "tickets.py claim": claim,
        "tickets.py done": step([], 1),
        "check_ticket.py": step([]),
        "planner_facts.py": step(["facts"]),
        "check_plan.py": step([]),
        "ticket_refs.py check": step([]),
        "plan.py check": step([]),
    }


def runner_lines(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(call["prompt"]).split("\n", 1)[0] for call in calls_of(ran, "runner")]


def nothing_started(ran: Dict[str, JsonValue]) -> bool:
    """The gate is the only call made, so its guarded prepare and board steps were skipped and no agent started."""
    calls = ran["calls"]
    assert isinstance(calls, list)
    return len(calls) == 1 and len(calls_of(ran, "runner")) == 1


def line_of(workflow: str, marker: str) -> str:
    text = (repo_root() / workflow).read_text(encoding="utf-8")
    found = [line for line in text.splitlines() if marker in line]
    assert len(found) == 1, marker
    return found[0]


class TestClaimWorkflows:
    """TKT-36: both ticket workflows claim the ticket before any agent or worktree starts."""

    def test_ticket_plan_stops_when_the_claim_is_refused(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, plan_commands(step([LINE], 1)), PLAN_ANSWERS)
        result = ran["result"]
        assert isinstance(result, dict)
        assert result["stopped"] == STOPPED
        assert LINE in result["problems"]
        assert calls_of(ran, "ticket-writer") == []
        assert calls_of(ran, "planner") == []

    def test_ticket_plan_claims_after_the_done_check_and_before_the_ticket_writer(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, plan_commands(step(["✅ T9.99 is yours."])), PLAN_ANSWERS)
        labels = [str(call["label"]) for call in ran["calls"]]
        assert "claim T9.99" in labels
        assert labels.index("done check T9.99") < labels.index("claim T9.99")
        assert labels.index("claim T9.99") < labels.index("ticket-writer T9.99")

    def test_ticket_plan_goes_on_when_the_claim_passes(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, plan_commands(step(["✅ T9.99 is yours."])), PLAN_ANSWERS)
        result = ran["result"]
        assert isinstance(result, dict)
        assert result.get("stopped") != STOPPED
        assert len(calls_of(ran, "ticket-writer")) >= 1
        assert len(calls_of(ran, "planner")) >= 1

    def test_ticket_run_stops_when_the_claim_is_refused(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"tickets.py claim": step([LINE], 1)})
        ran = simulate(tmp_path, RUN, commands, {})
        result = ran["result"]
        assert isinstance(result, dict)
        assert result["stopped"] == STOPPED
        assert LINE in result["problems"]
        assert nothing_started(ran)

    def test_ticket_run_with_force_is_still_stopped_by_a_refused_claim(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"tickets.py claim": step([LINE], 1)})
        ran = simulate(tmp_path, RUN, commands, {}, args="T9.99 --force")
        result = ran["result"]
        assert isinstance(result, dict)
        assert result["stopped"] == STOPPED
        assert nothing_started(ran)

    def test_ticket_run_goes_on_when_the_claim_passes(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"tickets.py claim": step(["✅ T9.99 is yours."])})
        ran = simulate(tmp_path, RUN, commands, {})
        result = ran["result"]
        assert isinstance(result, dict)
        assert result.get("stopped") != STOPPED
        assert any("ticket_tree.py prepare" in line for line in runner_lines(ran))

    def test_the_claim_step_of_the_run_gate_never_carries_force(self) -> None:
        found = line_of(RUN, "name: 'claim'")
        assert "tickets.py claim --ticket ${ID}" in found
        assert "FORCE" not in found
        assert "--force" not in found

    def test_prepare_waits_for_the_claim_whatever_force_is(self) -> None:
        found = line_of(RUN, "name: 'prepare'")
        listed = found.split("when:")[1]
        assert "'claim'" in listed.split("FORCE")[0]
