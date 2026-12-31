from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class PlannerAnswer:
    """The schema of the planner's structured answer, and the engine's check of it (UC-F5-02, D34, D47).

    Attributes:
        TASK_ID_PATTERN (str): The regular expression a task id matches: ``K`` and two or more digits.
        WORKERS (Tuple[str, ...]): The agents a task may name.
        NOT_BLANK (str): The regular expression of a string that holds a character other than a space.
        SCHEMA (JsonTypes.Object): The schema of the answer, of dicts and lists only.
        logger (Logger): Logger instance.

    Notes:
        - An empty field is refused, except ``interface`` and ``changes``, because a task that creates no
          module pins none and most tasks change no name their callers must follow.
        - The checker reads the keywords ``type``, ``required``, ``properties``, ``items``, ``minLength``, ``minItems``,
          ``pattern`` (with ``re.search`` semantics) and ``enum``, and needs no JSON schema package.
        - **The schema of the workflow ``ticket-plan.js`` must equal ``SCHEMA``**: a test compares them.
    """

    TASK_ID_PATTERN: ClassVar[str] = "^K\\d{2,}$"
    WORKERS: ClassVar[Tuple[str, ...]] = ("test-writer", "implementer", "frontend-implementer", "doc-writer")
    NOT_BLANK: ClassVar[str] = "\\S"
    SCHEMA: ClassVar[JsonTypes.Object] = {
        "type": "object",
        "properties": {
            "summary": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
            "tasks": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string", "pattern": TASK_ID_PATTERN},
                        "title": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
                        "agent": {
                            "type": "string",
                            "enum": ["test-writer", "implementer", "frontend-implementer", "doc-writer"],
                        },
                        "depends_on": {"type": "array", "items": {"type": "string", "pattern": TASK_ID_PATTERN}},
                        "files": {
                            "type": "array",
                            "minItems": 1,
                            "items": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
                        },
                        "brief": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
                        "done_when": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
                        "interface": {"type": "string"},
                        "changes": {"type": "array", "items": {"type": "string", "minLength": 1, "pattern": NOT_BLANK}},
                    },
                    "required": [
                        "id",
                        "title",
                        "agent",
                        "depends_on",
                        "files",
                        "brief",
                        "done_when",
                        "interface",
                        "changes",
                    ],
                },
            },
            "assumptions": {
                "type": "array",
                "items": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
            },
        },
        "required": ["summary", "tasks", "assumptions"],
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check of the planner's answer.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _type_name(self, value: JsonTypes.Value) -> str:
        """Return the JSON type name of a value.

        Args:
            value (JsonTypes.Value): The value.

        Returns:
            str: ``object``, ``array``, ``string``, ``boolean``, ``number`` or ``null``.
        """
        if isinstance(value, dict):
            return "object"
        if isinstance(value, list):
            return "array"
        if isinstance(value, str):
            return "string"
        if isinstance(value, bool):
            return "boolean"
        if isinstance(value, (int, float)):
            return "number"
        return "null"

    def _check_string(self, schema: JsonTypes.Object, value: str, path: str, found: List[str]) -> None:
        """Check a string against its length, pattern and enumeration.

        Args:
            schema (JsonTypes.Object): The schema of the string.
            value (str): The string.
            path (str): Its path in the answer.
            found (List[str]): The problems found so far, added to.
        """
        min_length = schema.get("minLength")
        if isinstance(min_length, int) and len(value) < min_length:
            found.append(f"{path}: Must not be empty.")
        pattern = schema.get("pattern")
        if isinstance(pattern, str) and not re.search(pattern, value):
            found.append(f"{path}: Must match the pattern {pattern!r}.")
        allowed = schema.get("enum")
        if isinstance(allowed, list) and value not in allowed:
            found.append(f"{path}: Must be one of {', '.join(str(item) for item in allowed)}.")

    def _check_object(
        self, schema: JsonTypes.Object, value: Dict[str, JsonTypes.Value], path: str, found: List[str]
    ) -> None:
        """Check an object against its required keys and its properties.

        Args:
            schema (JsonTypes.Object): The schema of the object.
            value (Dict[str, JsonTypes.Value]): The object.
            path (str): Its path in the answer.
            found (List[str]): The problems found so far, added to.
        """
        prefix = f"{path}." if path else ""
        required = schema.get("required")
        if isinstance(required, list):
            for key in required:
                if key not in value:
                    found.append(f"{prefix}{key}: Is required.")
        properties = schema.get("properties")
        if isinstance(properties, dict):
            for key, sub_schema in properties.items():
                if key in value and isinstance(sub_schema, dict):
                    self._check(sub_schema, value[key], f"{prefix}{key}", found)

    def _check_array(self, schema: JsonTypes.Object, value: List[JsonTypes.Value], path: str, found: List[str]) -> None:
        """Check an array against its length and its items.

        Args:
            schema (JsonTypes.Object): The schema of the array.
            value (List[JsonTypes.Value]): The array.
            path (str): Its path in the answer.
            found (List[str]): The problems found so far, added to.
        """
        min_items = schema.get("minItems")
        if isinstance(min_items, int) and len(value) < min_items:
            found.append(f"{path}: Must hold at least {min_items} item(s).")
        items = schema.get("items")
        if isinstance(items, dict):
            for index, item in enumerate(value):
                self._check(items, item, f"{path}[{index}]", found)

    def _check(self, schema: JsonTypes.Object, value: JsonTypes.Value, path: str, found: List[str]) -> None:
        """Check a value against a schema, then what is below it.

        Args:
            schema (JsonTypes.Object): The schema of the value.
            value (JsonTypes.Value): The value.
            path (str): Its path in the answer.
            found (List[str]): The problems found so far, added to.
        """
        expected = schema.get("type")
        actual = self._type_name(value)
        if isinstance(expected, str) and expected != actual:
            found.append(f"{path}: Must be of type {expected}, not {actual}.")
            return
        if isinstance(value, str):
            self._check_string(schema, value, path, found)
        elif isinstance(value, dict):
            self._check_object(schema, value, path, found)
        elif isinstance(value, list):
            self._check_array(schema, value, path, found)

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, answer: JsonTypes.Value) -> List[str]:
        """List the faults of the planner's answer.

        Args:
            answer (JsonTypes.Value): The answer, as parsed from JSON.

        Returns:
            List[str]: One ``<path>: <why>`` sentence per fault, empty when the answer is valid.

        Notes:
            - The path of a fault is ``summary``, ``tasks[1].brief``, ``tasks[0].files[2]`` and so on.
            - An answer that is not an object has the path ``answer``.
        """
        found: List[str] = []
        if not isinstance(answer, dict):
            found.append(f"answer: Must be an object, not {self._type_name(answer)}.")
        else:
            self._check(self.SCHEMA, answer, "", found)
        if found:
            self.logger.warning("The planner's answer has %d problem(s).", len(found))
        else:
            self.logger.debug("The planner's answer is valid.")
        return found
