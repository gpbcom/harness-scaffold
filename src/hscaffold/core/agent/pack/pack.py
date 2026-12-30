from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, NoReturn, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.agent.exception import (
    SEAgentPackBodyMissing,
    SEAgentPackFileInvalid,
    SEAgentPackFileUnreadable,
    SEAgentPackSectionInvalid,
)
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEException
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class AgentPackFile:
    """The reader of an agent pack, the shipped one or one installed from Git (REQ-T05-15, D56).

    Attributes:
        SECTION (ClassVar[str]): The key of the section of app.yaml that holds the shipped pack.
        BODY_OWNER (ClassVar[Tuple[str, ...]]): The folder of the templates that holds the shipped instructions.
        PACK_FOLDER (ClassVar[str]): The folder of the agent files in a pack installed from Git.
        BODY_SUFFIX (ClassVar[str]): The suffix of a file of instructions or of an agent.
        SECTION_KEYS (ClassVar[Tuple[str, ...]]): The keys of the section.
        TEXT_KEYS (ClassVar[Tuple[str, ...]]): The keys of a definition that are never written beside its other
            values, as the reader gives them.
        FRONT_MATTER_PATTERN (ClassVar[str]): What a text with a YAML front matter matches.
        app_config (AppConfigFile): The configuration file to read.
        logger (Logger): The logger of the reader.
        cache (Optional[AgentPack]): The shipped pack, once read.
    """

    SECTION: ClassVar[str] = "agent-pack"
    BODY_OWNER: ClassVar[Tuple[str, ...]] = ("agent",)
    PACK_FOLDER: ClassVar[str] = "agent"
    BODY_SUFFIX: ClassVar[str] = ".md"
    SECTION_KEYS: ClassVar[Tuple[str, ...]] = ("name", "kinds")
    TEXT_KEYS: ClassVar[Tuple[str, ...]] = ("kind", "instructions")
    FRONT_MATTER_PATTERN: ClassVar[str] = r"(?ms)\A---[ \t]*\n(.*?)^---[ \t]*$\n?(.*)\Z"

    def __init__(self, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of agent packs.

        Args:
            app_config (Optional[AppConfigFile]): The configuration file, the one shipped with the engine by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.app_config = app_config if app_config else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)
        self.cache: Optional[AgentPack] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse_section(self, problem: str, cause: Optional[Exception] = None) -> NoReturn:
        """Refuse the section of the configuration file.

        Args:
            problem (str): What is wrong, as a sentence.
            cause (Optional[Exception]): The error that shows it, if any.

        Raises:
            SEAgentPackSectionInvalid: Always.
        """
        self.logger.error("Invalid %s section in %s: %s", self.SECTION, self.app_config.path, problem)
        raise SEAgentPackSectionInvalid(
            f"Invalid {self.SECTION} section in {self.app_config.path}: {problem}",
            "Give it a name and its kinds, each with its description, tier, tools and handoff.",
        ) from cause

    def _body(self, kind: AgentKind) -> str:
        """Read the instructions of a shipped kind of agent.

        Args:
            kind (AgentKind): The kind of agent.

        Returns:
            str: The text of the body file.

        Raises:
            SEAgentPackBodyMissing: If the file is missing or cannot be read.
        """
        path = self.body_path(kind)
        self.logger.debug("Reading %s.", path)
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEAgentPackBodyMissing(
                f"The {kind.value} agent has no body to read at {path}.",
                "Add the file, in UTF-8, or remove the kind from the section.",
            ) from error

    def _definition(self, kind: str, entry: JsonValue) -> AgentDefinition:
        """Build the definition of one kind of the section.

        Args:
            kind (str): The key of the entry.
            entry (JsonValue): The entry of the section.

        Returns:
            AgentDefinition: The definition, with the instructions of its body file.

        Raises:
            SEAgentPackSectionInvalid: If the kind or the entry is invalid.
            SEAgentPackBodyMissing: If the kind has no body file.
        """
        self.logger.debug("Reading the definition of %r.", kind)
        if not isinstance(entry, dict) or any(key in entry for key in self.TEXT_KEYS):
            self._refuse_section(f"The entry of {kind!r} is not a mapping of the values of a definition.")
        try:
            member = AgentKind(kind)
        except ValueError as error:
            self._refuse_section(f"The kind {kind!r} is unknown.", error)
        body = self._body(member)
        try:
            return AgentDefinition.model_validate({**entry, "kind": kind, "instructions": body})
        except (SEException, ValidationError) as error:
            self._refuse_section(f"The definition of {kind!r} is invalid.", error)

    ############################
    # Publicly Exposed Methods #
    ############################

    def body_path(self, kind: AgentKind) -> Path:
        """Give the file of the instructions of a shipped kind of agent.

        Args:
            kind (AgentKind): The kind of agent.

        Returns:
            Path: The file in the agent templates.
        """
        return self.app_config.templates(*self.BODY_OWNER) / f"{kind.value}{self.BODY_SUFFIX}"

    def read(self) -> AgentPack:
        """Read the pack of the configuration file, once.

        Returns:
            AgentPack: The pack, its agents in the order of the section.

        Raises:
            SEAgentPackSectionInvalid: If the section is missing, is not a mapping or holds an invalid definition.
            SEAgentPackBodyMissing: If a kind has no body file.
        """
        if self.cache:
            return self.cache
        try:
            section = self.app_config.section(self.SECTION)
        except SEException as error:
            self._refuse_section("The section cannot be read.", error)
        if not isinstance(section, dict) or sorted(section) != sorted(self.SECTION_KEYS):
            self._refuse_section("The section is not a mapping of a name and kinds.")
        kinds = section["kinds"]
        if not isinstance(kinds, dict):
            self._refuse_section("The kinds are not a mapping.")
        agents = [self._definition(kind, entry) for kind, entry in kinds.items()]
        try:
            self.cache = AgentPack.model_validate({"name": section["name"], "agents": agents})
        except (SEException, ValidationError) as error:
            self._refuse_section("The pack is invalid.", error)
        self.logger.info("Read the agent pack %s of %d agents.", self.cache.name, len(agents))
        return self.cache

    def parse(self, kind: str, text: str) -> AgentDefinition:
        """Read the definition of one agent from a Markdown text with a YAML front matter.

        Args:
            kind (str): The kind of agent.
            text (str): The front matter (description, tier, tools, handoff) followed by the instructions.

        Returns:
            AgentDefinition: The definition.

        Raises:
            SEAgentPackFileInvalid: If the front matter is missing or unreadable, or the definition is invalid.
        """
        match = re.match(self.FRONT_MATTER_PATTERN, text)
        try:
            front: JsonValue = yaml.safe_load(match.group(1)) if match else None
            if match and isinstance(front, dict) and not any(key in front for key in self.TEXT_KEYS):
                definition = AgentDefinition.model_validate({**front, "kind": kind, "instructions": match.group(2)})
                self.logger.debug("Parsed the %s agent.", definition.kind.value)
                return definition
        except (SEException, ValueError, yaml.YAMLError) as error:
            self.logger.error("Invalid %r agent: %s.", kind, type(error).__name__)
            raise SEAgentPackFileInvalid(
                f"Invalid {kind!r} agent.",
                "Give it a front matter with a description, tier, tools and handoff, then its instructions.",
            ) from error
        self.logger.error("The %r agent has no front matter of a definition.", kind)
        raise SEAgentPackFileInvalid(
            f"The {kind!r} agent has no front matter of a definition.",
            "Open it with a YAML mapping between two --- lines.",
        )

    def read_folder(self, folder: Path) -> AgentPack:
        """Read a pack installed from Git.

        Args:
            folder (Path): The folder of the pack, whose name is the name of the pack.

        Returns:
            AgentPack: The pack, its agents in the order of ``AgentKind``.

        Raises:
            SEAgentPackFileUnreadable: If the folder or a file cannot be read.
            SEAgentPackFileInvalid: If an agent or the name of the folder is invalid.

        Notes:
            - A file of the agent folder named after no kind is left out, with a warning.
        """
        place = folder / self.PACK_FOLDER
        self.logger.debug("Reading the agent pack of %s.", folder)
        try:
            files = {path.name: path for path in place.iterdir()}
            texts = {
                kind: files.pop(f"{kind.value}{self.BODY_SUFFIX}").read_text(encoding="utf-8")
                for kind in AgentKind
                if f"{kind.value}{self.BODY_SUFFIX}" in files
            }
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read the agent pack of %s: %s.", folder, type(error).__name__)
            raise SEAgentPackFileUnreadable(
                f"Cannot read the agent pack of {folder}.",
                f"Check that it holds a folder {self.PACK_FOLDER} of files in UTF-8 that you may read.",
            ) from error
        if files:
            self.logger.warning("Left out of %s, named after no kind: %s.", place, ", ".join(sorted(files)))
        agents = [self.parse(kind.value, text) for kind, text in texts.items()]
        try:
            pack = AgentPack(name=folder.name, agents=agents)
        except (SEException, ValidationError) as error:
            self.logger.error("Invalid agent pack in %s: %s.", folder, type(error).__name__)
            raise SEAgentPackFileInvalid(
                f"Invalid agent pack in {folder}.",
                "Give its folder a name in kebab-case.",
            ) from error
        self.logger.info("Read the agent pack %s of %d agents.", pack.name, len(agents))
        return pack
