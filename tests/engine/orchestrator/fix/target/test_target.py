from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.fix.target.target import ClaimTarget
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class TestClaimTarget:
    def _task(self, task_id: str, agent: str, depends_on: List[str], files: List[str]) -> PlanTask:
        return PlanTask(
            id=task_id,
            title=f"Task {task_id}",
            agent=agent,
            depends_on=depends_on,
            files=files,
            brief="Does the work.",
            done_when="It passes.",
        )

    def _tasks(self) -> List[PlanTask]:
        return [
            self._task(
                "K01",
                "test-writer",
                [],
                ["tests/pkg/", "tests/pkg/test_*.py", "tests/pkg/test_a.py", "tests/pkg/test_a2.py"],
            ),
            self._task("K02", "test-writer", [], ["tests/other/test_b.py"]),
            self._task("K03", "worker", ["K01"], ["src/pkg/a.py"]),
            self._task("K04", "worker", ["K02"], ["src/pkg/b.py"]),
            self._task("K05", "worker", [], ["src/pkg/c.py"]),
            self._task("K06", "worker", ["K03"], ["src/pkg/d.py"]),
            self._task("K07", "worker", ["K02", "K01"], ["src/pkg/e.py"]),
            self._task("K08", "test-writer", [], ["tests/only/", "tests/only/test_[ab].py", "tests/only/test_?.py"]),
            self._task("K09", "worker", ["K08"], ["src/pkg/f.py"]),
        ]

    def test_a_target_holds_the_tasks_and_their_ownership(self) -> None:
        target = ClaimTarget(self._tasks())
        assert [task.id for task in target.tasks][:3] == ["K01", "K02", "K03"]
        assert isinstance(target.ownership, FileOwnership)

    @pytest.mark.parametrize(
        ("path", "expected"),
        [("tests/pkg/test_a.py", True), ("tests/other/test_b.py", True), ("src/pkg/a.py", False), ("x.py", False)],
    )
    def test_a_path_a_test_writer_owns_is_a_test(self, path: str, expected: bool) -> None:
        assert ClaimTarget(self._tasks()).is_test(path) is expected

    def test_the_ownership_given_decides_what_is_a_test(self) -> None:
        target = ClaimTarget(self._tasks(), {"K02": ["tests/other/test_b.py", "tests/new/test_n.py"]})
        assert target.is_test("tests/new/test_n.py") is True

    def test_the_named_check_is_the_target(self) -> None:
        claim = BlockerClaim(task="K04", file="tests/pkg/test_a.py", check="tests/pkg/test_a2.py::test_x")
        assert ClaimTarget(self._tasks()).target(claim) == "tests/pkg/test_a2.py::test_x"

    def test_a_claimed_test_file_is_the_target(self) -> None:
        claim = BlockerClaim(task="K04", file="tests/pkg/test_a2.py")
        assert ClaimTarget(self._tasks()).target(claim) == "tests/pkg/test_a2.py"

    @pytest.mark.parametrize(
        ("task", "file", "expected"),
        [
            ("K04", "src/pkg/a.py", "tests/pkg/test_a.py"),
            ("K04", "docs/guide.md", "tests/other/test_b.py"),
            ("K04", "src/pkg/c.py", "tests/other/test_b.py"),
            ("K07", "docs/guide.md", "tests/pkg/test_a.py"),
            ("K05", "src/pkg/c.py", None),
            ("K06", "src/pkg/d.py", None),
            ("K09", "src/pkg/f.py", None),
        ],
        ids=[
            "tests-of-the-owner",
            "tests-of-the-claiming-task",
            "owner-without-tests",
            "plan-order",
            "no-test",
            "indirect-test",
            "only-folders-and-globs",
        ],
    )
    def test_the_target_is_one_test_of_the_owner_then_of_the_claiming_task(
        self, task: str, file: str, expected: Optional[str]
    ) -> None:
        assert ClaimTarget(self._tasks()).target(BlockerClaim(task=task, file=file)) == expected
