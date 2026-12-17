from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus
from hscaffold.module.ticket.exception import SETicketAgentAnswerInvalid, SETicketToolMissing


class TicketAgent:
    """The call through which the ticket module asks one agent for a structured answer.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time one agent run may take, in seconds.
        root (Path): The project root the agent works in.
        adapter (Optional[AiToolAdapter]): The adapter to use, or ``None`` to load the first configured tool.
        lookup (AdapterLookup): The loader of the adapters.
        logger (Logger): The logger of the class.

    Notes:
        - **The prompt and the answer are never logged or quoted**, only the ticket, the kind and the status.
    """

    TIMEOUT_S: ClassVar[int] = 1800

    def __init__(
        self,
        root: Path,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent call.

        Args:
            root (Path): The project root the agent works in.
            adapter (Optional[AiToolAdapter]): The adapter to use, the first configured tool when ``None``.
            lookup (Optional[AdapterLookup]): The loader of the adapters, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.adapter = adapter
        self.lookup = lookup if lookup else AdapterLookup()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter:
        """Find the adapter to run the agent with.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AiToolAdapter: The adapter given, else the one of the first tool of ``ai-tools``.

        Raises:
            SETicketToolMissing: When no adapter was given and the configuration lists no tool.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        if not adapters:
            self.logger.error("The configuration lists no AI tool.")
            raise SETicketToolMissing(
                "The configuration lists no AI tool.",
                "Add an AI tool to ai-tools in harness.yaml.",
            )
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

    async def ask(
        self,
        config: HarnessConfig,
        kind: AgentKind,
        ticket_id: str,
        template: Path,
        values: Dict[str, str],
    ) -> Dict[str, JsonValue]:
        """Fill a template and run one agent of a kind on it.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            kind (AgentKind): The kind of the agent.
            ticket_id (str): The ticket the agent works for.
            template (Path): The prompt template, with ``{{name}}`` placeholders.
            values (Dict[str, str]): The value of each placeholder.

        Returns:
            Dict[str, JsonValue]: The structured answer of the agent.

        Raises:
            SETicketAgentAnswerInvalid: When the run is not done or the answer is no JSON object.
            SETemplateVariableMissing: When a placeholder has no value.
            SETicketToolMissing: When there is no adapter to run with.
        """
        prompt = TemplateRenderer().fill(template, values)
        adapter = self.adapter_for(config)
        builder = AgentRunRequestBuilder()
        request = builder.build(ticket_id, kind, prompt, str(self.root), self.TIMEOUT_S)
        request = request.model_copy(update={"tools": list(builder.READ_ONLY_TOOLS)})
        self.logger.debug("Asking the %s agent of %s.", kind.value, ticket_id)
        run = AgentRunFactory(adapter, request).create()
        await run.execute()
        result = run.result
        if result is None or result.status != AgentStatus.DONE or result.output.result is None:
            status = result.status.value if result is not None else "none"
            self.logger.error("The %s agent of %s gave no usable answer, status %s.", kind.value, ticket_id, status)
            raise SETicketAgentAnswerInvalid(
                f"The {kind.value} agent of {ticket_id} gave no usable answer.",
                "Run the command again, and check the AI tool.",
            )
        self.logger.info("The %s agent of %s is done.", kind.value, ticket_id)
        return result.output.result
