from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import List, Sequence

# First-party imports
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.gate import DoneGate
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot


def a_tree(root: Path) -> Path:
    """Return a tree whose path holds spaces, with ``src/a.py`` in it."""
    tree = root / "my project tree"
    (tree / "src").mkdir(parents=True)
    (tree / "src" / "a.py").write_text("import os\n", encoding="utf-8")
    return tree


def a_step(
    name: str,
    code: str,
    pack: str = "python",
    folder: str = ".",
    heavy: bool = False,
) -> DoneStep:
    """Return a step that runs ``code`` with the interpreter of the tests."""
    command = ToolchainCommand(
        name=name,
        arguments=[sys.executable, "-c", code],
        working_folder=folder,
        cost_class=CostClass.HEAVY if heavy else CostClass.LIGHT,
    )
    return DoneStep(pack=pack, command=command, folder=folder)


def a_missing_step(name: str, program: str, pack: str = "python", folder: str = ".") -> DoneStep:
    """Return a step whose program is installed nowhere."""
    command = ToolchainCommand(name=name, arguments=[program, "--check"], working_folder=folder)
    return DoneStep(pack=pack, command=command, folder=folder)


def a_slot(root: Path) -> HeavySlot:
    """Return a slot in its own folder, which polls fast."""
    return HeavySlot(root / "slots", slots=2, poll_interval_s=0.05)


def a_gate(
    root: Path,
    tree: Path,
    steps: Sequence[DoneStep],
    timeout_s: int = 60,
    slot: HeavySlot = None,  # type: ignore[assignment]
) -> DoneGate:
    """Return a gate over ``steps``, writing its evidence under ``root``."""
    return DoneGate(
        steps=steps,
        tree=tree,
        evidence=EvidenceFile(root / "evidence"),
        slot=slot if slot is not None else a_slot(root),
        timeout_s=timeout_s,
    )


def names_of(gate: DoneGate) -> List[str]:
    """Return the names of the verdicts of ``gate``, in order."""
    return [verdict.name for verdict in gate.verdicts]
