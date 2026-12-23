from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Pattern

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.exception import SETicketToolMissing
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.run.exception import SETicketRunPathMissing


class TicketRunGate(TicketFlow):
    """What a run meets before any agent starts: the approval, the paths and the tool (UC-F5-04, BR-F5-01).

    Attributes:
        LINK (ClassVar[Pattern[str]]): A Markdown link, its target in the first group.
        SCHEME (ClassVar[Pattern[str]]): The start of a web address or a mail link.
        adapter (Optional[AiToolAdapter]): The adapter given, or ``None`` to load the first configured tool.
        logger (Logger): The logger of the gate.

    Notes:
        - The steps run in order and the first failure stops the run, with an error that names the step.
        - The approval gate already refuses a graph in which two tasks of one wave own one file: it is not checked
          again here.
        - **The start rule (T5.11) and the verified assignee (T5.23) are other tickets and are not checked here.**
        - Nothing is written by the paths and the tool steps.
    """

    LINK: ClassVar[Pattern[str]] = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^)]*[\"'])?\s*\)")
    SCHEME: ClassVar[Pattern[str]] = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter that runs the agents, the first configured tool when
                ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.adapter = adapter
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _target(self, link: str) -> str:
        """Read the path a link target points to.

        Args:
            link (str): The target of a Markdown link.

        Returns:
            str: The path with its fragment and query removed, empty for a web address, a mail link or a bare
                fragment.
        """
        if self.SCHEME.match(link):
            self.logger.debug("Left out the link to a web address or a mail address.")
            return ""
        return link.partition("#")[0].partition("?")[0].strip()

    def _owned(self, target: str, tasks: List[PlanTask]) -> bool:
        """Say whether a task of the plan creates a path, as a file or below a folder.

        Args:
            target (str): The path.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            bool: ``True`` when it is a file of a task, or below one.
        """
        wanted = target.removeprefix("./").rstrip("/")
        self.logger.debug("Looking for %s among the files of %d tasks.", wanted, len(tasks))
        for task in tasks:
            for file in task.files:
                owned = file.removeprefix("./").rstrip("/")
                if wanted == owned or wanted.startswith(owned + "/"):
                    return True
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]:
        """List the files the briefs link to that are not in the tree and that no task creates.

        Args:
            ticket_id (str): The ID of the ticket.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            List[str]: One ``<task id>: <path>`` per link, a path being found from the project root or from the
                folder of the ticket.
        """
        folder = self.folder(ticket_id)
        missing: List[str] = []
        for task in tasks:
            for link in self.LINK.findall(task.brief):
                target = self._target(link)
                if not target:
                    continue
                if (self.root / target).exists() or (folder / target).exists() or self._owned(target, tasks):
                    continue
                text = f"{task.id}: {target}"
                if text not in missing:
                    missing.append(text)
        self.logger.debug("Found %d missing paths in the briefs of %s.", len(missing), ticket_id)
        return missing

    async def check(self, ticket_id: str) -> AiToolAdapter:
        """Pass the approval, the paths and the tool, in that order.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            AiToolAdapter: The adapter that runs the agents.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPlanNotApproved: When the person has not approved the plan.
            SETicketPlanStale: When the plan changed after its view.
            SETicketPlanUnreadable: When the plan cannot be read.
            SETicketRunPathMissing: When a brief links a file that does not exist and no task creates.
            SETicketToolMissing: When no tool is configured, or the tool is not installed or has no headless mode.
        """
        identifier = self.ticket_id(ticket_id)
        await PlanApprovalGate(self.root, self.console).check(identifier)
        tasks = TicketPlanFile(self.folder(identifier)).tasks()
        missing = self.missing_paths(identifier, tasks)
        if missing:
            self.logger.error("The plan of %s links %d paths that do not exist.", identifier, len(missing))
            raise SETicketRunPathMissing(
                f"The plan of {identifier} links paths that do not exist: {', '.join(missing)}.",
                "Correct the plan, then approve it again.",
            )
        config = self.harness()
        adapter = self.adapter if self.adapter is not None else TicketAgent(self.root).adapter_for(config)
        availability = await adapter.check_available()
        if not availability.installed:
            self.logger.error("The tool %s is not installed.", adapter.ID)
            raise SETicketToolMissing(
                f"The tool {adapter.ID} is not installed.",
                "Install it, or list another tool in ai-tools of harness.yaml.",
            )
        if not availability.headless:
            self.logger.error("The tool %s has no headless mode.", adapter.ID)
            raise SETicketToolMissing(
                f"The tool {adapter.ID} has no headless mode.",
                "Use a tool that runs without a person, and list it in ai-tools of harness.yaml.",
            )
        self.logger.info("The run of %s passed its gate with the tool %s.", identifier, adapter.ID)
        return adapter
