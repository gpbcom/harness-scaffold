from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Type

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.enums import ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding
from hscaffold.module.adoption.scan.plugin.plugin import PluginRoll
from hscaffold.module.adoption.scan.tree.tree import ProjectTree


class ToolFinder:
    """The finder that asks every AI coding tool adapter which instruction and settings files the project holds.

    Attributes:
        tree (ProjectTree): The files of the project.
        roll (PluginRoll[AiToolAdapter]): The caller of the adapters, which keeps their gaps.
        logger (Logger): The logger of the finder.

    Notes:
        - No name of an adapter is written here: every registered adapter, third-party ones included, is asked.
        - Two files or more of one sub-folder are reported as that one folder.
        - **No file is read beyond one byte**: an unreadable one is a gap of the tree.
    """

    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None:
        """Create the finder.

        Args:
            registry (Registry): The registry the adapters come from.
            tree (ProjectTree): The files of the project.
            logger (Optional[Logger]): The logger of the finder.
        """
        self.tree = tree
        self.logger = logger if logger else getLogger(__name__)
        self.roll: PluginRoll[AiToolAdapter] = PluginRoll(registry, RegistryKind.AI_TOOL, ScanPart.AI_TOOL, self._build)

    ############################
    # Internal Helpers Methods #
    ############################

    def _build(self, name: str, plugin: Type[AiToolAdapter]) -> AiToolAdapter:
        """Build one adapter.

        Args:
            name (str): The registered name.
            plugin (Type[AiToolAdapter]): The class of the adapter.

        Returns:
            AiToolAdapter: The adapter.
        """
        self.logger.debug("Building the AI tool adapter %s.", name)
        return plugin()

    def _grouped(self, paths: List[Path]) -> List[Path]:
        """Replace the files of a sub-folder by the folder when there are two or more.

        Args:
            paths (List[Path]): The existing paths.

        Returns:
            List[Path]: The files alone in their folder, and the folders, in order of first appearance.
        """
        counts: Dict[Path, int] = {}
        for path in paths:
            counts[path.parent] = counts.get(path.parent, 0) + 1
        root = self.tree.root
        grouped: List[Path] = []
        for path in paths:
            item = path.parent if path.parent != root and counts[path.parent] > 1 else path
            if item not in grouped:
                grouped.append(item)
        self.logger.debug("Grouped %d paths into %d.", len(paths), len(grouped))
        return grouped

    def _ask(self, name: str, adapter: AiToolAdapter) -> Optional[ToolFinding]:
        """Ask one adapter which instruction and settings files exist, and build the finding.

        Args:
            name (str): The registered name.
            adapter (AiToolAdapter): The adapter.

        Returns:
            Optional[ToolFinding]: The finding, or ``None`` when the adapter has no readable file in the project.
        """
        display = adapter.DISPLAY_NAME if adapter.DISPLAY_NAME else name
        paths = adapter.instruction_files(self.tree.root)
        reader = adapter.instruction_reader()
        setting_reader = reader.setting_reader() if reader is not None else None
        if setting_reader is not None:
            paths = list(dict.fromkeys([*paths, *setting_reader.setting_files(self.tree.root)]))
        files: List[FileFinding] = []
        for path in self._grouped(paths):
            found = self.tree.finding(path, display)
            if found is not None:
                files.append(found)
        if not files:
            self.logger.debug("The adapter %s has no file in the project.", name)
            return None
        return ToolFinding(id=name, name=display, files=files)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def gaps(self) -> List[ScanGap]:
        """The gaps of the adapters.

        Returns:
            List[ScanGap]: One gap per adapter that failed, part AI tool.
        """
        return self.roll.gaps

    def find(self) -> List[ToolFinding]:
        """Find the AI coding tools of the project.

        Returns:
            List[ToolFinding]: One finding per adapter with an instruction or settings file, in the registry's order.
        """
        answers = self.roll.ask(self._ask)
        findings = [answer for _, answer in answers if answer is not None]
        self.logger.info("Found %d AI tools.", len(findings))
        return findings
