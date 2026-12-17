from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.core.terminal.prompt.prompt import Prompt


class ConfirmPrompt(Prompt[ConfirmAnswer]):
    """A yes or no question, whose unattended outcome is ``ConfirmAnswer.UNATTENDED``.

    Attributes:
        default (bool): Whether an empty line means yes.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        console: TerminalConsole,
        question: str,
        answer_from: str,
        default: bool = True,
        help_text: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the prompt.

        Args:
            console (TerminalConsole): The console to write and read through.
            question (str): The question.
            answer_from (str): The option or ``harness.yaml`` key that answers it without a terminal.
            default (bool): Whether an empty line means yes.
            help_text (Optional[str]): The help line, ``None`` for none.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(console, question, answer_from, help_text)
        self.logger = logger if logger else getLogger(__name__)
        self.default = default

    ############################
    # Internal Helpers Methods #
    ############################

    def _question_line(self) -> str:
        """Build the line that asks the question.

        Returns:
            str: The question, its choices with the default in capitals, and its help hint.
        """
        choices = "[Y/n]" if self.default else "[y/N]"
        self.logger.debug("Built the question line.")
        return f"{self.question} {choices}{self._help_suffix()}"

    def _parse(self, raw: str) -> Optional[ConfirmAnswer]:
        """Turn what was typed into an answer.

        Args:
            raw (str): The answer typed, stripped.

        Returns:
            Optional[ConfirmAnswer]: The answer, or ``None`` when it is neither yes nor no.
        """
        match raw.lower():
            case "y" | "yes":
                return ConfirmAnswer.YES
            case "n" | "no":
                return ConfirmAnswer.NO
            case "":
                self.logger.debug("Took the default.")
                return ConfirmAnswer.YES if self.default else ConfirmAnswer.NO
            case _:
                self.console.line(LineKind.WARNING, "Answer y or n.")
                return None

    def _unattended(self) -> ConfirmAnswer:
        """Answer when nobody can.

        Returns:
            ConfirmAnswer: ``ConfirmAnswer.UNATTENDED``, with nothing written or read.
        """
        self.logger.debug("Confirmation left to the unattended outcome.")
        return ConfirmAnswer.UNATTENDED
