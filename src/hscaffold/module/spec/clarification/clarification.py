from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer, ClarificationMode
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.clarification.edit.edit import SpecPageEdit
from hscaffold.module.spec.clarification.exception import SEClarificationEditRefused
from hscaffold.module.spec.clarification.record.record import ClarificationRecord
from hscaffold.module.spec.clarification.report.report import ClarificationReport
from hscaffold.module.spec.tree.tree import SpecTree


class SpecClarification:
    """The flow that raises, lists, asks and records the questions the semantic checks leave.

    Attributes:
        FREE_LABEL (ClassVar[str]): The label of the free option added to every question.
        CHOICE_QUESTION (ClassVar[str]): The question of the choice prompt.
        FREE_QUESTION (ClassVar[str]): The question of the free text prompt.
        WRITE_QUESTION (ClassVar[str]): The question of the confirmation of an edit.
        SKIP_KEY (ClassVar[str]): The answer that leaves a question for later.
        KEEP_KEY (ClassVar[str]): The answer that keeps the text as it is.
        ANSWER_FROM (ClassVar[str]): What answers a prompt, for the error of a prompt with no terminal.
        root (Path): The project root.
        tree (SpecTree): The parsed specifications.
        console (TerminalConsole): The console it asks and prints through.
        record (ClarificationRecord): The record of the answers.
        report (ClarificationReport): The printed side of the flow.
        page_edit (SpecPageEdit): The write of the approved edits.
        notices (List[str]): The notices to print, one per check passed over, then those of each check
            that ran, in order and never twice.
        unrecorded (bool): Whether the record could not be written, so that its notice is given once.
        logger (Logger): The logger of the flow.

    Notes:
        - **No page is written without a ``y`` to the edit shown**, and nothing is written or asked without a terminal.
        - The edits of one option are all shown, approved by one ``y`` and written all or none.
        - Nothing here raises to ``spec check``. The caller's ``refusals`` decide whether an answer changes its exit
          code.
        - **The text typed and the text of a page are never logged.**
        - Creating the flow writes nothing.
    """

    FREE_LABEL: ClassVar[str] = "Something else, I will write it"
    CHOICE_QUESTION: ClassVar[str] = "Your choice"
    FREE_QUESTION: ClassVar[str] = "The new text of the line"
    WRITE_QUESTION: ClassVar[str] = "Write this edit?"
    SKIP_KEY: ClassVar[str] = "s"
    KEEP_KEY: ClassVar[str] = "k"
    ANSWER_FROM: ClassVar[str] = "a terminal"

    def __init__(
        self,
        root: Path,
        tree: SpecTree,
        console: Optional[TerminalConsole] = None,
        record: Optional[ClarificationRecord] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            tree (SpecTree): The parsed specifications.
            console (Optional[TerminalConsole]): The console, a default one when ``None``.
            record (Optional[ClarificationRecord]): The record, one of this run at the root when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.tree = tree
        self.console = console if console else TerminalConsole()
        self.record = record if record else ClarificationRecord(root)
        self.report = ClarificationReport(self.console)
        self.page_edit = SpecPageEdit(tree.folder)
        self.notices: List[str] = []
        self.unrecorded = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line_text(self, page: str, line: int) -> Optional[str]:
        """Read one line of a page of the tree.

        Args:
            page (str): The relative path of the page.
            line (int): The line, from 1.

        Returns:
            Optional[str]: The line, or ``None`` when the page or the line is not in the tree.
        """
        for document in self.tree.documents:
            if document.relative == page and 1 <= line <= len(document.lines):
                return document.lines[line - 1]
        self.logger.debug("The line %d of %s is not in the tree.", line, page)
        return None

    def _digest(self, page: str, line: int) -> str:
        """Compute the digest of one line of a page, of an empty text when it is not in the tree.

        Args:
            page (str): The relative path of the page.
            line (int): The line, from 1.

        Returns:
            str: The digest.
        """
        text = self._line_text(page, line)
        self.logger.debug("Computed the digest of line %d of %s.", line, page)
        return TextFile().digest((text if text is not None else "").encode("utf-8"))

    def _with_free(self, finding: ClarificationFinding) -> List[ClarificationOption]:
        """Give the options of a finding, with a free option last when it has none.

        Args:
            finding (ClarificationFinding): The finding.

        Returns:
            List[ClarificationOption]: The options.
        """
        options = list(finding.options)
        if not any(option.free for option in options):
            self.logger.debug("Added the free option to a finding.")
            options.append(ClarificationOption(label=self.FREE_LABEL, free=True))
        return options

    def _gather(self, checks: Sequence[SemanticCheck], config: HarnessConfig) -> List[ClarificationFinding]:
        """Run each check, passing over one that fails.

        Args:
            checks (Sequence[SemanticCheck]): The checks.
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[ClarificationFinding]: The findings of the checks that ran.

        Notes:
            - The broad ``except Exception`` is the one allowed: a check that fails must be reported, never end the run.
            - Only the type of the error is logged and printed.
            - The notices of a check that returned are kept once each, and their text is never logged.
        """
        findings: List[ClarificationFinding] = []
        for check in checks:
            try:
                found = check.questions(self.tree, config)
            except Exception as error:
                name = check.NAME.value
                self.logger.warning("The %s check stopped with %s and was skipped.", name, type(error).__name__)
                self.notices.append(f"The {name} check stopped with {type(error).__name__} and was skipped.")
                continue
            self.logger.debug("The %s check found %d findings.", check.NAME.value, len(found))
            findings.extend(found)
            kept = 0
            for text in check.notices:
                if text not in self.notices:
                    self.notices.append(text)
                    kept += 1
            if check.notices:
                self.logger.warning(
                    "The %s check gave %d notices, %d kept.", check.NAME.value, len(check.notices), kept
                )
        return findings

    def _reason(self, cause: str) -> str:
        """Keep the reason of a cause, without the path and the numbers that come before it.

        Args:
            cause (str): The cause of an exception, such as ``Cannot write x.json: NotADirectoryError.``.

        Returns:
            str: What follows the last colon and a space, so that a notice stays on one line.
        """
        reason = cause.rsplit(": ", 1)[-1]
        self.logger.debug("Kept a reason of %d characters.", len(reason))
        return reason

    def _notice(self, text: str) -> None:
        """Remember a notice and print it now.

        Args:
            text (str): The notice.
        """
        self.notices.append(text)
        self.report.write_notice(text)
        self.logger.warning("Gave a notice of %d characters.", len(text))

    def _record(self, questions: Sequence[ClarificationQuestion]) -> None:
        """Write the record when at least one question is answered, with one notice if it cannot be written.

        Args:
            questions (Sequence[ClarificationQuestion]): All the questions of the run.
        """
        if not any(question.answer is not None for question in questions):
            self.logger.debug("Nothing was answered, so nothing is recorded.")
            return
        try:
            self.record.write(questions)
        except SETextFileUnwritable as error:
            self.logger.warning("The record was not written: %s.", type(error).__name__)
            if not self.unrecorded:
                self.unrecorded = True
                cause = error.cause.replace(str(self.record.path), self.record.path.name)
                self._notice(f"The answers were not recorded: {cause}")

    def _refused(self, cause: str) -> None:
        """Give the notice of an edit that was not written.

        Args:
            cause (str): Why, ending with a full stop.
        """
        self._notice(f"The edit was not written: {cause} The question stays open.")

    def _confirm(
        self, question: ClarificationQuestion, number: int, edits: Sequence[ClarificationEdit]
    ) -> Optional[ClarificationQuestion]:
        """Show the edits, ask once to write them and write them all on a yes.

        Args:
            question (ClarificationQuestion): The question.
            number (int): The number of the chosen option.
            edits (Sequence[ClarificationEdit]): The edits, at least one.

        Returns:
            Optional[ClarificationQuestion]: The answered question, or ``None`` when the edits were refused.

        Notes:
            - Ctrl-C answers the number without applying it. A closed input reaches the caller.
        """
        for edit in edits:
            self.report.write_edit(edit, self.page_edit.lines(edit))
        prompt = ConfirmPrompt(self.console, self.WRITE_QUESTION, self.ANSWER_FROM, default=False)
        try:
            confirmed = prompt.ask() == ConfirmAnswer.YES
        except KeyboardInterrupt:
            self.logger.info("Interrupted at the confirmation of an edit.")
            confirmed = False
        now = datetime.now(UTC)
        if not confirmed:
            self.logger.info(
                "The %d edits of %s, line %d, were not confirmed.", len(edits), question.page, question.line
            )
            return question.answered(number, now)
        try:
            self.page_edit.apply_all(edits)
        except SEClarificationEditRefused as error:
            self._refused(self._reason(error.cause))
            return None
        self.logger.info("Applied %d edits for %s, line %d.", len(edits), question.page, question.line)
        return question.answered(number, now, applied=True)

    def _free(self, question: ClarificationQuestion, number: int) -> Optional[ClarificationQuestion]:
        """Ask the new text of the line and go on to the same steps as an option with an edit.

        Args:
            question (ClarificationQuestion): The question.
            number (int): The number of the free option.

        Returns:
            Optional[ClarificationQuestion]: The answered question, or ``None`` when no edit can be made.
        """
        typed = TextPrompt(self.console, self.FREE_QUESTION, self.ANSWER_FROM).ask()
        before = self._line_text(question.page, question.line)
        if before is None:
            self._refused("The line is not in the page.")
            return None
        if typed == before:
            self.logger.info("The text typed is the line, so nothing is written.")
            return question.answered(number, datetime.now(UTC))
        try:
            edit = ClarificationEdit(page=question.page, line=question.line, before=before, after=typed)
        except SEInvalidModelException as error:
            self._refused(self._reason(error.cause))
            return None
        return self._confirm(question, number, [edit])

    def _ask(self, question: ClarificationQuestion, number: int, count: int) -> Optional[ClarificationQuestion]:
        """Ask one question.

        Args:
            question (ClarificationQuestion): The question.
            number (int): Its position from 1.
            count (int): The number of questions.

        Returns:
            Optional[ClarificationQuestion]: The question with its answer, or ``None`` when its edit was refused.

        Notes:
            - A closed input at any prompt, or Ctrl-C at the choice or at the free text, reaches the caller.
        """
        self.report.write_question(question, number, count)
        offered = [str(position) for position in range(1, len(question.options) + 1)]
        choice = ChoicePrompt(
            self.console, self.CHOICE_QUESTION, self.ANSWER_FROM, [*offered, self.SKIP_KEY, self.KEEP_KEY], default="1"
        ).ask()
        if choice == self.SKIP_KEY:
            return question.answered(ClarificationAnswer.SKIP, datetime.now(UTC))
        if choice == self.KEEP_KEY:
            return question.answered(ClarificationAnswer.KEEP, datetime.now(UTC))
        chosen = int(choice)
        option = question.options[chosen - 1]
        if option.free:
            return self._free(question, chosen)
        if option.edit is None:
            self.logger.info("Option %d changes nothing.", chosen)
            return question.answered(chosen, datetime.now(UTC))
        return self._confirm(question, chosen, [option.edit, *option.more_edits])

    def _ask_all(self, questions: Sequence[ClarificationQuestion]) -> List[ClarificationQuestion]:
        """Ask each question in turn, recording after each answer.

        Args:
            questions (Sequence[ClarificationQuestion]): The questions, asked.

        Returns:
            List[ClarificationQuestion]: The questions in their last state.
        """
        current = list(questions)
        count = len(current)
        for index in range(count):
            try:
                answered = self._ask(current[index], index + 1, count)
            except (SETerminalNonInteractiveError, KeyboardInterrupt) as error:
                self.logger.warning("The questions stopped at %d of %d: %s.", index + 1, count, type(error).__name__)
                current[index:] = [question.warned() for question in current[index:]]
                self._record(current)
                self.report.write_warnings(current[index:])
                return current
            if answered is not None:
                current[index] = answered
                self._record(current)
        return current

    ############################
    # Publicly Exposed Methods #
    ############################

    def can_ask(self) -> bool:
        """Tell whether the questions can be asked.

        Returns:
            bool: ``True`` when the input is interactive and the out stream is a terminal, a closed stream being none.
        """
        if not self.console.probe.is_interactive():
            return False
        try:
            return bool(self.console.probe.out_stream().isatty())
        except ValueError:
            self.logger.debug("The out stream is closed, so nothing is asked.")
            return False

    def raise_all(
        self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True
    ) -> List[ClarificationQuestion]:
        """Run the checks and turn their findings into numbered questions, asking and writing nothing.

        Args:
            checks (Sequence[SemanticCheck]): The checks, run in turn.
            config (HarnessConfig): The configuration of the project.
            asking (bool): Whether the questions may be asked.

        Returns:
            List[ClarificationQuestion]: The questions not closed by an earlier run, sorted by page, line, check and
                finding, from ``Q-001``.
        """
        findings = sorted(
            self._gather(checks, config), key=lambda found: (found.page, found.line, found.check.value, found.finding)
        )
        if not findings:
            self.logger.debug("No finding was raised.")
            return []
        closed = self.record.closed()
        mode = ClarificationMode.ASKED if asking and self.can_ask() else ClarificationMode.WARNING
        questions: List[ClarificationQuestion] = []
        for found in findings:
            digest = self._digest(found.page, found.line)
            question = ClarificationQuestion(
                check=found.check,
                page=found.page,
                line=found.line,
                finding=found.finding,
                options=self._with_free(found),
                id=f"Q-{len(questions) + 1:03d}",
                mode=mode,
                text_digest=digest,
            )
            if question.key in closed:
                self.logger.debug("A question of %s is closed already.", found.page)
                continue
            questions.append(question)
        self.logger.info("Raised %d questions in the mode %s.", len(questions), mode.value)
        return questions

    def settle(
        self,
        questions: Sequence[ClarificationQuestion],
        failure_count: int,
        code: ExitCode,
        refusals: Optional[Callable[[Sequence[ClarificationQuestion]], Sequence[ClarificationQuestion]]] = None,
    ) -> List[ClarificationQuestion]:
        """Print the questions and, in a terminal, ask them one by one and record the answers.

        Args:
            questions (Sequence[ClarificationQuestion]): The raised questions.
            failure_count (int): The number of failures they come from.
            code (ExitCode): The exit code of the command before the answers.
            refusals (Optional[Callable[[Sequence[ClarificationQuestion]], Sequence[ClarificationQuestion]]]): Lists
                the answered questions that fail the command, none when ``None``.

        Returns:
            List[ClarificationQuestion]: The questions in their last state.

        Notes:
            - It raises nothing for a refused edit, an unwritten record, a closed terminal or Ctrl-C.
            - The summary gives ``FAILURE`` when ``refusals`` lists a question, else ``code``.
        """
        for notice in self.notices:
            self.report.write_notice(notice)
        if not questions:
            self.logger.debug("No question to settle.")
            return []
        if not any(question.mode == ClarificationMode.ASKED for question in questions):
            self.report.write_warnings(questions)
            return list(questions)
        self.report.write_list(questions, failure_count)
        settled = self._ask_all(questions)
        refused = refusals is not None and bool(refusals(settled))
        self.report.write_summary(settled, ExitCode.FAILURE if refused else code)
        self.logger.info("Settled %d questions.", len(settled))
        return settled
