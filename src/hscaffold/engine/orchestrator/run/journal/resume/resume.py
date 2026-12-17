from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalPlanChanged, SEJournalUnknownTask
from hscaffold.engine.orchestrator.run.journal.resume.plan_digest import JournalPlanDigest
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal


class JournalResumePlanner:
    """Plans the resume of a stopped run from its journal and its plan (UC-F5-11, REQ-T06-05).

    Attributes:
        ACTION (ClassVar[str]): The action a changed plan suggests.
        plan_digest (JournalPlanDigest): The digest calculator of the plan and its tasks.
        logger (Logger): The logger of the planner.

    Notes:
        - The planner is pure logic on the journal and the plan's task objects, and writes no file.
        - **A changed plan is never resumed**: it needs a new approval first (BR-F5-01).
    """

    ACTION: ClassVar[str] = "Approve the plan again before the run resumes."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the planner.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.plan_digest = JournalPlanDigest()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_known(self, journal: RunJournal, waves: Sequence[Sequence[str]]) -> None:
        """Check that every id of the waves is a task of the journal.

        Args:
            journal (RunJournal): The journal of the run.
            waves (Sequence[Sequence[str]]): The task ids of each wave.

        Raises:
            SEJournalUnknownTask: If an id is not in the journal.
        """
        known = {task.id for task in journal.tasks}
        for wave in waves:
            for task_id in wave:
                if task_id not in known:
                    self.logger.error("The task %s of the waves is not in the journal.", task_id)
                    raise SEJournalUnknownTask(
                        f"The task {task_id} is not in the journal.",
                        "Plan the waves from the tasks of the approved plan.",
                    )

    ############################
    # Publicly Exposed Methods #
    ############################

    def changed_tasks(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> List[str]:
        """List the tasks of a plan that differ from the journal's.

        Args:
            journal (RunJournal): The journal of the run.
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            List[str]: The changed and added ids in plan order, then the removed ids in journal order, or
                the ids whose position changed when only the order differs.

        Raises:
            SEJournalPlanInvalid: If a plan task has no valid id.
        """
        digests = self.plan_digest.task_digests(tasks)
        recorded = {task.id: task.digest for task in journal.tasks}
        changed = [task_id for task_id, digest in digests.items() if recorded.get(task_id) != digest]
        changed.extend(task_id for task_id in recorded if task_id not in digests)
        if not changed:
            old_order = [task.id for task in journal.tasks]
            changed = [task_id for position, task_id in enumerate(digests) if old_order[position] != task_id]
        self.logger.debug("Found %d changed tasks in the plan.", len(changed))
        return changed

    def check_plan(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> None:
        """Check that a plan is the one the journal records.

        Args:
            journal (RunJournal): The journal of the run.
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Raises:
            SEJournalPlanChanged: If a task changed or the plan digest differs.
            SEJournalPlanInvalid: If a plan task has no valid id.
        """
        changed = self.changed_tasks(journal, tasks)
        if not changed and self.plan_digest.plan_digest(tasks) == journal.plan_digest:
            self.logger.debug("The plan is the one the journal records.")
            return
        names = ", ".join(changed) if changed else "none"
        self.logger.error("The plan changed since its approval, tasks: %s.", names)
        raise SEJournalPlanChanged(
            changed,
            f"The plan changed since it was approved. "  # noqa: E501
            f"The changed tasks are: {names}.",
            self.ACTION,
        )

    def remaining_waves(self, journal: RunJournal, waves: Sequence[Sequence[str]]) -> List[List[str]]:
        """List the waves without their integrated tasks.

        Args:
            journal (RunJournal): The journal of the run.
            waves (Sequence[Sequence[str]]): The task ids of each wave.

        Returns:
            List[List[str]]: The waves in order, the integrated tasks and the empty waves dropped.

        Raises:
            SEJournalUnknownTask: If an id is not in the journal.
        """
        self._check_known(journal, waves)
        integrated = set(journal.integrated_ids())
        remaining = [[task_id for task_id in wave if task_id not in integrated] for wave in waves]
        remaining = [wave for wave in remaining if wave]
        skipped = len([task_id for wave in waves for task_id in wave if task_id in integrated])
        self.logger.info("Resuming with %d waves left, skipping %d integrated tasks.", len(remaining), skipped)
        return remaining

    def first_wave_with_work(self, journal: RunJournal, waves: Sequence[Sequence[str]]) -> Optional[int]:
        """Find the first wave that holds a task not integrated.

        Args:
            journal (RunJournal): The journal of the run.
            waves (Sequence[Sequence[str]]): The task ids of each wave.

        Returns:
            Optional[int]: The index of the wave, from 0, or ``None`` when every task is integrated.

        Raises:
            SEJournalUnknownTask: If an id is not in the journal.
        """
        self._check_known(journal, waves)
        integrated = set(journal.integrated_ids())
        for index, wave in enumerate(waves):
            if any(task_id not in integrated for task_id in wave):
                self.logger.info("The resume point is the wave %d.", index)
                return index
        self.logger.info("Every task of the waves is integrated.")
        return None

    def pending_handoffs(self, journal: RunJournal) -> Dict[str, str]:
        """Map each handed-off task to its patch.

        Args:
            journal (RunJournal): The journal of the run.

        Returns:
            Dict[str, str]: The handoff of each handed-off task id, in journal order.
        """
        handoffs: Dict[str, str] = {}
        for task in journal.tasks:
            match task.state:
                case JournalTaskState.HANDED_OFF if task.handoff:
                    handoffs[task.id] = task.handoff
                case _:
                    self.logger.debug("The task %s has no pending hand-off.", task.id)
        self.logger.debug("Found %d pending hand-offs.", len(handoffs))
        return handoffs
