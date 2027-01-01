from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Type, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ModelWrapValidatorHandler,
    SerializerFunctionWrapHandler,
    ValidationInfo,
    field_validator,
    model_serializer,
    model_validator,
)

# First-party imports
from hscaffold.model.module.mcp.schema.exception import (
    SEMcpJsonSchemaInvalidDefault,
    SEMcpJsonSchemaInvalidEnum,
    SEMcpJsonSchemaInvalidFlag,
    SEMcpJsonSchemaInvalidName,
    SEMcpJsonSchemaInvalidRequired,
    SEMcpJsonSchemaInvalidSchemas,
    SEMcpJsonSchemaInvalidText,
    SEMcpJsonSchemaUnknownKey,
)


class McpJsonSchema(BaseModel):
    """One JSON Schema object, made of the keys the engine reads or writes.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads and writes by alias.
        defs (List[McpJsonSchema]): The shared schemas, each with its name, alias ``$defs``.
        ref (Optional[str]): The reference to a shared schema, alias ``$ref``.
        additional_properties (Optional[Union[bool, McpJsonSchema]]): Whether other properties are allowed, or
            the schema of each, alias ``additionalProperties``.
        any_of (List[McpJsonSchema]): The alternative schemas, alias ``anyOf``.
        default (Optional[JsonValue]): The scalar or list default.
        description (Optional[str]): What the value is.
        enum (List[str]): The allowed strings.
        items (Optional[McpJsonSchema]): The schema of each item of an array.
        name (Optional[str]): The key of this schema in its parent's ``properties`` or ``$defs``.
        pattern (Optional[str]): The regular expression a string matches.
        properties (List[McpJsonSchema]): The schemas of the properties of an object, each with its own name.
        required (List[str]): The names of the required properties.
        title (Optional[str]): The title of the value.
        type (Optional[str]): The JSON type of the value.

    Notes:
        - **A schema is written back with exactly the keys it was given, in their order,** so the MCP payloads stay
          as they were.
        - The order of the keys given is kept as the order of the instance's own fields.
        - ``name`` is never written: its parent writes it as the key of the schema.
    """

    model_config = ConfigDict(
        extra="forbid", frozen=True, validate_by_name=True, validate_by_alias=True, serialize_by_alias=True
    )

    defs: List[McpJsonSchema] = Field(default_factory=list, alias="$defs", description="The shared schemas.")
    ref: Optional[str] = Field(default=None, alias="$ref", description="The reference to a shared schema.")
    additional_properties: Optional[Union[bool, McpJsonSchema]] = Field(
        default=None, alias="additionalProperties", description="Whether other properties are allowed, or their schema."
    )
    any_of: List[McpJsonSchema] = Field(default_factory=list, alias="anyOf", description="The alternative schemas.")
    default: Optional[JsonValue] = Field(default=None, description="The scalar or list default.")
    description: Optional[str] = Field(default=None, description="What the value is.")
    enum: List[str] = Field(default_factory=list, description="The allowed strings.")
    items: Optional[McpJsonSchema] = Field(default=None, description="The schema of each item of an array.")
    name: Optional[str] = Field(default=None, description="The key of the schema in its parent's mapping.")
    pattern: Optional[str] = Field(default=None, description="The regular expression a string matches.")
    properties: List[McpJsonSchema] = Field(default_factory=list, description="The schemas of the properties.")
    required: List[str] = Field(default_factory=list, description="The names of the required properties.")
    title: Optional[str] = Field(default=None, description="The title of the value.")
    type: Optional[str] = Field(default=None, description="The JSON type of the value.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @model_validator(mode="wrap")
    def validate_order(
        cls: Type[McpJsonSchema],
        value: Union[JsonValue, McpJsonSchema],
        handler: ModelWrapValidatorHandler[McpJsonSchema],
    ) -> McpJsonSchema:
        """Keep the order in which the keys were given, so the schema is written back in it.

        Args:
            value (Union[JsonValue, McpJsonSchema]): The raw input.
            handler (ModelWrapValidatorHandler[McpJsonSchema]): The rest of the validation.

        Returns:
            McpJsonSchema: The schema, its fields in the order of the input.
        """
        schema = handler(value)
        if isinstance(value, dict):
            names = {field.alias: name for name, field in cls.model_fields.items() if field.alias}
            for key in value:
                name = names.get(key, key)
                schema.__dict__[name] = schema.__dict__.pop(name)
        return schema

    @model_validator(mode="before")
    def validate_keys(
        cls, value: Union[JsonValue, McpJsonSchema]
    ) -> Union[JsonValue, McpJsonSchema, Dict[str, Union[JsonValue, List[JsonValue]]]]:
        """Refuse an unknown key and read the ``properties`` and ``$defs`` mappings into named schemas.

        Args:
            value (Union[JsonValue, McpJsonSchema]): The raw input.

        Returns:
            Union[JsonValue, McpJsonSchema, Dict[str, Union[JsonValue, List[JsonValue]]]]: The input, each mapping of
            schemas turned into a list.

        Raises:
            SEMcpJsonSchemaUnknownKey: If a key is none of the schema's.
        """
        if not isinstance(value, dict):
            return value
        known = {*cls.model_fields, *(field.alias for field in cls.model_fields.values() if field.alias)}
        unknown = [key for key in value if key not in known]
        if unknown:
            raise SEMcpJsonSchemaUnknownKey(
                f"Invalid keys: {unknown!r}.",  # noqa: E501
                f"Must be among {', '.join(sorted(known))}.",
            )
        read = dict(value)
        for key in ("$defs", "defs", "properties"):
            schemas = read.get(key)
            if isinstance(schemas, dict) and all(isinstance(schema, dict) for schema in schemas.values()):
                read[key] = [{**schema, "name": name} for name, schema in schemas.items() if isinstance(schema, dict)]
        return read

    @field_validator("defs", "any_of", "properties", mode="before")
    def validate_schemas(
        cls, value: Union[JsonValue, List[McpJsonSchema]], info: ValidationInfo
    ) -> List[McpJsonSchema]:
        """Check that ``defs``, ``any_of`` or ``properties`` is a list of schemas.

        Args:
            value (Union[JsonValue, List[McpJsonSchema]]): The raw input.
            info (ValidationInfo): The field being checked.

        Returns:
            List[McpJsonSchema]: The schemas, none for ``None``.

        Raises:
            SEMcpJsonSchemaInvalidSchemas: If the value is no list of schemas.
            SEMcpJsonSchemaInvalidName: If a property or a shared schema has no name of its own.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (McpJsonSchema, dict)) for item in value):
            raise SEMcpJsonSchemaInvalidSchemas(
                f"Invalid {info.field_name}: {value!r}.",  # noqa: E501
                "Must hold JSON Schema objects.",
            )
        schemas = [McpJsonSchema.model_validate(item) for item in value]
        if info.field_name != "any_of":
            names = [schema.name for schema in schemas]
            if None in names or len(set(names)) != len(names):
                raise SEMcpJsonSchemaInvalidName(
                    f"Invalid name in {info.field_name}: {names!r}.",  # noqa: E501
                    "Must give each schema its own name.",
                )
        return schemas

    @field_validator("ref", "description", "pattern", "title", "type", mode="before")
    def validate_text(cls, value: JsonValue, info: ValidationInfo) -> Optional[str]:
        """Check that a text key is a string.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being checked.

        Returns:
            Optional[str]: The text, as given.

        Raises:
            SEMcpJsonSchemaInvalidText: If the value is no string.
        """
        if value is not None and not isinstance(value, str):
            raise SEMcpJsonSchemaInvalidText(
                f"Invalid {info.field_name}: {value!r}.",  # noqa: E501
                "Must be a string.",
            )
        return value

    @field_validator("additional_properties", mode="before")
    def validate_additional_properties(
        cls, value: Union[JsonValue, McpJsonSchema]
    ) -> Optional[Union[bool, McpJsonSchema]]:
        """Check that ``additional_properties`` is a boolean or a schema.

        Args:
            value (Union[JsonValue, McpJsonSchema]): The raw input.

        Returns:
            Optional[Union[bool, McpJsonSchema]]: The flag, or the schema of the other properties.

        Raises:
            SEMcpJsonSchemaInvalidFlag: If the value is neither a boolean nor a schema.
        """
        if value is None or isinstance(value, bool):
            return value
        if not isinstance(value, (McpJsonSchema, dict)):
            raise SEMcpJsonSchemaInvalidFlag(
                f"Invalid additional properties: {value!r}.",  # noqa: E501
                "Must be a boolean or a JSON Schema object.",
            )
        return McpJsonSchema.model_validate(value)

    @field_validator("default", mode="before")
    def validate_default(cls, value: JsonValue) -> JsonValue:
        """Check that ``default`` is no mapping.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The same value.

        Raises:
            SEMcpJsonSchemaInvalidDefault: If the value is a mapping.
        """
        if isinstance(value, dict):
            raise SEMcpJsonSchemaInvalidDefault(
                f"Invalid default: {value!r}.",  # noqa: E501
                "Must be a scalar or a list.",
            )
        return value

    @field_validator("enum", mode="before")
    def validate_enum(cls, value: JsonValue) -> List[str]:
        """Check that ``enum`` is a list of strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The strings, none for ``None``.

        Raises:
            SEMcpJsonSchemaInvalidEnum: If the value is no list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise SEMcpJsonSchemaInvalidEnum(
                f"Invalid enum: {value!r}.",  # noqa: E501
                "Must be a list of strings.",
            )
        return [item for item in value if isinstance(item, str)]

    @field_validator("items", mode="before")
    def validate_items(cls, value: Union[JsonValue, McpJsonSchema]) -> Optional[McpJsonSchema]:
        """Check that ``items`` is a schema.

        Args:
            value (Union[JsonValue, McpJsonSchema]): The raw input.

        Returns:
            Optional[McpJsonSchema]: The schema.

        Raises:
            SEMcpJsonSchemaInvalidSchemas: If the value is no schema.
        """
        if value is None:
            return None
        if not isinstance(value, (McpJsonSchema, dict)):
            raise SEMcpJsonSchemaInvalidSchemas(
                f"Invalid items: {value!r}.",  # noqa: E501
                "Must be a JSON Schema object.",
            )
        return McpJsonSchema.model_validate(value)

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> Optional[str]:
        """Check that ``name`` is a string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The name.

        Raises:
            SEMcpJsonSchemaInvalidName: If the value is no string.
        """
        if value is not None and not isinstance(value, str):
            raise SEMcpJsonSchemaInvalidName(
                f"Invalid name: {value!r}.",  # noqa: E501
                "Must be a string.",
            )
        return value

    @field_validator("required", mode="before")
    def validate_required(cls, value: JsonValue) -> List[str]:
        """Check that ``required`` is a list of strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The names, none for ``None``.

        Raises:
            SEMcpJsonSchemaInvalidRequired: If the value is no list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise SEMcpJsonSchemaInvalidRequired(
                f"Invalid required: {value!r}.",  # noqa: E501
                "Must be a list of strings.",
            )
        return [item for item in value if isinstance(item, str)]

    @model_serializer(mode="wrap")
    def serialize_schema(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Write back exactly the keys that were given, by alias and in their order.

        Args:
            handler (Callable): The default serialiser, unused as it writes every field.

        Returns:
            Dict[str, JsonValue]: The JSON Schema mapping.

        Notes:
            - Runs for every event: the caller that dumps the schema logs the outcome.
        """
        written: Dict[str, JsonValue] = {}
        for name, value in self.__dict__.items():
            if name == "name" or name not in self.model_fields_set:
                continue
            key = type(self).model_fields[name].alias or name
            if name in ("defs", "properties"):
                written[key] = {schema.name: schema.model_dump() for schema in value}
            elif name == "any_of":
                written[key] = [schema.model_dump() for schema in value]
            elif isinstance(value, McpJsonSchema):
                written[key] = value.model_dump()
            else:
                written[key] = value
        return written
