from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.prompt import Prompt


class ChoicePrompt(Prompt[str]):
    """A question answered with one of the values it offers.

    Attributes:
        choices (List[str]): The values offered.
        default (Optional[str]): The answer of an empty line, ``None`` for none.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        console: TerminalConsole,
        question: str,
        answer_from: str,
        choices: Sequence[str],
        default: Optional[str] = None,
        help_text: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the prompt.

        Args:
            console (TerminalConsole): The console to write and read through.
            question (str): The question.
            answer_from (str): The option or ``harness.yaml`` key that answers it without a terminal.
            choices (Sequence[str]): The values offered.
            default (Optional[str]): The answer of an empty line, ``None`` for none.
            help_text (Optional[str]): The help line, ``None`` for none.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(console, question, answer_from, help_text)
        self.logger = logger if logger else getLogger(__name__)
        self.choices: List[str] = list(choices)
        self.default = default

    ############################
    # Internal Helpers Methods #
    ############################

    def _question_line(self) -> str:
        """Build the line that asks the question.

        Returns:
            str: The question, its choices, its default and its help hint.
        """
        default = f" [{self.default}]" if self.default is not None else ""
        self.logger.debug("Built the question line.")
        return f"{self.question} ({'/'.join(self.choices)}){default}{self._help_suffix()}"

    def _parse(self, raw: str) -> Optional[str]:
        """Turn what was typed into an answer.

        Args:
            raw (str): The answer typed, stripped.

        Returns:
            Optional[str]: The choice as offered, the default for an empty line, or ``None`` when refused.
        """
        if raw == "" and self.default is not None:
            self.logger.debug("Took the default.")
            return self.default
        for choice in self.choices:
            if choice.lower() == raw.lower():
                return choice
        self.console.line(LineKind.WARNING, f"{raw!r} is not offered. Choose one of: {', '.join(self.choices)}.")
        return None
