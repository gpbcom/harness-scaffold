from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.routing.exception import (
    SERoutingToolMissingError,
    SERoutingToolUnavailableError,
)
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.routing.route.route import AgentRoute
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class AgentRouting:
    """Maps each agent kind of a run to one tool of ``ai-tools`` through ``orchestrator.routing``.

    Attributes:
        config (HarnessConfig): The validated ``harness.yaml``.
        adapters (Optional[Dict[str, AiToolAdapter]]): The adapter of each tool name, ``None`` until loaded.
        lookup (AdapterLookup): The lookup that loads the adapters.
        logger (Logger): Logger of the routing.

    Notes:
        - A kind that ``orchestrator.routing`` does not name runs on the first tool of ``ai-tools``.
        - **The routing changes no configuration, pack or request**, so it never changes a control (BR-F5-12).
    """

    def __init__(
        self,
        config: HarnessConfig,
        adapters: Optional[Mapping[str, AiToolAdapter]] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the routing of one configuration.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapters (Optional[Mapping[str, AiToolAdapter]]): The adapter of each tool name of ``ai-tools``, loaded on
                first use when ``None``.
            lookup (Optional[AdapterLookup]): The lookup that loads the adapters, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.config = config
        self.adapters: Optional[Dict[str, AiToolAdapter]] = None if adapters is None else dict(adapters)
        self.lookup = lookup if lookup else AdapterLookup()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _adapter(self, tool: str) -> AiToolAdapter:
        """Find the adapter of a tool, loading the adapters on first use.

        Args:
            tool (str): The name of the tool.

        Returns:
            AiToolAdapter: The adapter of the tool.

        Raises:
            SERoutingToolMissingError: When the tool has no adapter.
        """
        if self.adapters is None:
            found = self.lookup.ai_tools(self.config, AiToolScope.PROJECT, AiToolScope.PROJECT)
            self.adapters = {adapter.ID: adapter for adapter in found}
            self.logger.debug("Loaded the adapters of %d tools.", len(self.adapters))
        if tool not in self.adapters:
            self.logger.error("The tool %s has no adapter.", tool)
            raise SERoutingToolMissingError(
                f"The tool {tool} has no adapter.",
                f"List {tool} in ai-tools, or route its agent kinds to another tool in orchestrator.routing.",
            )
        return self.adapters[tool]

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_routed(self) -> bool:
        """Say whether the configuration routes any agent kind.

        Returns:
            bool: ``True`` when ``orchestrator.routing`` is a non-empty mapping.
        """
        return bool(self.config.orchestrator and self.config.orchestrator.routing)

    def tool_names(self) -> List[str]:
        """List the tools of ``ai-tools``.

        Returns:
            List[str]: The name of each tool, in configuration order.
        """
        return [tool.id.value for tool in self.config.ai_tools]

    def default_tool(self) -> str:
        """Find the tool of the agent kinds that are not routed.

        Returns:
            str: The first tool of ``ai-tools``.

        Raises:
            SERoutingToolMissingError: When ``ai-tools`` lists no tool.
        """
        names = self.tool_names()
        if not names:
            self.logger.error("The list ai-tools holds no tool.")
            raise SERoutingToolMissingError(
                "The list ai-tools holds no tool.", "List at least one AI coding tool in ai-tools."
            )
        self.logger.debug("The default tool is %s.", names[0])
        return names[0]

    def tool_for(self, kind: AgentKind) -> str:
        """Find the tool an agent kind runs on.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            str: The tool ``orchestrator.routing`` names for the kind, else the default tool.

        Raises:
            SERoutingToolMissingError: When the kind is not routed and ``ai-tools`` lists no tool.
        """
        section = self.config.orchestrator
        routing = (section.routing or []) if section else []
        tool = next((entry.value for entry in routing if entry.key == kind.value), None)
        if tool is not None:
            self.logger.debug("The %s agent is routed to %s.", kind.value, tool)
            return tool
        return self.default_tool()

    def routes(self) -> List[AgentRoute]:
        """List the route of every agent kind.

        Returns:
            List[AgentRoute]: The route of each agent kind, in ``AgentKind`` order.

        Raises:
            SERoutingToolMissingError: When a kind is not routed and ``ai-tools`` lists no tool.
        """
        routes = [AgentRoute(kind=kind, tool=self.tool_for(kind)) for kind in AgentKind]
        self.logger.debug("Routed %d agent kinds.", len(routes))
        return routes

    def adapter_for(self, kind: AgentKind) -> AiToolAdapter:
        """Find the adapter an agent kind runs on.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            AiToolAdapter: The adapter of the kind's tool.

        Raises:
            SERoutingToolMissingError: When the kind has no tool, or its tool has no adapter.
        """
        return self._adapter(self.tool_for(kind))

    def default_adapter(self) -> AiToolAdapter:
        """Find the adapter of the default tool.

        Returns:
            AiToolAdapter: The adapter of the first tool of ``ai-tools``.

        Raises:
            SERoutingToolMissingError: When ``ai-tools`` lists no tool, or the first one has no adapter.
        """
        return self._adapter(self.default_tool())

    def provider_for(self, kind: AgentKind) -> str:
        """Find the provider whose budget the credit check keeps for an agent kind.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            str: The catalogue provider of the kind's adapter, else the adapter's id.

        Raises:
            SERoutingToolMissingError: When the kind has no tool, or its tool has no adapter.
        """
        adapter = self.adapter_for(kind)
        provider = adapter.CATALOG_PROVIDER or adapter.ID
        self.logger.debug("The %s agent draws on the provider %s.", kind.value, provider)
        return provider

    async def check_available(self, kinds: Sequence[AgentKind]) -> None:
        """Check that the tool of each agent kind is installed and runs headless.

        Args:
            kinds (Sequence[AgentKind]): The agent kinds about to run.

        Raises:
            SERoutingToolMissingError: When a kind has no tool, or its tool has no adapter.
            SERoutingToolUnavailableError: When a tool is not installed or has no headless mode.

        Notes:
            - Each distinct tool is checked once, and the error names the first kind that runs on it.
        """
        first_kinds: Dict[str, AgentKind] = {}
        for kind in kinds:
            first_kinds.setdefault(self.tool_for(kind), kind)
        for tool, kind in first_kinds.items():
            availability = await self._adapter(tool).check_available()
            if availability.installed and availability.headless:
                self.logger.debug("The tool %s is available.", tool)
                continue
            reason = "has no headless mode" if availability.installed else "is not installed"
            self.logger.error("The %s agent is routed to %s, which %s.", kind.value, tool, reason)
            raise SERoutingToolUnavailableError(
                kind.value,
                tool,
                f"The {kind.value} agent is routed to {tool}, which {reason}.",
                f"Install {tool}, or route {kind.value} to another tool of ai-tools in orchestrator.routing.",
            )
        self.logger.info("Checked the availability of %d tools.", len(first_kinds))
