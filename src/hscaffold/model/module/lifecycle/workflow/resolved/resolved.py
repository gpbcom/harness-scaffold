from __future__ import annotations

# Standard library imports
import re
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.module.lifecycle.workflow.resolved.exception import (
    SEResolvedWorkflowPackInvalidChain,
    SEResolvedWorkflowPackInvalidOrigins,
)


class ResolvedWorkflowPack(BaseModel):
    """A workflow pack as it runs, with the packs that made it (REQ-T06-26).

    Attributes:
        pack (WorkflowPack): The workflow pack, every extension applied.
        chain (List[str]): The packs that made it, each ``<name>@<version>``, from the deepest base up to the pack
            itself.
        origins (Dict[str, str]): The name of the pack that set each step, by step name.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    pack: WorkflowPack = Field(description="The workflow pack, every extension applied.")
    chain: List[str] = Field(description="The packs that made it, <name>@<version>, from the deepest base up.")
    origins: Dict[str, str] = Field(description="The name of the pack that set each step, by step name.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def extends_nothing(self) -> bool:
        """Tell whether the pack extends no other pack.

        Returns:
            bool: ``True`` when the chain holds the pack alone.
        """
        return len(self.chain) == 1

    @field_validator("chain", mode="before")
    def validate_chain(cls, value: JsonValue) -> List[str]:
        """Check that ``chain`` is a non-empty list of ``<name>@<version>`` texts and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped links of the chain.

        Raises:
            SEResolvedWorkflowPackInvalidChain: If the value is no such list.
        """
        pattern = f"(?:{WorkflowPack.NAME_PATTERN})@(?:{WorkflowPack.VERSION_PATTERN})"
        if (
            not isinstance(value, list)
            or not value
            or not all(isinstance(item, str) and re.fullmatch(pattern, item.strip()) for item in value)
        ):
            raise SEResolvedWorkflowPackInvalidChain(
                f"Invalid chain: {value!r}.", "Must be a non-empty list of <name>@<version>, as in default@1.0.0."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("origins", mode="before")
    def validate_origins(cls, value: JsonValue) -> Dict[str, str]:
        """Check that ``origins`` is a mapping of step names to pack names and strip the pack names.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, str]: The pack name of each step.

        Raises:
            SEResolvedWorkflowPackInvalidOrigins: If the value is no mapping of texts to non-empty texts.
        """
        if not isinstance(value, dict) or not all(
            isinstance(step, str) and isinstance(name, str) and name.strip() for step, name in value.items()
        ):
            raise SEResolvedWorkflowPackInvalidOrigins(
                f"Invalid origins: {value!r}.", "Must be a mapping of each step name to a pack name."
            )
        return {step: name.strip() for step, name in value.items() if isinstance(name, str)}

    @model_validator(mode="after")
    def validate_step_origins(self) -> ResolvedWorkflowPack:  # noqa: N804
        """Check that the origins name every step of the pack and nothing else.

        Returns:
            ResolvedWorkflowPack: The resolved pack.

        Raises:
            SEResolvedWorkflowPackInvalidOrigins: If a step has no origin or a key is no step.
        """
        if set(self.origins) != {step.name for step in self.pack.steps}:
            raise SEResolvedWorkflowPackInvalidOrigins(
                f"Invalid origins: {self.origins!r}.", "Must name each step of the pack and no other."
            )
        return self
