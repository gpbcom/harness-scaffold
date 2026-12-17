from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphTestsMissing
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from tests.engine.orchestrator.run.graph.helpers import AGENT_ROLES, a_task


class TestGraphTestsFirst:
    def test_an_implementer_depending_on_a_test_writer_is_accepted(self) -> None:
        tasks = [a_task("K01", "test-writer"), a_task("K02", "implementer", ["K01"])]
        TaskGraph(tasks, AGENT_ROLES).validate()

    def test_an_implementer_with_no_dependency_is_refused(self) -> None:
        tasks = [a_task("K01", "implementer")]
        with pytest.raises(SEGraphTestsMissing) as caught:
            TaskGraph(tasks, AGENT_ROLES).validate()
        assert caught.value.task_ids == ["K01"]
        assert caught.value.field == "depends-on"
        assert "K01" in caught.value.cause
        assert caught.value.exit_code == ExitCode.USAGE

    def test_an_implementer_depending_only_on_an_implementer_is_refused(self) -> None:
        tasks = [
            a_task("K01", "test-writer"),
            a_task("K02", "implementer", ["K01"]),
            a_task("K03", "implementer", ["K02"]),
        ]
        with pytest.raises(SEGraphTestsMissing) as caught:
            TaskGraph(tasks, AGENT_ROLES).validate()
        assert caught.value.task_ids == ["K03"]
        assert caught.value.field == "depends-on"
        assert "K03" in caught.value.cause

    def test_every_implementer_without_tests_is_named_in_plan_order(self) -> None:
        tasks = [a_task("K01", "implementer"), a_task("K02", "doc-writer"), a_task("K03", "implementer")]
        with pytest.raises(SEGraphTestsMissing) as caught:
            TaskGraph(tasks, AGENT_ROLES).validate()
        assert caught.value.task_ids == ["K01", "K03"]

    @pytest.mark.parametrize("agent", ["doc-writer", "test-writer"])
    def test_a_task_that_is_not_code_needs_no_test_task(self, agent: str) -> None:
        TaskGraph([a_task("K01", agent)], AGENT_ROLES).validate()
