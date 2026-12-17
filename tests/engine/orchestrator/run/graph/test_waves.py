from __future__ import annotations

# Standard library imports
import random
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphCycle, SEGraphEmpty
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from tests.engine.orchestrator.run.graph.helpers import AGENT_ROLES, a_task


def wave_ids(graph: TaskGraph) -> List[List[str]]:
    return [[task.id for task in wave] for wave in graph.waves()]


class TestGraphWaves:
    def test_a_chain_gives_one_task_per_wave(self) -> None:
        tasks = [
            a_task("K01"),
            a_task("K02", depends_on=["K01"]),
            a_task("K03", depends_on=["K02"]),
        ]
        assert wave_ids(TaskGraph(tasks, AGENT_ROLES)) == [["K01"], ["K02"], ["K03"]]

    def test_a_diamond_gives_three_waves(self) -> None:
        tasks = [
            a_task("K01"),
            a_task("K02", depends_on=["K01"]),
            a_task("K03", depends_on=["K01"]),
            a_task("K04", depends_on=["K02", "K03"]),
        ]
        assert wave_ids(TaskGraph(tasks, AGENT_ROLES)) == [["K01"], ["K02", "K03"], ["K04"]]

    def test_tasks_keep_plan_order_within_a_wave(self) -> None:
        tasks = [a_task("K03"), a_task("K01"), a_task("K02")]
        assert wave_ids(TaskGraph(tasks, AGENT_ROLES)) == [["K03", "K01", "K02"]]

    def test_a_task_goes_after_its_deepest_dependency(self) -> None:
        tasks = [
            a_task("K01"),
            a_task("K02", depends_on=["K01"]),
            a_task("K03", depends_on=["K01", "K02"]),
        ]
        assert wave_ids(TaskGraph(tasks, AGENT_ROLES)) == [["K01"], ["K02"], ["K03"]]

    def test_repeated_calls_give_equal_waves(self) -> None:
        tasks = [a_task("K01"), a_task("K02", depends_on=["K01"]), a_task("K03", depends_on=["K01"])]
        graph = TaskGraph(tasks, AGENT_ROLES)
        assert graph.waves() == graph.waves()

    def test_a_new_graph_of_the_same_tasks_gives_equal_waves(self) -> None:
        tasks = [a_task("K01"), a_task("K02", depends_on=["K01"]), a_task("K03", depends_on=["K01"])]
        assert TaskGraph(tasks, AGENT_ROLES).waves() == TaskGraph(list(tasks), dict(AGENT_ROLES)).waves()

    def test_waves_raises_what_validate_raises(self) -> None:
        with pytest.raises(SEGraphEmpty):
            TaskGraph([], AGENT_ROLES).waves()
        cyclic = [a_task("K01", depends_on=["K02"]), a_task("K02", depends_on=["K01"])]
        with pytest.raises(SEGraphCycle):
            TaskGraph(cyclic, AGENT_ROLES).waves()

    @pytest.mark.parametrize("seed", [0, 1, 2, 3, 7, 11, 42, 99, 2024, 31337])
    def test_every_task_of_a_random_graph_is_in_one_wave_after_its_dependencies(self, seed: int) -> None:
        rng = random.Random(seed)
        count = rng.randint(1, 25)
        ids = [f"K{index:02d}" for index in range(1, count + 1)]
        tasks = []
        for index, task_id in enumerate(ids):
            earlier = ids[:index]
            depends_on = rng.sample(earlier, rng.randint(0, len(earlier))) if earlier else []
            agent = rng.choice(["test-writer", "doc-writer"])
            tasks.append(a_task(task_id, agent, depends_on, [f"src/file{index}.py"]))
        waves = TaskGraph(tasks, AGENT_ROLES).waves()
        wave_of = {task.id: number for number, wave in enumerate(waves) for task in wave}
        assert sorted(wave_of) == sorted(ids)
        assert sum(len(wave) for wave in waves) == count
        for task in tasks:
            for dependency in task.depends_on:
                assert wave_of[dependency] < wave_of[task.id]
