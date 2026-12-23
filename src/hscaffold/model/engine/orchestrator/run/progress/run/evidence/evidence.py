from __future__ import annotations

# Standard library imports
from datetime import datetime
from typing import List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence import AgentEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.exception import (
    SERunEvidenceDuplicateTask,
    SERunEvidenceInvalidAgents,
    SERunEvidenceInvalidLive,
)


class RunEvidence(BaseModel):
    """What the journal says of a run beyond its snapshot.

    Attributes:
        live (bool): Whether the run's process is live.
        agents (List[AgentEvidence]): The evidence of each agent, in order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    live: bool = Field(default=True, description="Whether the run's process is live.")
    agents: List[AgentEvidence] = Field(default_factory=list, description="The evidence of each agent, in order.")

    @field_validator("live", mode="before")
    def validate_live(cls, value: Optional[JsonValue]) -> bool:
        """Check that the live flag is a bool.

        Args:
            value (Optional[JsonValue]): The raw flag.

        Returns:
            bool: The flag, ``True`` for ``None``.

        Raises:
            SERunEvidenceInvalidLive: If the value is not a bool.
        """
        if value is None:
            return True
        if not isinstance(value, bool):
            raise SERunEvidenceInvalidLive(f"Invalid live: {value!r}.", "Must be a bool.")
        return value

    @field_validator("agents", mode="before")
    def validate_agents(
        cls, value: Optional[Union[JsonValue, List[Union[AgentEvidence, JsonValue, datetime]]]]
    ) -> List[AgentEvidence]:
        """Check that the agents are a list of evidence or of dictionaries that make evidence.

        Args:
            value (Optional[Union[JsonValue, List[Union[AgentEvidence, JsonValue, datetime]]]]): The raw agents.

        Returns:
            List[AgentEvidence]: The evidence, in the order given.

        Raises:
            SERunEvidenceInvalidAgents: If the value is not such a list or an item is refused.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERunEvidenceInvalidAgents(f"Invalid agents: {value!r}.", "Must be a list of agent evidence.")
        agents: List[AgentEvidence] = []
        for item in value:
            if isinstance(item, AgentEvidence):
                agents.append(item)
                continue
            try:
                agents.append(AgentEvidence.model_validate(item))
            except (ValidationError, SEInvalidModelException) as error:
                raise SERunEvidenceInvalidAgents(
                    f"Invalid agents: {value!r}.", "Must hold only valid agent evidence."
                ) from error
        return agents

    @model_validator(mode="after")
    def validate_tasks(self) -> RunEvidence:  # noqa: N804
        """Check that no two agents have the same task id.

        Returns:
            RunEvidence: The evidence.

        Raises:
            SERunEvidenceDuplicateTask: If two agents have the same task id.
        """
        task_ids = [agent.task_id for agent in self.agents]
        if len(set(task_ids)) != len(task_ids):
            raise SERunEvidenceDuplicateTask(f"Invalid agents: {task_ids!r}.", "Must not repeat a task id.")
        return self
