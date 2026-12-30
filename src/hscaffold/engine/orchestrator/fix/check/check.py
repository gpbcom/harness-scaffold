from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from pathlib import Path

# First-party imports
from hscaffold.model.engine.orchestrator.fix.check.check import ClaimCheckResult


class ClaimCheck(ABC):
    """The one check that proves a claim (BR-F5-15)."""

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def result(self, folder: Path, target: str) -> ClaimCheckResult:
        """Run the one test target once in a folder.

        Args:
            folder (Path): The folder the check runs in.
            target (str): The one test target, a test file or a node id.

        Returns:
            ClaimCheckResult: ``passed`` is False when the target fails, True when it passes and None when it cannot
                run.
        """
