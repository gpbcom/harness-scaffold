from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.setup.summary.file.group.group import SummaryFileGroup
from hscaffold.model.module.setup.summary.summary import SetupSummary
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.init.replay.exception import SESetupReplayClashError
from hscaffold.module.setup.init.summary.screen.screen import SummaryScreen
from hscaffold.module.setup.init.summary.summary import SummaryBuilder


class UnattendedSummary:
    """The S-F1-03 summary printed without its question, because the file is the confirmation.

    Attributes:
        console (TerminalConsole): The console the summary is printed on.
        packs (PackSet): The language packs of the configuration.
        lookup (AdapterLookup): The AI tool adapters of the configuration.
        builder (SummaryBuilder): The builder of the summary and its groups.
        screen (SummaryScreen): The screen that prints the summary.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        console: Optional[TerminalConsole] = None,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        builder: Optional[SummaryBuilder] = None,
        screen: Optional[SummaryScreen] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the unattended summary.

        Args:
            console (Optional[TerminalConsole]): The console. ``None`` means a default console.
            packs (Optional[PackSet]): The pack set. ``None`` means a default one.
            lookup (Optional[AdapterLookup]): The lookup. ``None`` means a default one.
            builder (Optional[SummaryBuilder]): The builder. ``None`` means a default one.
            screen (Optional[SummaryScreen]): The screen. ``None`` means one on the console.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.console = console if console else TerminalConsole()
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
        self.builder = builder if builder else SummaryBuilder()
        self.screen = screen if screen else SummaryScreen(self.console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
        """List the file groups of the summary, the packs first, then the AI tools.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[SummaryFileGroup]: One group per pack, then one per AI tool.
        """
        groups: List[SummaryFileGroup] = []
        for pack in self.packs.packs(config):
            groups.append(self.builder.pack_group(pack, config, self.packs.folders(config, pack)))
        for scope in self.lookup.scopes(config, None):
            tools = [tool for tool in config.ai_tools if tool.scope == scope]
            for adapter, tool in zip(self.lookup.ai_tools(config, scope, None), tools, strict=False):
                groups.append(self.builder.ai_tool_group(adapter, tool, config))
        self.logger.debug("Listed %d file groups.", len(groups))
        return groups

    def display_summary(self, config: HarnessConfig, folder: Path) -> SetupSummary:
        """Print the summary without asking to confirm it.

        Args:
            config (HarnessConfig): The configuration.
            folder (Path): The project folder.

        Returns:
            SetupSummary: The summary that was printed.

        Raises:
            SESetupReplayClashError: When two sources write the same path.
        """
        summary = self.builder.build(config, folder, self.groups(config))
        self.screen.display(summary)
        if summary.is_clashing:
            clash = summary.clashes[0]
            cause = f"{clash.path} is written by both " + " and ".join(clash.sources) + "."
            self.logger.error("The replay summary clashes on %s.", clash.path)
            raise SESetupReplayClashError(
                cause,
                "Change harness.yaml so that one source writes it, "  # noqa: E501
                "then run `hscaffold init --config harness.yaml` again.",
            )
        self.logger.info("Showed the summary of %d files.", summary.file_count)
        return summary
