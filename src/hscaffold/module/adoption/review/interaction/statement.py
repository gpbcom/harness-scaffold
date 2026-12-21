from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class StatementPrompt(TextPrompt):
    """Ask for the new statement of an edited rule (UC-F2-06, S-F2-02).

    Attributes:
        EMPTY_LINE (ClassVar[str]): The line written for an empty answer.
        TOO_LONG_LINE (ClassVar[str]): The line written for an answer that is too long.
        SECRET_LINE (ClassVar[str]): The line written for an answer that holds a secret.
        QUESTION (ClassVar[str]): The question, with the id of the rule.
        ANSWER_FROM (ClassVar[str]): The file that answers it without a terminal.
        logger (Logger): Logger instance.

    Notes:
        - **The text typed is never logged**, as it may hold a secret.
    """

    EMPTY_LINE: ClassVar[str] = (
        "The statement cannot be empty. Write one sentence of at most 200 characters, with no secret."
    )
    TOO_LONG_LINE: ClassVar[str] = (
        "The statement is too long. Write one sentence of at most 200 characters, with no secret."
    )
    SECRET_LINE: ClassVar[str] = (
        "The statement holds a secret. Write one sentence of at most 200 characters, with no secret."
    )
    QUESTION: ClassVar[str] = "New statement of {rule_id}"
    ANSWER_FROM: ClassVar[str] = ".hscaffold/adoption/review.yaml"

    def __init__(self, console: TerminalConsole, rule_id: str, logger: Optional[Logger] = None) -> None:
        """Create the prompt.

        Args:
            console (TerminalConsole): The console to write and read through.
            rule_id (str): The id of the rule being edited.
            logger (Optional[Logger]): Logger to use, a module logger by default.
        """
        super().__init__(console, self.QUESTION.format(rule_id=rule_id), self.ANSWER_FROM)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, raw: str) -> Optional[str]:
        """Take a statement, or refuse it after a line that says why.

        Args:
            raw (str): The answer typed, stripped.

        Returns:
            Optional[str]: The statement, or ``None`` when it is empty, too long or holds a secret.
        """
        if raw == "":
            self.logger.warning("Refused an empty statement.")
            self.console.line(LineKind.REFUSED, self.EMPTY_LINE)
            return None
        if len(raw) > ReviewDecision.EDITED_STATEMENT_LENGTH_MAX:
            self.logger.warning("Refused a statement of %d characters.", len(raw))
            self.console.line(LineKind.REFUSED, self.TOO_LONG_LINE)
            return None
        if SecretText().holds_secret(raw):
            self.logger.warning("Refused a statement that holds a secret.")
            self.console.line(LineKind.REFUSED, self.SECRET_LINE)
            return None
        self.logger.debug("Took a statement of %d characters.", len(raw))
        return raw
