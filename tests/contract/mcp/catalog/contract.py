from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, FrozenSet, List, Type

# Third-party imports
from pydantic import BaseModel, JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.model.module.board.watch.table.table import WatchTable
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.model.module.mcp.progress.progress import TicketProgress


class McpCatalogContract:
    """The checks of the ``mcp`` catalogue: every tool only reads (REQ-T06-24, REQ-T08-04).

    Attributes:
        FORBIDDEN_WORDS (ClassVar[FrozenSet[str]]): The words of a writing or person-only action a tool name may not
            hold.
        OUTPUT_MODELS (ClassVar[Dict[str, Type[BaseModel]]]): The output models a tool may answer with, by name.
    """

    FORBIDDEN_WORDS: ClassVar[FrozenSet[str]] = frozenset(
        {
            "approve",
            "push",
            "merge",
            "release",
            "claim",
            "move",
            "start",
            "run",
            "babysit",
            "post",
            "comment",
            "credential",
            "credentials",
            "set",
            "write",
            "create",
            "delete",
            "publish",
            "prune",
            "sync",
            "fix",
        }
    )
    OUTPUT_MODELS: ClassVar[Dict[str, Type[BaseModel]]] = {
        "BoardScreen": BoardScreen,
        "BoardTicketLine": BoardTicketLine,
        "TicketProgress": TicketProgress,
        "Diagnostic": Diagnostic,
        "WatchTable": WatchTable,
    }

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusal(self, section: Dict[str, JsonValue]) -> List[str]:
        try:
            McpCatalog.model_validate(section)
        except (SEInvalidModelException, ValidationError) as error:
            return [f"McpCatalog refuses it with {type(error).__name__}."]
        return []

    def _matches(self, schema: JsonValue, node: JsonValue, parts: List[str]) -> bool:
        if not isinstance(node, dict):
            return False
        reference = node.get("$ref")
        if isinstance(reference, str) and isinstance(schema, dict):
            definitions = schema.get("$defs")
            target = definitions.get(reference.split("/")[-1]) if isinstance(definitions, dict) else None
            return self._matches(schema, target, parts)
        if not parts:
            return True
        for keyword in ("anyOf", "allOf", "oneOf"):
            branches = node.get(keyword)
            if isinstance(branches, list) and any(self._matches(schema, branch, parts) for branch in branches):
                return True
        head, rest = parts[0], parts[1:]
        if head == "*":
            return any(self._matches(schema, node.get(key), rest) for key in ("items", "additionalProperties"))
        properties = node.get("properties")
        return isinstance(properties, dict) and head in properties and self._matches(schema, properties[head], rest)

    def _problems(self, entry: JsonValue) -> List[str]:
        if not isinstance(entry, dict):
            return ["it is no mapping."]
        problems = self._refusal({"tools": [entry]})
        name = entry.get("name")
        words = set(re.split(r"[-_]", name)) if isinstance(name, str) else set()
        forbidden = sorted(words & self.FORBIDDEN_WORDS)
        if forbidden:
            problems.append(f"its name holds the writing words {', '.join(forbidden)}.")
        operation = entry.get("operation")
        if operation not in [member.value for member in McpOperation]:
            problems.append(f"its operation {operation!r} is no McpOperation value.")
        output = entry.get("output-model")
        if not isinstance(output, str) or output not in self.OUTPUT_MODELS:
            problems.append(f"its output-model {output!r} is none of the output models.")
            return problems
        schema = self.OUTPUT_MODELS[output].model_json_schema(by_alias=True)
        untrusted = entry.get("untrusted")
        for path in untrusted if isinstance(untrusted, list) else []:
            if not isinstance(path, str) or not self._matches(schema, schema, path.split(".")):
                problems.append(f"its untrusted path {path!r} matches no field of {output}.")
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def failures(self, section: Dict[str, JsonValue]) -> List[str]:
        """Give one message per failing entry of the section, each naming the entry.

        Args:
            section (Dict[str, JsonValue]): The ``mcp`` section of ``app.yaml``.

        Returns:
            List[str]: The messages, empty for a catalogue of read-only tools.
        """
        tools = section.get("tools")
        entries = tools if isinstance(tools, list) else []
        names = [entry.get("name") if isinstance(entry, dict) else None for entry in entries]
        messages: List[str] = []
        for index, entry in enumerate(entries):
            name = names[index]
            label = name if isinstance(name, str) else f"tools[{index}]"
            problems = self._problems(entry)
            if isinstance(name, str) and names.index(name) != index:
                problems.append("its name is listed twice.")
            if problems:
                messages.append(f"Tool {label!r}: {' '.join(problems)}")
        if not messages:
            messages = [f"Section mcp: {problem}" for problem in self._refusal(section)]
        return messages
