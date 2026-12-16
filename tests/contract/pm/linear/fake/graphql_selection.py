from __future__ import annotations

# Standard library imports
import re
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue


class GraphqlSelection:
    """Reads the selection set of a GraphQL document and keeps only the fields it selects.

    A node of the tree is ``{"first": Optional[int], "fields": {name: node}}``.
    """

    TOKEN = re.compile(r"\.\.\.|[A-Za-z_][A-Za-z0-9_]*|\d+|[{}()]|[^\s{}()A-Za-z_\d]")

    def parse(self, document: str) -> Dict[str, JsonValue]:
        root: Dict[str, JsonValue] = {"first": None, "fields": {}}
        stack: List[Dict[str, JsonValue]] = []
        last: Optional[Dict[str, JsonValue]] = None
        depth = 0
        tokens = self.TOKEN.findall(document)
        for index, token in enumerate(tokens):
            if token == "(":
                depth += 1
            elif token == ")":
                depth -= 1
            elif depth > 0:
                if token == "first" and index + 2 < len(tokens) and last is not None:
                    value = tokens[index + 2]
                    last["first"] = int(value) if value.isdigit() else None
            elif token == "{":
                stack.append(root if not stack else (last if last is not None else root))
            elif token == "}":
                stack.pop()
            elif stack:
                last = {"first": None, "fields": {}}
                fields = stack[-1]["fields"]
                assert isinstance(fields, dict)
                fields[token] = last
        return root

    def first_at(self, tree: Dict[str, JsonValue], path: List[str]) -> Optional[int]:
        node = tree
        for name in path:
            fields = node.get("fields")
            child = fields.get(name) if isinstance(fields, dict) else None
            if not isinstance(child, dict):
                return None
            node = child
        first = node.get("first")
        return first if isinstance(first, int) else None

    def apply(self, value: JsonValue, node: Dict[str, JsonValue]) -> JsonValue:
        fields = node.get("fields")
        if not isinstance(fields, dict) or not fields:
            return value
        if isinstance(value, list):
            return [self.apply(item, node) for item in value]
        if not isinstance(value, dict):
            return value
        kept: Dict[str, JsonValue] = {}
        for name, child in fields.items():
            if name in value and isinstance(child, dict):
                kept[name] = self.apply(value[name], child)
        return kept
