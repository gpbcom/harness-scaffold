from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.plan.answer.exception import SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks


class PlanAnswer(BaseModel):
    """What the planner answers: the task graph of a plan and its assumptions (UC-F5-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        tasks (List[PlanTask]): The tasks of the plan.
        assumptions (List[str]): The assumptions the planner made.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    tasks: List[PlanTask] = Field(description="The tasks of the plan.")
    assumptions: List[str] = Field(default=[], description="The assumptions the planner made.")

    @field_validator("tasks", mode="before")
    def validate_tasks(cls, value: JsonValue) -> List[PlanTask]:
        """Check that ``tasks`` is a non-empty list of tasks and validate each one.

        Args:
            value (JsonValue): The raw input, each item a ``PlanTask`` or a dictionary that is one.

        Returns:
            List[PlanTask]: The validated tasks.

        Raises:
            SEPlanAnswerInvalidTasks: If the value is no non-empty list of tasks, naming the task and the field at
                fault.
        """
        if not isinstance(value, list) or not value:
            raise SEPlanAnswerInvalidTasks(
                f"Invalid tasks: {value!r}.",
                "Must be a non-empty list of tasks.",
            )
        tasks: List[PlanTask] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, PlanTask):
                tasks.append(item)
                continue
            label = (
                f"task {item['id']!r} (position {position})"
                if isinstance(item, dict) and "id" in item
                else (f"task at position {position}")
            )
            if not isinstance(item, dict):
                raise SEPlanAnswerInvalidTasks(
                    f"Invalid tasks: {label} is {item!r}.",
                    "Each task must be a dictionary of the task's keys.",
                )
            try:
                tasks.append(PlanTask.model_validate(item))
            except ValidationError as error:
                detail = "; ".join(f"{'.'.join(str(part) for part in e['loc'])}: {e['msg']}" for e in error.errors())
                raise SEPlanAnswerInvalidTasks(
                    f"Invalid tasks: {label} is refused on {detail}.",
                    "Fix that task's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEPlanAnswerInvalidTasks(
                    f"Invalid tasks: {label} is refused. {error.cause}",
                    "Fix that task's field.",
                ) from error
        return tasks

    @field_validator("assumptions", mode="before")
    def validate_assumptions(cls, value: JsonValue) -> List[str]:
        """Check that ``assumptions`` is a list of non-empty strings, strip them, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEPlanAnswerInvalidAssumptions: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEPlanAnswerInvalidAssumptions(
                f"Invalid assumptions: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]
