from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.registry.source.clash.clash import PackClash
from hscaffold.extension.registry.source.exception import SEPackSourceContentError
from hscaffold.extension.registry.source.hook.hook import PackHookFile
from hscaffold.extension.registry.source.layout.layout import PackLayout
from hscaffold.extension.registry.source.manifest.manifest import PackManifestFile
from hscaffold.extension.registry.source.server.server import PackServerFile
from hscaffold.extension.registry.source.skill.skill import PackSkillFile
from hscaffold.model.extension.registry.source.content.content import PackContent
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class PackContentFile:
    """What an installed pack of skills, hooks or MCP servers holds, checked as it is read (E-F3-04).

    Attributes:
        KINDS (ClassVar[Tuple[PackKind, ...]]): The kinds of pack read.
        layout (PackLayout): The check that a pack holds only data files.
        manifests (PackManifestFile): The check that a pack is neutral.
        skills (PackSkillFile): The reader of skills.
        hooks (PackHookFile): The reader of hooks.
        servers (PackServerFile): The reader of MCP servers.
        clash (PackClash): The check that a pack clashes with nothing of the harness.
        logger (Logger): The logger of the class.

    Notes:
        - No code of a pack is run (D43).
    """

    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)

    def __init__(
        self,
        layout: Optional[PackLayout] = None,
        manifests: Optional[PackManifestFile] = None,
        skills: Optional[PackSkillFile] = None,
        hooks: Optional[PackHookFile] = None,
        servers: Optional[PackServerFile] = None,
        clash: Optional[PackClash] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            layout (Optional[PackLayout]): The layout check.
            manifests (Optional[PackManifestFile]): The neutral check.
            skills (Optional[PackSkillFile]): The reader of skills.
            hooks (Optional[PackHookFile]): The reader of hooks.
            servers (Optional[PackServerFile]): The reader of MCP servers.
            clash (Optional[PackClash]): The clash check.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.layout = layout if layout else PackLayout()
        self.manifests = manifests if manifests else PackManifestFile()
        self.skills = skills if skills else PackSkillFile()
        self.hooks = hooks if hooks else PackHookFile()
        self.servers = servers if servers else PackServerFile()
        self.clash = clash if clash else PackClash()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent:
        """Check the files of a pack, then read what it holds.

        Args:
            pin (PackPin): The pin of the pack.
            folder (Path): The folder of the pack.
            names (Sequence[str]): The files of the pack, as ``PackStore.files`` lists them.

        Returns:
            PackContent: The pin and the skills, hooks or servers of the pack.

        Raises:
            SEPackSourceContentError: When the kind of the pin is not read, or a content file is missing or invalid.
            SEPackSourceLayoutError: When a file is outside the layout, a binary or a script.
            SEPackSourceNotNeutralError: When a file names a provider, a tool or a model.
            SEPackSourceClashError: When the pack clashes with the harness.
            SEPackSourceReadError: When a file cannot be read.
        """
        if pin.kind not in self.KINDS:
            self.logger.error("A pack of kind %s has no content to read.", pin.kind.value)
            raise SEPackSourceContentError(
                f"The pack {pin.name} is of kind {pin.kind.value}, which has no content to read.",
                "Read a pack of skills, hooks or MCP servers.",
            )
        self.layout.check(pin.kind, folder, names)
        self.manifests.ensure_neutral(folder, list(names))
        match pin.kind:
            case PackKind.SKILL:
                skills = self.skills.read(folder)
                self.clash.check_skills(skills)
                content = PackContent(pin=pin, skills=skills)
            case PackKind.HOOK:
                hooks = self.hooks.read(folder)
                self.clash.check_hooks(hooks)
                content = PackContent(pin=pin, hooks=hooks.hooks)
            case _:
                servers = self.servers.read(folder)
                self.clash.check_servers(servers)
                content = PackContent(pin=pin, servers=servers.servers)
        self.logger.info("Read the content of the %s pack %s.", pin.kind.value, pin.name)
        return content
