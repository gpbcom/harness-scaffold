from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.prompt import Prompt


class MultipleChoicePrompt(Prompt[List[str]]):
    """A question answered with several of the values it offers, picked by number.

    Attributes:
        choices (List[str]): The values offered.
        defaults (List[str]): The values an empty line picks.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        console: TerminalConsole,
        question: str,
        answer_from: str,
        choices: Sequence[str],
        defaults: Sequence[str] = (),
        help_text: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the prompt.

        Args:
            console (TerminalConsole): The console to write and read through.
            question (str): The question.
            answer_from (str): The option or ``harness.yaml`` key that answers it without a terminal.
            choices (Sequence[str]): The values offered.
            defaults (Sequence[str]): The values an empty line picks.
            help_text (Optional[str]): The help line, ``None`` for none.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(console, question, answer_from, help_text)
        self.logger = logger if logger else getLogger(__name__)
        self.choices: List[str] = list(choices)
        self.defaults: List[str] = list(defaults)

    ############################
    # Internal Helpers Methods #
    ############################

    def _default_numbers(self) -> List[str]:
        """List the numbers of the defaults.

        Returns:
            List[str]: The 1-based numbers of the defaults, in offered order.
        """
        return [str(number) for number, choice in enumerate(self.choices, start=1) if choice in self.defaults]

    def _question_line(self) -> str:
        """Write the numbered list of choices, then build the line that asks the question.

        Returns:
            str: The question, its default numbers and its help hint.
        """
        for number, choice in enumerate(self.choices, start=1):
            mark = "x" if choice in self.defaults else " "
            self.console.text(f"{number}. [{mark}] {choice}")
        numbers = self._default_numbers()
        self.logger.debug("Listed %d choices.", len(self.choices))
        default = f" [{','.join(numbers)}]" if numbers else ""
        return f"{self.question} (numbers separated by commas){default}{self._help_suffix()}"

    def _parse(self, raw: str) -> Optional[List[str]]:
        """Turn what was typed into an answer.

        Args:
            raw (str): The answer typed, stripped.

        Returns:
            Optional[List[str]]: The choices picked in offered order, the defaults for an empty line, or ``None``.
        """
        if raw == "":
            self.logger.debug("Took the defaults.")
            return [choice for choice in self.choices if choice in self.defaults]
        tokens = raw.replace(",", " ").split()
        count = len(self.choices)
        if not tokens or not all(token.isdecimal() and 1 <= int(token) <= count for token in tokens):
            self.console.line(LineKind.WARNING, f"Answer numbers from 1 to {count}, separated by commas.")
            return None
        picked = {int(token) for token in tokens}
        return [choice for number, choice in enumerate(self.choices, start=1) if number in picked]
