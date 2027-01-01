from __future__ import annotations

# Standard library imports
from json import dumps
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.mcp.answer.answer import McpAnswer
from hscaffold.model.module.mcp.schema.exception import (
    SEInvalidMcpJsonSchemaException,
    SEMcpJsonSchemaInvalidDefault,
    SEMcpJsonSchemaInvalidEnum,
    SEMcpJsonSchemaInvalidFlag,
    SEMcpJsonSchemaInvalidName,
    SEMcpJsonSchemaInvalidRequired,
    SEMcpJsonSchemaInvalidSchemas,
    SEMcpJsonSchemaInvalidText,
    SEMcpJsonSchemaUnknownKey,
)
from hscaffold.model.module.mcp.schema.schema import McpJsonSchema

# The keys are in the order the catalogue of conf/app.yaml writes them, which is not the alphabetical one.
TOOL_INPUT: Dict[str, JsonValue] = {
    "type": "object",
    "properties": {
        "ticket": {"type": "string", "pattern": "^T[0-9]+\\.[0-9]+$", "description": "The id of the ticket."},
        "scope": {"type": "string", "enum": ["project", "global"]},
        "phases": {
            "type": "array",
            "items": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]},
        },
    },
    "required": ["ticket"],
    "additionalProperties": False,
}
REFERENCES: Dict[str, JsonValue] = {
    "$defs": {"Any": {}, "Row": {"properties": {"cell": {"$ref": "#/$defs/Any"}}, "type": "object"}},
    "anyOf": [{"$ref": "#/$defs/Row"}, {"type": "null"}],
    "default": ["a", 1],
    "title": "Table",
}


