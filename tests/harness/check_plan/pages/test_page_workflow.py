from __future__ import annotations

# Standard library imports
import re

# First-party imports
from tests.harness.wiring.helpers import phase_titles, repo_text


class TestPageWorkflow:
    PLAN = ".claude/workflows/ticket-plan.js"
    PLANNER = ".claude/agents/planner.md"

    def test_the_plan_is_written_through_plan_py_write(self) -> None:
        assert "python3 .claude/scripts/tickets/plan.py write --ticket ${ID}" in repo_text(self.PLAN)

    def test_no_agent_writes_the_plan_and_the_engine_computes_the_waves(self) -> None:
        text = repo_text(self.PLAN)
        assert "Write docs/tickets/${ID}/PLAN.md" not in text
        assert "function computeWaves(" not in text

    def test_the_phases_are_unchanged(self) -> None:
        assert phase_titles(self.PLAN) == ["Ticket", "Check", "Plan", "Write"]

    def test_the_plan_is_still_checked_and_the_ticket_moved_to_planned(self) -> None:
        text = repo_text(self.PLAN)
        assert "python3 .claude/skills/ticket/scripts/check_plan.py ${ID}" in text
        assert "board.py move --ticket ${ID} --status planned" in text

    def test_the_plan_schema_refuses_empty_values(self) -> None:
        match = re.search(r"^const PLAN_SCHEMA = \{.*?^\}", repo_text(self.PLAN), re.DOTALL | re.MULTILINE)
        assert match
        block = match.group(0)
        assert "minLength: 1" in block
        assert "minItems: 1" in block
        assert "id: { type: 'string', pattern: TASK_ID_PATTERN }," in block

    def test_the_planner_knows_the_engine_writes_the_plan(self) -> None:
        text = repo_text(self.PLANNER)
        assert "The engine writes `PLAN.md` from your structured answer, never an agent" in text
        assert "a field left empty is refused" in text
        assert "TKT-21" in text
