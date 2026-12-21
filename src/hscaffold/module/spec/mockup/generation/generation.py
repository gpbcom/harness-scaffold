from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentOutputUnreadable,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.mockup.exception import SESpecMockupAgentFailed


class MockupGeneration:
    """The call through which one agent draws the mock-up of a screen state.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time one agent run may take, in seconds.
        ANSWER_KEY (ClassVar[str]): The key of the structured answer that holds the HTML.
        TEMPLATE (ClassVar[str]): The brief template, below ``conf/templates``.
        EVERY_PERSONA (ClassVar[str]): The persona text of a mock-up that has no persona.
        ANSWER_PLACEHOLDER (ClassVar[str]): The placeholder of the answer key in the template.
        root (Path): The project root the agent works in.
        adapter (Optional[AiToolAdapter]): The adapter to use, or ``None`` to load the first configured tool.
        lookup (AdapterLookup): The loader of the adapters.
        logger (Logger): The logger of the class.

    Notes:
        - **The brief, the prompt and the HTML are never logged**, only the task, the adapter and the status.
        - The engine writes the file, never the agent.
        - The renderer only knows kebab-case names, so the template's ``{{answer_key}}`` is replaced here.
    """

    TIMEOUT_S: ClassVar[int] = 1800
    ANSWER_KEY: ClassVar[str] = "html"
    TEMPLATE: ClassVar[str] = "spec/mockup/brief.md"
    EVERY_PERSONA: ClassVar[str] = "every persona of the row"
    ANSWER_PLACEHOLDER: ClassVar[str] = "{{answer_key}}"

    def __init__(
        self,
        root: Path,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the generation.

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
    # Internal Helpers Methods #
    ############################

    def _task_id(self, mockup: Mockup) -> str:
        """Name the agent task of a mock-up.

        Args:
            mockup (Mockup): The mock-up to draw.

        Returns:
            str: The lower-case task ID.
        """
        parts = [mockup.screen, mockup.state, mockup.device]
        if mockup.persona:
            parts.append(mockup.persona)
        task_id = ("mockup-" + "-".join(parts)).lower()
        self.logger.debug("Named the task %s.", task_id)
        return task_id

    def _relative(self, source: Path) -> str:
        """Write a source path relative to the root when it lies below it.

        Args:
            source (Path): The source file.

        Returns:
            str: The path with forward slashes.
        """
        try:
            return source.relative_to(self.root).as_posix()
        except ValueError:
            return source.as_posix()

    ############################
    # Publicly Exposed Methods #
    ############################

    def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]:
        """Pick the AI coding tool of the project.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Optional[AiToolAdapter]: The adapter given, else the first configured one, else ``None``.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        if not adapters:
            self.logger.debug("The configuration lists no AI tool.")
            return None
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

    def brief(self, mockup: Mockup, state: ScreenState, sources: Sequence[Path], language: str) -> str:
        """Fill the brief template of one mock-up.

        Args:
            mockup (Mockup): The mock-up to draw.
            state (ScreenState): The screen state it shows.
            sources (Sequence[Path]): The files the agent reads.
            language (str): The language of the labels and data when the persona has none.

        Returns:
            str: The brief.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
        """
        listed: List[str] = [self._relative(source) for source in sources]
        values: Dict[str, str] = {
            "screen": mockup.screen,
            "state": state.state,
            "device": mockup.device,
            "persona": mockup.persona if mockup.persona else self.EVERY_PERSONA,
            "interface": mockup.interface,
            "language": language,
            "sources": "\n".join(listed),
            "path": mockup.path,
            "answer-key": self.ANSWER_KEY,
        }
        template = AppConfigFile().templates() / self.TEMPLATE
        self.logger.debug("Filled the brief of %s.", mockup.screen)
        filled = TemplateRenderer().fill(template, values)
        return filled.replace(self.ANSWER_PLACEHOLDER, self.ANSWER_KEY)

    async def generate(self, adapter: AiToolAdapter, mockup: Mockup, brief: str) -> str:
        """Run one read-only agent and return the HTML it answers.

        Args:
            adapter (AiToolAdapter): The AI tool to run.
            mockup (Mockup): The mock-up to draw.
            brief (str): The filled brief.

        Returns:
            str: The HTML of the structured answer.

        Raises:
            SESpecMockupAgentFailed: When the run fails or answers no HTML.
        """
        task_id = self._task_id(mockup)
        builder = AgentRunRequestBuilder()
        request = builder.build(task_id, AgentKind.FRONTEND_IMPLEMENTER, brief, str(self.root), self.TIMEOUT_S)
        request = request.model_copy(update={"tools": list(builder.READ_ONLY_TOOLS)})
        self.logger.debug("Asking the agent of %s through %s.", task_id, adapter.ID)
        run = AgentRunFactory(adapter, request).create()
        try:
            await run.execute()
        except (SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable) as error:
            self.logger.error("The agent of %s failed: %s.", task_id, type(error).__name__)
            raise SESpecMockupAgentFailed(
                f"The agent of {task_id} failed.",
                "Run the command again, and check the AI tool.",
            ) from error
        result = run.result
        if result is None or result.status != AgentStatus.DONE:
            status = result.status.value if result is not None else "none"
            self.logger.error("The agent of %s through %s ended with status %s.", task_id, adapter.ID, status)
            raise SESpecMockupAgentFailed(
                f"The agent of {task_id} did not finish.",
                "Run the command again, and check the AI tool.",
            )
        answer = result.output.result
        html = answer.get(self.ANSWER_KEY) if answer is not None else None
        if not isinstance(html, str) or not html.strip():
            self.logger.error("The agent of %s through %s answered no HTML.", task_id, adapter.ID)
            raise SESpecMockupAgentFailed(
                f"The agent of {task_id} answered no HTML.",
                "Run the command again, and check the AI tool.",
            )
        self.logger.info("The agent of %s through %s is done.", task_id, adapter.ID)
        return html
