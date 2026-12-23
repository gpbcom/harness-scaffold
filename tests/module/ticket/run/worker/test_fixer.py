from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.worker import TaskWorker
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTaskWorkerFixer:
    def _run(self, root: Path, blocked_by: List[str], instruction: str) -> TaskWorker:
        task = a_task("K01", files=["src/k01.py", "src/k01_more.py"])
        answer: Dict[str, JsonValue] = {"status": "blocked", "blocked-by": list(blocked_by)}
        steps: Dict[str, List[Dict[str, JsonValue]]] = {"K01": [{"write": {"src/k01.py": "# k01\n"}, "answer": answer}]}
        adapter = StandInWorkerAdapter(WorktreeFolder(root, TICKET).path, root, [task], steps)
        worker = TaskWorker(root, TICKET, task, adapter, TicketTestLoad(a_config()), instruction)
        asyncio.run(worker.execute())
        return worker

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path)

    @pytest.mark.parametrize(
        "blocked_by",
        [["src/k01.py: change it"], ["src/k01.py: change it", "src/k01_more.py: and this"]],
        ids=["one-own-file", "two-own-files"],
    )
    def test_a_fixer_blocked_only_by_its_own_files_hands_off_as_done(self, root: Path, blocked_by: List[str]) -> None:
        worker = self._run(root, blocked_by, "Fix the files.")
        assert worker.handoff is not None
        assert worker.handoff.status == HandoffStatus.DONE
        assert worker.problem == ""

    @pytest.mark.parametrize(
        "blocked_by",
        [["src/other.py: change it"], ["src/k01.py: change it", "src/other.py: change it"]],
        ids=["another-task", "own-and-another-task"],
    )
    def test_a_fixer_blocked_by_a_file_of_another_task_stays_blocked(self, root: Path, blocked_by: List[str]) -> None:
        worker = self._run(root, blocked_by, "Fix the files.")
        assert worker.handoff is not None
        assert worker.handoff.status == HandoffStatus.BLOCKED
        assert worker.handoff.blocked_by == blocked_by

    def test_a_worker_with_no_instruction_keeps_the_blocked_status(self, root: Path) -> None:
        worker = self._run(root, ["src/k01.py: change it"], "")
        assert worker.handoff is not None
        assert worker.handoff.status == HandoffStatus.BLOCKED
        assert worker.handoff.blocked_by == ["src/k01.py: change it"]
