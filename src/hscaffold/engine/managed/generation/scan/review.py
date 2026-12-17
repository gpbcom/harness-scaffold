from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.engine.managed.generation.scan.question_view import ScanQuestionView
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanAnswer
from hscaffold.model.engine.managed.safety.scan.question.question import SafetyScanQuestion


class ScanReview:
    """Asks about each finding of the safety scan and returns the batch to write.

    Attributes:
        ANSWER_FROM (str): Where the answers come from, as the prompts word it.
        QUESTION (str): The question of a prompt.
        CONFIRM (str): The question that confirms the files left out.
        console (TerminalConsole): The console that writes and reads.
        scan (SafetyScan): The scan of the batch.
        view (ScanQuestionView): The view of a question or a warning.
        logger (Logger): The logger of the review.

    Notes:
        - **A finding never refuses a write**: without a terminal the batch is returned unchanged.
        - **A file is left out only after a confirmation that defaults to No** (BR-F3-08, D49).
        - **A typed answer is never logged nor kept.**
    """

    ANSWER_FROM: ClassVar[str] = "a terminal"
    QUESTION: ClassVar[str] = "Your answer"
    CONFIRM: ClassVar[str] = "Leave these files out of the write?"

    def __init__(
        self,
        console: Optional[TerminalConsole] = None,
        scan: Optional[SafetyScan] = None,
        view: Optional[ScanQuestionView] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the review.

        Args:
            console (Optional[TerminalConsole]): The console to use, a new one by default.
            scan (Optional[SafetyScan]): The scan to use, a new one by default.
            view (Optional[ScanQuestionView]): The view to use, one on the console by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console if console else TerminalConsole()
        self.scan = scan if scan else SafetyScan()
        self.view = view if view else ScanQuestionView(self.console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _warn(self, questions: Sequence[SafetyScanQuestion]) -> None:
        """Print every question as a warning line.

        Args:
            questions (Sequence[SafetyScanQuestion]): The questions to print.
        """
        for question in questions:
            self.view.warning(question)
        self.logger.info("Printed %d warnings without a terminal.", len(questions))

    def _ask(self, questions: Sequence[SafetyScanQuestion]) -> Set[str]:
        """Ask every question and collect the paths chosen to be left out.

        Args:
            questions (Sequence[SafetyScanQuestion]): The questions to ask.

        Returns:
            Set[str]: The paths chosen to be left out.
        """
        left_out: Set[str] = set()
        for question in questions:
            path = question.finding.path
            if path in left_out:
                self.logger.debug("Skipped a question about a path already left out.")
                continue
            self.view.display(question)
            options = [option.value for option in question.options]
            answer = ChoicePrompt(self.console, self.QUESTION, self.ANSWER_FROM, options).ask()
            self.logger.debug("Answered a question about %s with %s.", path, answer)
            if answer == SafetyScanAnswer.SKIP.value:
                left_out.add(path)
            elif answer == SafetyScanAnswer.OTHER.value:
                TextPrompt(self.console, self.QUESTION, self.ANSWER_FROM).ask()
                self.console.line(
                    LineKind.INFORMATION,
                    f"{path} is written as it is: a typed answer changes no file on its own.",
                )
        self.logger.info("Asked %d questions, left out %d files.", len(questions), len(left_out))
        return left_out

    ############################
    # Publicly Exposed Methods #
    ############################

    def questions(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[SafetyScanQuestion]:
        """Turn each finding of the batch into a question.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch to scan.

        Returns:
            List[SafetyScanQuestion]: One question per finding, in the order of the scan.
        """
        return [SafetyScanQuestion(finding=finding) for finding in self.scan.scan_batch(files)]

    def review(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]:
        """Ask about each finding and return the batch to write.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch about to be written.

        Returns:
            List[Tuple[ManagedFile, bytes]]: The batch to write, without the files the person left out.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        questions = self.questions(files)
        if not questions:
            self.logger.debug("No finding: the batch is written as it is.")
            return list(files)
        if not self.console.probe.is_interactive():
            self._warn(questions)
            return list(files)
        left_out = self._ask(questions)
        if not left_out:
            return list(files)
        self.console.line(LineKind.INFORMATION, f"Left out of this write: {', '.join(sorted(left_out))}.")
        if ConfirmPrompt(self.console, self.CONFIRM, self.ANSWER_FROM, default=False).ask() == ConfirmAnswer.YES:
            self.logger.info("Left out %d files after confirmation.", len(left_out))
            return [item for item in files if item[0].path not in left_out]
        self.console.line(LineKind.INFORMATION, "Nothing left out: every file is written as it is.")
        self.logger.info("The person kept every file.")
        return list(files)
