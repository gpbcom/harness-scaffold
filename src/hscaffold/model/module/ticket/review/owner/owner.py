from __future__ import annotations

# Standard library imports
import re
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.review.finding.exception import SEInvalidReviewFindingException
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.owner.exception import (
    SETaskFindingsInvalidFindings,
    SETaskFindingsInvalidTaskId,
)


class TaskFindings(BaseModel):
    """The review findings that one task of the plan fixes (UC-F5-06).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        task_id (str): The id of the task, ``K<nn>``.
        findings (List[ReviewFinding]): The findings, at least one.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(description="The id of the task that fixes the findings.")
    findings: List[ReviewFinding] = Field(description="The findings of the task, at least one.")

    @field_validator("task_id", mode="before")
    def validate_task_id(cls, value: JsonValue) -> str:
        """Check that ``task_id`` is a task id of a plan and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SETaskFindingsInvalidTaskId: If the value is no ``K<nn>`` id.
        """
        if isinstance(value, str) and re.match(PlanTask.ID_PATTERN, value.strip()):
            return value.strip()
        raise SETaskFindingsInvalidTaskId(
            f"Invalid task_id: {value!r}.",  # noqa: E501
            "Must be a K<nn> task id.",
        )

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: JsonValue) -> List[ReviewFinding]:
        """Check that ``findings`` is a non-empty list of review findings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[ReviewFinding]: The findings.

        Raises:
            SETaskFindingsInvalidFindings: If the value is no such list.
        """
        if not isinstance(value, list) or not value:
            raise SETaskFindingsInvalidFindings(
                f"Invalid findings: {type(value).__name__}.",  # noqa: E501
                "Must be a non-empty list of findings.",
            )
        try:
            return [ReviewFinding.model_validate(item) for item in value]
        except (SEInvalidReviewFindingException, ValidationError) as error:
            raise SETaskFindingsInvalidFindings(
                f"Invalid findings: {type(error).__name__}.",  # noqa: E501
                "Must be a non-empty list of findings.",
            ) from error
