from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.engine.managed.layer.agent.agent import AgentPackLayering
from hscaffold.engine.managed.layer.chain.chain import PackChain
from hscaffold.engine.managed.layer.exception import (
    SEPackLayerBaseRangeError,
    SEPackLayerChangeError,
    SEPackLayerUnreadableError,
)
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.extension.registry.source.enums import PackKind


class AgentPackResolver:
    """The agent pack of a project: shipped, replaced by pinned packs, then extended by the team's packs.

    Attributes:
        TEAM_FOLDER_PARTS (ClassVar[Tuple[str, ...]]): The folder of the team's agent packs, below the project root.
        SUFFIX (ClassVar[str]): The suffix of a file of the team folder.
        root (Path): The project root.
        packs (AgentPackFile): The reader of agent packs.
        source (PackSource): The pins of the project.
        store (PackStore): The pack store of the project.
        engine_version (Optional[str]): The running engine's version, the installed one when ``None``.
        logger (Logger): The logger of the resolver.
        cache (Optional[AgentPack]): The resolved pack, once read.

    Notes:
        - It runs no Git and no network.
        - See REQ-T05-15 and REQ-T06-26.
    """

    TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "agent-packs")
    SUFFIX: ClassVar[str] = ".yaml"

    def __init__(
        self,
        root: Path,
        packs: Optional[AgentPackFile] = None,
        source: Optional[PackSource] = None,
        store: Optional[PackStore] = None,
        engine_version: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the resolver of a project, reading nothing.

        Args:
            root (Path): The project root.
            packs (Optional[AgentPackFile]): The reader of agent packs, a new one by default.
            source (Optional[PackSource]): The pins of the project, those of ``root`` by default.
            store (Optional[PackStore]): The pack store, the one of ``root`` by default.
            engine_version (Optional[str]): The running engine's version, the installed one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.packs = packs if packs else AgentPackFile()
        self.source = source if source else PackSource(root)
        self.store = store if store else PackStore(root)
        self.engine_version = engine_version
        self.logger = logger if logger else getLogger(__name__)
        self.cache: Optional[AgentPack] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _extension(self, path: Path) -> PackExtension:
        """Read one extension of the team folder.

        Args:
            path (Path): The file of the extension.

        Returns:
            PackExtension: The extension.

        Raises:
            SEPackLayerUnreadableError: If the file cannot be read, or is not UTF-8 or YAML.
            SEPackLayerChangeError: If it does not validate, or its name is not the stem of the file.
        """
        self.logger.debug("Reading %s.", path)
        try:
            data: JsonValue = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEPackLayerUnreadableError(
                f"Cannot read the agent pack {path}.",
                "Make it a file of YAML in UTF-8 that you may read.",
            ) from error
        try:
            extension = PackExtension.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("Invalid agent pack %s: %s.", path, type(error).__name__)
            raise SEPackLayerChangeError(
                f"The agent pack {path} is no valid extension.",
                "Give it a name, version, engine, extends and its changes.",
            ) from error
        if extension.name != path.stem:
            self.logger.error("The agent pack %s is not named after its file.", path)
            raise SEPackLayerChangeError(
                f"The agent pack {path} is not named after its file.",
                f"Set its name to {path.stem!r}, or rename the file.",
            )
        return extension

    def _chain(self, team: List[PackExtension]) -> List[PackExtension]:
        """Order the team extensions from the deepest base up.

        Args:
            team (List[PackExtension]): The team extensions, at least one.

        Returns:
            List[PackExtension]: The extensions as one chain, the deepest first.

        Raises:
            SEPackLayerBaseMissingError: When a base is neither the default pack nor a team extension.
            SEPackLayerLoopError: When a chain comes back to a pack.
            SEPackLayerTooDeepError: When a chain holds too many extensions.
            SEPackLayerChangeError: When the extensions are not one chain.
        """
        extensions = {extension.name: extension for extension in team}
        bases: Dict[str, Optional[str]] = {AgentPack.DEFAULT_NAME: None}
        bases.update({extension.name: extension.extends.name for extension in team})
        ordering = PackChain()
        chains = {name: ordering.order(name, bases) for name in extensions}
        extended = {extension.extends.name for extension in team}
        heads = [name for name in extensions if name not in extended]
        if len(heads) != 1:
            self.logger.error("The team agent packs make %d chains.", len(heads))
            raise SEPackLayerChangeError(
                f"The team agent packs are not one chain: {', '.join(heads)} are extended by none.",
                "Make each of them but one the base of another.",
            )
        self.logger.debug("Ordered %d team agent packs.", len(team))
        return [extensions[name] for name in chains[heads[0]][1:]]

    def _check_ranges(self, chain: List[PackExtension]) -> None:
        """Check that each extension of the default pack runs over the running engine.

        Args:
            chain (List[PackExtension]): The team extensions.

        Raises:
            SEPackLayerBaseRangeError: When the range of an extension of default does not hold the engine version.
        """
        for extension in chain:
            if extension.extends.name != AgentPack.DEFAULT_NAME:
                continue
            installed = self.engine_version if self.engine_version else PackageVersion().read()
            if not extension.extends.contains(installed):
                self.logger.error("Pack %s does not extend default %s.", extension.name, installed)
                raise SEPackLayerBaseRangeError(
                    f"The agent pack {extension.name!r} extends {extension.extends.text!r}, not {installed}.",
                    "Update the range in extends, or use an engine that it holds.",
                )
        self.logger.debug("Checked the ranges of %d team agent packs.", len(chain))

    ############################
    # Publicly Exposed Methods #
    ############################

    def pinned(self) -> List[AgentPack]:
        """Read the agent packs the project pins.

        Returns:
            List[AgentPack]: The packs in the order of the lock, or ``[]`` when there is no lock.

        Raises:
            SEPackSourceLockError: When a pinned pack's folder is missing or does not match its hash.
            SEAgentPackFileUnreadable: If a pack cannot be read.
            SEAgentPackFileInvalid: If a pack is invalid.
        """
        found = [
            self.packs.read_folder(self.store.folder(PackKind.AGENT, pin.name))
            for pin in self.source.pinned()
            if pin.kind == PackKind.AGENT
        ]
        self.logger.debug("Read %d pinned agent packs.", len(found))
        return found

    def team_folder(self) -> Path:
        """Give the folder of the team's agent packs.

        Returns:
            Path: The folder, which may be missing.
        """
        return self.root.joinpath(*self.TEAM_FOLDER_PARTS)

    def team(self) -> List[PackExtension]:
        """Read the agent pack extensions of the team.

        Returns:
            List[PackExtension]: The extensions sorted by name, or ``[]`` when there is no team folder.

        Raises:
            SEPackLayerUnreadableError: If the folder or a file cannot be read, or is not UTF-8 or YAML.
            SEPackLayerChangeError: If a file does not validate, or its name is not the stem of the file.
        """
        folder = self.team_folder()
        if not folder.exists():
            self.logger.debug("No team folder of agent packs at %s.", folder)
            return []
        try:
            paths = [path for path in folder.iterdir() if path.suffix == self.SUFFIX]
        except OSError as error:
            self.logger.error("Cannot list %s: %s.", folder, type(error).__name__)
            raise SEPackLayerUnreadableError(
                f"Cannot list the agent packs of {folder}.",
                "Make it a folder that you may read.",
            ) from error
        found = [self._extension(path) for path in sorted(paths, key=lambda path: path.stem)]
        self.logger.debug("Read %d team agent packs.", len(found))
        return found

    def resolve(self) -> AgentPack:
        """Resolve the agent pack of the project, once.

        Returns:
            AgentPack: The shipped pack, each pinned pack replacing in order the kinds the shipped one holds, then the
                team extensions applied from the deepest base up.

        Raises:
            SEAgentPackSectionInvalid: If the shipped section is invalid.
            SEAgentPackBodyMissing: If a shipped kind has no body file.
            SEPackSourceLockError: When a pinned pack's folder is missing or does not match its hash.
            SEAgentPackFileUnreadable: If a pinned pack cannot be read.
            SEAgentPackFileInvalid: If a pinned pack is invalid.
            SEPackLayerUnreadableError: If a team file cannot be read, or is not UTF-8 or YAML.
            SEPackLayerChangeError: If a team file is invalid, a change does not apply or the extensions are not one
                chain.
            SEPackLayerBaseMissingError: If a base is neither the default pack nor a team extension.
            SEPackLayerLoopError: If a chain comes back to a pack.
            SEPackLayerTooDeepError: If a chain holds more than three extensions.
            SEPackLayerBaseRangeError: If an extension of default does not hold the engine version.
            SEPackLayerControlError: If a read-only agent is given a tool that changes something.
        """
        if self.cache:
            return self.cache
        resolved = self.packs.read()
        for pack in self.pinned():
            resolved = resolved.replaced_by(pack)
            self.logger.debug("Applied the pinned agent pack %s.", pack.name)
        team = self.team()
        if team:
            chain = self._chain(team)
            self._check_ranges(chain)
            resolved = AgentPackLayering().apply(resolved, resolved.name, chain)
        self.cache = resolved
        self.logger.info("Resolved the agent pack %s of %d agents.", resolved.name, len(resolved.agents))
        return resolved
