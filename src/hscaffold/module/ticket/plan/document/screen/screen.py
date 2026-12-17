from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class PlanScreen:
    """Prints the plan view of a ticket, as S-F5-02 draws it, through the terminal console only.

    Attributes:
        COMMAND (ClassVar[str]): The command named in the header.
        NARROW_COLS_MAX (ClassVar[int]): At this width or less, a task takes two lines.
        EMPTY (ClassVar[str]): The line printed when the ticket has no plan.
        STALE (ClassVar[str]): The line printed when the view no longer matches the json block.
        console (TerminalConsole): The console that writes.
        logger (Logger): The logger of the class.

    Notes:
        - The status is always a word, so that colour is never the only signal.
        - The screen asks nothing and changes nothing.
    """

    COMMAND: ClassVar[str] = "ticket"
    NARROW_COLS_MAX: ClassVar[int] = 79
    EMPTY: ClassVar[str] = "No plan yet. Run: hscaffold ticket plan {ticket}"
    STALE: ClassVar[str] = "STALE: render again before approving"

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the screen.

        Args:
            console (Optional[TerminalConsole]): The console to write to, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _task(self, task: PlanTask, narrow: bool) -> None:
        """Print one task, on one line or on two.

        Args:
            task (PlanTask): The task.
            narrow (bool): Whether the console is narrow.
        """
        head = f"  {task.id}  {task.agent}  {task.title}"
        tail = "  ".join(
            part
            for part in (f"after {' '.join(task.depends_on)}" if task.depends_on else "", ", ".join(task.files))
            if part
        )
        self.logger.debug("Printing the task %s.", task.id)
        if narrow:
            self.console.text(head)
            self.console.text(f"    {tail}".rstrip())
        else:
            self.console.text(f"{head}  {tail}".rstrip())

    ############################
    # Publicly Exposed Methods #
    ############################

    def show(
        self,
        ticket_id: str,
        title: str,
        plan: TicketPlanFile,
        location: str,
        held_by: List[str],
        assumptions: List[str],
    ) -> None:
        """Print the plan of a ticket.

        Args:
            ticket_id (str): The ticket's ID.
            title (str): The ticket's title.
            plan (TicketPlanFile): The plan file.
            location (str): The path of ``PLAN.md`` relative to the project root, with ``/``.
            held_by (List[str]): The tickets that hold files this plan needs.
            assumptions (List[str]): The assumptions of the plan.

        Raises:
            SETicketPlanUnreadable: When the plan cannot be read.
            SEGraphError: When the task graph is refused.
        """
        self.console.header(self.COMMAND, f"Plan of {ticket_id} {title}")
        if not plan.exists():
            self.logger.warning("The ticket %s has no plan.", ticket_id)
            self.console.text(self.EMPTY.format(ticket=ticket_id))
            return
        waves = plan.waves()
        approved = plan.approved()
        status = "APPROVED" if approved else "AWAITING APPROVAL"
        self.console.text(f"Plan: {status}   Push: {plan.push()}")
        if not plan.current():
            self.console.text(self.STALE)
        width = self.console.probe.width()
        narrow = width is not None and width <= self.NARROW_COLS_MAX
        for number, wave in enumerate(waves, start=1):
            self.console.text(f"Wave {number}")
            for task in wave:
                self._task(task, narrow)
        count = sum(len(wave) for wave in waves)
        widest = max((len(wave) for wave in waves), default=0)
        agents = min(widest, OrchestratorConfig().max_agents)
        holders = ", ".join(held_by) if held_by else "nothing"
        self.console.text(f"{count} tasks, {len(waves)} waves, up to {agents} agents at once. Held by: {holders}.")
        if assumptions:
            self.console.text("Assumptions:")
            for assumption in assumptions:
                self.console.text(f"  {assumption}")
        else:
            self.console.text("Assumptions: none.")
        if not approved:
            self.console.text(f"To approve: set the line `{plan.APPROVED}` in {location}")
            self.console.text(f"Then run: hscaffold {self.COMMAND} run {ticket_id}")
        self.logger.info("Printed the plan of %s, %d tasks.", ticket_id, count)
