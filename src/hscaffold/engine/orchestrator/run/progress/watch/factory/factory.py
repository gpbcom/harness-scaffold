from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Awaitable, Callable, Optional, Sequence, Set

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.engine.orchestrator.run.progress.pull.source.source import PullRequestSource
from hscaffold.engine.orchestrator.run.progress.source.journal.journal import JournalProgressSource
from hscaffold.engine.orchestrator.run.progress.watch.watch import ProgressWatch
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig


class ProgressWatchFactory(RunnableFactory[ProgressWatch]):
    """Factory that builds the watch of the runs.

    Attributes:
        reporters (Sequence[ProgressReporter]): Prints the report of each run, in the order of the sources.
        sources (Sequence[JournalProgressSource]): The journal source of each run.
        console (TerminalConsole): The writer of the watch.
        pulls (Optional[PullRequestSource]): The pull requests of the tickets.
        merged (Optional[Callable[[], Awaitable[Set[str]]]]): Reads the ids of the merged tickets.
        config (Optional[OrchestratorConfig]): The configuration of the orchestrator.
        sleep (Optional[Callable[[float], Awaitable[None]]]): Waits between two rounds.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        reporters: Sequence[ProgressReporter],
        sources: Sequence[JournalProgressSource],
        console: TerminalConsole,
        pulls: Optional[PullRequestSource] = None,
        merged: Optional[Callable[[], Awaitable[Set[str]]]] = None,
        config: Optional[OrchestratorConfig] = None,
        sleep: Optional[Callable[[float], Awaitable[None]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            reporters (Sequence[ProgressReporter]): One for each source, in the order of the sources.
            sources (Sequence[JournalProgressSource]): The journal source of each run.
            console (TerminalConsole): The writer of the watch.
            pulls (Optional[PullRequestSource]): The pull requests of the tickets, ``None`` for no section.
            merged (Optional[Callable[[], Awaitable[Set[str]]]]): Reads the merged ticket ids, ``None`` for none.
            config (Optional[OrchestratorConfig]): The configuration, the default one when ``None``.
            sleep (Optional[Callable[[float], Awaitable[None]]]): Waits, ``asyncio.sleep`` when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.reporters = reporters
        self.sources = sources
        self.console = console
        self.pulls = pulls
        self.merged = merged
        self.config = config
        self.sleep = sleep
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ProgressWatch:
        """Build a new watch.

        Returns:
            ProgressWatch: A new watch, not yet initialised.
        """
        self.logger.debug("Creating the watch of %d runs.", len(self.sources))
        return ProgressWatch(
            self.reporters,
            self.sources,
            self.console,
            pulls=self.pulls,
            merged=self.merged,
            config=self.config,
            sleep=self.sleep,
        )
