from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.exception import SERegistryError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind


class HookToolLookup:
    """Find the hook mapping of an AI coding tool through the registry.

    Attributes:
        DEFAULT_TOOL (ClassVar[str]): The tool whose mapping stands in for an unknown one.
        ALIASES (ClassVar[Dict[str, str]]): The older names of the tools.
        registry (Registry): The registry the adapters are found in.
        logger (Logger): The logger of the lookup.

    Notes:
        - **A hook never fails on a missing tool** (BR-F7-03): an unknown tool gets Claude Code's mapping.
    """

    DEFAULT_TOOL: ClassVar[str] = "claude-code"
    ALIASES: ClassVar[Dict[str, str]] = {"claude": "claude-code"}

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the lookup.

        Args:
            registry (Optional[Registry]): The registry, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.registry = registry if registry else Registry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, tool_id: str) -> Optional[HookMapping]:
        """Find the hook mapping of a tool.

        Args:
            tool_id (str): The id of the tool, or an older name of it.

        Returns:
            Optional[HookMapping]: The mapping, ``None`` for an unknown tool or one with no mapping.
        """
        name = self.ALIASES.get(tool_id, tool_id)
        if name not in self.registry.names(RegistryKind.AI_TOOL):
            self.logger.debug("The tool %r has no adapter.", name)
            return None
        try:
            adapter = self.registry.get(RegistryKind.AI_TOOL, name)()
        except SERegistryError as error:
            self.logger.warning("The tool %r has no adapter (%s).", name, type(error).__name__)
            return None
        if not isinstance(adapter, AiToolAdapter):
            self.logger.warning("The adapter of the tool %r is no AI tool adapter.", name)
            return None
        mapping = adapter.hook_mapping()
        if mapping is None:
            self.logger.debug("The tool %s has no hook mapping.", name)
        return mapping

    def mapping(self, tool_id: str) -> HookMapping:
        """Give the hook mapping of a tool, Claude Code's when the tool has none.

        Args:
            tool_id (str): The id of the tool.

        Returns:
            HookMapping: The mapping of the tool, or of ``DEFAULT_TOOL``.

        Raises:
            SERegistryError: If even the default tool has no mapping.
        """
        found = self.find(tool_id)
        if found is not None:
            return found
        self.logger.warning("The tool %r has no hooks, so the mapping of %s is used.", tool_id, self.DEFAULT_TOOL)
        fallback = self.find(self.DEFAULT_TOOL)
        if fallback is None:
            self.logger.error("The default tool %s has no hook mapping.", self.DEFAULT_TOOL)
            raise SERegistryError(
                f"The default tool {self.DEFAULT_TOOL} has no hook mapping.",
                "Install the adapter of the default tool.",
            )
        return fallback
