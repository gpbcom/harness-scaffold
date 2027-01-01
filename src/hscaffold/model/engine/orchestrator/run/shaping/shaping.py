from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.count.exception import SEInvalidCountEntryException
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.engine.orchestrator.run.shaping.exception import (
    SEStepShapingInvalidCompanySource,
    SEStepShapingInvalidCompanyVersion,
    SEStepShapingInvalidInputs,
    SEStepShapingInvalidRefusals,
    SEStepShapingInvalidToolCalls,
)
from hscaffold.model.engine.orchestrator.run.shaping.input.exception import SEInvalidShapingInputException
from hscaffold.model.engine.orchestrator.run.shaping.input.input import ShapingInput
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.refusal.exception import SEInvalidHookRefusalException
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal


class StepShaping(BaseModel):
    """What shaped the agent of one step: names, versions, hashes and paths, never their content.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        inputs (List[ShapingInput]): The packs, catalogue, overrides and personal variants, in record order.
        company_source (Optional[str]): The source of the company configuration.
        company_version (Optional[str]): The version of the company configuration.
        tool_calls (Optional[List[CountEntry]]): The number of calls of each tool, None when not known.
        refusals (Optional[List[HookRefusal]]): The refusals of the hooks, None when not known.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    inputs: List[ShapingInput] = Field(default_factory=list, description="The inputs, in record order.")
    company_source: Optional[str] = Field(default=None, description="The source of the company configuration.")
    company_version: Optional[str] = Field(default=None, description="The version of the company configuration.")
    tool_calls: Optional[List[CountEntry]] = Field(
        default=None, description="The number of calls of each tool, None when not known."
    )
    refusals: Optional[List[HookRefusal]] = Field(
        default=None, description="The refusals of the hooks, None when not known."
    )

    @field_validator("inputs", mode="before")
    def validate_inputs(cls, value: Optional[List[Union[ShapingInput, Dict[str, JsonValue]]]]) -> List[ShapingInput]:
        """Check that the inputs are a list of shaping inputs.

        Args:
            value (Optional[List[Union[ShapingInput, Dict[str, JsonValue]]]]): The raw inputs.

        Returns:
            List[ShapingInput]: The inputs, empty if None.

        Raises:
            SEStepShapingInvalidInputs: If the value is not a list of valid inputs.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEStepShapingInvalidInputs(f"Invalid inputs: {value!r}.", "Must be a list of shaping inputs.")
        try:
            return [ShapingInput.model_validate(item) for item in value]
        except (ValidationError, SEInvalidShapingInputException) as error:
            raise SEStepShapingInvalidInputs(
                f"Invalid inputs: {value!r}.", "Must be a list of shaping inputs."
            ) from error

    @field_validator("company_source", mode="before")
    def validate_company_source(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the company source is None or a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw source.

        Returns:
            Optional[str]: The stripped source, or None.

        Raises:
            SEStepShapingInvalidCompanySource: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEStepShapingInvalidCompanySource(
                f"Invalid company-source: {value!r}.", "Must be a non-empty string."
            )
        return value.strip()

    @field_validator("company_version", mode="before")
    def validate_company_version(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the company version is None or a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw version.

        Returns:
            Optional[str]: The stripped version, or None.

        Raises:
            SEStepShapingInvalidCompanyVersion: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEStepShapingInvalidCompanyVersion(
                f"Invalid company-version: {value!r}.", "Must be a non-empty string."
            )
        return value.strip()

    @field_validator("tool_calls", mode="before")
    def validate_tool_calls(cls, value: Optional[Union[JsonValue, List[CountEntry]]]) -> Optional[List[CountEntry]]:
        """Read the tool calls from a mapping of tool name to count or from a list of entries, or keep None.

        Args:
            value (Optional[Union[JsonValue, List[CountEntry]]]): The raw counts.

        Returns:
            Optional[List[CountEntry]]: The count of each tool, in the order read, or None when not known.

        Raises:
            SEStepShapingInvalidToolCalls: If the value is no mapping or list, holds an invalid count, names
                something that is no agent tool or names a tool twice.
        """
        if value is None:
            return None
        tools = [tool.value for tool in AgentTool]
        refusal = SEStepShapingInvalidToolCalls(
            f"Invalid tool-calls: {value!r}.",  # noqa: E501
            f"Must map {', '.join(tools)}, each once, to counts of zero or more.",
        )
        items: List[Union[JsonValue, CountEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "count": count} for key, count in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [CountEntry.model_validate(item) for item in items]
        except (SEInvalidCountEntryException, ValidationError) as error:
            raise refusal from error
        names = {entry.key for entry in entries}
        if len(names) != len(entries) or not names.issubset(tools):
            raise refusal
        return entries

    @field_validator("refusals", mode="before")
    def validate_refusals(
        cls, value: Optional[List[Union[HookRefusal, Dict[str, JsonValue]]]]
    ) -> Optional[List[HookRefusal]]:
        """Check that the refusals are a list of hook refusals.

        Args:
            value (Optional[List[Union[HookRefusal, Dict[str, JsonValue]]]]): The raw refusals.

        Returns:
            Optional[List[HookRefusal]]: The refusals, or None when not known.

        Raises:
            SEStepShapingInvalidRefusals: If the value is not a list of valid refusals.
        """
        if value is None:
            return None
        if not isinstance(value, list):
            raise SEStepShapingInvalidRefusals(f"Invalid refusals: {value!r}.", "Must be a list of hook refusals.")
        try:
            return [HookRefusal.model_validate(item) for item in value]
        except (ValidationError, SEInvalidHookRefusalException) as error:
            raise SEStepShapingInvalidRefusals(
                f"Invalid refusals: {value!r}.", "Must be a list of hook refusals."
            ) from error

    @field_serializer("tool_calls")
    def serialize_tool_calls(self, tool_calls: Optional[List[CountEntry]]) -> Optional[Dict[str, int]]:
        """Write the tool calls back as the mapping of tool name to count.

        Args:
            tool_calls (Optional[List[CountEntry]]): The calls per tool.

        Returns:
            Optional[Dict[str, int]]: The count of each tool, in the list's order, or None.
        """
        return None if tool_calls is None else {entry.key: entry.count for entry in tool_calls}

    ############################
    # Publicly Exposed Methods #
    ############################

    def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]:
        """Return the inputs of one kind.

        Args:
            kind (ShapingInputKind): The kind wanted.

        Returns:
            List[ShapingInput]: The inputs of that kind, in record order.
        """
        return [item for item in self.inputs if item.kind is kind]

    def telemetry(self) -> StepShaping:
        """Return the form of this record that telemetry may hold.

        Returns:
            StepShaping: A copy without any path and without the company source.
        """
        inputs = [item.model_copy(update={"path": None}) for item in self.inputs]
        return self.model_copy(update={"inputs": inputs, "company_source": None})
