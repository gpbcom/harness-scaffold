from __future__ import annotations

# Standard library imports
import asyncio
import json
import sys
import tempfile
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.scratch.scratch import ScratchFolder
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.gate import DoneGate
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot
from tests.module.ticket.done.check.gate.helpers import a_step, a_tree

TINY_SUITE = """\
import time
from pathlib import Path


def test_tiny(tmp_path):
    (tmp_path / "left.txt").write_text("x", encoding="utf-8")
    Path("marker.txt").write_text(str(tmp_path), encoding="utf-8")
    if Path("hang").exists():
        time.sleep(120)
"""


def a_private_temporary_folder(root: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Make a folder of this test the system's temporary folder, so that no other process writes in it."""
    folder = root / "system temporary"
    folder.mkdir()
    for name in ("TEMP", "TMP", "TMPDIR"):
        monkeypatch.setenv(name, str(folder))
    for name in ("HSCAFFOLD_HEAVY_SLOT", "PYTEST_ADDOPTS", "PYTEST_DEBUG_TEMPROOT"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(tempfile, "tempdir", None)
    return folder


def listing() -> List[str]:
    """Return the names in the system's temporary folder."""
    return sorted(path.name for path in Path(tempfile.gettempdir()).iterdir())


def environment_step(record: Path, heavy: bool) -> DoneStep:
    """Return a step which writes the variables it sees to ``record``."""
    code = "\n".join(
        [
            "import json, os",
            "from pathlib import Path",
            "names = ['TEMP', 'TMP', 'TMPDIR', 'HSCAFFOLD_HEAVY_SLOT']",
            f"Path({str(record)!r}).write_text(json.dumps([os.environ.get(n) for n in names]), encoding='utf-8')",
        ]
    )
    return a_step("test", code, heavy=heavy)


def a_gate_of(root: Path, tree: Path, step: DoneStep, scratch: ScratchFolder) -> DoneGate:
    """Return a gate over one step, with a scratch folder."""
    return DoneGate(
        steps=[step],
        tree=tree,
        evidence=EvidenceFile(root / "evidence"),
        slot=HeavySlot(root / "slots", poll_interval_s=0.05, environment={}),
        timeout_s=90,
        scratch=scratch,
    )


class TestDoneGateTemporary:
    def test_a_command_sees_the_scratch_folder_and_the_heavy_slot(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        a_private_temporary_folder(tmp_path, monkeypatch)
        tree = a_tree(tmp_path)
        scratch = ScratchFolder(tree)
        scratch.create()
        record = tmp_path / "record.json"
        gate = a_gate_of(tmp_path, tree, environment_step(record, heavy=True), scratch)
        asyncio.run(gate.execute())
        assert gate.verdicts[0].status == DoneStatus.PASSED
        assert json.loads(record.read_text(encoding="utf-8")) == [
            str(scratch.path),
            str(scratch.path),
            str(scratch.path),
            str(tmp_path / "slots" / "heavy-1.lock"),
        ]

    def test_a_killed_pytest_run_leaves_nothing_in_the_temporary_folder_of_the_system(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        a_private_temporary_folder(tmp_path, monkeypatch)
        tree = a_tree(tmp_path)
        (tree / "test_tiny.py").write_text(TINY_SUITE, encoding="utf-8")
        (tree / "hang").touch()
        marker = tree / "marker.txt"
        command = ToolchainCommand(
            name="test",
            arguments=[sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--rootdir=.", "test_tiny.py"],
            working_folder=".",
            cost_class=CostClass.HEAVY,
        )
        step = DoneStep(pack="python", command=command, folder=".")
        scratch = ScratchFolder(tree)
        scratch.create()
        before = listing()

        async def killed() -> None:
            running = asyncio.create_task(a_gate_of(tmp_path, tree, step, scratch).execute())
            for _ in range(1200):
                if marker.exists() and marker.read_text(encoding="utf-8"):
                    break
                await asyncio.sleep(0.05)
            assert marker.exists()
            running.cancel()
            await asyncio.wait([running], timeout=30)

        asyncio.run(killed())
        assert scratch.path.resolve() in Path(marker.read_text(encoding="utf-8")).resolve().parents
        (tree / "hang").unlink()
        marker.unlink()
        gate = a_gate_of(tmp_path, tree, step, scratch)
        asyncio.run(gate.execute())
        assert gate.verdicts[0].status == DoneStatus.PASSED
        assert scratch.path.resolve() in Path(marker.read_text(encoding="utf-8")).resolve().parents
        scratch.remove()
        assert not scratch.path.exists()
        assert listing() == before

    def test_a_gate_with_no_end_to_end_step_and_no_scratch_gives_the_verdicts_of_today(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        system = a_private_temporary_folder(tmp_path, monkeypatch)
        record = tmp_path / "record.json"
        steps = [
            environment_step(record, heavy=False),
            a_step("lint", "raise SystemExit(3)"),
            a_step("types", "pass", folder="absent"),
        ]
        gate = DoneGate(
            steps=steps,
            tree=a_tree(tmp_path),
            evidence=EvidenceFile(tmp_path / "evidence"),
            slot=HeavySlot(tmp_path / "slots", environment={}),
        )
        asyncio.run(gate.execute())
        assert [(verdict.status, verdict.exit_code) for verdict in gate.verdicts] == [
            (DoneStatus.PASSED, 0),
            (DoneStatus.FAILED, 3),
            (DoneStatus.NOT_APPLICABLE, None),
        ]
        assert json.loads(record.read_text(encoding="utf-8")) == [str(system), str(system), str(system), None]
