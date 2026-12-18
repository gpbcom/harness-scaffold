from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PlanQuestionAnswer(StrEnum):
    """An answer the person can give to a plan question.

    Attributes:
        ADD_COVERS: Add the requirement to the ``covers`` of the tasks that meet it.
        ADD_TASK: Add a task that meets the requirement.
        CHANGE_FILE: Add the changed file to a task.
        KEEP: Keep the plan as it is.
        OTHER: A free answer, typed by the person.
    """

    ADD_COVERS = "add-covers"
    ADD_TASK = "add-task"
    CHANGE_FILE = "change-file"
    KEEP = "keep"
    OTHER = "other"


@unique
class PlanQuestionKind(StrEnum):
    """What the plan seems to miss.

    Attributes:
        COMPOSE_FILE: A compose file is changed by no task that says so.
        DATA_MODEL: A data model is changed without its documentation.
        REQUIREMENT: A requirement is covered by no task.
    """

    COMPOSE_FILE = "compose-file"
    DATA_MODEL = "data-model"
    REQUIREMENT = "requirement"
