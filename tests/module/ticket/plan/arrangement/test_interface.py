from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.graph import exception as graph_exception
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphCycle, SEGraphFileShared
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from tests.module.ticket.plan.helpers import a_task


class TestPlanArrangementInterface:
    @staticmethod
    def _pinning(
        task_id: str,
        agent: str,
        files: List[str],
        depends_on: Optional[List[str]] = None,
        interface: str = "",
    ) -> PlanTask:
        task = a_task(task_id, agent=agent, depends_on=depends_on, files=files)
        return task.model_copy(update={"interface": interface.strip()})

    def _plans(self, interface: str) -> List[List[PlanTask]]:
        return [
            [self._pinning("K01", "test-writer", ["src/a.py"], interface=interface)],
            [
                self._pinning("K01", "test-writer", ["tests/test_a.py"], interface=interface),
                self._pinning("K02", "implementer", ["src/a.py"], depends_on=["K01"]),
            ],
        ]

    @pytest.mark.parametrize("path", ["src/a.py", "frontend/app/src/Board.vue", "pkg/x.ts", "src/b.js", "src/c.tsx"])
    def test_a_source_file_is_a_module(self, path: str) -> None:
        task = self._pinning("K01", "test-writer", [path])
        assert PlanArrangement().module_files(task) == [path]

    @pytest.mark.parametrize(
        "path",
        [
            "tests/test_a.py",
            "src/tests/helpers.py",
            "src/test/helpers.py",
            "frontend/app/e2e/board.spec.ts",
            "ui/button.test.ts",
            "ui/button.spec.ts",
            "src/test_a.py",
            "src/a_test.py",
            "conftest.py",
            "README.md",
            "conf/app.yaml",
        ],
    )
    def test_a_test_or_a_file_of_another_kind_is_no_module(self, path: str) -> None:
        task = self._pinning("K01", "test-writer", [path])
        assert PlanArrangement().module_files(task) == []

    def test_the_module_files_of_a_task_keep_its_order(self) -> None:
        files = ["src/z.py", "README.md", "tests/test_a.py", "src/a.py"]
        task = self._pinning("K01", "test-writer", files)
        assert PlanArrangement().module_files(task) == ["src/z.py", "src/a.py"]

    def test_the_tests_tasks_that_pin_nothing_are_listed_in_plan_order(self) -> None:
        tasks = [
            self._pinning("K02", "test-writer", ["src/b.py"]),
            self._pinning("K01", "test-writer", ["tests/test_a.py"]),
            self._pinning("K03", "frontend-implementer", ["ui/Board.vue"], depends_on=["K01"]),
            self._pinning("K04", "test-writer", ["src/d.py"], interface="def d() -> None"),
        ]
        assert PlanArrangement().unpinned(tasks) == ["K02", "K01"]

    @pytest.mark.parametrize(
        ("agent", "files"),
        [
            ("doc-writer", ["src/a.py"]),
            ("implementer", ["README.md"]),
        ],
    )
    def test_a_dependent_that_writes_no_code_module_asks_for_no_interface(self, agent: str, files: List[str]) -> None:
        tasks = [
            self._pinning("K01", "test-writer", ["tests/test_a.py"]),
            self._pinning("K02", agent, files, depends_on=["K01"]),
        ]
        assert PlanArrangement().unpinned(tasks) == []

    def test_only_a_direct_dependent_asks_for_an_interface(self) -> None:
        tasks = [
            self._pinning("K01", "test-writer", ["tests/test_a.py"]),
            self._pinning("K02", "doc-writer", ["README.md"], depends_on=["K01"]),
            self._pinning("K03", "implementer", ["src/a.py"], depends_on=["K02"]),
        ]
        assert PlanArrangement().unpinned(tasks) == []

    def test_a_code_task_that_pins_nothing_is_not_listed(self) -> None:
        tasks = [self._pinning("K01", "implementer", ["src/a.py"])]
        assert PlanArrangement().unpinned(tasks) == []

    @pytest.mark.parametrize("interface", ["", "   "])
    @pytest.mark.parametrize("plan", [0, 1])
    def test_a_tests_task_that_pins_no_interface_is_refused(self, plan: int, interface: str) -> None:
        with pytest.raises(graph_exception.SEGraphInterfaceMissing) as refusal:
            PlanArrangement().waves(self._plans(interface)[plan])
        assert refusal.value.task_ids == ["K01"]
        assert refusal.value.field == "interface"

    @pytest.mark.parametrize("plan", [0, 1])
    def test_a_tests_task_that_pins_an_interface_is_accepted(self, plan: int) -> None:
        tasks = self._plans("def a() -> None")[plan]
        waves = PlanArrangement().waves(tasks)
        assert [task.id for wave in waves for task in wave] == [task.id for task in tasks]

    def test_a_tests_task_followed_only_by_documentation_is_accepted(self) -> None:
        tasks = [
            self._pinning("K01", "test-writer", ["tests/test_a.py"]),
            self._pinning("K02", "doc-writer", ["README.md"], depends_on=["K01"]),
        ]
        waves = PlanArrangement().waves(tasks)
        assert [[task.id for task in wave] for wave in waves] == [["K01"], ["K02"]]

    def test_a_cycle_is_refused_before_a_missing_interface(self) -> None:
        tasks = [
            self._pinning("K01", "test-writer", ["src/a.py"], depends_on=["K02"]),
            self._pinning("K02", "test-writer", ["src/b.py"], depends_on=["K01"]),
        ]
        with pytest.raises(SEGraphCycle):
            PlanArrangement().waves(tasks)

    def test_a_shared_file_is_refused_before_a_missing_interface(self) -> None:
        tasks = [
            self._pinning("K01", "test-writer", ["src/a.py"]),
            self._pinning("K02", "test-writer", ["src/a.py"]),
        ]
        with pytest.raises(SEGraphFileShared):
            PlanArrangement().waves(tasks)
