from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers


class WizardStep(ABC):
    """One step of the setup wizard: its header, its questions or the kept interview answer, and its done line.

    Attributes:
        STEP_COUNT (ClassVar[int]): The number of steps.
        FROM_INTERVIEW (ClassVar[str]): The mark of an answer given by the interview.
        NUMBER (ClassVar[int]): The number of the step, set by each step.
        TITLE (ClassVar[str]): The title of the step, set by each step.
        KEY (ClassVar[str]): The ``WizardAnswers.INTERVIEW_KEYS`` entry the step answers, set by each step.
        console (TerminalConsole): The console to write and read through.
        logger (Logger): The logger of the step.

    Notes:
        - **A step never writes a file**: the answers stay in memory until the summary is confirmed.
    """

    STEP_COUNT: ClassVar[int] = 5
    FROM_INTERVIEW: ClassVar[str] = "[from the interview]"
    NUMBER: ClassVar[int]
    TITLE: ClassVar[str]
    KEY: ClassVar[str]

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            console (TerminalConsole): The console to write and read through.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    @abstractmethod
    def _ask(self, answers: WizardAnswers) -> WizardAnswers:
        """Ask the questions of the step.

        Args:
            answers (WizardAnswers): The answers so far.

        Returns:
            WizardAnswers: The answers with the field of the step set.
        """

    @abstractmethod
    def _shown(self, answers: WizardAnswers) -> str:
        """Give the answer of the step in words.

        Args:
            answers (WizardAnswers): The answers, with the step's field set.

        Returns:
            str: The answer, such as ``Python, TypeScript``.
        """

    def _check(self, answers: WizardAnswers) -> WizardAnswers:
        """Check an answer kept from the interview.

        Args:
            answers (WizardAnswers): The answers, with the step's field set by the interview.

        Returns:
            WizardAnswers: The answers, unchanged by default.
        """
        self.logger.debug("Nothing to check for step %d.", self.NUMBER)
        return answers

    def _header(self, subtitle: Optional[str] = None) -> None:
        """Write the header of the step.

        Args:
            subtitle (Optional[str]): A subtitle added after a dot, none by default.
        """
        self.logger.debug("Writing the header of step %d.", self.NUMBER)
        text = f"Step {self.NUMBER} of {self.STEP_COUNT}   {self.TITLE}"
        self.console.write(f"{text} · {subtitle}" if subtitle else text)

    ############################
    # Publicly Exposed Methods #
    ############################

    def answer(self, answers: WizardAnswers) -> WizardAnswers:
        """Run the step and return the new answers.

        Args:
            answers (WizardAnswers): The answers so far, left unchanged.

        Returns:
            WizardAnswers: The answers with the step's field set.
        """
        self._header()
        if self.KEY in answers.from_interview:
            checked = self._check(answers)
            self.console.write(f"{self._shown(checked)}  {self.FROM_INTERVIEW} (answered in INTERVIEW.md)")
            keep = ConfirmPrompt(self.console, "Keep it?", self.KEY, default=True).ask()
            match keep:
                case ConfirmAnswer.NO:
                    self.logger.debug("The interview answer %s was not kept.", self.KEY)
                    remaining = [key for key in checked.from_interview if key != self.KEY]
                    result = self._ask(checked.model_copy(update={"from_interview": remaining}))
                case _:
                    self.logger.debug("The interview answer %s was kept.", self.KEY)
                    result = checked
        else:
            result = self._ask(answers)
        self.console.line(LineKind.DONE, f"Step {self.NUMBER} of {self.STEP_COUNT} {self.TITLE}: {self._shown(result)}")
        self.logger.info("Step %d done.", self.NUMBER)
        return result
