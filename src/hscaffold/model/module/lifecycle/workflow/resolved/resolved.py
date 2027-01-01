from __future__ import annotations

# Standard library imports
import re
from typing import Dict, List, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.model.core.entry.text.exception import SEInvalidTextEntryException
from hscaffold.model.core.entry.text.text import TextEntry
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
        origins (List[TextEntry]): The name of the pack that set each step, keyed by step name, dumped as step name
            to pack name.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    pack: WorkflowPack = Field(description="The workflow pack, every extension applied.")
    chain: List[str] = Field(description="The packs that made it, <name>@<version>, from the deepest base up.")
    origins: List[TextEntry] = Field(description="The name of the pack that set each step, by step name.")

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

    @field_validator("origins", mode="before", json_schema_input_type=Dict[str, str])
    def validate_origins(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Read ``origins`` from a mapping of step names to pack names or a list of entries, pack names stripped.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw input.

        Returns:
            List[TextEntry]: The pack name of each step, in the order given.

        Raises:
            SEResolvedWorkflowPackInvalidOrigins: If the value is neither, a step is given twice or a pack name is
                empty or no text.
        """
        refusal = SEResolvedWorkflowPackInvalidOrigins(
            f"Invalid origins: {value!r}.", "Must be a mapping of each step name to a pack name."
        )
        items = [{"key": step, "value": name} for step, name in value.items()] if isinstance(value, dict) else value
        if not isinstance(items, list):
            raise refusal
        try:
            entries = [TextEntry.model_validate(item) for item in items]
        except (SEInvalidTextEntryException, ValidationError) as error:
            raise refusal from error
        stripped = [TextEntry(key=entry.key, value=entry.value.strip()) for entry in entries]
        if len({entry.key for entry in stripped}) != len(stripped) or not all(entry.value for entry in stripped):
            raise refusal
        return stripped

    @field_serializer("origins")
    def serialize_origins(self, value: List[TextEntry]) -> Dict[str, str]:
        """Write ``origins`` back as the mapping of its entries.

        Args:
            value (List[TextEntry]): The entries.

        Returns:
            Dict[str, str]: The pack name of each step, in the order of the entries.
        """
        return {entry.key: entry.value for entry in value}

    @model_validator(mode="after")
    def validate_step_origins(self) -> ResolvedWorkflowPack:  # noqa: N804
        """Check that the origins name every step of the pack and nothing else.

        Returns:
            ResolvedWorkflowPack: The resolved pack.

        Raises:
            SEResolvedWorkflowPackInvalidOrigins: If a step has no origin or a key is no step.
        """
        if {entry.key for entry in self.origins} != {step.name for step in self.pack.steps}:
            raise SEResolvedWorkflowPackInvalidOrigins(
                f"Invalid origins: {self.serialize_origins(self.origins)!r}.",  # noqa: E501
                "Must name each step of the pack and no other.",
            )
        return self
