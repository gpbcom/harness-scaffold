from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, Generic, NoReturn, Optional, TypeVar

# First-party imports
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind

AnswerT = TypeVar("AnswerT")


class Prompt(ABC, Generic[AnswerT]):
    """A question put to the person, with a default and a help line, that never waits without a terminal.

    Attributes:
        HELP_KEY (ClassVar[str]): The answer that shows the help line.
        HELP_HINT (ClassVar[str]): The hint shown after a question that has a help line.
        console (TerminalConsole): The console that writes the question and reads the answer.
        question (str): The question.
        answer_from (str): The option or ``harness.yaml`` key that answers it without a terminal.
        help_text (Optional[str]): The help line, ``None`` for none.
        logger (Logger): Logger of the prompt.

    Notes:
        - Subclasses implement ``_question_line`` and ``_parse``, and never re-implement ``ask``.
        - **The answer typed is never logged, since it may be a secret.**
    """

    HELP_KEY: ClassVar[str] = "?"
    HELP_HINT: ClassVar[str] = "(? for help)"

    def __init__(
        self,
        console: TerminalConsole,
        question: str,
        answer_from: str,
        help_text: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the prompt.

        Args:
            console (TerminalConsole): The console to write and read through.
            question (str): The question.
            answer_from (str): The option or ``harness.yaml`` key that answers it without a terminal.
            help_text (Optional[str]): The help line, ``None`` for none.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.question = question
        self.answer_from = answer_from
        self.help_text = help_text
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    @abstractmethod
    def _question_line(self) -> str:
        """Build the line that asks the question.

        Returns:
            str: The question with its default and its help hint.
        """

    @abstractmethod
    def _parse(self, raw: str) -> Optional[AnswerT]:
        """Turn what was typed into an answer.

        Args:
            raw (str): The answer typed, stripped.

        Returns:
            Optional[AnswerT]: The answer, or ``None`` when it is refused after a warning line.
        """

    def _help_suffix(self) -> str:
        """Build the hint that follows a question with a help line.

        Returns:
            str: A space and the hint, or an empty string without a help line.
        """
        return f" {self.HELP_HINT}" if self.help_text else ""

    def _no_answer(self) -> NoReturn:
        """Refuse to wait for an answer nobody can give.

        Raises:
            SETerminalNonInteractiveError: Always, naming the option or key that answers the question.
        """
        cause = f"No terminal to answer the question: {self.question}"
        action = f"Give the answer with {self.answer_from}."
        self.logger.error("%s %s", cause, action)
        raise SETerminalNonInteractiveError(cause, action)

    def _unattended(self) -> AnswerT:
        """Answer when nobody can, by default with an error.

        Returns:
            AnswerT: The unattended answer, from a subclass that has one.
        """
        self.logger.debug("No unattended answer is defined.")
        self._no_answer()

    ############################
    # Publicly Exposed Methods #
    ############################

    def ask(self) -> AnswerT:
        """Ask the question until it is answered.

        Returns:
            AnswerT: The answer.

        Raises:
            SETerminalNonInteractiveError: When there is no terminal, or the input ends.
        """
        if not self.console.probe.is_interactive():
            self.logger.info("Answered from %s, since there is no terminal.", self.answer_from)
            return self._unattended()
        while True:
            raw = self.console.read(self._question_line())
            if raw is None:
                self.logger.debug("The input ended before an answer.")
                self._no_answer()
            if raw == self.HELP_KEY and self.help_text:
                self.logger.debug("Showed the help line.")
                self.console.line(LineKind.INFORMATION, self.help_text)
                continue
            answer = self._parse(raw)
            if answer is not None:
                self.logger.info("Answered the question that %s answers.", self.answer_from)
                return answer
            self.logger.debug("Refused an answer and asked again.")
