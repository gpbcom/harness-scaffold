from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union


class JsonTypes:
    """The typed JSON of the harness (D577).

    Attributes:
        Value (TypeAliasType): Any JSON value: null, a boolean, a number, a string, a list or an object.
        Object (TypeAliasType): A JSON object, with string keys and JSON values.

    Notes:
        - Write ``JsonTypes.Value`` and ``JsonTypes.Object`` in place of ``Any``, ``object`` and
          ``Dict[str, object]``.
        - The aliases are class attributes, because nothing sits at module level.
    """

    type Value = Union[bool, int, float, str, List[Value], Dict[str, Value], None]
    type Object = Dict[str, JsonTypes.Value]
