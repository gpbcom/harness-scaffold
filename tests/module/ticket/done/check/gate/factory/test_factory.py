from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.factory.factory import DoneGateFactory
from hscaffold.module.ticket.done.check.gate.gate import DoneGate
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
