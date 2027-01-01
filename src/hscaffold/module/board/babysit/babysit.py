from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.board.babysit.answer.answer import RoundAnswers
from hscaffold.module.board.babysit.approval.approval import RoundApproval
from hscaffold.module.board.babysit.bound.bound import FixDiffMeasure
from hscaffold.module.board.babysit.build.build import FixBuild
from hscaffold.module.board.babysit.clean.clean import RoundWorktrees
from hscaffold.module.board.babysit.gate.gate import TicketGates
from hscaffold.module.board.babysit.notice.notice import RoundNotices
from hscaffold.module.board.babysit.plan.plan import FixPlanGate
from hscaffold.module.board.babysit.plan.writer.writer import FixPlanWriter
from hscaffold.module.board.babysit.push.push import RoundPush
from hscaffold.module.board.babysit.qa.fleet.fleet import FleetRoundQa
from hscaffold.module.board.babysit.round.round import FixRounds
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection
from hscaffold.module.board.watch.classifier.classifier import CommentClassifier
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from hscaffold.module.board.watch.watch import BoardWatch


class BoardBabysit(BoardFlow):
    """The scheduled babysitting run: the watch round, then the fix rounds (UC-F6-08, UC-F6-09).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        lookup (AdapterLookup): Builds the adapter of the Git host.
        store (PullRequestWatchFile): The watch files.
        classifier (Optional[CommentClassifier]): The classifier, one of the configuration when ``None``.
        rounds (Optional[FixRounds]): The fix rounds, those of the configuration when ``None``.
        clock (Optional[Callable[[], datetime]]): Gives the time of the round, in UTC.
        logger (Logger): The logger of the run.
    """

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        lookup: Optional[AdapterLookup] = None,
        store: Optional[PullRequestWatchFile] = None,
        classifier: Optional[CommentClassifier] = None,
        rounds: Optional[FixRounds] = None,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            lookup (Optional[AdapterLookup]): The adapter lookup, a new one when ``None``.
            store (Optional[PullRequestWatchFile]): The watch files, those of ``root`` when ``None``.
            classifier (Optional[CommentClassifier]): The classifier, one of the configuration when ``None``.
            rounds (Optional[FixRounds]): The fix rounds, those of the configuration when ``None``.
            clock (Optional[Callable[[], datetime]]): The clock of the watch round.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.lookup = lookup if lookup else AdapterLookup()
        self.store = store if store else PullRequestWatchFile(root)
        self.classifier = classifier
        self.rounds = rounds
        self.clock = clock
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _rounds(self, config: HarnessConfig, host: GitHostAdapter) -> FixRounds:
        """Give the fix rounds.

        Args:
            config (HarnessConfig): The harness configuration.
            host (GitHostAdapter): The Git host adapter.

        Returns:
            FixRounds: The rounds given, or those of the configuration.
        """
        if self.rounds is not None:
            self.logger.debug("Using the fix rounds given.")
            return self.rounds
        notify = config.orchestrator.notify if config.orchestrator else None
        self.logger.debug("Built the fix rounds of the configuration.")
        return FixRounds(
            self.root,
            self.store,
            TicketGates(self.root, self.console),
            FixPlanWriter(self.root),
            FixBuild(self.root, self.console),
            FixDiffMeasure(self.root),
            FleetRoundQa(self.root),
            RoundPush(self.root, host, self.console),
            RoundAnswers(host, BoardWatchCatalogSection().read()),
            RoundApproval(self.console),
            RoundNotices(self.root, config.project.name, notify),
            RoundWorktrees(self.root),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def babysit(self) -> ExitCode:
        """Run one watch round, then move the fix rounds.

        Returns:
            ExitCode: The code of the watch round, ``SUCCESS`` on plain Git.

        Raises:
            SEBoardConfigRefused: When ``harness.yaml`` cannot be used.
            SEBoardModuleOff: When the board module is off.
        """
        config = self.harness()
        if config.git.host is GitHost.PLAIN:
            self.console.write(BoardWatch.PLAIN)
            self.logger.info("Plain Git has no pull request to babysit.")
            return ExitCode.SUCCESS
        host = self.lookup.git_host(config)
        rounds = self._rounds(config, host)
        before = rounds.opened()
        watch = BoardWatch(
            self.root,
            self.console,
            self.lookup,
            self.store,
            self.classifier,
            gate=FixPlanGate(self.root, host),
            clock=self.clock,
        )
        code = await watch.babysit()
        for gone in [known for known in before if not self.store.path(known.number).is_file()]:
            await rounds.drop(gone)
        for line in [*rounds.set_back(before), *await rounds.advance(config)]:
            self.console.write(line)
        self.logger.info("Ended the babysitting run with the code %d.", code)
        return code
