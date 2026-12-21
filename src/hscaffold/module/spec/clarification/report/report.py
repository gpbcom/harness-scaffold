from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.document.icon.icon import DocumentIcons


class ClarificationReport:
    """The printed side of the clarification questions: the list, a question, the warnings and the summary.

    Attributes:
        ICON_ENTRY (ClassVar[str]): The entry of the document icon list for the icon of the rich headings.
        WIDTH_COLS_MIN (ClassVar[int]): The width below which a terminal is narrow, in columns.
        INDENT (ClassVar[str]): The indent of a question's lines.
        WARNING_INDENT (ClassVar[str]): The indent of the lines under a warning.
        PLAIN_LABEL (ClassVar[str]): The word that starts a plain heading.
        console (TerminalConsole): The one writer of the kit.
        icons (DocumentIcons): The document icon list.
        logger (Logger): Logger of the report.

    Notes:
        - It prints and nothing else: it asks nothing, decides nothing and writes no file.
        - **A page's text is never logged**, only counts.
    """

    ICON_ENTRY: ClassVar[str] = "question"
    WIDTH_COLS_MIN: ClassVar[int] = 80
    INDENT: ClassVar[str] = "   "
    WARNING_INDENT: ClassVar[str] = "      "
    PLAIN_LABEL: ClassVar[str] = "Question  "

    def __init__(
        self,
        console: TerminalConsole,
        icons: Optional[DocumentIcons] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the report.

        Args:
            console (TerminalConsole): The console it prints through.
            icons (Optional[DocumentIcons]): The document icon list, the shipped one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console
        self.icons = icons if icons else DocumentIcons()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _narrow(self) -> bool:
        """Tell whether the terminal is narrow.

        Returns:
            bool: ``True`` when the width is known and below ``WIDTH_COLS_MIN``.
        """
        width = self.console.probe.width()
        narrow = width is not None and width < self.WIDTH_COLS_MIN
        self.logger.debug("The terminal is %s.", "narrow" if narrow else "wide")
        return narrow

    def _put(self, indent: str, text: str, hang: int = 0) -> None:
        """Print an indented text, wrapped only when it does not fit.

        Args:
            indent (str): The indent of every line.
            text (str): The text, whose double spaces are kept when it fits.
            hang (int): The extra indent of the wrapped lines.
        """
        width = self.console.probe.width()
        if width is None or self.console.cell_width(indent + text) <= width:
            self.console.write(indent + text)
            return
        lines = self.console.wrap(text, width - len(indent), hang)
        self.logger.debug("Wrapped a text into %d lines.", len(lines))
        for line in lines:
            self.console.write(indent + line)

    def _label(self, option_text: str, reason: Optional[str], recommended: bool) -> str:
        """Build the text of one option.

        Args:
            option_text (str): The numbered label.
            reason (Optional[str]): Its reason.
            recommended (bool): Whether it is the recommended one.

        Returns:
            str: The label with its note.
        """
        if recommended:
            note = f" (recommended: {reason})" if reason else " (recommended)"
        else:
            note = f" ({reason})" if reason else ""
        self.logger.debug("Built an option text of %d characters.", len(option_text + note))
        return option_text + note

    ############################
    # Publicly Exposed Methods #
    ############################

    def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None:
        """Print the heading and one line per question.

        Args:
            questions (Sequence[ClarificationQuestion]): The questions.
            failure_count (int): The number of failures they come from.
        """
        if not questions:
            self.logger.debug("No question to list.")
            return
        count = len(questions)
        plain = self.console.probe.is_plain()
        label = self.PLAIN_LABEL if plain else f"{self.icons.icon(self.ICON_ENTRY)} "
        noun = "question" if count == 1 else "questions"
        failures = "failure" if failure_count == 1 else "failures"
        heading = (
            f"{count} {noun}, {failure_count} {failures}. "
            "They are asked one by one, or printed as warnings with no terminal."
        )
        self.console.write("")
        self._put("", label + heading, self.console.cell_width(label))
        for number, question in enumerate(questions, start=1):
            check = question.check.value
            if plain:
                row = f"Question {number}  {check}  {question.page}  line {question.line}  {question.finding}"
                self._put("", row, 2)
            else:
                row = f"line {question.line:<5}{check:<15}{question.finding}  ({question.page}, question {number})"
                self._put("  ", row, 2)
        self.logger.info("Listed %d questions.", count)

    def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None:
        """Print one question, its finding and its options.

        Args:
            question (ClarificationQuestion): The question.
            number (int): Its position from 1.
            count (int): The number of questions.
        """
        check = question.check.value
        place = f"{question.page}  line {question.line}"
        plain = self.console.probe.is_plain()
        if plain:
            header = f"Question {number} of {count}  {check}"
            full = f"{header}  {place}"
        else:
            header = f"{self.icons.icon(self.ICON_ENTRY)} Question {number} of {count}  ·  {check}"
            full = f"{header}  ·  {place}"
        self.console.write("")
        if self._narrow():
            self._put("", header)
            self._put(self.INDENT, place)
        else:
            self._put("", full)
        self._put(self.INDENT, question.finding)
        for position, option in enumerate(question.options, start=1):
            text = self._label(f"{position}. {option.label}", option.reason, position == question.recommended)
            self._put(self.INDENT, text, 3)
        self.logger.info("Printed question %d of %d with %d options.", number, count, len(question.options))

    def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None:
        """Print each question as a warning, with its options and the promise that nothing changed.

        Args:
            questions (Sequence[ClarificationQuestion]): The questions.
        """
        narrow = self._narrow()
        for question in questions:
            check = question.check.value
            place = f"{question.page}:{question.line}"
            if narrow:
                self.console.write(f"WARN  {check}")
                self._put(self.WARNING_INDENT, place)
                self._put(self.WARNING_INDENT, question.finding)
            else:
                self._put("", f"WARN  {check}  {place}  {question.finding}", 6)
            parts: List[str] = []
            for position, option in enumerate(question.options, start=1):
                mark = " (recommended)" if position == question.recommended else ""
                parts.append(f"{position}{mark} {option.label.rstrip('.')}")
            self._put(self.WARNING_INDENT, f"Options: {'; '.join(parts)}.")
            self._put(self.WARNING_INDENT, "Nothing was changed.")
        self.logger.info("Printed %d warnings.", len(questions))

    def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None:
        """Print a proposed edit, its lines never wrapped.

        Args:
            edit (ClarificationEdit): The edit.
            lines (Sequence[str]): The lines to show.
        """
        self.console.write("")
        self.console.write(f"{self.INDENT}Proposed edit, {edit.page}, line {edit.line}:")
        for line in lines:
            self.console.write(self.INDENT + line)
        self.logger.info("Printed an edit of %d lines.", len(lines))

    def write_notice(self, text: str) -> None:
        """Print one warning line.

        Args:
            text (str): The notice.
        """
        self._put("", f"WARN  {text}", 6)
        self.logger.debug("Printed a notice.")

    def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None:
        """Print the counts, the result and the exit code.

        Args:
            questions (Sequence[ClarificationQuestion]): The questions.
            code (ExitCode): The exit code of the command.
        """
        count = len(questions)
        applied = sum(1 for question in questions if question.applied)
        kept = sum(1 for question in questions if question.is_closed and not question.applied)
        skipped = sum(1 for question in questions if question.answer == ClarificationAnswer.SKIP)
        left_open = count - applied - kept - skipped
        pairs = [(applied, "applied"), (kept, "kept"), (skipped, "skipped"), (left_open, "left open")]
        counts = ", ".join(f"{number} {name}" for number, name in pairs if number)
        noun = "question" if count == 1 else "questions"
        result = "ok" if code == ExitCode.SUCCESS else "FAIL"
        self.console.write("")
        self._put("", f"{count} {noun}: {counts}. Result {result}. Exit code {int(code)}.")
        self.logger.info("Summarised %d questions with exit code %d.", count, int(code))