class TestMcpJsonSchema:
    def test_defaults(self) -> None:
        schema = McpJsonSchema()

        assert schema.defs == []
        assert schema.ref is None
        assert schema.additional_properties is None
        assert schema.any_of == []
        assert schema.default is None
        assert schema.description is None
        assert schema.enum == []
        assert schema.items is None
        assert schema.name is None
        assert schema.properties == []
        assert schema.required == []
        assert schema.title is None
        assert schema.type is None
        assert schema.model_dump(by_alias=True) == {}

    def test_full_valid_construction(self) -> None:
        schema = McpJsonSchema.model_validate(
            {
                "$defs": {"Row": {"type": "object"}},
                "$ref": "#/$defs/Row",
                "additionalProperties": True,
                "anyOf": [{"type": "string"}],
                "default": 3,
                "description": "A table.",
                "enum": ["a", "b"],
                "items": {"type": "string"},
                "properties": {"ticket": {"type": "string"}},
                "required": ["ticket"],
                "title": "Table",
                "type": "object",
            }
        )

        assert schema.defs == [McpJsonSchema.model_validate({"name": "Row", "type": "object"})]
        assert schema.defs[0].name == "Row"
        assert schema.ref == "#/$defs/Row"
        assert schema.additional_properties is True
        assert [choice.type for choice in schema.any_of] == ["string"]
        assert schema.default == 3
        assert schema.description == "A table."
        assert schema.enum == ["a", "b"]
        assert schema.items == McpJsonSchema(type="string")
        assert [(entry.name, entry.type) for entry in schema.properties] == [("ticket", "string")]
        assert schema.required == ["ticket"]
        assert schema.title == "Table"
        assert schema.type == "object"

    def test_the_fields_load_by_their_names_and_take_instances(self) -> None:
        item = McpJsonSchema(type="string")
        schema = McpJsonSchema.model_validate(
            {
                "additional_properties": False,
                "any_of": [item],
                "items": item,
                "properties": [McpJsonSchema(name="ticket", type="string")],
            }
        )

        assert schema.model_dump(by_alias=True) == {
            "additionalProperties": False,
            "anyOf": [{"type": "string"}],
            "items": {"type": "string"},
            "properties": {"ticket": {"type": "string"}},
        }

    @pytest.mark.parametrize(
        ("key", "attribute", "default"),
        [
            ("$defs", "defs", []),
            ("$ref", "ref", None),
            ("additionalProperties", "additional_properties", None),
            ("anyOf", "any_of", []),
            ("default", "default", None),
            ("description", "description", None),
            ("enum", "enum", []),
            ("items", "items", None),
            ("name", "name", None),
            ("properties", "properties", []),
            ("required", "required", []),
            ("title", "title", None),
            ("type", "type", None),
        ],
    )
    def test_none_becomes_the_default(self, key: str, attribute: str, default: JsonValue) -> None:
        assert getattr(McpJsonSchema.model_validate({key: None}), attribute) == default

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("default", {"a": 1}, SEMcpJsonSchemaInvalidDefault),
            ("enum", "a", SEMcpJsonSchemaInvalidEnum),
            ("enum", [1], SEMcpJsonSchemaInvalidEnum),
            ("additionalProperties", "yes", SEMcpJsonSchemaInvalidFlag),
            ("additionalProperties", 1, SEMcpJsonSchemaInvalidFlag),
            ("name", 3, SEMcpJsonSchemaInvalidName),
            ("required", "ticket", SEMcpJsonSchemaInvalidRequired),
            ("required", [1], SEMcpJsonSchemaInvalidRequired),
            ("$defs", "Row", SEMcpJsonSchemaInvalidSchemas),
            ("$defs", {"Row": 3}, SEMcpJsonSchemaInvalidSchemas),
            ("anyOf", "string", SEMcpJsonSchemaInvalidSchemas),
            ("anyOf", [3], SEMcpJsonSchemaInvalidSchemas),
            ("items", "string", SEMcpJsonSchemaInvalidSchemas),
            ("items", 3, SEMcpJsonSchemaInvalidSchemas),
            ("properties", "ticket", SEMcpJsonSchemaInvalidSchemas),
            ("properties", {"ticket": "string"}, SEMcpJsonSchemaInvalidSchemas),
            ("$ref", 3, SEMcpJsonSchemaInvalidText),
            ("description", 3, SEMcpJsonSchemaInvalidText),
            ("title", True, SEMcpJsonSchemaInvalidText),
            ("type", ["object"], SEMcpJsonSchemaInvalidText),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, exception: Type[SEInvalidMcpJsonSchemaException]
    ) -> None:
        with pytest.raises(exception):
            McpJsonSchema.model_validate({key: value})

    @pytest.mark.parametrize("key", ["$defs", "properties"])
    def test_a_name_given_twice_is_refused(self, key: str) -> None:
        entries: List[McpJsonSchema] = [McpJsonSchema(name="a"), McpJsonSchema(name="a", type="string")]

        with pytest.raises(SEMcpJsonSchemaInvalidName):
            McpJsonSchema.model_validate({key: entries})

    @pytest.mark.parametrize(
        "value",
        [
            {"type": "object", "format": "uri"},
            {"additional_property": True},
            {"properties": {"ticket": {"type": "string", "format": "uri"}}},
            {"items": {"format": "uri"}},
        ],
    )
    def test_rejects_unknown_keys(self, value: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEMcpJsonSchemaUnknownKey):
            McpJsonSchema.model_validate(value)

    @pytest.mark.parametrize(
        "source",
        [
            TOOL_INPUT,
            REFERENCES,
            McpAnswer.model_json_schema(by_alias=True),
            {},
            {"type": "boolean", "default": False},
            {"default": []},
            {"type": "object", "properties": {}, "required": []},
        ],
        ids=["tool-input", "references", "answer", "empty", "default-false", "default-list", "empty-members"],
    )
    def test_round_trip(self, source: Dict[str, JsonValue]) -> None:
        schema = McpJsonSchema.model_validate(source)

        assert dumps(schema.model_dump(by_alias=True)) == dumps(source)
        assert dumps(schema.model_dump()) == dumps(source)
        assert dumps(schema.model_dump(mode="json", by_alias=True)) == dumps(source)
        assert McpJsonSchema.model_validate(schema.model_dump(by_alias=True)) == schema
        assert McpJsonSchema.model_validate_json(schema.model_dump_json(by_alias=True)) == schema

    def test_a_property_s_name_is_never_written_inside_its_own_schema(self) -> None:
        schema = McpJsonSchema.model_validate({"$defs": {"Row": {}}, "properties": {"ticket": {"type": "string"}}})

        assert schema.properties[0].name == "ticket"
        assert schema.properties[0].model_dump(by_alias=True) == {"type": "string"}
        assert schema.defs[0].model_dump(by_alias=True) == {}
        assert schema.model_dump(by_alias=True) == {"$defs": {"Row": {}}, "properties": {"ticket": {"type": "string"}}}

    def test_the_model_is_frozen(self) -> None:
        schema = McpJsonSchema(type="object")

        with pytest.raises(ValidationError):
            schema.type = "array"

    @pytest.mark.parametrize(
        "exception",
        [
            SEMcpJsonSchemaInvalidDefault,
            SEMcpJsonSchemaInvalidEnum,
            SEMcpJsonSchemaInvalidFlag,
            SEMcpJsonSchemaInvalidName,
            SEMcpJsonSchemaInvalidRequired,
            SEMcpJsonSchemaInvalidSchemas,
            SEMcpJsonSchemaInvalidText,
            SEMcpJsonSchemaUnknownKey,
        ],
    )
    def test_every_exception_is_a_json_schema_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidMcpJsonSchemaException)
        assert issubclass(SEInvalidMcpJsonSchemaException, SEInvalidModelException)
