from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, NoReturn, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEException
from hscaffold.core.skill.exception import SESkillPackInvalid, SESkillPackUnreadable
from hscaffold.model.core.skill.definition.definition import SkillDefinition


class SkillPackFile:
    """The reader of the skills of the neutral agent pack, in the skill templates (REQ-T05-15, D56).

    Attributes:
        OWNER (ClassVar[Tuple[str, ...]]): The folder of the templates that holds the skills.
        FILE_NAME (ClassVar[str]): The name of the file of a skill, in the folder of its name.
        BODY_KEY (ClassVar[str]): The key of the body, never written in the front matter.
        FRONT_MATTER_PATTERN (ClassVar[str]): What a text with a YAML front matter matches.
        app_config (AppConfigFile): The configuration file, beside which the templates are.
        logger (Logger): The logger of the reader.
        cache (Optional[List[SkillDefinition]]): The skills, once read.
    """

    OWNER: ClassVar[Tuple[str, ...]] = ("skill",)
    FILE_NAME: ClassVar[str] = "SKILL.md"
    BODY_KEY: ClassVar[str] = "body"
    FRONT_MATTER_PATTERN: ClassVar[str] = r"(?ms)\A---[ \t]*\n(.*?)^---[ \t]*$\n?(.*)\Z"

    def __init__(self, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the skills.

        Args:
            app_config (Optional[AppConfigFile]): The configuration file, the one shipped with the engine by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.app_config = app_config if app_config else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)
        self.cache: Optional[List[SkillDefinition]] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse_unreadable(self, path: Path, cause: Exception) -> NoReturn:
        """Refuse a path that cannot be read.

        Args:
            path (Path): The folder or file.
            cause (Exception): The error met.

        Raises:
            SESkillPackUnreadable: Always.
        """
        self.logger.error("Cannot read the skills at %s: %s.", path, type(cause).__name__)
        raise SESkillPackUnreadable(
            f"Cannot read the skills at {path}.",
            "Check that it is there, in UTF-8, and that you may read it.",
        ) from cause

    def _text(self, name: str) -> str:
        """Read the file of one skill.

        Args:
            name (str): The name of the skill.

        Returns:
            str: The text of the file.

        Raises:
            SESkillPackUnreadable: If the file cannot be read.
        """
        path = self.path(name)
        self.logger.debug("Reading %s.", path)
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self._refuse_unreadable(path, error)

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self) -> Path:
        """Give the folder of the skill templates.

        Returns:
            Path: The folder.
        """
        return self.app_config.templates(*self.OWNER)

    def names(self) -> List[str]:
        """Give the names of the skills.

        Returns:
            List[str]: The sorted names of the sub-folders that hold a skill file.

        Raises:
            SESkillPackUnreadable: If the folder of the skills cannot be read.
        """
        folder = self.folder()
        try:
            names = sorted(path.name for path in folder.iterdir() if (path / self.FILE_NAME).is_file())
        except OSError as error:
            self._refuse_unreadable(folder, error)
        self.logger.debug("Found %d skills in %s.", len(names), folder)
        return names

    def path(self, name: str) -> Path:
        """Give the file of one skill.

        Args:
            name (str): The name of the skill.

        Returns:
            Path: The file.
        """
        return self.folder() / name / self.FILE_NAME

    def parse(self, name: str, text: str) -> SkillDefinition:
        """Read one skill from a Markdown text with a YAML front matter.

        Args:
            name (str): The name of the folder of the skill.
            text (str): The front matter (name, description, optional side-effects) followed by the body.

        Returns:
            SkillDefinition: The skill.

        Raises:
            SESkillPackInvalid: If the front matter is missing or unreadable, the skill is invalid or its name is
                not ``name``.
        """
        match = re.match(self.FRONT_MATTER_PATTERN, text)
        try:
            front: JsonValue = yaml.safe_load(match.group(1)) if match else None
            if match and isinstance(front, dict) and self.BODY_KEY not in front:
                skill = SkillDefinition.model_validate({**front, self.BODY_KEY: match.group(2)})
                if skill.name == name:
                    self.logger.debug("Parsed the skill %s.", skill.name)
                    return skill
        except (SEException, ValueError, yaml.YAMLError) as error:
            self.logger.error("Invalid skill %r: %s.", name, type(error).__name__)
            raise SESkillPackInvalid(
                f"Invalid skill {name!r}.",
                "Give it a front matter with its name and description, then its instructions.",
            ) from error
        self.logger.error("The skill %r has no front matter under its name.", name)
        raise SESkillPackInvalid(
            f"The skill {name!r} has no front matter under its name.",
            "Open it with a YAML mapping between two --- lines, whose name is the name of its folder.",
        )

    def read(self) -> List[SkillDefinition]:
        """Read every skill, once.

        Returns:
            List[SkillDefinition]: The skills, in the order of ``names``.

        Raises:
            SESkillPackUnreadable: If the folder or a file cannot be read.
            SESkillPackInvalid: If a skill is invalid.
        """
        if self.cache is None:
            self.cache = [self.parse(name, self._text(name)) for name in self.names()]
            self.logger.info("Read %d skills.", len(self.cache))
        return list(self.cache)
