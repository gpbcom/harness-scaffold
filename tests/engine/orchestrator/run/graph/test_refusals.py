from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.graph.exception import (
    SEGraphAgentUnknown,
    SEGraphCycle,
    SEGraphDependencyUnknown,
    SEGraphEmpty,
    SEGraphError,
    SEGraphFileShared,
    SEGraphTaskDuplicated,
)
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.engine.orchestrator.run.graph.helpers import AGENT_ROLES, a_task


def a_graph(tasks: List[PlanTask]) -> TaskGraph:
    return TaskGraph(tasks, AGENT_ROLES)


class TestGraphRefusals:
    def test_a_graph_without_task_is_refused(self) -> None:
        with pytest.raises(SEGraphEmpty) as caught:
            a_graph([]).validate()
        assert caught.value.task_ids == []
        assert caught.value.field is None
        assert caught.value.exit_code == ExitCode.USAGE

    def test_a_duplicated_id_is_refused(self) -> None:
        tasks = [a_task("K01"), a_task("K02"), a_task("K02", files=["src/other.py"])]
        with pytest.raises(SEGraphTaskDuplicated) as caught:
            a_graph(tasks).validate()
        assert caught.value.task_ids == ["K02"]
        assert caught.value.field == "id"
        assert "K02" in caught.value.cause
        assert caught.value.exit_code == ExitCode.USAGE

    def test_an_unknown_agent_kind_gives_every_task_that_has_it(self) -> None:
        tasks = [a_task("K01", "ghost"), a_task("K02"), a_task("K03", "phantom")]
        with pytest.raises(SEGraphAgentUnknown) as caught:
            a_graph(tasks).validate()
        assert caught.value.task_ids == ["K01", "K03"]
        assert caught.value.field == "agent"
        assert "K01" in caught.value.cause
        assert "K03" in caught.value.cause
        assert caught.value.exit_code == ExitCode.USAGE

    def test_an_unknown_dependency_is_refused_with_its_id(self) -> None:
        tasks = [a_task("K01"), a_task("K02", depends_on=["K01", "K09"])]
        with pytest.raises(SEGraphDependencyUnknown) as caught:
            a_graph(tasks).validate()
        assert caught.value.task_ids == ["K02"]
        assert caught.value.field == "depends-on"
        assert "K02" in caught.value.cause
        assert "K09" in caught.value.cause
        assert caught.value.exit_code == ExitCode.USAGE

    def test_a_cycle_of_two_tasks_is_refused_without_the_task_that_only_depends_on_it(self) -> None:
        tasks = [
            a_task("K01", depends_on=["K02"]),
            a_task("K02", depends_on=["K01"]),
            a_task("K03", depends_on=["K01"]),
        ]
        with pytest.raises(SEGraphCycle) as caught:
            a_graph(tasks).validate()
        assert caught.value.task_ids == ["K01", "K02"]
        assert caught.value.field == "depends-on"
        assert "K01" in caught.value.cause
        assert "K02" in caught.value.cause
        assert caught.value.exit_code == ExitCode.USAGE

    def test_a_task_depending_on_itself_is_a_cycle(self) -> None:
        tasks = [a_task("K01"), a_task("K02", depends_on=["K02"])]
        with pytest.raises(SEGraphCycle) as caught:
            a_graph(tasks).validate()
        assert caught.value.task_ids == ["K02"]
        assert caught.value.field == "depends-on"
        assert "K02" in caught.value.cause
        assert caught.value.exit_code == ExitCode.USAGE

    def test_two_tasks_of_one_wave_owning_one_file_are_refused(self) -> None:
        tasks = [
            a_task("K01", files=["src/shared.py"]),
            a_task("K02", files=["src/own.py", "src/shared.py"]),
        ]
        with pytest.raises(SEGraphFileShared) as caught:
            a_graph(tasks).validate()
        assert caught.value.task_ids == ["K01", "K02"]
        assert caught.value.field == "files"
        assert "K01" in caught.value.cause
        assert "K02" in caught.value.cause
        assert "src/shared.py" in caught.value.cause
        assert caught.value.exit_code == ExitCode.USAGE

    def test_the_same_file_in_two_different_waves_is_accepted(self) -> None:
        tasks = [
            a_task("K01", "test-writer", files=["src/shared.py"]),
            a_task("K02", "doc-writer", depends_on=["K01"], files=["src/shared.py"]),
        ]
        a_graph(tasks).validate()

    def test_an_unknown_agent_is_reported_before_a_cycle(self) -> None:
        tasks = [
            a_task("K01", "ghost"),
            a_task("K02", depends_on=["K03"]),
            a_task("K03", depends_on=["K02"]),
        ]
        with pytest.raises(SEGraphAgentUnknown) as caught:
            a_graph(tasks).validate()
        assert caught.value.task_ids == ["K01"]

    @pytest.mark.parametrize(
        "tasks",
        [
            [],
            [a_task("K01"), a_task("K01", files=["src/x.py"])],
            [a_task("K01", "ghost")],
            [a_task("K01", depends_on=["K05"])],
            [a_task("K01", depends_on=["K01"])],
            [a_task("K01", files=["src/s.py"]), a_task("K02", files=["src/s.py"])],
        ],
    )
    def test_every_refusal_is_a_graph_error_with_the_usage_exit_code(self, tasks: List[PlanTask]) -> None:
        with pytest.raises(SEGraphError) as caught:
            a_graph(tasks).validate()
        assert caught.value.exit_code == ExitCode.USAGE
