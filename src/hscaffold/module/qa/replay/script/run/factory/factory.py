from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.replay.script.run.run import ScriptPlayRun


class ScriptPlayRunFactory(RunnableFactory[ScriptPlayRun]):
    """Factory that builds the play of the script of one scenario.

    Attributes:
        script (Path): The Python file of the scenario.
        scenario (QaScenario): The scenario played.
        folder (Path): The evidence folder.
        target (Optional[str]): The test environment, when given.
        hidden (Sequence[str]): The names of the variables the script never sees.
        interpreter (Optional[str]): The interpreter, the one of this process when ``None``.
        timeout_s (Optional[float]): The time a play may take, the default of the run when ``None``.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        script: Path,
        scenario: QaScenario,
        folder: Path,
        target: Optional[str] = None,
        hidden: Sequence[str] = (),
        interpreter: Optional[str] = None,
        timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            script (Path): The Python file of the scenario.
            scenario (QaScenario): The scenario played.
            folder (Path): The evidence folder.
            target (Optional[str]): The test environment, not told to the script by default.
            hidden (Sequence[str]): The names of the variables removed from the environment of the script.
            interpreter (Optional[str]): The interpreter, the one of this process by default.
            timeout_s (Optional[float]): The time a play may take, the default of the run when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.script = script
        self.scenario = scenario
        self.folder = folder
        self.target = target
        self.hidden = hidden
        self.interpreter = interpreter
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ScriptPlayRun:
        """Build a new play.

        Returns:
            ScriptPlayRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating the play of %s.", self.scenario.id)
        return ScriptPlayRun(
            self.script,
            self.scenario,
            self.folder,
            target=self.target,
            hidden=self.hidden,
            interpreter=self.interpreter,
            timeout_s=self.timeout_s,
        )
