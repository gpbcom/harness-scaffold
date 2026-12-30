from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.engine.orchestrator.run.scratch.scratch import ScratchFolder
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.factory.factory import DoneGateFactory
from hscaffold.module.ticket.done.check.gate.gate import DoneGate
from hscaffold.module.ticket.done.check.lock.lock import EndToEndLock
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot
from tests.module.ticket.done.check.gate.helpers import a_slot, a_step, a_tree


class TestDoneGateFactory:
    def _factory(self, root: Path) -> DoneGateFactory:
        return DoneGateFactory(
            steps=[a_step("lint", "pass")],
            tree=a_tree(root),
            evidence=EvidenceFile(root / "evidence"),
            slot=a_slot(root),
            timeout_s=42,
        )

    def test_create_gives_a_gate(self, tmp_path: Path) -> None:
        assert isinstance(self._factory(tmp_path).create(), DoneGate)

    def test_create_gives_a_new_gate_each_time(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path)
        assert factory.create() is not factory.create()

    def test_the_gate_runs_the_given_steps(self, tmp_path: Path) -> None:
        gate = self._factory(tmp_path).create()
        asyncio.run(gate.execute())
        assert [verdict.name for verdict in gate.verdicts] == ["python-lint"]
        assert gate.verdicts[0].status == DoneStatus.PASSED

    def test_the_lock_and_the_scratch_folder_are_passed_on(self, tmp_path: Path) -> None:
        tree = a_tree(tmp_path)
        scratch = ScratchFolder(tree)
        scratch.create()
        record = tmp_path / "record.txt"
        code = (
            "import os; from pathlib import Path; "
            f"Path({str(record)!r}).write_text(os.environ['TMPDIR'], encoding='utf-8')"
        )
        factory = DoneGateFactory(
            steps=[a_step("e2e", code, heavy=True)],
            tree=tree,
            evidence=EvidenceFile(tmp_path / "evidence"),
            slot=HeavySlot(tmp_path / "slots", poll_interval_s=0.05, environment={}),
            lock=EndToEndLock(tmp_path / "elsewhere", poll_interval_s=0.05),
            scratch=scratch,
        )
        gate = factory.create()
        asyncio.run(gate.execute())
        assert gate.verdicts[0].status == DoneStatus.PASSED
        assert record.read_text(encoding="utf-8") == str(scratch.path)
        assert (tmp_path / "elsewhere" / EndToEndLock.FILE_NAME).exists()
        assert not (tmp_path / "slots" / EndToEndLock.FILE_NAME).exists()
