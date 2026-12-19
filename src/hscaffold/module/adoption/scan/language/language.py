from __future__ import annotations

# Standard library imports
from fnmatch import fnmatch
from logging import Logger, getLogger
from posixpath import basename, dirname, normpath
from typing import List, Optional, Type

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.enums import ScanPart
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.module.adoption.scan.plugin.plugin import PluginRoll
from hscaffold.module.adoption.scan.tree.tree import ProjectTree


class LanguageFinder:
    """The finder that asks every language pack which languages the project uses.

    Attributes:
        tree (ProjectTree): The files of the project.
        roll (PluginRoll[LanguagePack]): The caller of the packs, which keeps their gaps.
        logger (Logger): The logger of the finder.

    Notes:
        - No name of a pack is written here: every registered pack, third-party ones included, is asked.
        - A configuration file is a file directly in a recognised folder whose name matches a pattern of the pack.
    """

    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None:
        """Create the finder.

        Args:
            registry (Registry): The registry the packs come from.
            tree (ProjectTree): The files of the project.
            logger (Optional[Logger]): The logger of the finder.
        """
        self.tree = tree
        self.logger = logger if logger else getLogger(__name__)
        self.roll: PluginRoll[LanguagePack] = PluginRoll(
            registry, RegistryKind.LANGUAGE_PACK, ScanPart.LANGUAGE, self._build
        )

    ############################
    # Internal Helpers Methods #
    ############################

    def _build(self, name: str, plugin: Type[LanguagePack]) -> LanguagePack:
        """Build one pack.

        Args:
            name (str): The registered name.
            plugin (Type[LanguagePack]): The class of the pack.

        Returns:
            LanguagePack: The pack.
        """
        self.logger.debug("Building the language pack %s.", name)
        return plugin()

    def _config_files(self, pack: LanguagePack, folders: List[str]) -> List[str]:
        """List the configuration files of a pack in its recognised folders.

        Args:
            pack (LanguagePack): The pack.
            folders (List[str]): The relative POSIX folders it recognised.

        Returns:
            List[str]: The relative POSIX paths, sorted.
        """
        patterns = pack.config_files()
        parents = {"" if normpath(folder) == "." else normpath(folder) for folder in folders}
        found = [
            path
            for path in self.tree.files()
            if dirname(path) in parents and any(fnmatch(basename(path), pattern) for pattern in patterns)
        ]
        self.logger.debug("Matched %d configuration files.", len(found))
        return found

    def _ask(self, name: str, pack: LanguagePack) -> Optional[LanguageFinding]:
        """Ask one pack what it recognises, and build the finding.

        Args:
            name (str): The registered name.
            pack (LanguagePack): The pack.

        Returns:
            Optional[LanguageFinding]: The finding, or ``None`` when the pack recognises nothing.
        """
        recognition = pack.recognise(self.tree.root)
        if recognition is None:
            self.logger.debug("The pack %s recognises nothing.", name)
            return None
        return LanguageFinding(
            id=name,
            name=pack.describe().name,
            folders=list(recognition.folders),
            package_manager=recognition.package_manager,
            config_files=self._config_files(pack, list(recognition.folders)),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def gaps(self) -> List[ScanGap]:
        """The gaps of the packs.

        Returns:
            List[ScanGap]: One gap per pack that failed, part language.
        """
        return self.roll.gaps

    def find(self) -> List[LanguageFinding]:
        """Find the languages of the project.

        Returns:
            List[LanguageFinding]: One finding per pack that recognises the project, in the registry's order.
        """
        answers = self.roll.ask(self._ask)
        findings = [answer for _, answer in answers if answer is not None]
        self.logger.info("Found %d languages.", len(findings))
        return findings
