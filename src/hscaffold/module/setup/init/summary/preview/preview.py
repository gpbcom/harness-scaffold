from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.setup.summary.file.group.group import SummaryFileGroup
from hscaffold.model.module.setup.summary.summary import SetupSummary
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.init.summary.summary import SummaryBuilder


class SetupPreview:
    """The summary of what an interactive init will write, built before anything is written.

    Attributes:
        packs (PackSet): The language packs of a configuration.
        lookup (AdapterLookup): The AI tool adapters of a configuration.
        builder (SummaryBuilder): The builder of the summary and its groups.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        builder: Optional[SummaryBuilder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the preview.

        Args:
            packs (Optional[PackSet]): The pack set. ``None`` means a default one.
            lookup (Optional[AdapterLookup]): The lookup. ``None`` means a default one.
            builder (Optional[SummaryBuilder]): The summary builder. ``None`` means a default one.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
        self.builder = builder if builder else SummaryBuilder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def toolchains(self, config: HarnessConfig) -> Dict[str, List[str]]:
        """Map each chosen pack to its declared toolchains.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            Dict[str, List[str]]: The toolchains of each pack id, the default first.
        """
        return self.builder.toolchains(self.packs.packs(config))

    def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
        """Gather the groups of files the packs and the AI tool adapters will write.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[SummaryFileGroup]: The pack groups, then the AI tool groups, without the harness group.
        """
        groups: List[SummaryFileGroup] = []
        for pack in self.packs.packs(config):
            groups.append(self.builder.pack_group(pack, config, self.packs.folders(config, pack)))
        for tool in config.ai_tools:
            adapters = [
                adapter for adapter in self.lookup.ai_tools(config, tool.scope, None) if tool.id.value == adapter.ID
            ]
            if not adapters:
                self.logger.warning("No adapter for the AI tool %s.", tool.id.value)
                continue
            groups.append(self.builder.ai_tool_group(adapters[0], tool, config))
        self.logger.debug("Gathered %d groups.", len(groups))
        return groups

    def summary(self, config: HarnessConfig, folder: Path) -> SetupSummary:
        """Build the summary of what an init will write.

        Args:
            config (HarnessConfig): The configuration.
            folder (Path): The project folder, which is only read.

        Returns:
            SetupSummary: The summary, with the harness group last.
        """
        summary = self.builder.build(config, folder, self.groups(config))
        self.logger.debug("Summarised %d groups and %d files.", len(summary.groups), summary.file_count)
        return summary
