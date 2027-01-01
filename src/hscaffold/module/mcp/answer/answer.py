from __future__ import annotations

# Standard library imports
from copy import deepcopy
from logging import Logger, getLogger
from typing import List, Optional, Type, TypeVar, Union

# Third-party imports
from pydantic import BaseModel, JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.module.mcp.answer.answer import McpAnswer
from hscaffold.model.module.mcp.answer.text.text import McpUntrustedText
from hscaffold.model.module.mcp.catalog.entry.entry import McpToolEntry
from hscaffold.module.mcp.exception import SEMcpAnswerUnrestorable

BaseModelT = TypeVar("BaseModelT", bound=BaseModel)


class McpAnswerBuilder:
    """Build the answer of a tool, with the text from outside the engine set apart and secrets masked.

    Attributes:
        mask (SecretMask): The mask of the registered secrets.
        logger (Logger): The logger of the builder.

    Notes:
        - **Only paths and counts are logged,** never a text of an answer.
    """

    def __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            mask (Optional[SecretMask]): The mask of the secrets, or ``None`` for a new one.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.mask = mask if mask else SecretMask()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _keys(self, node: JsonValue, segment: str) -> List[Union[str, int]]:
        """Give the keys of a node that one segment of a path names.

        Args:
            node (JsonValue): The node of the answer.
            segment (str): A key, a list index or ``*`` for every item of a list.

        Returns:
            List[Union[str, int]]: The keys, none when the node does not hold the segment.

        Notes:
            - Runs for every event: its outcome is logged in ``build`` and ``restore``.
        """
        if isinstance(node, dict):
            return [segment] if segment in node else []
        if not isinstance(node, list):
            return []
        if segment == "*":
            return list(range(len(node)))
        return [index for index in range(len(node)) if str(index) == segment]

    def _child(self, node: JsonValue, key: Union[str, int]) -> JsonValue:
        """Give the value of a node under one of its keys.

        Args:
            node (JsonValue): A dictionary or a list.
            key (Union[str, int]): A key that ``_keys`` gave for the node.

        Returns:
            JsonValue: The value, or ``None`` for a node that is no dictionary and no list.

        Notes:
            - Runs for every event: its outcome is logged in ``build`` and ``restore``.
        """
        if isinstance(node, dict):
            return node[str(key)]
        if isinstance(node, list):
            return node[int(key)]
        return None

    def _set(self, node: JsonValue, key: Union[str, int], value: JsonValue) -> None:
        """Replace the value of a node under one of its keys.

        Args:
            node (JsonValue): A dictionary or a list, changed in place.
            key (Union[str, int]): A key that ``_keys`` gave for the node.
            value (JsonValue): The new value.

        Notes:
            - Runs for every event: its outcome is logged in ``build`` and ``restore``.
        """
        if isinstance(node, dict):
            node[str(key)] = value
        elif isinstance(node, list):
            node[int(key)] = value

    def _move(self, node: JsonValue, segments: List[str], trail: List[str], untrusted: List[McpUntrustedText]) -> None:
        """Move every non-empty string at a path out of a node, leaving ``None`` in its place.

        Args:
            node (JsonValue): The node of the answer, changed in place.
            segments (List[str]): The segments of the path still to follow.
            trail (List[str]): The concrete segments followed so far.
            untrusted (List[McpUntrustedText]): The moved texts, masked, appended to.

        Notes:
            - Runs for every event: its outcome is logged in ``build``.
        """
        for key in self._keys(node, segments[0]):
            path = [*trail, str(key)]
            value = self._child(node, key)
            if len(segments) > 1:
                self._move(value, segments[1:], path, untrusted)
            elif isinstance(value, str) and value:
                untrusted.append(McpUntrustedText(path=".".join(path), text=self.mask.mask(value)))
                self._set(node, key, None)

    def _masked(self, node: JsonValue) -> JsonValue:
        """Mask every string of a node, the keys of its dictionaries included.

        Args:
            node (JsonValue): The node to mask.

        Returns:
            JsonValue: A masked copy of the node.

        Notes:
            - Runs for every event: its outcome is logged in ``build``.
        """
        if isinstance(node, str):
            return self.mask.mask(node)
        if isinstance(node, list):
            return [self._masked(item) for item in node]
        if isinstance(node, dict):
            return {self.mask.mask(key): self._masked(value) for key, value in node.items()}
        return node

    def _unrestorable(self, tool: str, problem: str) -> SEMcpAnswerUnrestorable:
        """Build the refusal of an answer that cannot be restored.

        Args:
            tool (str): The name of the tool of the answer.
            problem (str): What stops the answer being restored, holding no text of the answer.

        Returns:
            SEMcpAnswerUnrestorable: The refusal to raise.
        """
        return SEMcpAnswerUnrestorable(
            f"Cannot restore the answer of {tool}: {problem}.",
            "Check that the answer comes from the same version of the tool as its output model.",
        )

    def _put_back(self, result: JsonValue, tool: str, untrusted: McpUntrustedText) -> None:
        """Put one untrusted text back at its path.

        Args:
            result (JsonValue): The result of the answer, changed in place.
            tool (str): The name of the tool of the answer.
            untrusted (McpUntrustedText): The text and its path.

        Raises:
            SEMcpAnswerUnrestorable: If the path does not exist in the result.
        """
        segments = untrusted.path.split(".")
        node = result
        for position, segment in enumerate(segments):
            keys = self._keys(node, segment)
            if not keys:
                self.logger.error("Cannot restore the answer of %s: no value at %s.", tool, untrusted.path)
                raise self._unrestorable(tool, f"no value at the path {untrusted.path}")
            if position < len(segments) - 1:
                node = self._child(node, keys[0])
            else:
                self._set(node, keys[0], untrusted.text)
        self.logger.debug("Put a text back at %s.", untrusted.path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(self, entry: McpToolEntry, output: BaseModel) -> McpAnswer:
        """Build the answer of a tool from its output.

        Args:
            entry (McpToolEntry): The catalogue entry of the tool.
            output (BaseModel): The output of the tool.

        Returns:
            McpAnswer: The masked result, with the untrusted texts set apart.
        """
        result = output.model_dump(mode="json", by_alias=True)
        untrusted: List[McpUntrustedText] = []
        for pattern in entry.untrusted:
            self._move(result, pattern.split("."), [], untrusted)
        masked = [JsonEntry(key=self.mask.mask(key), value=self._masked(value)) for key, value in result.items()]
        answer = McpAnswer(tool=entry.name, result=masked, untrusted=untrusted)
        self.logger.info("Built the answer of %s with %d untrusted texts.", entry.name, len(untrusted))
        return answer

    def restore(self, answer: McpAnswer, model: Type[BaseModelT]) -> BaseModelT:
        """Turn an answer back into its output model.

        Args:
            answer (McpAnswer): The answer of a tool.
            model (Type[BaseModelT]): The output model of the tool.

        Returns:
            BaseModelT: The validated output.

        Raises:
            SEMcpAnswerUnrestorable: If a path does not exist in the result or the model refuses it.
        """
        result: JsonValue = {entry.key: deepcopy(entry.value) for entry in answer.result}
        for untrusted in answer.untrusted:
            self._put_back(result, answer.tool, untrusted)
        try:
            output = model.model_validate(result)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("Cannot restore the answer of %s: %s refuses it.", answer.tool, model.__name__)
            raise self._unrestorable(answer.tool, f"{model.__name__} refuses it") from error
        self.logger.info("Restored the answer of %s as %s.", answer.tool, model.__name__)
        return output
