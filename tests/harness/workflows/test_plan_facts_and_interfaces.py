from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import PLAN, calls_of, simulate, step

FACTS = "docs/tickets/T9.99/tests-evidences/planner-facts.md"
INTERFACE = "erp_demo.thing.Thing: def make(self, count: int) -> str; raises SEThingInvalidCount."
TICKET: Dict[str, JsonValue] = {"id": "T9.99", "title": "Demo", "criteria": 1, "specs": ["D438"], "assumptions": []}
PLANNED: Dict[str, JsonValue] = {
    "summary": "Two tasks.",
    "assumptions": [],
    "tasks": [
        {
            "id": "K01",
            "title": "Tests",
            "agent": "test-writer",
            "depends_on": [],
            "files": ["backend/shared/demo/tests/test_thing.py"],
            "brief": "Write the tests.",
            "done_when": "They fail.",
            "interface": INTERFACE,
        },
        {
            "id": "K02",
            "title": "Code",
            "agent": "implementer",
            "depends_on": ["K01"],
            "files": ["backend/shared/demo/src/erp_demo/thing.py"],
            "brief": "Write the code.",
            "done_when": "The tests pass.",
            "interface": INTERFACE,
        },
    ],
}
ANSWERS: Dict[str, JsonValue] = {
    "ticket-writer": TICKET,
    "planner": PLANNED,
    "scribe": {"written": ["PLAN.md"], "problems": []},
}


class TestPlanFactsAndInterfaces:
    """LV-P0-06 and LV-P0-03: the planner gets its facts ready, and pins one interface for the tests and the code."""

    def commands(self, facts_exit: int = 0) -> Dict[str, Dict[str, JsonValue]]:
        return {
            "tickets.py done": step([], 1),
            "check_ticket.py": step([]),
            "planner_facts.py": step([f"{FACTS} (0 open tickets)"], facts_exit),
            "check_plan.py": step([]),
            "ticket_refs.py check": step([]),
            "plan.py check": step([]),
        }

    def graph_written(self, ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        prompt = next(str(c["prompt"]) for c in calls_of(ran, "scribe") if "## Task graph" in str(c["prompt"]))
        found = re.search(r"in a json block, exactly: (\[.*\])\. Then run", prompt)
        assert found is not None
        return json.loads(found.group(1))

    def test_the_planner_reads_the_facts_the_script_wrote(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, self.commands(), ANSWERS)
        runners = [str(c["prompt"]) for c in calls_of(ran, "runner")]
        assert any("planner_facts.py --ticket T9.99" in p and "check_ticket.py T9.99" in p for p in runners)
        planner = str(calls_of(ran, "planner")[0]["prompt"])
        assert f"Read {FACTS} first" in planner
        assert "do not search for them again" in planner
        assert ran["result"]["plannerFacts"] == FACTS

    def test_without_facts_the_planner_is_not_sent_to_a_missing_file(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, self.commands(facts_exit=1), ANSWERS)
        assert FACTS not in str(calls_of(ran, "planner")[0]["prompt"])
        assert ran["result"]["plannerFacts"] == "not written"

    def test_the_planner_must_return_an_interface_for_every_task(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, self.commands(), ANSWERS)
        schema = calls_of(ran, "planner")[0]["schema"]
        assert isinstance(schema, dict)
        task = schema["properties"]["tasks"]["items"]
        assert "interface" in task["required"]

    def test_the_pinned_interface_reaches_both_briefs(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, self.commands(), ANSWERS)
        graph = self.graph_written(ran)
        for task in graph:
            assert task["interface"] == INTERFACE
            assert INTERFACE in str(task["brief"])

    def test_the_written_plan_is_checked_in_one_runner_step(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, self.commands(), ANSWERS)
        checks = [str(c["prompt"]) for c in calls_of(ran, "runner") if "check_plan.py T9.99" in str(c["prompt"])]
        assert len(checks) == 1
        assert "ticket_refs.py check --ticket T9.99" in checks[0]
        assert "plan.py check --ticket T9.99" in checks[0]
        assert ran["result"]["planCheck"] == "passed"
        assert ran["result"]["checks"] == "passed"
        assert len(calls_of(ran, "runner")) == 3
