from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CarryStage
from hscaffold.module.adoption.ticket.exception import SECarryPlanChangedError, SECarryWriteError


class CarriedJournal:
    """The engine's run journal of a carried ticket, with its integrated tasks recorded as integrated (E-F5-03).

    Attributes:
        STAGES (ClassVar[Tuple[CarryStage, ...]]): The stages of a ticket whose run has started, which need a journal.
        git_dir (Path): The git folder that holds the journals.
        clock (Optional[Callable[[], datetime]]): The clock that stamps the transitions, the recorder's own when
            ``None``.
        logger (Logger): The logger of the journal.

    Notes:
        - A re-run resumes at the first wave with work left (UC-F5-11, BR-F2-09).
        - **A journal that exists is never changed**, so a second carry-over does nothing (REQ-T01-03).
        - ``JournalRecorder`` writes every change atomically.
    """

    STAGES: ClassVar[Tuple[CarryStage, ...]] = (CarryStage.STOPPED, CarryStage.CODE_REVIEW, CarryStage.PUSH_APPROVED)

    def __init__(
        self,
        git_dir: Path,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the journal writer.

        Args:
            git_dir (Path): The git folder that holds the journals.
            clock (Optional[Callable[[], datetime]]): The clock to use, the current time in UTC when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.git_dir = git_dir
        self.clock = clock
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_integrated(self, ticket: CarriedTicket, tasks: List[PlanTask]) -> None:
        """Check that every integrated id of the ticket is a task of the plan.

        Args:
            ticket (CarriedTicket): The carried ticket.
            tasks (List[PlanTask]): The tasks of its plan.

        Raises:
            SECarryPlanChangedError: If an integrated id is no task of the plan.
        """
        planned = {task.id for task in tasks}
        unknown = [task_id for task_id in ticket.integrated if task_id not in planned]
        if unknown:
            self.logger.error("The integrated tasks %s of %s are not in the plan.", unknown, ticket.ticket)
            raise SECarryPlanChangedError(
                f"The field integrated of {ticket.ticket} names {', '.join(unknown)}, which the plan does not hold.",
                "Correct the plan or the journal of the other harness, then run the command again.",
            )
        self.logger.debug("Every integrated task of %s is in the plan.", ticket.ticket)

    ############################
    # Publicly Exposed Methods #
    ############################

    def needed(self, ticket: CarriedTicket) -> bool:
        """Tell whether the ticket needs a journal.

        Args:
            ticket (CarriedTicket): The carried ticket.

        Returns:
            bool: ``True`` when its run has started and it is not carried yet.
        """
        return ticket.stage in self.STAGES and not ticket.carried

    def location(self, ticket: str) -> Path:
        """Give the place of a ticket's journal.

        Args:
            ticket (str): The ticket id.

        Returns:
            Path: The path of the journal file.
        """
        return JournalRecorder(self.git_dir, ticket).location()

    def write(self, ticket: CarriedTicket, tasks: List[PlanTask]) -> Optional[RunJournal]:
        """Write the journal of a carried ticket, if it needs one and has none.

        Args:
            ticket (CarriedTicket): The carried ticket.
            tasks (List[PlanTask]): The tasks of its plan.

        Returns:
            Optional[RunJournal]: The journal written, or ``None`` when nothing is written.

        Raises:
            SECarryPlanChangedError: If an integrated id is no task of the plan.
        """
        recorder = JournalRecorder(self.git_dir, ticket.ticket, self.clock)
        if not self.needed(ticket) or recorder.exists():
            self.logger.debug("No journal to write for %s.", ticket.ticket)
            return None
        self._check_integrated(ticket, tasks)
        integrated = ticket.integrated if ticket.stage == CarryStage.STOPPED else [task.id for task in tasks]
        journal = recorder.begin(ticket.own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        for task_id in integrated:
            recorder.task_started(task_id)
            recorder.task_ended(task_id, JournalTaskState.HANDED_OFF, handoff=ticket.folder)
            journal = recorder.task_integrated(task_id)
        self.logger.info(
            "Wrote the journal of %s with %d of %d tasks integrated.", ticket.ticket, len(integrated), len(tasks)
        )
        return journal

    def remove(self, ticket: str) -> None:
        """Remove the journal of a ticket, and its folder when it is left empty.

        Args:
            ticket (str): The ticket id.

        Raises:
            SECarryWriteError: If the journal or its folder cannot be removed.

        Notes:
            - **Call it only for a ticket whose journal ``write`` returned**, to undo that write.
        """
        location = self.location(ticket)
        if not location.exists():
            self.logger.debug("No journal of %s to remove.", ticket)
            return
        try:
            location.unlink()
            if not any(location.parent.iterdir()):
                location.parent.rmdir()
        except OSError as error:
            self.logger.error("Cannot remove %s: %s.", location, type(error).__name__)
            raise SECarryWriteError(
                f"Cannot remove the journal {location}.",
                "Remove it by hand, then run the command again.",
            ) from error
        self.logger.info("Removed the journal of %s.", ticket)
