from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple, Union

# First-party imports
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
from hscaffold.module.adoption.screen.spec.brief.brief import DrawingBrief
from hscaffold.module.adoption.screen.spec.exception import SEDrawingAgentFailedError, SEDrawingWriteRefusedError


class DrawingAgent:
    """The call through which one read-only agent draws the specification of one screen.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time one agent run may take, in seconds.
        IGNORED (ClassVar[Tuple[str, ...]]): The names of the files and folders whose changes are not watched.
        root (Path): The project root the agent works in.
        adapter (Optional[AiToolAdapter]): The adapter to use, or ``None`` to load the first tool of project scope.
        lookup (AdapterLookup): The loader of the adapters.
        logger (Logger): The logger of the class.

    Notes:
        - **The brief, the prompt and the answer are never logged**, only the task, the adapter and the status.
        - The engine writes the page, never the agent: a run during which a project file changed is refused.
    """

    TIMEOUT_S: ClassVar[int] = 1800
    IGNORED: ClassVar[Tuple[str, ...]] = (".git",)

    def __init__(
        self,
        root: Path,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent.

        Args:
            root (Path): The project root the agent works in.
            adapter (Optional[AiToolAdapter]): The adapter to use, the first tool of project scope when ``None``.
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

    def _snapshot(self) -> Dict[str, Tuple[int, int]]:
        """Record the size and modification time of every watched file of the project.

        Returns:
            Dict[str, Tuple[int, int]]: ``(size, mtime_ns)`` by root-relative POSIX path.

        Notes:
            - A symbolic link is recorded as itself and never followed.
        """
        files: Dict[str, Tuple[int, int]] = {}
        for folder, folders, names in os.walk(self.root):
            base = Path(folder)
            links = [name for name in folders if (base / name).is_symlink()]
            folders[:] = [name for name in folders if name not in self.IGNORED]
            for name in [*names, *links]:
                if name in self.IGNORED:
                    continue
                path = base / name
                try:
                    status = path.lstat()
                except FileNotFoundError:
                    self.logger.debug("A file vanished while the project was read.")
                    continue
                files[path.relative_to(self.root).as_posix()] = (status.st_size, status.st_mtime_ns)
        self.logger.debug("Recorded %d files of the project.", len(files))
        return files

    def _refuse_writes(
        self, task_id: str, before: Dict[str, Tuple[int, int]], after: Dict[str, Tuple[int, int]]
    ) -> None:
        """Refuse a run during which a file of the project changed, appeared or vanished.

        Args:
            task_id (str): The identifier of the task.
            before (Dict[str, Tuple[int, int]]): The files before the run.
            after (Dict[str, Tuple[int, int]]): The files after the run.

        Raises:
            SEDrawingWriteRefusedError: When the two records differ.
        """
        changed = sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))
        if not changed:
            self.logger.debug("The agent of %s changed no file.", task_id)
            return
        self.logger.error("Refused the run of %s: %d files of the project changed.", task_id, len(changed))
        raise SEDrawingWriteRefusedError(
            f"The project file {changed[0]} changed while the read-only agent of {task_id} ran.",
            "Undo the change, keep the project unchanged during the drawing, and run the command again.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]:
        """Pick the AI coding tool that draws the screens.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Optional[AiToolAdapter]: The adapter given, else the first configured one of project scope, else ``None``.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, None)
        if not adapters:
            self.logger.debug("The configuration lists no AI tool of project scope.")
            return None
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

    async def draw(self, adapter: AiToolAdapter, task_id: str, brief: str) -> str:
        """Run one read-only agent and return the page it answers.

        Args:
            adapter (AiToolAdapter): The AI tool to run.
            task_id (str): The identifier of the task.
            brief (str): The filled brief.

        Returns:
            str: The page of the structured answer, stripped.

        Raises:
            SEDrawingWriteRefusedError: When a file of the project changed during the run.
            SEDrawingAgentFailedError: When the run fails, does not finish or answers no page.
        """
        builder = AgentRunRequestBuilder()
        request = builder.build(task_id, AgentKind.TICKET_WRITER, brief, str(self.root), self.TIMEOUT_S)
        request = request.model_copy(update={"tools": list(builder.READ_ONLY_TOOLS)})
        run = AgentRunFactory(adapter, request).create()
        before = self._snapshot()
        failure: Optional[Union[SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable]] = None
        self.logger.debug("Asking the agent of %s through %s.", task_id, adapter.ID)
        try:
            await run.execute()
        except (SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable) as error:
            self.logger.warning("The agent of %s through %s failed: %s.", task_id, adapter.ID, type(error).__name__)
            failure = error
        self._refuse_writes(task_id, before, self._snapshot())
        action = "Run the command again, and check the AI tool."
        if failure is not None:
            self.logger.error("The agent of %s through %s did not run to its end.", task_id, adapter.ID)
            raise SEDrawingAgentFailedError(f"The agent of {task_id} failed.", action) from failure
        result = run.result
        if result is None or result.status != AgentStatus.DONE:
            status = result.status.value if result is not None else "none"
            self.logger.error("The agent of %s through %s ended with status %s.", task_id, adapter.ID, status)
            raise SEDrawingAgentFailedError(f"The agent of {task_id} did not finish.", action)
        output = result.output.result
        page = output.get(DrawingBrief.ANSWER_KEY) if output is not None else None
        if not isinstance(page, str) or not page.strip():
            self.logger.error("The agent of %s through %s answered no page.", task_id, adapter.ID)
            raise SEDrawingAgentFailedError(f"The agent of {task_id} answered no page.", action)
        self.logger.info("The agent of %s through %s is done.", task_id, adapter.ID)
        return page.strip()
