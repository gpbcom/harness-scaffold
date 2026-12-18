from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.branch.survey.survey import BranchSurvey
from hscaffold.module.board.branch.table.table import BranchTable
from hscaffold.module.board.flow import BoardFlow


class BranchListing(BoardFlow):
    """List every branch with its verdict (UC-F6-05).

    Attributes:
        host (Optional[GitHostAdapter]): The host given, ``None`` until the survey asks for it.
        logger (Logger): The logger of the listing.

    Notes:
        - **Nothing is deleted or written.**
    """

    def __init__(
        self,
        root: Path,
        host: Optional[GitHostAdapter] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the listing.

        Args:
            root (Path): The project root.
            host (Optional[GitHostAdapter]): The Git host, built from the configuration when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(root, console)
        self.host = host
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def branches(self) -> ExitCode:
        """Print the notes of the survey, then the table of verdicts.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.
        """
        config = self.harness()
        report = await BranchSurvey(self.root, config, self.host).survey()
        for note in report.notes:
            self.console.line(LineKind.INFORMATION, note)
        BranchTable(self.console).show(report.verdicts)
        self.logger.info("Listed %d branches.", len(report.verdicts))
        return ExitCode.SUCCESS
