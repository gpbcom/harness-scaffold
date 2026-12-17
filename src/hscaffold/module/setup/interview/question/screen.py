from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart


class QuestionScreen(TerminalView[InterviewQuestion]):
    """Print one interview question in plain text through the terminal kit.

    Attributes:
        PART_WORDS (ClassVar[Dict[InterviewPart, str]]): The word that names each part of the interview.
        RECOMMENDED (ClassVar[str]): The mark of the recommended option.
        PROPOSED (ClassVar[str]): The mark of a proposed option, with the source to fill in.
        FREE (ClassVar[str]): The free answer, always numbered 0.
        PROPOSAL_NOTE (ClassVar[str]): The note that a proposal counts only when chosen.
        KEY_LINE (ClassVar[str]): The line naming the key of ``harness.yaml`` the answer fills.
        ACTIONS (ClassVar[str]): The line listing the actions.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the screen.

    Notes:
        - Nothing is printed but through the console.
        - The marks are words, never colours.
    """

    PART_WORDS: ClassVar[Dict[InterviewPart, str]] = {
        InterviewPart.FUNCTIONAL: "Functional",
        InterviewPart.TECHNICAL: "Technical",
    }
    RECOMMENDED: ClassVar[str] = "(Recommended)"
    PROPOSED: ClassVar[str] = "(Proposed, from {source})"
    FREE: ClassVar[str] = "0. Other: type your own answer"
    PROPOSAL_NOTE: ClassVar[str] = "A proposal counts as an answer only when you choose it."
    KEY_LINE: ClassVar[str] = "Used for: harness.yaml key {key}. Not asked again by hscaffold init."
    ACTIONS: ClassVar[str] = 'Type a number, or "later", "not applicable" or "back".'

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the screen.

        Args:
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _option_line(self, number: int, option: QuestionOption) -> str:
        """Build the line of one option.

        Args:
            number (int): The number of the option, from 1.
            option (QuestionOption): The option.

        Returns:
            str: The numbered label, its marks, then its description when it has one.
        """
        line = f"  {number}. {option.label}"
        if option.is_proposed:
            line += f" {self.PROPOSED.format(source=option.proposed_from)}"
        if option.recommended:
            line += f" {self.RECOMMENDED}"
        if option.description:
            line += f"  {option.description}"
        self.logger.debug("Built the line of option %d.", number)
        return line

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, question: InterviewQuestion) -> List[str]:
        """Build the lines of the screen of one question.

        Args:
            question (InterviewQuestion): The question.

        Returns:
            List[str]: The question line, the text, the options, the free answer, the proposal note, the key line
                and the actions, the note and the key line only when they apply.
        """
        lines = [
            f"{self.PART_WORDS[question.part]} {question.position} of {question.total}. "
            f"{question.topic_id} {question.topic_title}.",
            question.text,
        ]
        lines.extend(self._option_line(number, option) for number, option in enumerate(question.options, start=1))
        lines.append(f"  {self.FREE}")
        if any(option.is_proposed for option in question.options):
            lines.append(self.PROPOSAL_NOTE)
        if question.harness_key:
            lines.append(self.KEY_LINE.format(key=question.harness_key))
        lines.append(self.ACTIONS)
        self.logger.debug("Built %d lines for question %s.", len(lines), question.id)
        return lines

    def display(self, question: InterviewQuestion) -> None:
        """Print the screen of one question, one line at a time.

        Args:
            question (InterviewQuestion): The question to print.
        """
        for line in self.lines(question):
            self.console.write(line)
        self.logger.info("Showed question %s.", question.id)
