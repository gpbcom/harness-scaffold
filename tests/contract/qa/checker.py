from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, FrozenSet, List

# Third-party imports
from pydantic import JsonValue


class SchemaChecker:
    """A small checker of the JSON Schema keywords the fleet's contracts use.

    Notes:
        - It refuses a keyword it does not know (``unsupported``), so that a schema never relies on a rule nothing
          checks.
        - A problem reads ``<JSON pointer of the value>: <what is wrong>``, the root being the empty pointer.
    """

    KEYWORDS: ClassVar[FrozenSet[str]] = frozenset(
        {
            "$schema",
            "$id",
            "$defs",
            "$ref",
            "title",
            "description",
            "type",
            "enum",
            "const",
            "pattern",
            "minLength",
            "minimum",
            "minItems",
            "maxItems",
            "uniqueItems",
            "items",
            "properties",
            "propertyNames",
            "required",
            "additionalProperties",
            "allOf",
            "anyOf",
            "not",
            "if",
            "then",
        }
    )
    SUBSCHEMAS: ClassVar[FrozenSet[str]] = frozenset(
        {"items", "propertyNames", "additionalProperties", "not", "if", "then"}
    )
    SUBSCHEMA_LISTS: ClassVar[FrozenSet[str]] = frozenset({"allOf", "anyOf"})
    SUBSCHEMA_MAPS: ClassVar[FrozenSet[str]] = frozenset({"properties", "$defs"})

    def __init__(self, schema: Dict[str, JsonValue]) -> None:
        self.schema = schema

    def _walk(self, schema: JsonValue, pointer: str, found: List[str]) -> None:
        if not isinstance(schema, dict):
            return
        for keyword, value in schema.items():
            if keyword not in self.KEYWORDS:
                found.append(f"{pointer}/{keyword}")
            elif keyword in self.SUBSCHEMAS:
                self._walk(value, f"{pointer}/{keyword}", found)
            elif keyword in self.SUBSCHEMA_LISTS and isinstance(value, list):
                for index, item in enumerate(value):
                    self._walk(item, f"{pointer}/{keyword}/{index}", found)
            elif keyword in self.SUBSCHEMA_MAPS and isinstance(value, dict):
                for name, item in value.items():
                    self._walk(item, f"{pointer}/{keyword}/{name}", found)

    def _resolve(self, reference: str) -> JsonValue:
        prefix = "#/$defs/"
        defs = self.schema.get("$defs")
        name = reference[len(prefix) :]
        if not reference.startswith(prefix) or not isinstance(defs, dict) or name not in defs:
            return {"not": {}}
        return defs[name]

    def _is_type(self, name: str, instance: JsonValue) -> bool:
        number = isinstance(instance, (int, float)) and not isinstance(instance, bool)
        match name:
            case "object":
                return isinstance(instance, dict)
            case "array":
                return isinstance(instance, list)
            case "string":
                return isinstance(instance, str)
            case "boolean":
                return isinstance(instance, bool)
            case "null":
                return instance is None
            case "integer":
                return isinstance(instance, int) and not isinstance(instance, bool)
            case "number":
                return number
        return False

    def _same(self, left: JsonValue, right: JsonValue) -> bool:
        return type(left) is type(right) and left == right

    def _check_type(self, schema: Dict[str, JsonValue], instance: JsonValue, pointer: str, out: List[str]) -> None:
        declared = schema["type"]
        names = declared if isinstance(declared, list) else [declared]
        if not any(isinstance(name, str) and self._is_type(name, instance) for name in names):
            out.append(f"{pointer}: expected type {declared!r}, got {type(instance).__name__}.")

    def _check_value(self, schema: Dict[str, JsonValue], instance: JsonValue, pointer: str, out: List[str]) -> None:
        enum = schema.get("enum")
        if isinstance(enum, list) and not any(self._same(instance, item) for item in enum):
            out.append(f"{pointer}: {instance!r} is not one of {enum!r}.")
        if "const" in schema and not self._same(instance, schema["const"]):
            out.append(f"{pointer}: {instance!r} is not the constant {schema['const']!r}.")
        pattern = schema.get("pattern")
        if isinstance(pattern, str) and isinstance(instance, str) and not re.search(pattern, instance):
            out.append(f"{pointer}: {instance!r} does not match the pattern {pattern!r}.")
        length = schema.get("minLength")
        if isinstance(length, int) and isinstance(instance, str) and len(instance) < length:
            out.append(f"{pointer}: the string is shorter than {length} characters.")
        low = schema.get("minimum")
        if (
            isinstance(low, (int, float))
            and isinstance(instance, (int, float))
            and not isinstance(instance, bool)
            and instance < low
        ):
            out.append(f"{pointer}: {instance!r} is below the minimum {low!r}.")

    def _check_array(self, schema: Dict[str, JsonValue], instance: JsonValue, pointer: str, out: List[str]) -> None:
        if not isinstance(instance, list):
            return
        low = schema.get("minItems")
        high = schema.get("maxItems")
        if isinstance(low, int) and len(instance) < low:
            out.append(f"{pointer}: the array holds fewer than {low} items.")
        if isinstance(high, int) and len(instance) > high:
            out.append(f"{pointer}: the array holds more than {high} items.")
        if schema.get("uniqueItems") is True:
            for index, item in enumerate(instance):
                if any(self._same(item, other) for other in instance[:index]):
                    out.append(f"{pointer}/{index}: the item {item!r} is repeated.")
        items = schema.get("items")
        if isinstance(items, dict):
            for index, item in enumerate(instance):
                self._check(items, item, f"{pointer}/{index}", out)

    def _check_object(self, schema: Dict[str, JsonValue], instance: JsonValue, pointer: str, out: List[str]) -> None:
        if not isinstance(instance, dict):
            return
        required = schema.get("required")
        for key in required if isinstance(required, list) else []:
            if key not in instance:
                out.append(f"{pointer}: missing required key {key!r}.")
        properties = schema.get("properties")
        known = properties if isinstance(properties, dict) else {}
        for key, sub in known.items():
            if key in instance:
                self._check(sub, instance[key], f"{pointer}/{key}", out)
        names = schema.get("propertyNames")
        extra = schema.get("additionalProperties")
        for key, value in instance.items():
            if isinstance(names, dict):
                self._check(names, key, f"{pointer}/{key}", out)
            if key in known:
                continue
            if extra is False:
                out.append(f"{pointer}/{key}: unknown key {key!r}.")
            elif isinstance(extra, dict):
                self._check(extra, value, f"{pointer}/{key}", out)

    def _check_combined(self, schema: Dict[str, JsonValue], instance: JsonValue, pointer: str, out: List[str]) -> None:
        all_of = schema.get("allOf")
        for sub in all_of if isinstance(all_of, list) else []:
            self._check(sub, instance, pointer, out)
        any_of = schema.get("anyOf")
        if isinstance(any_of, list) and not any(not self._problems_of(sub, instance, pointer) for sub in any_of):
            out.append(f"{pointer}: matches none of the alternatives.")
        negated = schema.get("not")
        if negated is not None and not self._problems_of(negated, instance, pointer):
            out.append(f"{pointer}: matches a schema it must not match.")
        condition = schema.get("if")
        then = schema.get("then")
        if condition is not None and then is not None and not self._problems_of(condition, instance, pointer):
            inner = self._problems_of(then, instance, pointer)
            if inner:
                out.append(f"{pointer}: does not satisfy the 'then' schema ({' '.join(inner)})")

    def _problems_of(self, schema: JsonValue, instance: JsonValue, pointer: str) -> List[str]:
        found: List[str] = []
        self._check(schema, instance, pointer, found)
        return found

    def _check(self, schema: JsonValue, instance: JsonValue, pointer: str, out: List[str]) -> None:
        if schema is True or schema is None:
            return
        if schema is False:
            out.append(f"{pointer}: no value is allowed here.")
            return
        if not isinstance(schema, dict):
            return
        reference = schema.get("$ref")
        if isinstance(reference, str):
            self._check(self._resolve(reference), instance, pointer, out)
        if "type" in schema:
            self._check_type(schema, instance, pointer, out)
        self._check_value(schema, instance, pointer, out)
        self._check_array(schema, instance, pointer, out)
        self._check_object(schema, instance, pointer, out)
        self._check_combined(schema, instance, pointer, out)

    def unsupported(self) -> List[str]:
        """Return the JSON pointers of the keywords of the schema that are outside ``KEYWORDS``."""
        found: List[str] = []
        self._walk(self.schema, "", found)
        return found

    def problems(self, instance: JsonValue) -> List[str]:
        """Return one ``<JSON pointer>: <what is wrong>`` per problem of the instance, empty when it is valid."""
        found: List[str] = []
        self._check(self.schema, instance, "", found)
        return found
