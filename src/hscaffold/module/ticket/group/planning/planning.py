from __future__ import annotations

# Standard library imports
from asyncio import gather, to_thread
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.module.ticket.assignee.assignee import TicketAssignee
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.group.group import TicketGroup
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.planning import TicketPlanning


class TicketGroupPlanning(TicketFlow):
    """The flow of ``hscaffold ticket plan <refs>``: plan every ticket of a group that has no plan.

    Attributes:
        BEING_WRITTEN_LINE (ClassVar[str]): The line that announces a plan being written.
        KEPT_LINE (ClassVar[str]): The line of a ticket that has a plan.
        LEFT_OUT_LINE (ClassVar[str]): The line of a done ticket.
        FAILED_LINE (ClassVar[str]): The line of a ticket whose plan could not be written.
        root (Path): The project root.
        console (TerminalConsole): The console of the flow.
        logger (Logger): The logger of the flow.
        adapter (Optional[AiToolAdapter]): The adapter that runs the planner, the default tool when ``None``.
        group (TicketGroup): The resolver of the group.
        assignee (TicketAssignee): Claims the tickets for the verified person before they are planned (BR-F5-11).
        planned (List[str]): The tickets planned by the last call.
        kept (List[str]): The tickets whose plan was kept.
        left_out (List[str]): The done tickets left out.
        failed (List[str]): The tickets whose plan was not written.
        held (List[str]): The tickets left to their assignee by the last call.

    Notes:
        - A single ticket ID goes to ``TicketPlanning``, which may ask to confirm a proposed workflow pack.
        - Several tickets are planned at once, so none of them asks about its pack.
        - Batches hold at most ``orchestrator.max-agents`` tickets.
        - The tickets to plan are claimed together, once, before any planner; a ticket with a plan is not claimed.
    """

    BEING_WRITTEN_LINE: ClassVar[str] = "{ticket}: plan being written"
    KEPT_LINE: ClassVar[str] = "{ticket}: has a plan, kept as it is"
    LEFT_OUT_LINE: ClassVar[str] = "{ticket}: done, left out"
    FAILED_LINE: ClassVar[str] = "{ticket}: no plan written. {cause}"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        group: Optional[TicketGroup] = None,
        assignee: Optional[TicketAssignee] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter of the planner, the first configured tool when ``None``.
            group (Optional[TicketGroup]): The group resolver, a new one when ``None``.
            assignee (Optional[TicketAssignee]): The claim of the tickets, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.adapter = adapter
        self.group = group if group else TicketGroup(root, self.console)
        self.assignee = assignee if assignee else TicketAssignee(root, self.console)
        self.planned: List[str] = []
        self.kept: List[str] = []
        self.left_out: List[str] = []
        self.failed: List[str] = []
        self.held: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _write(self, ticket_id: str, workflow: Optional[str]) -> None:
        """Plan one ticket, and note whether it worked.

        Args:
            ticket_id (str): The ticket to plan.
            workflow (Optional[str]): The workflow pack the person names, ``None`` for none.
        """
        self.console.line(LineKind.RUNNING, self.BEING_WRITTEN_LINE.format(ticket=ticket_id))
        try:
            planning = TicketPlanning(self.root, self.console, self.adapter, assignee=self.assignee)
            await planning.plan(ticket_id, workflow, ask=False)
        except SEError as error:
            self.logger.warning("No plan was written for %s: %s.", ticket_id, type(error).__name__)
            self.console.line(LineKind.FAILED, self.FAILED_LINE.format(ticket=ticket_id, cause=error.cause))
            self.failed.append(ticket_id)
            return
        self.logger.info("Planned %s.", ticket_id)
        self.planned.append(ticket_id)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode:
        """Plan the tickets of the references that have no plan.

        Args:
            refs (Sequence[str]): The references: ticket IDs, epics and phases.
            workflow (Optional[str]): The workflow pack the person names for every ticket, ``None`` for none.

        Returns:
            ExitCode: ``SUCCESS`` when no plan failed, else ``FAILURE``.

        Notes:
            - The errors of the claim are not caught here, so no ticket is planned after one.
        """
        self.held = []
        if self.group.is_single(refs):
            self.logger.debug("One ticket: it goes to the ticket planning.")
            planning = TicketPlanning(self.root, self.console, self.adapter, assignee=self.assignee)
            return await planning.plan(refs[0].strip(), workflow)
        config = self.harness()
        rows = await self.group.resolve(refs)
        self.planned, self.kept, self.failed = [], [], []
        self.left_out = list(self.group.left_out)
        for ticket_id in self.left_out:
            self.console.line(LineKind.SKIPPED, self.LEFT_OUT_LINE.format(ticket=ticket_id))
        todo: List[str] = []
        for row in rows:
            if TicketPlanFile(self.folder(row.id)).exists():
                self.kept.append(row.id)
                self.console.line(LineKind.INFORMATION, self.KEPT_LINE.format(ticket=row.id))
            else:
                todo.append(row.id)
        if todo:
            self.logger.debug("Claiming the group off the event loop.")
            own = await to_thread(self.assignee.ensure, todo)
            self.held = [ticket_id for ticket_id in todo if ticket_id not in own]
            todo = [ticket_id for ticket_id in todo if ticket_id in own]
            self.logger.info("Claimed the group, %d tickets left to their assignee.", len(self.held))
        orchestrator = config.orchestrator if config.orchestrator else OrchestratorConfig()
        size = max(1, orchestrator.max_agents)
        self.logger.debug("Planning %d tickets in batches of %d.", len(todo), size)
        for start in range(0, len(todo), size):
            await gather(*(self._write(ticket_id, workflow) for ticket_id in todo[start : start + size]))
        self.logger.info("Planned %d tickets, kept %d, %d failed.", len(self.planned), len(self.kept), len(self.failed))
        return ExitCode.FAILURE if self.failed else ExitCode.SUCCESS
