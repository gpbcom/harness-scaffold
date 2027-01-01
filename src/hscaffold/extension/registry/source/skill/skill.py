from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.skill.exception import SESkillPackInvalid
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.extension.registry.source.exception import SEPackSourceContentError
from hscaffold.extension.registry.source.layout.layout import PackLayout
from hscaffold.model.core.skill.definition.definition import SkillDefinition


class PackSkillFile:
    """The skills of a skill pack, each a folder in the Agent Skills layout (REQ-T01-12).

    Attributes:
        skills (SkillPackFile): What parses a skill file, as for the skills of the engine.
        logger (Logger): The logger of the class.

    Notes:
        - **No content of a file is ever logged**, only paths and type names.
    """

    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            skills (Optional[SkillPackFile]): What parses a skill file.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.skills = skills if skills else SkillPackFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _skill(self, folder: Path, name: str) -> SkillDefinition:
        """Read the skill file of one skill folder.

        Args:
            folder (Path): The folder of the pack.
            name (str): The name of the skill folder.

        Returns:
            SkillDefinition: The skill.

        Raises:
            SEPackSourceContentError: When the file is unreadable or invalid, or names another skill than its folder.
        """
        relative = f"{PackLayout.SKILL_FOLDER}/{name}/{PackLayout.SKILL_FILE}"
        try:
            text = (folder / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", folder / relative, type(error).__name__)
            raise SEPackSourceContentError(
                f"Cannot read {relative} in {folder}.",
                "Give every skill folder a skill file in UTF-8, then tag a new version.",
            ) from error
        try:
            skill = self.skills.parse(name, text)
        except SESkillPackInvalid as error:
            reason = error.__cause__.cause if isinstance(error.__cause__, SEException) else error.cause
            self.logger.error("Invalid skill file %s: %s.", folder / relative, type(error).__name__)
            raise SEPackSourceContentError(f"Invalid {relative} in {folder}: {reason}", error.action) from error
        self.logger.debug("Read the skill %s.", skill.name)
        return skill

    ############################
    # Publicly Exposed Methods #
    ############################

    def names(self, folder: Path) -> List[str]:
        """Give the names of the skill folders of a pack.

        Args:
            folder (Path): The folder of the pack.

        Returns:
            List[str]: The sorted names of the ``skills/<name>/`` folders, none when there is no ``skills`` folder.

        Raises:
            SEPackSourceContentError: When the ``skills`` folder cannot be read.
        """
        skills = folder / PackLayout.SKILL_FOLDER
        try:
            names = sorted(path.name for path in skills.iterdir() if path.is_dir()) if skills.is_dir() else []
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", skills, type(error).__name__)
            raise SEPackSourceContentError(
                f"Cannot read the folder {PackLayout.SKILL_FOLDER} in {folder}.",
                "Check that you may read every folder of the pack.",
            ) from error
        self.logger.debug("Found %d skill folders in %s.", len(names), skills)
        return names

    def read(self, folder: Path) -> List[SkillDefinition]:
        """Read every skill of a pack.

        Args:
            folder (Path): The folder of the pack.

        Returns:
            List[SkillDefinition]: The skills, in the order of ``names``.

        Raises:
            SEPackSourceContentError: When there is no skill, or a skill file is unreadable or invalid.
        """
        names = self.names(folder)
        if not names:
            self.logger.error("The pack at %s has no skill.", folder)
            raise SEPackSourceContentError(
                f"The pack at {folder} has no skill.",
                f"Add {PackLayout.SKILL_FOLDER}/<name>/{PackLayout.SKILL_FILE}, then tag a new version.",
            )
        skills = [self._skill(folder, name) for name in names]
        self.logger.info("Read %d skills from %s.", len(skills), folder)
        return skills
