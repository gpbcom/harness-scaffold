from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import (
    SEGraphAgentUnknown,
    SEGraphCycle,
    SEGraphDependencyUnknown,
    SEGraphError,
    SEGraphTestsMissing,
)
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from tests.module.ticket.plan.helpers import a_plan, a_task


def wave_ids(waves: List[List[PlanTask]]) -> List[List[str]]:
    return [[task.id for task in wave] for wave in waves]


class TestPlanArrangement:
    def test_the_agents_a_plan_may_use_have_their_roles(self) -> None:
        assert PlanArrangement.AGENT_ROLES == {
            "test-writer": AgentRole.TESTS,
            "implementer": AgentRole.CODE,
            "frontend-implementer": AgentRole.CODE,
            "doc-writer": AgentRole.OTHER,
        }

    def test_a_valid_plan_gives_three_waves(self) -> None:
        assert wave_ids(PlanArrangement().waves(a_plan())) == [["K01", "K02"], ["K03", "K04"], ["K05"]]

    def test_two_tasks_owning_one_file_end_in_two_waves(self) -> None:
        tasks = [a_task("K01", files=["src/shared.py"]), a_task("K02", files=["src/shared.py"])]
        arranged, moves = PlanArrangement().arrange(tasks)
        assert [task.id for task in arranged] == ["K01", "K02"]
        assert arranged[1].depends_on == ["K01"]
        assert wave_ids(PlanArrangement().waves(arranged)) == [["K01"], ["K02"]]
        assert moves == ["K02 moved to a later wave: it shares src/shared.py with K01."]

    def test_three_tasks_owning_one_file_end_in_three_waves(self) -> None:
        tasks = [a_task(f"K0{number}", files=["src/shared.py"]) for number in (1, 2, 3)]
        arranged, moves = PlanArrangement().arrange(tasks)
        assert wave_ids(PlanArrangement().waves(arranged)) == [["K01"], ["K02"], ["K03"]]
        assert len(moves) == 2
        assert all("src/shared.py" in move for move in moves)

    def test_a_plan_with_no_shared_file_comes_back_unchanged(self) -> None:
        tasks = a_plan()
        arranged, moves = PlanArrangement().arrange(tasks)
        assert arranged == tasks
        assert moves == []

    @pytest.mark.parametrize(
        ("tasks", "refusal"),
        [
            ([a_task("K01", depends_on=["K02"]), a_task("K02", depends_on=["K01"])], SEGraphCycle),
            ([a_task("K01", depends_on=["K09"])], SEGraphDependencyUnknown),
            ([a_task("K01", agent="planner")], SEGraphAgentUnknown),
            ([a_task("K01", agent="implementer")], SEGraphTestsMissing),
        ],
    )
    def test_an_invalid_graph_is_refused(self, tasks: List[PlanTask], refusal: Type[SEGraphError]) -> None:
        with pytest.raises(refusal):
            PlanArrangement().arrange(tasks)

    def test_waves_refuses_a_cycle(self) -> None:
        tasks = [a_task("K01", depends_on=["K02"]), a_task("K02", depends_on=["K01"])]
        with pytest.raises(SEGraphCycle):
            PlanArrangement().waves(tasks)
