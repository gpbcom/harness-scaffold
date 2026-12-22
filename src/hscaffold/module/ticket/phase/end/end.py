from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.writing.writing import EfficiencyReportWriting
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.phase.drawing.factory.factory import PhaseGraphDrawingFactory
from hscaffold.module.ticket.phase.exception import SETicketPhaseNotDone


class PhaseEnd(TicketFlow):
    """The step that ends a phase: it draws the code graphs, then has the efficiency report written (D57).

    Attributes:
        DRAWN_LINE (ClassVar[str]): The line printed when graphs were committed.
        UNCHANGED_LINE (ClassVar[str]): The line printed when the graphs were already up to date.
        reader (PhaseFactsReader): The reader of the facts of a phase.
        writing (EfficiencyReportWriting): The flow that writes the efficiency report.
        command (Optional[Sequence[str]]): The draw command, the default one when ``None``.
        logger (Logger): The logger of the step.

    Notes:
        - **A phase that is not done is refused before anything is drawn or written.**
        - The drawing is built only through ``PhaseGraphDrawingFactory``.
    """

    DRAWN_LINE: ClassVar[str] = "Drew the code graphs of {count} folders on {branch}, commit {commit}."
    UNCHANGED_LINE: ClassVar[str] = "The code graphs of {phase} are up to date: nothing to commit."

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        reader: Optional[PhaseFactsReader] = None,
        writing: Optional[EfficiencyReportWriting] = None,
        command: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            reader (Optional[PhaseFactsReader]): The facts reader, a new one when ``None``.
            writing (Optional[EfficiencyReportWriting]): The report writing, a new one when ``None``.
            command (Optional[Sequence[str]]): The draw command, the default one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.reader = reader if reader else PhaseFactsReader(root)
        self.writing = writing if writing else EfficiencyReportWriting(root, self.console)
        self.command = command
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def end_phase(self, phase: str) -> ExitCode:
        """Draw the code graphs of a done phase, then write its efficiency report.

        Args:
            phase (str): The phase, such as ``P5``.

        Returns:
            ExitCode: The exit code of the report writing.

        Raises:
            SETicketPhaseNotDone: When a ticket of the phase is not done.
        """
        facts = await self.reader.read(phase)
        pending = [ticket.ticket for ticket in facts.tickets if not ticket.done]
        if pending:
            self.logger.error("The phase %s has %d tickets not done.", facts.phase, len(pending))
            raise SETicketPhaseNotDone(
                f"The phase {facts.phase} is not done: {', '.join(pending)}.",
                "Finish these tickets, then end the phase again.",
            )
        development_branch = self.harness().git.development_branch
        drawing = PhaseGraphDrawingFactory(self.root, facts.phase, development_branch, self.command).create()
        await drawing.execute()
        if drawing.changed:
            self.console.line(
                LineKind.DONE,
                self.DRAWN_LINE.format(
                    count=len(drawing.folders),
                    branch=drawing.BRANCH.format(phase=facts.phase.lower()),
                    commit=drawing.commit,
                ),
            )
        else:
            self.console.line(LineKind.DONE, self.UNCHANGED_LINE.format(phase=facts.phase))
        self.logger.info("Drew the graphs of %s, now writing its report.", facts.phase)
        return await self.writing.write(facts.phase)
