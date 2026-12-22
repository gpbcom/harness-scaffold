from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod

# First-party imports
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt


class ScriptRunner(ABC):
    """Plays the script of one scenario on the test environment.

    Notes:
        - It is no ``Runnable``: it plays a script and starts no process of its own.
    """

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def restore(self) -> None:
        """Restore the starting state of the test environment.

        Raises:
            SEVerdictRestoreFailed: If the environment cannot be restored.
        """

    @abstractmethod
    async def play(self, scenario: str) -> ScriptAttempt:
        """Play the script of a scenario once.

        Args:
            scenario (str): The ID of the scenario.

        Returns:
            ScriptAttempt: What the play gave.
        """
