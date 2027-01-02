from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.model.engine.orchestrator.run.graph.task.exception import SEInvalidPlanTaskException
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.adoption.ticket.enums import CarryStage
from hscaffold.module.adoption.ticket.exception import SECarryPlanChangedError
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class CarriedPlan:
    """The plan of a carried ticket in the engine's format, proven to mean the same (UC-F2-10, BR-F2-09).

    Attributes:
        MATERIAL_FIELDS (ClassVar[Tuple[str, ...]]): The source keys whose values must be the same after the
            carry-over.
        ENGINE_FIELDS (ClassVar[Dict[str, str]]): Each source key the engine has a field for, with the key the engine
            writes it under.
        IGNORED_FIELDS (ClassVar[Tuple[str, ...]]): The source keys the engine computes itself, so their values are
            left out.
        EMPTY_VALUES (ClassVar[Tuple[JsonValue, ...]]): The values that say nothing, as an absent key does.
        text_file (TextFile): The reader and writer of the plan.
        logger (Logger): The logger of the class.

    Notes:
        - **An approval is never carried to a plan that changed**: ``same`` runs before anything is written, and
          again on the written file.
        - ``wave`` is left out: the engine computes the waves from ``depends_on``. The other harness may set a later
          wave than that, so the two are not compared, and the engine refuses two tasks of one wave owning one file.
        - The approved line is the approval a person gave in the other harness, kept on a plan proven unchanged (the
          exception of UC-F5-03). No agent gives it (REQ-T08-04).
    """

    MATERIAL_FIELDS: ClassVar[Tuple[str, ...]] = (
        "id",
        "title",
        "agent",
        "depends_on",
        "files",
        "brief",
        "done_when",
        "interface",
        "changes",
    )
    ENGINE_FIELDS: ClassVar[Dict[str, str]] = {
        "id": "id",
        "title": "title",
        "agent": "agent",
        "depends_on": "depends-on",
        "files": "files",
        "brief": "brief",
        "done_when": "done-when",
        "covers": "covers",
        "interface": "interface",
        "changes": "changes",
    }
    IGNORED_FIELDS: ClassVar[Tuple[str, ...]] = ("wave",)
    EMPTY_VALUES: ClassVar[Tuple[JsonValue, ...]] = (None, "", [], {})

    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the carrier of plans.

        Args:
            text_file (Optional[TextFile]): The text file to use, a new one when ``None``.
            logger (Optional[Logger]): The logger of the class.
        """
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _changed(self, cause: str) -> SECarryPlanChangedError:
        """Build the exception of a plan that would not mean the same.

        Args:
            cause (str): What differs.

        Returns:
            SECarryPlanChangedError: The exception to raise.
        """
        return SECarryPlanChangedError(cause, "Finish the ticket in the other harness, or plan it again.")

    def _label(self, index: int, item: Dict[str, JsonValue]) -> str:
        """Name a source task.

        Args:
            index (int): The position of the task in the plan, from 0.
            item (Dict[str, JsonValue]): The source task.

        Returns:
            str: Its id, or its position from 1 when it has none.
        """
        return str(item.get("id") or f"number {index + 1}")

    def _value(self, value: JsonValue) -> JsonValue:
        """Read a value for a comparison.

        Args:
            value (JsonValue): The value.

        Returns:
            JsonValue: ``None`` for an empty value, else the value.
        """
        return None if value in self.EMPTY_VALUES else value

    def _source(self, task: PlanTask) -> Dict[str, JsonValue]:
        """Spell a task as a source task.

        Args:
            task (PlanTask): The task.

        Returns:
            Dict[str, JsonValue]: The values of the task under the source keys.
        """
        dumped = task.model_dump(mode="json", by_alias=True)
        self.logger.debug("Spelling the task %s with the source keys.", task.id)
        return {key: dumped.get(field) for key, field in self.ENGINE_FIELDS.items()}

    def _task(self, ticket: str, index: int, item: Dict[str, JsonValue]) -> PlanTask:
        """Build one task of the engine from a source task.

        Args:
            ticket (str): The ticket.
            index (int): The position of the task in the plan, from 0.
            item (Dict[str, JsonValue]): The source task.

        Returns:
            PlanTask: The task.

        Raises:
            SECarryPlanChangedError: When a value has no field, or the task is refused.
        """
        label = self._label(index, item)
        for key, value in item.items():
            if key not in (*self.ENGINE_FIELDS, *self.IGNORED_FIELDS) and self._value(value) is not None:
                self.logger.error("The task %s of %s holds the unknown field %s.", label, ticket, key)
                raise self._changed(f"The task {label} of {ticket} holds {key}, which the engine has no field for.")
        values = {self.ENGINE_FIELDS[key]: value for key, value in item.items() if key in self.ENGINE_FIELDS}
        try:
            task = PlanTask.model_validate(values)
        except SEInvalidPlanTaskException as error:
            self.logger.error("Refused the task %s of %s: %s.", label, ticket, type(error).__name__)
            raise self._changed(f"The task {label} of {ticket} is refused: {error.cause}") from error
        except ValidationError as error:
            first = error.errors()[0]
            field = ".".join(str(part) for part in first["loc"]).replace("-", "_") or "task"
            self.logger.error("Refused the task %s of %s in the field %s.", label, ticket, field)
            raise self._changed(
                f"The task {label} of {ticket} is refused in the field {field}: {first['msg']}."
            ) from error
        self.logger.debug("Converted the task %s of %s.", label, ticket)
        return task

    ############################
    # Publicly Exposed Methods #
    ############################

    def convert(self, ticket: str, raw: Sequence[Dict[str, JsonValue]]) -> List[PlanTask]:
        """Convert the tasks of another harness into tasks of the engine, and prove they mean the same.

        Args:
            ticket (str): The ticket.
            raw (Sequence[Dict[str, JsonValue]]): The source tasks, in plan order.

        Returns:
            List[PlanTask]: One task per source task, in the same order.

        Raises:
            SECarryPlanChangedError: When a task is refused, a value has no field, or a value differs.
        """
        tasks = [self._task(ticket, index, item) for index, item in enumerate(raw)]
        self.same(ticket, raw, tasks)
        self.logger.info("Converted %d tasks of %s.", len(tasks), ticket)
        return tasks

    def same(self, ticket: str, raw: Sequence[Dict[str, JsonValue]], tasks: Sequence[PlanTask]) -> None:
        """Check that the tasks say what the source tasks say, task by task and field by field.

        Args:
            ticket (str): The ticket.
            raw (Sequence[Dict[str, JsonValue]]): The source tasks, in plan order.
            tasks (Sequence[PlanTask]): The tasks of the engine, in plan order.

        Raises:
            SECarryPlanChangedError: On the first difference, naming the ticket, the task and the field.
        """
        if len(raw) != len(tasks):
            index = min(len(raw), len(tasks))
            label = self._label(index, raw[index]) if len(raw) > len(tasks) else tasks[index].id
            self.logger.error("The tasks of %s differ in number from the task %s on.", ticket, label)
            raise self._changed(
                f"The field tasks of {ticket} differs from the task {label} on: {len(raw)} became {len(tasks)}."
            )
        for index, (item, task) in enumerate(zip(raw, tasks, strict=True)):
            written = self._source(task)
            for field in self.MATERIAL_FIELDS:
                if self._value(item.get(field)) != self._value(written.get(field)):
                    label = self._label(index, item)
                    self.logger.error("The field %s of the task %s of %s differs.", field, label, ticket)
                    raise self._changed(f"The field {field} of the task {label} of {ticket} would change.")
        self.logger.debug("The %d tasks of %s mean the same.", len(tasks), ticket)

    def write(self, folder: Path, title: str, tasks: List[PlanTask], stage: CarryStage) -> None:
        """Write the ``PLAN.md`` of a planned ticket at its stage, and check the written tasks.

        Args:
            folder (Path): The folder of the ticket, named after it.
            title (str): The title of the plan.
            tasks (List[PlanTask]): The converted tasks, in plan order.
            stage (CarryStage): Where the ticket stands, never ``NOT_PLANNED``.

        Raises:
            SECarryPlanChangedError: When the engine refuses the plan, or the written plan would not mean the same.

        Notes:
            - The approved line is the approval a person gave in the other harness, kept on a plan proven unchanged
              (the exception of UC-F5-03). No agent gives it.
        """
        plan = TicketPlanFile(folder, text_file=self.text_file)
        try:
            plan.write(title, tasks)
            match stage:
                case CarryStage.NOT_PLANNED | CarryStage.AWAITING_APPROVAL:
                    self.logger.debug("The plan of %s stays awaiting approval.", folder.name)
                case CarryStage.APPROVED | CarryStage.STOPPED:
                    plan.approve()
                case CarryStage.CODE_REVIEW:
                    plan.approve()
                    plan.write_push(plan.push_awaiting_line())
                case CarryStage.PUSH_APPROVED | CarryStage.PULL_REQUEST:
                    plan.approve()
                    plan.write_push(plan.push_approved_line())
            written = plan.tasks()
        except (SEGraphError, SETicketPlanUnreadable) as error:
            self.logger.error("Refused the plan of %s: %s.", folder.name, type(error).__name__)
            raise self._changed(f"The plan of {folder.name} is refused: {error.cause}") from error
        self.same(folder.name, [self._source(task) for task in tasks], written)
        self.logger.info("Carried the plan of %s at the stage %s.", folder.name, stage.value)
