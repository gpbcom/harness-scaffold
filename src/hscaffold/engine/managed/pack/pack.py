from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.extension.registry.source.content.content import PackContentFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.extension.registry.source.content.content import PackContent
from hscaffold.model.extension.registry.source.hook.entry.entry import PackHookEntry
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.server.entry.entry import PackServerEntry


class PinnedPacks:
    """The skills, hooks and MCP servers of the packs a project pins, read once (REQ-T01-12).

    Attributes:
        root (Path): The root of the scope.
        source (PackSource): The source of the pinned packs.
        content (PackContentFile): The reader of the content of a pack.
        logger (Logger): The logger of the class.
        cache (Optional[List[PackContent]]): The contents, once read.

    Notes:
        - It runs no Git and no network, only the store of the scope is read.
    """

    def __init__(
        self,
        root: Path,
        source: Optional[PackSource] = None,
        content: Optional[PackContentFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the pinned packs, reading nothing.

        Args:
            root (Path): The root of the scope.
            source (Optional[PackSource]): The source of the pins, the one of ``root`` by default.
            content (Optional[PackContentFile]): The reader of the content, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.source = source if source else PackSource(root)
        self.content = content if content else PackContentFile()
        self.logger = logger if logger else getLogger(__name__)
        self.cache: Optional[List[PackContent]] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    def contents(self) -> List[PackContent]:
        """Read the pinned packs of skills, hooks and MCP servers.

        Returns:
            List[PackContent]: The content of each pack, in lock order.

        Raises:
            SEPackSourceLockError: When a pinned pack's folder is missing or does not match its hash.
            SEPackSourceContentError: When a content file is missing or invalid.
            SEPackSourceLayoutError: When a file is outside the layout, a binary or a script.
            SEPackSourceNotNeutralError: When a file names a provider, a tool or a model.
            SEPackSourceClashError: When a pack clashes with the harness.
            SEPackSourceReadError: When a file cannot be read.
        """
        if self.cache is None:
            contents: List[PackContent] = []
            for pin in self.source.pinned():
                if pin.kind not in self.content.KINDS:
                    self.logger.debug("The pack %s holds no skill, hook or server.", pin.name)
                    continue
                folder = self.source.store.folder(pin.kind, pin.name)
                contents.append(self.content.read(pin, folder, self.source.store.files(folder)))
            self.cache = contents
            self.logger.info("Read %d pinned packs of skills, hooks and servers.", len(contents))
        return list(self.cache)

    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]:
        """List the skills of the pinned packs.

        Returns:
            List[Tuple[PackPin, SkillDefinition]]: Each skill with its pin, in lock order.

        Raises:
            SEPackSourceError: When the pinned packs cannot be read, as ``contents`` says.
        """
        found = [(content.pin, skill) for content in self.contents() for skill in content.skills]
        self.logger.debug("The packs hold %d skills.", len(found))
        return found

    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]:
        """List the hooks of the pinned packs.

        Returns:
            List[Tuple[PackPin, PackHookEntry]]: Each hook with its pin, in lock order then file order.

        Raises:
            SEPackSourceError: When the pinned packs cannot be read, as ``contents`` says.
        """
        found = [(content.pin, hook) for content in self.contents() for hook in content.hooks]
        self.logger.debug("The packs hold %d hooks.", len(found))
        return found

    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]:
        """List the MCP servers of the pinned packs.

        Returns:
            List[Tuple[PackPin, PackServerEntry]]: Each server with its pin, in lock order then file order.

        Raises:
            SEPackSourceError: When the pinned packs cannot be read, as ``contents`` says.
        """
        found = [(content.pin, server) for content in self.contents() for server in content.servers]
        self.logger.debug("The packs hold %d MCP servers.", len(found))
        return found
