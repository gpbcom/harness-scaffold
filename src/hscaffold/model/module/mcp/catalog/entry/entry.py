from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.model.module.mcp.catalog.entry.exception import (
    SEMcpToolEntryInvalidDescription,
    SEMcpToolEntryInvalidInputSchema,
    SEMcpToolEntryInvalidName,
    SEMcpToolEntryInvalidOperation,
    SEMcpToolEntryInvalidOutputModel,
    SEMcpToolEntryInvalidUntrusted,
)
from hscaffold.model.module.mcp.schema.exception import SEInvalidMcpJsonSchemaException
from hscaffold.model.module.mcp.schema.schema import McpJsonSchema


class McpToolEntry(BaseModel):
    """One tool of the MCP catalogue.

    Attributes:
        NAME_PATTERN (ClassVar[str]): The kebab-case shape of a tool's name.
        OUTPUT_MODEL_PATTERN (ClassVar[str]): The shape of an output model's class name.
        UNTRUSTED_PATTERN (ClassVar[str]): The shape of a dotted path into an answer.
        name (str): The name of the tool.
        description (str): What the tool reads.
        operation (McpOperation): The read operation the tool calls.
        input_schema (McpJsonSchema): The JSON Schema of the arguments, alias ``input-schema``.
        output_model (str): The class name of the answer's model, alias ``output-model``.
        untrusted (List[str]): The dotted paths of the answer that hold untrusted text.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
    OUTPUT_MODEL_PATTERN: ClassVar[str] = r"^[A-Z][A-Za-z0-9]*$"
    UNTRUSTED_PATTERN: ClassVar[str] = r"^(\*|[a-z0-9_-]+)(\.(\*|[a-z0-9_-]+))*$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    name: str = Field(description="The name of the tool, in kebab case.")
    description: str = Field(description="What the tool reads.")
    operation: McpOperation = Field(description="The read operation the tool calls.")
    input_schema: McpJsonSchema = Field(
        alias="input-schema", description="The JSON Schema object of the tool's arguments."
    )
    output_model: str = Field(alias="output-model", description="The class name of the answer's model.")
    untrusted: List[str] = Field(
        default_factory=list,
        description="The dotted paths into the answer that hold untrusted text, * standing for every item of a list.",
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a kebab-case string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEMcpToolEntryInvalidName: If the value is no kebab-case string.
        """
        if not isinstance(value, str) or not fullmatch(cls.NAME_PATTERN, value.strip()):
            raise SEMcpToolEntryInvalidName(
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
            str: The stripped description.

        Raises:
            SEMcpToolEntryInvalidDescription: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpToolEntryInvalidDescription(
                f"Invalid description: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("operation", mode="before")
    def validate_operation(cls, value: Union[JsonValue, McpOperation]) -> McpOperation:
        """Check that ``operation`` is one of the read operations.

        Args:
            value (Union[JsonValue, McpOperation]): The raw input.

        Returns:
            McpOperation: The operation.

        Raises:
            SEMcpToolEntryInvalidOperation: If the value names no read operation.
        """
        if not isinstance(value, str) or value not in [operation.value for operation in McpOperation]:
            raise SEMcpToolEntryInvalidOperation(
                f"Invalid operation: {value!r}.",  # noqa: E501
                f"Must be one of {', '.join(operation.value for operation in McpOperation)}.",
            )
        return McpOperation(value)

    @field_validator("input_schema", mode="before")
    def validate_input_schema(cls, value: Union[JsonValue, McpJsonSchema]) -> McpJsonSchema:
        """Check that ``input_schema`` is a JSON Schema of an object.

        Args:
            value (Union[JsonValue, McpJsonSchema]): The raw input.

        Returns:
            McpJsonSchema: The schema.

        Raises:
            SEMcpToolEntryInvalidInputSchema: If the value is no JSON Schema whose ``type`` is ``object``.
        """
        if not isinstance(value, (McpJsonSchema, dict)):
            raise SEMcpToolEntryInvalidInputSchema(
                f"Invalid input schema: {value!r}.",  # noqa: E501
                "Must be a JSON Schema whose type is object.",
            )
        try:
            schema = McpJsonSchema.model_validate(value)
        except SEInvalidMcpJsonSchemaException as error:
            raise SEMcpToolEntryInvalidInputSchema(
                f"Invalid input schema: {value!r}.",  # noqa: E501
                "Must be a JSON Schema of the keys the engine knows.",
            ) from error
        if schema.type != "object":
            raise SEMcpToolEntryInvalidInputSchema(
                f"Invalid input schema: {value!r}.",  # noqa: E501
                "Must be a JSON Schema whose type is object.",
            )
        return schema

    @field_validator("output_model", mode="before")
    def validate_output_model(cls, value: JsonValue) -> str:
        """Check that ``output_model`` is a class name and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped class name.

        Raises:
            SEMcpToolEntryInvalidOutputModel: If the value is no class name.
        """
        if not isinstance(value, str) or not fullmatch(cls.OUTPUT_MODEL_PATTERN, value.strip()):
            raise SEMcpToolEntryInvalidOutputModel(
                f"Invalid output model: {value!r}.",  # noqa: E501
                "Must be a class name.",
            )
        return value.strip()

    @field_validator("untrusted", mode="before")
    def validate_untrusted(cls, value: JsonValue) -> List[str]:
        """Check that ``untrusted`` is a list of dotted paths and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The paths, none for ``None``.

        Raises:
            SEMcpToolEntryInvalidUntrusted: If the value is no list of dotted paths.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEMcpToolEntryInvalidUntrusted(
                f"Invalid untrusted: {value!r}.",  # noqa: E501
                "Must be a list of dotted paths.",
            )
        paths: List[str] = []
        for item in value:
            if not isinstance(item, str) or not fullmatch(cls.UNTRUSTED_PATTERN, item.strip()):
                raise SEMcpToolEntryInvalidUntrusted(
                    f"Invalid untrusted: {value!r}.",  # noqa: E501
                    "Must be a list of dotted paths.",
                )
            paths.append(item.strip())
        return paths
