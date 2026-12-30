from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.fix.check.check import ClaimCheck
from hscaffold.model.engine.orchestrator.fix.check.check import ClaimCheckResult


class ScriptedClaimCheck(ClaimCheck):
    """A check that reads the folder it runs in: a target whose file holds "fails" fails."""

    def __init__(self, unrunnable: bool = False, error: Optional[Exception] = None) -> None:
        self.unrunnable = unrunnable
        self.error = error
        self.runs: List[Tuple[Path, str]] = []

    async def result(self, folder: Path, target: str) -> ClaimCheckResult:
        self.runs.append((folder, target))
        if self.error is not None:
            raise self.error
        if self.unrunnable:
            return ClaimCheckResult(passed=None, output=f"{target}: cannot run")
        file = folder / target.split("::")[0]
        if file.is_file() and "fails" in file.read_text(encoding="utf-8"):
            return ClaimCheckResult(passed=False, output=f"{target}: failed")
        return ClaimCheckResult(passed=True, output=f"{target}: passed")
