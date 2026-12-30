from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported


class ToolFolderSet:
    """The folders the chosen AI tools own at a scope, and their exceptions.

    Attributes:
        lookup (AdapterLookup): The lookup of the adapters.
        logger (Logger): The logger of the set.
    """

    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None:
        """Create the set of tool folders.

        Args:
            lookup (Optional[AdapterLookup]): The lookup of the adapters, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.lookup = lookup if lookup else AdapterLookup()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]:
        """List the folders the chosen tools own at a scope.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            scope (AiToolScope): The scope being worked on.

        Returns:
            List[str]: The folders, each once, in the order of the tools.
        """
        found: List[str] = []
        for adapter in self.lookup.ai_tools(config, scope, None):
            try:
                found.extend(adapter.tool_folders(scope))
            except SEAdapterScopeUnsupported:
                self.logger.debug("%s declares no tool folders at scope %s.", adapter.ID, scope.value)
        self.logger.debug("Listed the tool folders of scope %s.", scope.value)
        return list(dict.fromkeys(found))

    def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]:
        """List the exceptions of the folders of the chosen tools at a scope.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            scope (AiToolScope): The scope being worked on.

        Returns:
            List[str]: The exceptions, each once, in the order of the tools.
        """
        found: List[str] = []
        for adapter in self.lookup.ai_tools(config, scope, None):
            try:
                found.extend(adapter.folder_exceptions(scope))
            except SEAdapterScopeUnsupported:
                self.logger.debug("%s declares no folder exceptions at scope %s.", adapter.ID, scope.value)
        self.logger.debug("Listed the folder exceptions of scope %s.", scope.value)
        return list(dict.fromkeys(found))
