from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphCycle
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.engine.orchestrator.run.graph.helpers import AGENT_ROLES, a_task


def covering(task: PlanTask, covers: List[str]) -> PlanTask:
    return task.model_copy(update={"covers": covers})


class TestTaskGraphCoverage:
    def test_a_requirement_listed_by_one_task_is_covered(self) -> None:
        graph = TaskGraph([covering(a_task("K01"), ["REQ-1"]), a_task("K02")], AGENT_ROLES)
        assert graph.uncovered(["REQ-1"]) == []

    def test_a_requirement_listed_by_no_task_is_returned(self) -> None:
        graph = TaskGraph([covering(a_task("K01"), ["REQ-1"])], AGENT_ROLES)
        assert graph.uncovered(["REQ-1", "REQ-2"]) == ["REQ-2"]

    def test_the_order_given_is_kept(self) -> None:
        graph = TaskGraph([covering(a_task("K01"), ["REQ-2"])], AGENT_ROLES)
        assert graph.uncovered(["REQ-3", "REQ-2", "REQ-1"]) == ["REQ-3", "REQ-1"]

    def test_a_repeated_requirement_is_returned_once(self) -> None:
        graph = TaskGraph([a_task("K01")], AGENT_ROLES)
        assert graph.uncovered(["REQ-1", "REQ-2", "REQ-1"]) == ["REQ-1", "REQ-2"]

    def test_the_comparison_is_exact(self) -> None:
        graph = TaskGraph([covering(a_task("K01"), ["req-1"])], AGENT_ROLES)
        assert graph.uncovered(["REQ-1"]) == ["REQ-1"]

    def test_with_no_covers_every_requirement_is_returned_and_the_plan_is_accepted(self) -> None:
        graph = TaskGraph([a_task("K01"), a_task("K02", depends_on=["K01"])], AGENT_ROLES)
        assert graph.uncovered(["REQ-1", "REQ-2"]) == ["REQ-1", "REQ-2"]
        graph.validate()
        assert [[task.id for task in wave] for wave in graph.waves()] == [["K01"], ["K02"]]

    def test_no_requirement_gives_an_empty_list(self) -> None:
        graph = TaskGraph([covering(a_task("K01"), ["REQ-1"])], AGENT_ROLES)
        assert graph.uncovered([]) == []

    def test_a_plan_whose_every_requirement_is_covered_gives_an_empty_list(self) -> None:
        tasks = [covering(a_task("K01"), ["REQ-1"]), covering(a_task("K02"), ["REQ-2", "REQ-3"])]
        assert TaskGraph(tasks, AGENT_ROLES).uncovered(["REQ-1", "REQ-2", "REQ-3"]) == []

    def test_an_invalid_graph_still_answers(self) -> None:
        tasks = [
            covering(a_task("K01", depends_on=["K02"]), ["REQ-1"]),
            a_task("K02", depends_on=["K01"]),
        ]
        graph = TaskGraph(tasks, AGENT_ROLES)
        with pytest.raises(SEGraphCycle):
            graph.validate()
        assert graph.uncovered(["REQ-1", "REQ-2"]) == ["REQ-2"]
