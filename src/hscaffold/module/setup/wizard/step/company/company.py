from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.lifecycle.company.choice.choice import CompanyChoice


class CompanyStep:
    """The question of ``init`` about the company's shared configuration (REQ-T01-13).

    Attributes:
        TITLE (ClassVar[str]): The title of the question.
        console (TerminalConsole): The console to write and read through.
        folder (Path): The project folder.
        choice (CompanyChoice): What asks for the configuration, installs it and removes it.
        pin (Optional[PackPin]): The company pin installed, ``None`` when there is none.
        logger (Logger): The logger of the step.

    Notes:
        - It is no ``WizardStep``: it has no number, so the headers of the numbered steps stay as they are.
    """

    TITLE: ClassVar[str] = "Shared configuration"

    def __init__(
        self,
        console: TerminalConsole,
        folder: Path,
        choice: Optional[CompanyChoice] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            console (TerminalConsole): The console to write and read through.
            folder (Path): The project folder.
            choice (Optional[CompanyChoice]): What asks and installs, a new one on the folder when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console
        self.folder = folder
        self.choice = choice if choice else CompanyChoice(folder, console)
        self.pin: Optional[PackPin] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def undo(self) -> None:
        """Remove the company configuration installed by this step, after a cancelled setup.

        Raises:
            SEPackSourceError: When a pin cannot be removed or the lock cannot be deleted.
        """
        if self.pin is None:
            self.logger.debug("No company configuration to remove.")
            return
        self.choice.undo(self.pin)
        self.pin = None
        self.logger.info("Removed the company configuration of the cancelled setup.")

    async def choose(self, answers: WizardAnswers) -> WizardAnswers:
        """Ask for the shared configuration and keep it in the answers.

        Args:
            answers (WizardAnswers): The answers so far, left unchanged.

        Returns:
            WizardAnswers: The answers with ``extends`` set when a configuration was installed.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        self.console.write(self.TITLE)
        self.pin = await self.choice.choose()
        if self.pin is None:
            self.logger.debug("No company configuration was chosen.")
            return answers
        chosen = answers.model_copy(update={"extends": self.choice.extends(self.pin)})
        self.logger.info("Kept the company configuration in the answers.")
        return chosen
