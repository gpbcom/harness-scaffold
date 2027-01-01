from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.mcp.description.exception import (
    SEMcpToolDescriptionInvalidDescription,
    SEMcpToolDescriptionInvalidInputSchema,
    SEMcpToolDescriptionInvalidName,
    SEMcpToolDescriptionInvalidOutputModel,
    SEMcpToolDescriptionInvalidOutputSchema,
)
from hscaffold.model.module.mcp.schema.exception import SEInvalidMcpJsonSchemaException
from hscaffold.model.module.mcp.schema.schema import McpJsonSchema


class McpToolDescription(BaseModel):
    """One tool as the server lists it.

    Attributes:
        NAME_PATTERN (ClassVar[str]): The shape of a kebab-case tool name.
        name (str): The name of the tool.
        description (str): What the tool does.
        input_schema (McpJsonSchema): The JSON Schema of the arguments.
        output_model (str): The name of the model the result is a dump of.
        output_schema (McpJsonSchema): The JSON Schema of ``McpAnswer``.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    name: str = Field(description="The kebab-case name of the tool.")
    description: str = Field(description="What the tool does.")
    input_schema: McpJsonSchema = Field(alias="input-schema", description="The JSON Schema of the arguments.")
    output_model: str = Field(alias="output-model", description="The name of the model the result is a dump of.")
    output_schema: McpJsonSchema = Field(alias="output-schema", description="The JSON Schema of McpAnswer.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a kebab-case name and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEMcpToolDescriptionInvalidName: If the value is no kebab-case name.
        """
        if not isinstance(value, str) or not fullmatch(cls.NAME_PATTERN, value.strip()):
            raise SEMcpToolDescriptionInvalidName(
                f"Invalid name: {value!r}.",  # noqa: E501
                "Must be a kebab-case name.",
            )
        return value.strip()

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> str:
        """Check that ``description`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEMcpToolDescriptionInvalidDescription: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpToolDescriptionInvalidDescription(
                f"Invalid description: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("input_schema", mode="before")
    def validate_input_schema(cls, value: Union[JsonValue, McpJsonSchema]) -> McpJsonSchema:
        """Check that ``input_schema`` is a JSON Schema.

        Args:
            value (Union[JsonValue, McpJsonSchema]): The raw input.

        Returns:
            McpJsonSchema: The JSON Schema.

        Raises:
            SEMcpToolDescriptionInvalidInputSchema: If the value is no JSON Schema the engine knows.
        """
        if not isinstance(value, (McpJsonSchema, dict)):
            raise SEMcpToolDescriptionInvalidInputSchema(
                f"Invalid input schema: {value!r}.",  # noqa: E501
                "Must be a JSON Schema as a dictionary.",
            )
        try:
            return McpJsonSchema.model_validate(value)
        except SEInvalidMcpJsonSchemaException as error:
            raise SEMcpToolDescriptionInvalidInputSchema(
                f"Invalid input schema: {value!r}.",  # noqa: E501
                "Must be a JSON Schema of the keys the engine knows.",
            ) from error

    @field_validator("output_model", mode="before")
    def validate_output_model(cls, value: JsonValue) -> str:
        """Check that ``output_model`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEMcpToolDescriptionInvalidOutputModel: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpToolDescriptionInvalidOutputModel(
                f"Invalid output model: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("output_schema", mode="before")
    def validate_output_schema(cls, value: Union[JsonValue, McpJsonSchema]) -> McpJsonSchema:
        """Check that ``output_schema`` is a JSON Schema.

        Args:
            value (Union[JsonValue, McpJsonSchema]): The raw input.

        Returns:
            McpJsonSchema: The JSON Schema.

        Raises:
            SEMcpToolDescriptionInvalidOutputSchema: If the value is no JSON Schema the engine knows.
        """
        if not isinstance(value, (McpJsonSchema, dict)):
            raise SEMcpToolDescriptionInvalidOutputSchema(
                f"Invalid output schema: {value!r}.",  # noqa: E501
                "Must be a JSON Schema as a dictionary.",
            )
        try:
            return McpJsonSchema.model_validate(value)
        except SEInvalidMcpJsonSchemaException as error:
            raise SEMcpToolDescriptionInvalidOutputSchema(
                f"Invalid output schema: {value!r}.",  # noqa: E501
                "Must be a JSON Schema of the keys the engine knows.",
            ) from error
