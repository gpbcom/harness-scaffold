from __future__ import annotations

# Standard library imports
import logging
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.fix.claim.claim import ClaimReader
from hscaffold.engine.orchestrator.fix.router.router import FixRouter
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class TestClaimReader:
    def _task(self, task_id: str, agent: str, files: List[str]) -> PlanTask:
        return PlanTask(
            id=task_id,
            title=f"Task {task_id}",
            agent=agent,
            depends_on=[],
            files=files,
            brief="Does the work.",
            done_when="It passes.",
        )

    def _tasks(self) -> List[PlanTask]:
        return [
            self._task("K01", "worker", ["src/pkg/a.py"]),
            self._task("K02", "test-writer", ["tests/pkg/test_a.py", "tests/pkg/test_b.py"]),
            self._task("K03", "worker", ["src/pkg/b.py"]),
        ]

    def test_a_reader_holds_the_tasks_their_ownership_and_a_router(self) -> None:
        reader = ClaimReader(self._tasks())
        assert [task.id for task in reader.tasks] == ["K01", "K02", "K03"]
        assert isinstance(reader.ownership, FileOwnership)
        assert reader.ownership.owner("src/pkg/b.py") == "K03"
        assert isinstance(reader.router, FixRouter)

    def test_an_entry_is_read_into_a_claim(self) -> None:
        claims = ClaimReader(self._tasks()).read("K01", ["src/pkg/b.py: make it return 2"])
        assert claims == [BlockerClaim(task="K01", file="src/pkg/b.py", change="make it return 2")]
        assert claims[0].check is None

    def test_a_named_node_id_becomes_the_check(self) -> None:
        entry = "src/pkg/b.py: tests/pkg/test_a.py::test_x fails on it"
        claims = ClaimReader(self._tasks()).read("K01", [entry])
        assert claims[0].check == "tests/pkg/test_a.py::test_x"
        assert claims[0].change == "tests/pkg/test_a.py::test_x fails on it"

    @pytest.mark.parametrize(
        ("change", "check"),
        [
            ("tests/pkg/test_a.py::test_x fails", "tests/pkg/test_a.py::test_x"),
            ("tests/pkg/test_b.py fails", "tests/pkg/test_b.py"),
            ("tests/other/test_c.py::test_y fails", "tests/other/test_c.py::test_y"),
            ("src/pkg/a.py is wrong", None),
            ("tests/pkg/ fails", None),
            ("tests/pkg/test_*.py fails", None),
            ("uv run pytest tests -n 2 fails", None),
            ("make it return 2", None),
            ("", None),
        ],
    )
    def test_the_check_of_a_change_is_one_test_target_or_nothing(self, change: str, check: Optional[str]) -> None:
        assert ClaimReader(self._tasks()).check_of(change) == check

    @pytest.mark.parametrize(
        ("entry", "file", "change"),
        [
            ("The function of src/pkg/b.py: return 2", "src/pkg/b.py", "return 2"),
            ("src/pkg/b.py", "src/pkg/b.py", ""),
            ("Please fix src/pkg/b.py now", "src/pkg/b.py", ""),
            ("src/pkg/b.py:  return 2  ", "src/pkg/b.py", "return 2"),
        ],
    )
    def test_the_file_of_an_entry_is_the_one_it_names(self, entry: str, file: str, change: str) -> None:
        claims = ClaimReader(self._tasks()).read("K01", [entry])
        assert [(claim.file, claim.change) for claim in claims] == [(file, change)]

    def test_an_entry_naming_no_file_is_left_out_with_a_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.WARNING):
            claims = ClaimReader(self._tasks()).read("K01", ["the lint check fails", "src/pkg/b.py: fix it"])
        assert [claim.file for claim in claims] == ["src/pkg/b.py"]
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_the_same_file_and_change_are_read_once_in_entry_order(self) -> None:
        entries = ["src/pkg/b.py: one", "src/pkg/a.py: two", "src/pkg/b.py: one", "src/pkg/b.py: three"]
        claims = ClaimReader(self._tasks()).read("K01", entries)
        assert [(claim.file, claim.change) for claim in claims] == [
            ("src/pkg/b.py", "one"),
            ("src/pkg/a.py", "two"),
            ("src/pkg/b.py", "three"),
        ]

    @pytest.mark.parametrize(("file", "needed"), [("src/pkg/a.py", False), ("src/pkg/b.py", True), ("x/y.py", True)])
    def test_a_file_the_task_owns_needs_no_proof(self, file: str, needed: bool) -> None:
        claim = BlockerClaim(task="K01", file=file)
        assert ClaimReader(self._tasks()).needs_proof(claim) is needed

    def test_a_file_the_plan_entry_of_the_task_lists_needs_no_proof(self) -> None:
        reader = ClaimReader(self._tasks(), {"K01": ["src/pkg/a.py", "src/pkg/extra.py"]})
        assert reader.needs_proof(BlockerClaim(task="K01", file="src/pkg/extra.py")) is False
