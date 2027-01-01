from __future__ import annotations

# Standard library imports
from hashlib import sha256
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.engine.managed.override.neutral.neutral import NeutralOverride
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.company.company import CompanyConfig
from hscaffold.model.core.config.personal.method.method import PersonalMethod
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.module.lifecycle.override.exception import SEProposePathError, SEProposeUnreadableError


class OverrideSource:
    """The override a person proposes: a personal variant file or a project override.

    Attributes:
        HASH_PREFIX (ClassVar[str]): The prefix of a hash.
        AGENTS_FOLDER (ClassVar[str]): The folder of the personal agent briefs, below the personal overrides folder.
        BRIEF_SUFFIX (ClassVar[str]): The suffix of an agent brief.
        root (Path): The root of the project.
        settings (PersonalSettingsFile): The personal settings of the person at the machine.
        overrides (OverrideFolder): The overrides folder of the project.
        logger (Logger): The logger of the source.

    Notes:
        - The source writes nothing.
        - **A message and a log line name a relative path**, never a path of the home folder nor any content.
    """

    HASH_PREFIX: ClassVar[str] = "sha256:"
    AGENTS_FOLDER: ClassVar[str] = "agents"
    BRIEF_SUFFIX: ClassVar[str] = ".md"

    def __init__(
        self,
        root: Path,
        settings: Optional[PersonalSettingsFile] = None,
        overrides: Optional[OverrideFolder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the overrides of a project and of the person.

        Args:
            root (Path): The root of the project.
            settings (Optional[PersonalSettingsFile]): The personal settings, those of the machine by default.
            overrides (Optional[OverrideFolder]): The overrides folder, the default one of ``root`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.settings = settings if settings else PersonalSettingsFile()
        self.overrides = overrides if overrides else OverrideFolder(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _personal_folder(self) -> Optional[Path]:
        """Give the personal overrides folder of the settings, a leading ``~`` replaced by the home folder.

        Returns:
            Optional[Path]: The folder, or ``None`` when the person set none.

        Raises:
            SEPersonalSettingsUnreadable: If the settings file cannot be read.
            SEPersonalSettingsInvalid: If the settings file is refused.
        """
        value = self.settings.read().method.overrides_dir
        if value is None:
            self.logger.debug("No personal overrides folder is set.")
            return None
        if not value.startswith(PersonalMethod.HOME_MARK):
            return Path(value)
        self.logger.debug("Expanding a path of the home folder.")
        return self.settings.home / value[len(PersonalMethod.HOME_MARK) :].lstrip("/\\")

    def _locate(self, path: Path) -> Tuple[ShapingInputKind, str]:
        """Find the overrides folder a file lies below.

        Args:
            path (Path): The file, which may not exist.

        Returns:
            Tuple[ShapingInputKind, str]: The kind of the file and its POSIX path below its folder.

        Raises:
            SEProposePathError: If the file lies below neither folder.

        Notes:
            - The folders above the file are resolved, the file itself is not: a link is judged where it is.
        """
        located = path.parent.resolve() / path.name
        folders = (
            (ShapingInputKind.PERSONAL_VARIANT, self._personal_folder()),
            (ShapingInputKind.OVERRIDE, self.overrides.path),
        )
        for kind, folder in folders:
            if folder is None or path.name == "..":
                continue
            resolved = folder.resolve()
            if located != resolved and located.is_relative_to(resolved):
                relative = located.relative_to(resolved).as_posix()
                self.logger.debug("Found %s of the kind %s.", relative, kind.value)
                return kind, relative
        self.logger.error("The file %s is below no overrides folder.", path.name)
        raise SEProposePathError(
            f"The file {path.name} is below no overrides folder.",
            f"Give a file of {OverrideFolder.DEFAULT_FOLDER} or of your method.overrides-dir.",
        )

    def _agent_target(self, relative: str) -> Optional[str]:
        """Give the project path of a personal agent brief.

        Args:
            relative (str): The path below the personal overrides folder.

        Returns:
            Optional[str]: The path of the neutral override of the agent, relative to the project root, or ``None``
                when the path is not ``agents/<kind>.md`` for a known kind of agent.
        """
        path = PurePosixPath(relative)
        kinds = {f"{kind.value}{self.BRIEF_SUFFIX}": kind for kind in AgentKind}
        if path.parts[:-1] != (self.AGENTS_FOLDER,) or path.name not in kinds:
            self.logger.debug("The file %s is no agent brief.", relative)
            return None
        self.logger.debug("Mapping the agent brief %s to the project.", relative)
        return f"{OverrideFolder.DEFAULT_FOLDER}/{NeutralOverride(self.root).agent_path(kinds[path.name])}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def kind_of(self, path: Path) -> ShapingInputKind:
        """Tell whether a file is a personal variant or a project override.

        Args:
            path (Path): The file.

        Returns:
            ShapingInputKind: ``PERSONAL_VARIANT`` or ``OVERRIDE``.

        Raises:
            SEProposePathError: If the file lies below neither overrides folder.
        """
        return self._locate(path)[0]

    def relative(self, path: Path) -> str:
        """Give the path of a file below its overrides folder.

        Args:
            path (Path): The file.

        Returns:
            str: The POSIX path below the folder.

        Raises:
            SEProposePathError: If the file lies below neither overrides folder.
        """
        return self._locate(path)[1]

    def read(self, path: Path) -> bytes:
        """Read the bytes of an override.

        Args:
            path (Path): The file.

        Returns:
            bytes: Its content.

        Raises:
            SEProposeUnreadableError: If the file is missing, is no regular file, is a symbolic link or cannot be read.
        """
        action = "Give a regular file that you may read, not a folder nor a symbolic link."
        try:
            if path.is_symlink() or not path.is_file():
                self.logger.error("The override %s is no regular file.", path.name)
                raise SEProposeUnreadableError(f"The override {path.name} is no regular file.", action)
            content = path.read_bytes()
        except OSError as error:
            self.logger.error("Cannot read the override %s: %s.", path.name, type(error).__name__)
            raise SEProposeUnreadableError(f"The override {path.name} cannot be read.", action) from error
        self.logger.debug("Read the override %s.", path.name)
        return content

    def hash_of(self, content: bytes) -> str:
        """Hash the content of an override, as the step records hold it.

        Args:
            content (bytes): The content.

        Returns:
            str: The prefixed SHA-256 hex digest.
        """
        return f"{self.HASH_PREFIX}{sha256(content).hexdigest()}"

    def target_path(self, relative: str, kind: ShapingInputKind, level: OverrideLevel) -> str:
        """Map the path of an override to the target level.

        Args:
            relative (str): The path below its overrides folder.
            kind (ShapingInputKind): The kind of the file.
            level (OverrideLevel): The target level.

        Returns:
            str: The path relative to the root of the target repository.

        Raises:
            SEProposePathError: If the path is not valid at the level.
        """
        self.logger.debug("Mapping %s to the %s level.", relative, level.value)
        target: Optional[str] = None
        match (kind, level):
            case (ShapingInputKind.PERSONAL_VARIANT, OverrideLevel.PROJECT):
                target = self._agent_target(relative)
            case (ShapingInputKind.OVERRIDE, OverrideLevel.COMPANY):
                target = f"{CompanyConfig.OVERRIDES_FOLDER}/{relative}"
            case (ShapingInputKind.OVERRIDE, OverrideLevel.ENGINE):
                target = relative
        if target is None:
            self.logger.error("The path %s is not valid at the %s level.", relative, level.value)
            raise SEProposePathError(
                f"The path {relative} is not valid at the {level.value} level.",
                "Propose an agent brief to the project, or a project override to the company or the engine.",
            )
        return target
