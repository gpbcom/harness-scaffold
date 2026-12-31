from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentKindError,
    SEAgentNotDone,
    SEAgentRunError,
)
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.spec.mockup.drawing.drawing import MockupDrawing
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.mockup.exception import SESpecMockupAgentFailed


class MockupGeneration:
    """The call through which one agent draws the mock-up of a screen state.

    Attributes:
        ANSWER_KEY (ClassVar[str]): The key of the structured answer that holds the HTML.
        TEMPLATE (ClassVar[str]): The brief template, below ``conf/templates``.
        EVERY_PERSONA (ClassVar[str]): The persona text of a mock-up that has no persona.
        ANSWER_PLACEHOLDER (ClassVar[str]): The placeholder of the answer key in the template.
        KIND (ClassVar[AgentKind]): The kind of agent asked, which only reads.
        ACTION (ClassVar[str]): The action of a failed call.
        root (Path): The project root.
        config (HarnessConfig): The validated ``harness.yaml``.
        routing (Optional[AgentRouting]): The routing of the call, built from the configuration when ``None``.
        journal (Optional[CallJournal]): The journal of the call, the project's when ``None``.
        logger (Logger): The logger of the class.

    Notes:
        - **The brief, the prompt and the HTML are never logged**, only the task.
        - The agent works in a throwaway worktree of the project, and the engine writes the file, never the agent.
        - The renderer only knows kebab-case names, so the template's ``{{answer_key}}`` is replaced here.
    """

    ANSWER_KEY: ClassVar[str] = "html"
    TEMPLATE: ClassVar[str] = "spec/mockup/brief.md"
    EVERY_PERSONA: ClassVar[str] = "every persona of the row"
    ANSWER_PLACEHOLDER: ClassVar[str] = "{{answer_key}}"
    KIND: ClassVar[AgentKind] = AgentKind.MOCKUP_DRAWER
    ACTION: ClassVar[str] = "Run the command again, and check the AI tool."

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        routing: Optional[AgentRouting] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the generation.

        Args:
            root (Path): The project root.
            config (HarnessConfig): The validated ``harness.yaml``.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the calls, the project's when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.config = config
        self.routing = routing
        self.journal = journal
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

    async def _drawing(self, task_id: str, brief: str) -> MockupDrawing:
        """Ask one drawer, and read its typed answer.

        Args:
            task_id (str): The task of the call.
            brief (str): The filled brief.

        Returns:
            MockupDrawing: The validated answer.

        Raises:
            SESpecMockupAgentFailed: When the call ends with no answer.
            SEAgentRunError: When the run fails or its answer is refused.
            SEAgentKindError: When the kind of the drawer cannot be read.
            SERoutingError: When the drawer has no AI tool.
            SEScratchError: When the throwaway worktree fails, or the drawer wrote in it.
        """
        call = OneShotAgentFactory(
            self.KIND,
            task_id,
            brief,
            MockupDrawing,
            self.config,
            self.root,
            routing=self.routing,
            journal=self.journal,
        ).create()
        await call.execute()
        if call.answer is None:
            self.logger.error("The call of %s ended with no answer.", task_id)
            raise SESpecMockupAgentFailed(f"The agent of {task_id} failed.", self.ACTION)
        self.logger.debug("The agent of %s answered.", task_id)
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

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

    async def generate(self, mockup: Mockup, brief: str) -> str:
        """Ask one read-only agent for the HTML of a mock-up.

        Args:
            mockup (Mockup): The mock-up to draw.
            brief (str): The filled brief.

        Returns:
            str: The HTML of the typed answer.

        Raises:
            SESpecMockupAgentFailed: When the call fails, does not finish or answers no HTML.
        """
        task_id = self._task_id(mockup)
        refused = AsyncCallGuard(
            SESpecMockupAgentFailed,
            cause=f"The agent of {task_id} answered no HTML.",
            action=self.ACTION,
            mapped=(SEAgentAnswerInvalid,),
        )
        unfinished = AsyncCallGuard(
            SESpecMockupAgentFailed,
            cause=f"The agent of {task_id} did not finish.",
            action=self.ACTION,
            mapped=(SEAgentNotDone,),
        )
        failed = AsyncCallGuard(
            SESpecMockupAgentFailed,
            cause=f"The agent of {task_id} failed.",
            action=self.ACTION,
            mapped=(SEAgentRunError, SEAgentKindError, SERoutingError, SEScratchError),
        )
        drawing = await failed(unfinished(refused(self._drawing)))(task_id, brief)
        self.logger.info("The agent of %s is done.", task_id)
        return drawing.html
