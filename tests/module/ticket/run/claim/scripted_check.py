from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# First-party imports
from hscaffold.engine.orchestrator.fix.check.check import ClaimCheck
from hscaffold.model.engine.orchestrator.fix.check.check import ClaimCheckResult


class ScriptedClaimCheck(ClaimCheck):
    """A stand-in claim check: the target fails when its file holds the word ``fails``.

    Attributes:
        unrunnable (bool): Whether every run says that the check could not run.
        runs (List[Tuple[Path, str]]): The folder and target of each run, in order.
    """

    def __init__(self, unrunnable: bool = False) -> None:
        self.unrunnable = unrunnable
        self.runs: List[Tuple[Path, str]] = []

    def targets(self) -> List[str]:
        """Give the target of each run, in order."""
        return [target for _, target in self.runs]

    async def result(self, folder: Path, target: str) -> ClaimCheckResult:
        self.runs.append((folder, target))
        if self.unrunnable:
            return ClaimCheckResult(output=f"{target} could not run")
        path = folder / target.split("::")[0]
        failed = path.is_file() and "fails" in path.read_text(encoding="utf-8")
        return ClaimCheckResult(passed=not failed, output=f"{target} {'failed' if failed else 'passed'}")
