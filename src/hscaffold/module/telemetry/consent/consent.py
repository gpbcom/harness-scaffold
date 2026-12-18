from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.model.module.telemetry.enums import TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.exception import SETelemetryProjectMissingError, SETelemetryUnattendedError
from hscaffold.module.telemetry.queue.queue import TelemetryQueue
from hscaffold.module.telemetry.statement.statement import TelemetryStatement


class TelemetryConsentFlow:
    """The flow that turns telemetry on and off, after showing what it sends.

    Attributes:
        CONFIG_NAME (ClassVar[str]): The name of the configuration file.
        KEY (ClassVar[str]): The key of the file that turns telemetry on.
        QUESTION (ClassVar[str]): The question put to the person.
        ANSWER_FROM (ClassVar[str]): What answers the question when nobody can.
        NOW_ON (ClassVar[str]): The line printed when telemetry is on.
        STILL_OFF (ClassVar[str]): The line printed when telemetry stays off.
        NOW_OFF (ClassVar[str]): The line printed when telemetry is off and the queued events are deleted.
        NO_ADDRESS (ClassVar[str]): The line added when no collector address is set.
        project (Path): The project's folder.
        queue (TelemetryQueue): The queue that holds the consent.
        example (TelemetryEvent): The event shown as the example.
        address (Optional[str]): The collector address, ``None`` when none is set.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the flow.

    Notes:
        - **Nothing is written before the person says yes.**
        - The file is written only through ``HarnessConfigFile.write_keys``, the consent only through the queue.
    """

    CONFIG_NAME: ClassVar[str] = "harness.yaml"
    KEY: ClassVar[str] = "telemetry"
    QUESTION: ClassVar[str] = "Turn telemetry on?"
    ANSWER_FROM: ClassVar[str] = "hscaffold telemetry on"
    NOW_ON: ClassVar[str] = "Telemetry is now on."
    STILL_OFF: ClassVar[str] = "Telemetry is still off."
    NOW_OFF: ClassVar[str] = "Telemetry is off, and the queued events are deleted."
    NO_ADDRESS: ClassVar[str] = "No collector address is set, so nothing is sent or queued yet."

    def __init__(
        self,
        project: Path,
        queue: TelemetryQueue,
        example: TelemetryEvent,
        address: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            project (Path): The project's folder.
            queue (TelemetryQueue): The queue that holds the consent.
            example (TelemetryEvent): The event shown as the example.
            address (Optional[str]): The collector address, ``None`` when none is set.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.project = project
        self.queue = queue
        self.example = example
        self.address = address
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _config(self) -> Path:
        """Give the path of the configuration file.

        Returns:
            Path: The ``harness.yaml`` of the project.
        """
        return self.project / self.CONFIG_NAME

    def _conclude(self, text: str) -> None:
        """Print the closing line, with the note on the missing address when it applies.

        Args:
            text (str): The line that says what is now true.
        """
        line = text if self.address else f"{text} {self.NO_ADDRESS}"
        self.console.line(LineKind.INFORMATION, line)
        self.logger.debug("Printed the closing line.")

    def _ask(self) -> ConfirmAnswer:
        """Print the statement, then ask the question, defaulting to no.

        Returns:
            ConfirmAnswer: The answer, ``UNATTENDED`` when nobody can answer.
        """
        TelemetryStatement(self.address, self.console).display(self.example)
        prompt = ConfirmPrompt(self.console, self.QUESTION, self.ANSWER_FROM, default=False)
        answer = prompt.ask()
        self.logger.debug("The question was answered.")
        return answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def request(self) -> bool:
        """Ask for the consent of a project whose file already turns telemetry on.

        Returns:
            bool: ``True`` when the person agreed, ``False`` when refused or when nobody could answer.

        Notes:
            - The file is never written here, and nothing is printed or written without a terminal.
        """
        if not HarnessConfigFile().is_telemetry_on(self._config()):
            self.logger.debug("The key is not on, so nothing is asked.")
            return False
        if not self.console.probe.is_interactive():
            self.logger.info("Nobody can answer, so nothing is asked.")
            return False
        if self._ask() == ConfirmAnswer.YES:
            self.queue.set_consent(TelemetryConsent.GRANTED)
            self._conclude(self.NOW_ON)
            self.logger.info("Recorded the consent.")
            return True
        self.queue.set_consent(TelemetryConsent.REFUSED)
        self._conclude(self.STILL_OFF)
        self.logger.info("Recorded the refusal.")
        return False

    def turn_on(self) -> None:
        """Turn telemetry on once the person has said yes.

        Raises:
            SETelemetryProjectMissingError: If the folder holds no ``harness.yaml``.
            SETelemetryUnattendedError: If there is no terminal to answer on.
        """
        config = self._config()
        if not config.is_file():
            self.logger.error("There is no %s in the project.", self.CONFIG_NAME)
            raise SETelemetryProjectMissingError(
                f"The folder holds no {self.CONFIG_NAME}.",
                "Run `hscaffold init` first.",
            )
        if not self.console.probe.is_interactive():
            self.logger.error("Nobody can answer the question.")
            raise SETelemetryUnattendedError(
                "Nobody can confirm turning telemetry on.",
                f"Run `{self.ANSWER_FROM}` in a terminal.",
            )
        on = HarnessConfigFile().is_telemetry_on(config)
        if self._ask() == ConfirmAnswer.YES:
            HarnessConfigFile().write_keys({self.KEY: True}, config)
            self.queue.set_consent(TelemetryConsent.GRANTED)
            self._conclude(self.NOW_ON)
            self.logger.info("Turned telemetry on.")
            return
        if on:
            self.queue.set_consent(TelemetryConsent.REFUSED)
        self._conclude(self.STILL_OFF)
        self.logger.info("Telemetry stays off.")

    def turn_off(self) -> None:
        """Turn telemetry off and delete the queued events, which may be run again."""
        config = self._config()
        if HarnessConfigFile().is_telemetry_on(config):
            HarnessConfigFile().write_keys({self.KEY: False}, config)
        self.queue.remove()
        self._conclude(self.NOW_OFF)
        self.logger.info("Turned telemetry off.")
