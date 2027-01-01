from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.model.module.lifecycle.override.figure.figure import ProposalFigures
from hscaffold.model.module.lifecycle.override.proposal.proposal import OverrideProposal
from hscaffold.model.module.lifecycle.override.side.side import FigureSide


class OverrideView:
    """The preview of a proposal, its figure lines and the description of its pull request.

    Attributes:
        TITLE (ClassVar[str]): The title of the preview, without the icon of its command.
        COMMAND (ClassVar[str]): The command whose icon of the theme starts the title.
        NOT_KNOWN (ClassVar[str]): What reads for a figure no ticket knows.
        NEW_MARKERS (ClassVar[Tuple[str, ...]]): The starts of the difference lines that show the target is new.
        console (TerminalConsole): The writer of the preview.
        logger (Logger): The logger of the view.
    """

    TITLE: ClassVar[str] = "hscaffold override propose"
    COMMAND: ClassVar[str] = "override"
    NOT_KNOWN: ClassVar[str] = "not known"
    NEW_MARKERS: ClassVar[Tuple[str, ...]] = ("--- /dev/null", "@@ -0,0 ")

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The writer of the preview, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _side_line(self, name: str, side: FigureSide) -> str:
        """Write one side of the figures on one line.

        Args:
            name (str): The name of the side.
            side (FigureSide): The measures of the side.

        Returns:
            str: The ticket count and IDs, then each measure.
        """
        cost = None if side.cost is None else round(side.cost, 4)
        measures = (
            ("time (s)", side.time_s),
            ("tokens", side.tokens),
            ("cost", cost),
            ("rework rounds", side.rework),
            ("review findings", side.findings),
        )
        parts = [f"{name}: {side.count} tickets ({', '.join(side.tickets) or 'none'})"]
        parts.extend(f"{label}: {self.NOT_KNOWN if value is None else value}" for label, value in measures)
        self.logger.debug("Wrote the figures of %d tickets.", side.count)
        return "  ·  ".join(parts)

    def _mark(self, proposal: OverrideProposal) -> str:
        """Tell whether the proposal adds its target or changes it.

        Args:
            proposal (OverrideProposal): The proposal.

        Returns:
            str: ``+ added`` or ``~ changed``.

        Notes:
            - The engine's difference is empty when it has no template at the target, so the target is new.
        """
        new = any(line.startswith(self.NEW_MARKERS) for line in proposal.difference.splitlines())
        if not proposal.difference:
            new = proposal.level is OverrideLevel.ENGINE
        self.logger.debug("The target of the proposal is new: %s.", new)
        return "+ added  " if new else "~ changed"

    def _title(self) -> str:
        """Write the title of the preview, behind the icon of its command.

        Returns:
            str: The title, without its icon in plain mode.

        Notes:
            - The theme owns the icon.
        """
        if self.console.probe.is_plain():
            self.logger.debug("Wrote the title of a plain preview.")
            return self.TITLE
        self.logger.debug("Wrote the title behind the icon of its command.")
        return f"{self.console.theme.command_icon(self.COMMAND)} {self.TITLE}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def figure_lines(self, figures: ProposalFigures) -> List[str]:
        """Write the figures, one line per side.

        Args:
            figures (ProposalFigures): The figures of the proposal.

        Returns:
            List[str]: ``NOT_MEASURED`` alone when no ticket was shaped, else the shaped side and the others.
        """
        if not figures.measured:
            self.logger.debug("No ticket was shaped, so nothing is measured.")
            return [figures.NOT_MEASURED]
        self.logger.debug("Writing the figures of both sides.")
        return [self._side_line("shaped", figures.shaped), self._side_line("others", figures.others)]

    def lines(self, proposal: OverrideProposal) -> List[str]:
        """Write the preview of a proposal.

        Args:
            proposal (OverrideProposal): The proposal.

        Returns:
            List[str]: The title, the target repository and branch, the file, its difference and the figures.
        """
        if proposal.issue_url:
            destination = f"  Proposed change to {proposal.repository}, through an issue: {proposal.issue_url}"
        else:
            destination = f"  Proposed change to {proposal.repository}: {proposal.base} <- {proposal.branch}"
        lines = [
            f"{self._title()}  ·  {proposal.level.value} level  ·  {proposal.repository}",
            "",
            destination,
            "",
            f"  {self._mark(proposal)}   {proposal.target}",
            "",
        ]
        lines.extend(f"    {line}" for line in proposal.difference.splitlines())
        lines.extend(["", "  Figures"])
        lines.extend(f"    {line}" for line in self.figure_lines(proposal.figures))
        self.logger.debug("Wrote a preview of %d lines.", len(lines))
        return lines

    def description(self, proposal: OverrideProposal) -> str:
        """Write the description of the pull request.

        Args:
            proposal (OverrideProposal): The proposal.

        Returns:
            str: The source and target paths, the hash and the figure lines.

        Notes:
            - **It holds no content of the override or of a ticket**: only ticket IDs and measures.
        """
        lines = [
            f"Proposes a harness override to the {proposal.level.value} level.",
            "",
            f"- Source: `{proposal.source}`",
            f"- Target: `{proposal.target}`",
            f"- Hash: `{proposal.hash}`",
            "",
            "Figures:",
            "",
        ]
        lines.extend(f"- {line}" for line in self.figure_lines(proposal.figures))
        self.logger.debug("Wrote the description of the proposal of %s.", proposal.target)
        return "\n".join(lines)

    def show(self, proposal: OverrideProposal) -> None:
        """Print the preview through the console.

        Args:
            proposal (OverrideProposal): The proposal.

        Notes:
            - The lines are written unwrapped, so that the difference keeps its lines.
        """
        for line in self.lines(proposal):
            self.console.write(line)
        self.logger.info("Showed the preview of %s.", proposal.target)
