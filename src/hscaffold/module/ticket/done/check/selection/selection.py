from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.module.ticket.done.pack.pack import DonePack
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.setup.generation.pack.set import PackSet


class DoneSelection:
    """Select the checks the done gate runs for each language pack of a configuration (UC-F5-05).

    Attributes:
        CHECK_NAMES (ClassVar[Tuple[str, ...]]): The toolchain commands that are checks, in the order they run.
        INSTALL (ClassVar[str]): The name of the toolchain command that installs the dependencies.
        packs (PackSet): The set that builds the packs, their toolchains and their folders.
        logger (Logger): Logger instance.

    Notes:
        - **Rule 4 exists because ``PythonPack.checks`` returns nothing yet**, its file being held by ticket T5.28:
          without it, a Python ticket would pass with no check run. It adds nothing once a pack declares its own
          checks.
        - **Rule 6 exists because the clean tree has no installed dependencies**, so the install command comes first.
        - ``select`` runs nothing and names no language: a new pack needs no change here.
    """

    CHECK_NAMES: ClassVar[Tuple[str, ...]] = ("lint", "typecheck", "test")
    INSTALL: ClassVar[str] = "install"

    def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None:
        """Create the selection.

        Args:
            packs (Optional[PackSet]): The pack set. A new one when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.packs = packs if packs else PackSet()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _folder(self, config: HarnessConfig, pack: LanguagePack, tree: Path) -> str:
        """Give the folder a pack works in.

        Args:
            config (HarnessConfig): The configuration.
            pack (LanguagePack): The pack.
            tree (Path): The root of the tree.

        Returns:
            str: The first folder of the pack when it exists in the tree, else ``.``.
        """
        folder = self.packs.folders(config, pack)[0]
        if folder != "." and (tree / folder).is_dir():
            self.logger.debug("Pack %s works in its own folder %s.", pack.describe().id, folder)
            return folder
        self.logger.debug("Pack %s works on the root.", pack.describe().id)
        return "."

    def _paths(self, changed: Sequence[str], folder: str) -> List[str]:
        """Keep the changed paths below a folder, relative to it.

        Args:
            changed (Sequence[str]): The changed paths, relative to the tree.
            folder (str): The folder of the pack.

        Returns:
            List[str]: The paths below the folder, relative to it.
        """
        if folder == ".":
            return list(changed)
        prefix = f"{folder}/"
        paths = [path[len(prefix) :] for path in changed if path.startswith(prefix)]
        self.logger.debug("Kept %d paths below %s.", len(paths), folder)
        return paths

    def _commands(self, pack: LanguagePack, toolchain: str, paths: List[str]) -> List[ToolchainCommand]:
        """Choose the check commands of a pack for some paths, with rules 3 to 5.

        Args:
            pack (LanguagePack): The pack.
            toolchain (str): The toolchain in use.
            paths (List[str]): The changed paths, relative to the pack folder.

        Returns:
            List[ToolchainCommand]: The checks, without the install command.
        """
        description = pack.describe()
        available = {command.name: command for command in pack.commands(toolchain)}
        checks = list(pack.checks(paths))
        if not checks:
            if not any(path.endswith(tuple(description.extensions)) for path in paths):
                self.logger.debug("No path calls for a check of %s.", description.id)
                return []
            checks = [available[name] for name in type(self).CHECK_NAMES if name in available]
        elif toolchain != description.toolchains[0]:
            checks = [available.get(command.name, command) for command in checks]
        return checks

    ############################
    # Publicly Exposed Methods #
    ############################

    def select(self, config: HarnessConfig, changed: Sequence[str], tree: Path) -> List[DonePack]:
        """Select the steps of each language pack for the changed paths.

        Args:
            config (HarnessConfig): The configuration.
            changed (Sequence[str]): The changed paths, relative to the tree.
            tree (Path): The root of the tree.

        Returns:
            List[DonePack]: One item per pack, in the order of the configuration, its steps empty when no path calls
                for a check.
        """
        result: List[DonePack] = []
        for pack in self.packs.packs(config):
            pack_id = pack.describe().id
            folder = self._folder(config, pack, tree)
            toolchain = self.packs.toolchain(config, pack)
            checks = self._commands(pack, toolchain, self._paths(changed, folder))
            steps: List[DoneStep] = []
            if checks:
                installs = [command for command in pack.commands(toolchain) if command.name == type(self).INSTALL]
                steps = [DoneStep(pack=pack_id, command=command, folder=folder) for command in installs + checks]
            self.logger.info("Selected %d steps for %s in %s.", len(steps), pack_id, folder)
            result.append(DonePack(pack=pack_id, steps=steps))
        return result
