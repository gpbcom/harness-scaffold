from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.extension.registry.source.enums import PackKind


class AgentPackResolver:
    """The agent pack of a project: the shipped one, replaced by the agent packs pinned from Git (REQ-T05-15).

    Attributes:
        root (Path): The project root.
        packs (AgentPackFile): The reader of agent packs.
        source (PackSource): The pins of the project.
        store (PackStore): The pack store of the project.
        logger (Logger): The logger of the resolver.
        cache (Optional[AgentPack]): The resolved pack, once read.

    Notes:
        - It runs no Git and no network.
    """

    def __init__(
        self,
        root: Path,
        packs: Optional[AgentPackFile] = None,
        source: Optional[PackSource] = None,
        store: Optional[PackStore] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the resolver of a project, reading nothing.

        Args:
            root (Path): The project root.
            packs (Optional[AgentPackFile]): The reader of agent packs, a new one by default.
            source (Optional[PackSource]): The pins of the project, those of ``root`` by default.
            store (Optional[PackStore]): The pack store, the one of ``root`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.packs = packs if packs else AgentPackFile()
        self.source = source if source else PackSource(root)
        self.store = store if store else PackStore(root)
        self.logger = logger if logger else getLogger(__name__)
        self.cache: Optional[AgentPack] = None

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

    def resolve(self) -> AgentPack:
        """Resolve the agent pack of the project, once.

        Returns:
            AgentPack: The shipped pack, each pinned pack replacing in order the kinds the shipped one holds.

        Raises:
            SEAgentPackSectionInvalid: If the shipped section is invalid.
            SEAgentPackBodyMissing: If a shipped kind has no body file.
            SEPackSourceLockError: When a pinned pack's folder is missing or does not match its hash.
            SEAgentPackFileUnreadable: If a pinned pack cannot be read.
            SEAgentPackFileInvalid: If a pinned pack is invalid.
        """
        if self.cache:
            return self.cache
        resolved = self.packs.read()
        for pack in self.pinned():
            resolved = resolved.replaced_by(pack)
            self.logger.debug("Applied the pinned agent pack %s.", pack.name)
        self.cache = resolved
        self.logger.info("Resolved the agent pack %s of %d agents.", resolved.name, len(resolved.agents))
        return resolved
