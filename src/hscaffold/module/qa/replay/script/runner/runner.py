from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.replay.script.run.factory.factory import ScriptPlayRunFactory
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner


class ProcessScriptRunner(ScriptRunner):
    """Plays the stored script of one scenario in a child process, and starts no agent (BR-F8-04).

    Attributes:
        script (Path): The Python file of the scenario.
        scenario (QaScenario): The scenario played.
        folder (Path): The evidence folder.
        target (Optional[str]): The test environment, when given.
        hidden (Sequence[str]): The names of the variables the script never sees.
        interpreter (Optional[str]): The interpreter, the one of this process when ``None``.
        plays (int): The plays that gave an attempt so far.
        logger (Logger): Logger instance.

    Notes:
        - **It restores nothing**, as no test-environment contract exists.
        - **It isolates nothing**: the script runs on this machine, so only a replay allowed outside the isolated
          runner builds it (BR-F8-04).
    """

    def __init__(
        self,
        script: Path,
        scenario: QaScenario,
        folder: Path,
        target: Optional[str] = None,
        hidden: Sequence[str] = (),
        interpreter: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the runner.

        Args:
            script (Path): The Python file of the scenario.
            scenario (QaScenario): The scenario played.
            folder (Path): The evidence folder.
            target (Optional[str]): The test environment, not told to the script by default.
            hidden (Sequence[str]): The names of the variables removed from the environment of the script.
            interpreter (Optional[str]): The interpreter, the one of this process by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.script = script
        self.scenario = scenario
        self.folder = folder
        self.target = target
        self.hidden = hidden
        self.interpreter = interpreter
        self.plays = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def restore(self) -> None:
        """Restore nothing and warn about it, as no test-environment contract exists."""
        self.logger.warning("The product is not restored before %s, as no contract restores it.", self.scenario.id)

    async def play(self, scenario: str) -> ScriptAttempt:
        """Play the script of the scenario once.

        Args:
            scenario (str): The ID of the scenario.

        Returns:
            ScriptAttempt: What the play gave.

        Raises:
            SEReplayScriptUnreadable: If the play gives no valid attempt of the scenario.
        """
        self.logger.debug("Playing %s.", scenario)
        run = ScriptPlayRunFactory(
            self.script, self.scenario, self.folder, self.target, self.hidden, self.interpreter
        ).create()
        await run.execute()
        assert run.attempt is not None
        self.plays += 1
        self.logger.debug("Played %s %d times.", scenario, self.plays)
        return run.attempt
