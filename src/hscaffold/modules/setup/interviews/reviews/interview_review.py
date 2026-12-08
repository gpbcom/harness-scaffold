from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.interviews.records.enums import RecordStatus
from hscaffold.models.interviews.records.record import InterviewRecord
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.setup.interviews.exceptions import SEInterviewConfirmerMissing, SEInterviewRecordUnsettled
from hscaffold.modules.setup.interviews.keys.interview_key_carrier import InterviewKeyCarrier
from hscaffold.modules.setup.interviews.records.interview_record_file import InterviewRecordFile
from hscaffold.modules.setup.interviews.reports.interview_report import InterviewReport
from hscaffold.modules.setup.interviews.reports.screens.interview_report_screen import InterviewReportScreen
from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.exceptions import SETerminalNonInteractiveError


class InterviewReview:
    """Review the interview record and let a person confirm it (UC-F11-05).

    Attributes:
        CONFIRM_QUESTION (ClassVar[str]): The question that asks for the confirmation.
        NAME_QUESTION (ClassVar[str]): The question that asks for the name of the person who confirms.
        YES (ClassVar[Tuple[str, ...]]): The answers, lower case, that confirm.
        NON_INTERACTIVE (ClassVar[str]): The refusal printed when there is no terminal.
        ALREADY_CONFIRMED (ClassVar[str]): The line printed for a record that is already confirmed.
        NOT_YET (ClassVar[str]): The line printed when the record has unsettled topics or proposals.
        DIFFERENT_KEY (ClassVar[str]): The line printed for each key on which harness.yaml and the record differ.
        STAYS (ClassVar[str]): The line printed when the person does not confirm.
        NO_NAME (ClassVar[str]): The line printed when no name is given.
        CONFIRMED (ClassVar[str]): The line printed once the record is confirmed.
        NEXT_STEP (ClassVar[str]): The line that says what to do after the confirmation.
        roots (ScopeRoots): The folders of the project and of the user.
        today (date): The date written as the day of the confirmation.
        console (TerminalConsole): The console the review talks through.
        logger (Logger): The logger of the review.

    Notes:
        - **Confirming is a person's act**: it works only in a terminal and the agent never confirms.
        - A record with unsettled topics, proposals or a difference with harness.yaml is never confirmed.
        - The answers of the record never change.
    """

    CONFIRM_QUESTION: ClassVar[str] = "Confirm the record? (yes/no)"
    NAME_QUESTION: ClassVar[str] = "Name of the person who confirms:"
    YES: ClassVar[Tuple[str, ...]] = ("y", "yes")
    NON_INTERACTIVE: ClassVar[str] = "Confirming the interview record needs a person: run it in a terminal."
    ALREADY_CONFIRMED: ClassVar[str] = "The record is confirmed on {on} by {name}."
    NOT_YET: ClassVar[str] = "The record cannot be confirmed yet."
    DIFFERENT_KEY: ClassVar[str] = (
        "harness.yaml and the record differ on {key}: "
        "change harness.yaml, or revisit its topic with hscaffold interview --topic."
    )
    STAYS: ClassVar[str] = "The record stays in review."
    NO_NAME: ClassVar[str] = "A confirmation needs the name of the person who confirms."
    CONFIRMED: ClassVar[str] = "Confirmed {path} on {on} by {name}."
    NEXT_STEP: ClassVar[str] = "Next step: generate the specifications from the record, then run hscaffold init."

    def __init__(
        self,
        roots: ScopeRoots,
        today: Optional[date] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the review.

        Args:
            roots (ScopeRoots): The folders of the project and of the user.
            today (Optional[date]): The day of the confirmation, today by default.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.roots = roots
        self.today = today if today else date.today()
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsettled_cause(self, record: InterviewRecord) -> str:
        """Say what keeps a record from being confirmed.

        Args:
            record (InterviewRecord): The record.

        Returns:
            str: The unsettled topic ids, or the number of proposals left.
        """
        ids = [item.id for item in record.unsettled_topics]
        if ids:
            return f"The topics {', '.join(ids)} are not settled."
        if record.proposals:
            return f"{len(record.proposals)} proposals are left."
        self.logger.debug("The record has no topic.")
        return "The record has no topic."

    def _ask_name(self) -> Optional[str]:
        """Ask the name of the person who confirms.

        Returns:
            Optional[str]: The stripped name, ``None`` when it is blank or the input ended.
        """
        name = self.console.read(self.NAME_QUESTION)
        stripped = name.strip() if name else ""
        self.logger.debug("A name was %s.", "given" if stripped else "not given")
        return stripped if stripped else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord:
        """Confirm a record.

        Args:
            record (InterviewRecord): The record to confirm.
            person (str): The name of the person who confirms.
            on (date): The day of the confirmation.

        Returns:
            InterviewRecord: The record, confirmed by the person on that day.

        Raises:
            SEInterviewRecordUnsettled: If the record has unsettled topics or proposals.
            SEInterviewConfirmerMissing: If the name is blank.
        """
        if not record.is_confirmable:
            self.logger.error("The record is not confirmable.")
            raise SEInterviewRecordUnsettled(self._unsettled_cause(record), "Settle every topic and proposal first.")
        name = person.strip()
        if not name:
            self.logger.error("The confirmation has no name.")
            raise SEInterviewConfirmerMissing(self.NO_NAME, "Give the name of the person who confirms.")
        self.logger.info("Confirmed the record on %s.", on.isoformat())
        return record.model_copy(update={"status": RecordStatus.CONFIRMED, "confirmed_by": name, "confirmed_on": on})

    def review(self) -> ExitCode:
        """Show the record and ask the person to confirm it.

        Returns:
            ExitCode: ``SUCCESS`` when the record is confirmed, already confirmed or left in review by choice,
                else ``FAILURE``.

        Raises:
            SETerminalNonInteractiveError: If there is no terminal.
            SEInterviewRecordMissing: If the record does not exist.
            SEInterviewRecordConflicted: If the record holds Git conflict markers.
            SEInterviewRecordUnparsable: If the record cannot be parsed.
        """
        if not self.console.probe.is_interactive():
            self.logger.error("The review needs a terminal.")
            raise SETerminalNonInteractiveError(self.NON_INTERACTIVE, "Run it again from a terminal.")
        file = InterviewRecordFile()
        path = self.roots.project / InterviewRecordFile.RECORD_PATH
        record = file.read(path)
        if record.status == RecordStatus.CONFIRMED:
            self.console.write(self.ALREADY_CONFIRMED.format(on=record.confirmed_on, name=record.confirmed_by))
            self.logger.info("The record is already confirmed.")
            return ExitCode.SUCCESS
        keys = InterviewReport(self.roots, self.console).keys_written(record)
        InterviewReportScreen(self.console).display(record, InterviewRecordFile.RECORD_PATH, keys)
        if not record.is_confirmable:
            self.console.write(self.NOT_YET)
            self.logger.warning("The record has unsettled topics or proposals.")
            return ExitCode.FAILURE
        differing: List[str] = InterviewKeyCarrier().differences(record, self.roots.project)
        if differing:
            for key in differing:
                self.console.write(self.DIFFERENT_KEY.format(key=key))
            self.logger.warning("%d keys differ from harness.yaml.", len(differing))
            return ExitCode.FAILURE
        if record.status != RecordStatus.IN_REVIEW:
            record = record.model_copy(update={"status": RecordStatus.IN_REVIEW})
            file.write(path, record)
        answer = self.console.read(self.CONFIRM_QUESTION)
        if answer is None or answer.strip().lower() not in self.YES:
            self.console.write(self.STAYS)
            self.logger.info("The record stays in review.")
            return ExitCode.SUCCESS
        name = self._ask_name()
        if name is None:
            self.console.write(self.NO_NAME)
            self.logger.warning("The record stays in review for want of a name.")
            return ExitCode.FAILURE
        file.write(path, self.confirm(record, name, self.today))
        done = self.CONFIRMED.format(path=InterviewRecordFile.RECORD_PATH, on=self.today.isoformat(), name=name)
        self.console.write(done)
        self.console.write(self.NEXT_STEP)
        self.logger.info("Confirmed the record.")
        return ExitCode.SUCCESS
