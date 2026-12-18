from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.interview.objective.enums import ObjectiveBand
from hscaffold.model.module.setup.interview.objective.objective import InterviewObjective
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder


class ObjectiveBandAsk:
    """Asks each objective for its three bands, Passable, Good and Excellent.

    Attributes:
        BAND_QUESTION (ClassVar[str]): The question asked for a band with no value.
        OPEN_REASON (ClassVar[str]): The question and the reason of a band left open.
        KEPT (ClassVar[str]): The text kept for one band with a value.
        today (date): The date of the answers.
        console (TerminalConsole): The console the questions are asked on.
        recorder (AnswerRecorder): The recorder of the answers.
        logger (Logger): The logger of the class.

    Notes:
        - **It keeps a value given and never refuses an objective** (BR-F11-08, D47).
        - **No band value is ever logged**: only counts and band names are.
    """

    BAND_QUESTION: ClassVar[str] = "Which value is {band} for {name}? Press Enter to leave it open."
    OPEN_REASON: ClassVar[str] = "Which value is {band} for {name}?"
    KEPT: ClassVar[str] = "{band}: {value}."

    def __init__(
        self,
        today: date,
        console: Optional[TerminalConsole] = None,
        recorder: Optional[AnswerRecorder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the asker.

        Args:
            today (date): The date of the answers.
            console (Optional[TerminalConsole]): The console to ask on, or a new one.
            recorder (Optional[AnswerRecorder]): The recorder to use, or a new one.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.today = today
        self.console = console if console else TerminalConsole()
        self.recorder = recorder if recorder else AnswerRecorder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _next_number(self, record: InterviewRecord, question: InterviewQuestion) -> int:
        """Find the number after the highest one of the topic's answer ids.

        Args:
            record (InterviewRecord): The current record.
            question (InterviewQuestion): The question whose topic is searched.

        Returns:
            int: One more than the highest number, or 1 when there is none.
        """
        topic = record.topic(question.topic_id)
        prefix = f"{question.topic_id}."
        highest = 0
        if topic is not None:
            for answer in topic.answers:
                suffix = answer.id[len(prefix) :] if answer.id.startswith(prefix) else ""
                if suffix.isdigit():
                    highest = max(highest, int(suffix))
        self.logger.debug("The topic %s holds answers up to %d.", question.topic_id, highest)
        return highest + 1

    ############################
    # Publicly Exposed Methods #
    ############################

    def missing(self, objective: InterviewObjective) -> List[ObjectiveBand]:
        """List the bands with no value.

        Args:
            objective (InterviewObjective): The objective to check.

        Returns:
            List[ObjectiveBand]: The bands with no value, in band order, none for an unscaled objective.
        """
        if not objective.scaled:
            self.logger.debug("An objective with no scale has no band to ask.")
            return []
        return [band for band in ObjectiveBand if objective.value(band) is None]

    def ask(self, objective: InterviewObjective) -> InterviewObjective:
        """Ask for each missing band and keep every value.

        Args:
            objective (InterviewObjective): The objective, with at least one value.

        Returns:
            InterviewObjective: A new objective with the bands the person gave.
        """
        values: Dict[str, Optional[str]] = {band.value: objective.value(band) for band in ObjectiveBand}
        asked = 0
        for band in self.missing(objective):
            reply = self.console.read(self.BAND_QUESTION.format(band=band.value.capitalize(), name=objective.name))
            if reply is None:
                self.logger.debug("The input ended at the band %s.", band.value)
                break
            asked += 1
            if reply:
                values[band.value] = reply
        result = objective.model_copy(update=values)
        self.logger.info("Asked %d bands of an objective.", asked)
        return result

    def record(
        self, record: InterviewRecord, question: InterviewQuestion, objective: InterviewObjective, person: str
    ) -> InterviewRecord:
        """Record the bands with a value, then leave each open band open.

        Args:
            record (InterviewRecord): The record given.
            question (InterviewQuestion): The question of the topic.
            objective (InterviewObjective): The objective, as the person left it.
            person (str): The person who answered.

        Returns:
            InterviewRecord: A new record.

        Raises:
            SEInterviewTopicUnknown: If the record has no topic of the question.
        """
        kept = [
            self.KEPT.format(band=band.value.capitalize(), value=objective.value(band))
            for band in ObjectiveBand
            if objective.value(band) is not None
        ]
        result = self.recorder.type_answer(record, question, " ".join(kept), person, self.today)
        left = self.missing(objective)
        for band in left:
            text = self.OPEN_REASON.format(band=band.value.capitalize(), name=objective.name)
            number = self._next_number(result, question)
            open_question = question.model_copy(
                update={"id": f"{question.topic_id}.{number}", "text": text, "options": [], "harness_key": None}
            )
            result = self.recorder.leave_open(result, open_question, text, person, self.today)
        self.logger.info("Recorded %d bands kept and %d left open.", len(kept), len(left))
        return result
