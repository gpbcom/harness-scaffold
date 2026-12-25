"""Task IDs past K99 sort by their number wherever the harness orders tasks (TKT-3).

T7.05's approved plan grew from K99 to K115 on 2026-12-23. Sorted as text, ``K100`` comes before ``K11``.
"""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.plans.order.task_order import TaskOrder
from bootstrap_harness.plans.plan_graph import PlanGraph
from bootstrap_harness.tickets.tree.state.task_definitions import TaskDefinitions
from tests.harness.check_plan.helpers import APPROVED, a_task, write_plan

IDS = ["K100", "K11", "K02", "K115", "K99", "K101", "K10"]
IN_ORDER = ["K02", "K10", "K11", "K99", "K100", "K101", "K115"]


class TestTaskOrder:
    def test_ids_of_two_digits_come_first_then_those_of_three_by_their_number(self) -> None:
        assert sorted(IDS, key=TaskOrder().key) == IN_ORDER

    def test_an_id_of_another_shape_still_sorts(self) -> None:
        assert sorted(["K100", "K", "K01"], key=TaskOrder().key) == ["K", "K01", "K100"]

    def test_the_tasks_of_a_cycle_are_named_in_their_order(self) -> None:
        tasks: List[Dict[str, JsonValue]] = [a_task("K01", "test-writer", 1)]
        tasks += [a_task("K99", "implementer", 2, ["K01", "K100"]), a_task("K100", "implementer", 3, ["K99"])]
        tasks += [a_task("K11", "implementer", 4, ["K100", "K101"]), a_task("K101", "implementer", 5, ["K11"])]
        problems = PlanGraph().check_graph(tasks, 1)
        named = [p.split(":")[0] for p in problems if "cycle" in p]
        assert named == ["task K11", "task K99", "task K100", "task K101"]

    def test_the_tasks_changed_since_their_integration_are_listed_in_their_order(self, tmp_path: Path) -> None:
        tasks = [a_task(task_id, "implementer", 1) for task_id in IDS]
        plan = write_plan(tmp_path, APPROVED, tasks)
        definitions = TaskDefinitions()
        state: Dict[str, JsonValue] = {}
        definitions.record(plan, state, IDS)
        for task in tasks:
            task["done_when"] = f"{task['id']} passes again."
        write_plan(tmp_path, APPROVED, tasks)
        assert definitions.changed(plan, state, IDS) == IN_ORDER
