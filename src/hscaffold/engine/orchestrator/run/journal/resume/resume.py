from __future__ import annotations

# Standard library imports
import hashlib
import json
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import (
    SEJournalPlanChanged,
    SEJournalPlanInvalid,
    SEJournalUnknownTask,
)
from hscaffold.model.engine.orchestrator.run.journal.digest.digest import TaskDigest
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask


class JournalResumePlanner:
    """Plans the resume of a stopped run from its journal and its plan (UC-F5-11, REQ-T06-05).

    Attributes:
        ACTION (ClassVar[str]): The action a changed plan suggests.
        IDS_ACTION (ClassVar[str]): The action a plan with a bad task id suggests.
        PREFIX (ClassVar[str]): The prefix of every digest.
        MATERIAL_FIELDS (ClassVar[Tuple[str, ...]]): The keys of a task whose change runs it again (REQ-T06-30).
        CODE_KEY (ClassVar[str]): The key of the quoted code in the value a definition digests.
        FENCE_PATTERN (ClassVar[str]): A fenced code block, its second group the code, its info string left out.
        SPAN_PATTERN (ClassVar[str]): An inline code span between two runs of as many backticks, its second group
            the code.
        logger (Logger): The logger of the planner.

    Notes:
        - The planner is pure logic on the journal and the plan's task objects, and writes no file.
        - **A changed plan is never resumed**: it needs a new approval first (BR-F5-01).
        - A changed plan is seen by its digests, which the run journal records (E-F5-03). The key order and the
          whitespace of the json block do not count, and the task order does.
        - **Once approved again, only a material change runs an integrated task again** (REQ-T06-30): the
          definition digests the material fields and the code the brief quotes, never the title or the prose.
        - **Nothing of a task's content is logged**, only ids and counts.
    """

    ACTION: ClassVar[str] = "Approve the plan again before the run resumes."
    IDS_ACTION: ClassVar[str] = "Give every task of the plan one distinct, non-empty string id."
    PREFIX: ClassVar[str] = "sha256:"
    MATERIAL_FIELDS: ClassVar[Tuple[str, ...]] = ("agent", "depends-on", "done-when", "files", "interface")
    CODE_KEY: ClassVar[str] = "code"
    FENCE_PATTERN: ClassVar[str] = r"^[ \t]*(`{3,})[^`\n]*\n(.*?)^[ \t]*\1"
    SPAN_PATTERN: ClassVar[str] = r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the planner.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_ids(self, tasks: Sequence[Dict[str, JsonValue]]) -> List[str]:
        """Check that every task has a distinct non-empty string id.

        Args:
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            List[str]: The ids of the tasks, in plan order.

        Raises:
            SEJournalPlanInvalid: If an id is missing, empty, not a string or used twice.
        """
        ids: List[str] = []
        for position, task in enumerate(tasks):
            task_id = task.get("id")
            if not isinstance(task_id, str) or not task_id.strip():
                self.logger.error("The plan task at position %d has no non-empty string id.", position)
                raise SEJournalPlanInvalid(
                    f"The plan task at position {position} has no non-empty string id.",
                    self.IDS_ACTION,
                )
            if task_id in ids:
                self.logger.error("The plan holds the task id %s twice.", task_id)
                raise SEJournalPlanInvalid(f"The plan holds the task id {task_id} twice.", self.IDS_ACTION)
            ids.append(task_id)
        self.logger.debug("Checked the ids of %d plan tasks.", len(ids))
        return ids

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

    def _spans(self, prose: str) -> List[str]:
        """List the text of each inline code span of a piece of Markdown that holds no fenced block.

        Args:
            prose (str): The Markdown outside the fences.

        Returns:
            List[str]: The text between the backticks of each span, in order of appearance.
        """
        spans = [match.group(2) for match in re.finditer(self.SPAN_PATTERN, prose, re.DOTALL)]
        self.logger.debug("Found %d inline code spans.", len(spans))
        return spans

    ############################
    # Publicly Exposed Methods #
    ############################

    def canonical(self, value: JsonValue) -> str:
        """Write a value as canonical json: sorted keys, no whitespace, non-ASCII letters kept.

        Args:
            value (JsonValue): The value to write.

        Returns:
            str: The canonical json text.
        """
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    def digest(self, value: JsonValue) -> str:
        """Compute the digest of a value.

        Args:
            value (JsonValue): The value to digest.

        Returns:
            str: ``sha256:`` then the 64 lowercase hexadecimal characters of the canonical json.
        """
        result = self.PREFIX + hashlib.sha256(self.canonical(value).encode("utf-8")).hexdigest()
        self.logger.debug("Computed a digest of %s.", result)
        return result

    def task_digests(self, tasks: Sequence[Dict[str, JsonValue]]) -> List[TaskDigest]:
        """Compute the digest of each task of a plan.

        Args:
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            List[TaskDigest]: The id and digest of each task, in plan order.

        Raises:
            SEJournalPlanInvalid: If an id is missing, empty, not a string or used twice.
        """
        ids = self._check_ids(tasks)
        self.logger.debug("Digesting %d plan tasks one by one.", len(ids))
        return [TaskDigest(id=task_id, digest=self.digest(task)) for task_id, task in zip(ids, tasks, strict=True)]

    def plan_digest(self, tasks: Sequence[Dict[str, JsonValue]]) -> str:
        """Compute the digest of a whole plan.

        Args:
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            str: The digest of the list of tasks, so that the task order counts.

        Raises:
            SEJournalPlanInvalid: If an id is missing, empty, not a string or used twice.
        """
        self._check_ids(tasks)
        self.logger.debug("Digesting a plan of %d tasks.", len(tasks))
        return self.digest(list(tasks))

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
        digests = self.task_digests(tasks)
        recorded = {task.id: task.digest for task in journal.tasks}
        changed = [entry.id for entry in digests if recorded.get(entry.id) != entry.digest]
        planned = {entry.id for entry in digests}
        changed.extend(task_id for task_id in recorded if task_id not in planned)
        if not changed:
            old_order = [task.id for task in journal.tasks]
            changed = [entry.id for position, entry in enumerate(digests) if old_order[position] != entry.id]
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
        if not changed and self.plan_digest(tasks) == journal.plan_digest:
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

    def quoted_code(self, brief: str) -> List[str]:
        """List the code a brief quotes.

        Args:
            brief (str): The brief of a task, in Markdown.

        Returns:
            List[str]: The text of each fenced block and of each inline code span outside the fences, in order of
                appearance, stripped, the empty ones left out.
        """
        quoted: List[str] = []
        position = 0
        for fence in re.finditer(self.FENCE_PATTERN, brief, re.DOTALL | re.MULTILINE):
            quoted.extend(self._spans(brief[position : fence.start()]))
            quoted.append(fence.group(2))
            position = fence.end()
        quoted.extend(self._spans(brief[position:]))
        result = [code.strip() for code in quoted if code.strip()]
        self.logger.debug("Found %d pieces of quoted code.", len(result))
        return result

    def definition(self, task: Dict[str, JsonValue]) -> str:
        """Compute the digest of the material fields of a task.

        Args:
            task (Dict[str, JsonValue]): The task object of the plan.

        Returns:
            str: The digest of the material fields, a missing one as null, and of the code the brief quotes.
        """
        brief = task.get("brief")
        value: Dict[str, JsonValue] = {field: task.get(field) for field in self.MATERIAL_FIELDS}
        value[self.CODE_KEY] = [*self.quoted_code(brief if isinstance(brief, str) else "")]
        self.logger.debug("Digesting the definition of a task.")
        return self.digest(value)

    def changed_definitions(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> List[str]:
        """List the integrated tasks of a plan whose material fields changed.

        Args:
            journal (RunJournal): The journal of the run.
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            List[str]: The ids, in plan order, of the tasks integrated with a definition other than the plan's.

        Raises:
            SEJournalPlanInvalid: If a plan task has no valid id.
        """
        ids = self._check_ids(tasks)
        recorded = {
            task.id: task.definition
            for task in journal.tasks
            if task.state == JournalTaskState.INTEGRATED and task.definition is not None
        }
        changed = [
            task_id
            for task_id, task in zip(ids, tasks, strict=True)
            if task_id in recorded and recorded[task_id] != self.definition(task)
        ]
        self.logger.debug("Found %d integrated tasks with a changed definition.", len(changed))
        return changed

    def undefined_ids(self, journal: RunJournal) -> List[str]:
        """List the integrated tasks of a journal that recorded no definition.

        Args:
            journal (RunJournal): The journal of the run.

        Returns:
            List[str]: The ids of those tasks, in journal order.
        """
        undefined = [
            task.id for task in journal.tasks if task.state == JournalTaskState.INTEGRATED and task.definition is None
        ]
        self.logger.debug("Found %d integrated tasks with no definition.", len(undefined))
        return undefined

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

    def pending_handoffs(self, journal: RunJournal) -> List[JournalTask]:
        """List the handed-off tasks that have a patch.

        Args:
            journal (RunJournal): The journal of the run.

        Returns:
            List[JournalTask]: The handed-off tasks with a handoff, in journal order.
        """
        pending: List[JournalTask] = []
        for task in journal.tasks:
            match task.state:
                case JournalTaskState.HANDED_OFF if task.handoff:
                    pending.append(task)
                case _:
                    self.logger.debug("The task %s has no pending hand-off.", task.id)
        self.logger.debug("Found %d pending hand-offs.", len(pending))
        return pending
