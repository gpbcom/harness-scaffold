from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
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
        tool_calls (Optional[Dict[str, int]]): The number of calls of each tool, None when not known.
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
    tool_calls: Optional[Dict[str, int]] = Field(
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
    def validate_tool_calls(cls, value: Optional[JsonValue]) -> Optional[Dict[str, int]]:
        """Check that the tool calls count generic tools.

        Args:
            value (Optional[JsonValue]): The raw counts.

        Returns:
            Optional[Dict[str, int]]: The count of each tool, or None when not known.

        Raises:
            SEStepShapingInvalidToolCalls: If a key names no tool or a count is not a natural number.
        """
        if value is None:
            return None
        tools = [tool.value for tool in AgentTool]
        expected = f"Must map {', '.join(tools)} to counts of zero or more."
        if not isinstance(value, dict):
            raise SEStepShapingInvalidToolCalls(f"Invalid tool-calls: {value!r}.", expected)
        counts: Dict[str, int] = {}
        for tool, count in value.items():
            if tool not in tools or not isinstance(count, int) or isinstance(count, bool) or count < 0:
                raise SEStepShapingInvalidToolCalls(f"Invalid tool-calls: {value!r}.", expected)
            counts[tool] = count
        return counts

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
