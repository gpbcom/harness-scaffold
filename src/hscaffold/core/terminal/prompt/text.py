from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.prompt import Prompt


class TextPrompt(Prompt[str]):
    """A question answered with a line of text.

    Attributes:
        default (Optional[str]): The answer of an empty line, ``None`` for none.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        console: TerminalConsole,
        question: str,
        answer_from: str,
        default: Optional[str] = None,
        help_text: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the prompt.

        Args:
            console (TerminalConsole): The console to write and read through.
            question (str): The question.
            answer_from (str): The option or ``harness.yaml`` key that answers it without a terminal.
            default (Optional[str]): The answer of an empty line, ``None`` for none.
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
            str: The question, its default and its help hint.
        """
        default = f" [{self.default}]" if self.default is not None else ""
        self.logger.debug("Built the question line.")
        return f"{self.question}{default}{self._help_suffix()}"

    def _parse(self, raw: str) -> Optional[str]:
        """Turn what was typed into an answer.

        Args:
            raw (str): The answer typed, stripped.

        Returns:
            Optional[str]: The text, the default for an empty line, or ``None`` when an answer is needed.
        """
        if raw != "":
            return raw
        if self.default is not None:
            self.logger.debug("Took the default.")
            return self.default
        self.console.line(LineKind.WARNING, "An answer is needed.")
        return None
