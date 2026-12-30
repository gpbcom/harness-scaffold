from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class NeutralOverride:
    """The overrides of the neutral source, applied before any AI tool adapter renders it (REQ-T05-15).

    Attributes:
        AGENT_FOLDER (ClassVar[str]): The folder of the overrides of the agents.
        SKILL_FOLDER (ClassVar[str]): The folder of the overrides of the skills.
        SKILL_FILE (ClassVar[str]): The name of the file of a skill.
        overrides (OverrideFolder): The overrides folder of the scope.
        found (Set[str]): The paths of the overrides applied so far.
        logger (Logger): The logger of the class.

    Notes:
        - **The content of an override or of its target is never logged**, only paths.
    """

    AGENT_FOLDER: ClassVar[str] = "agent"
    SKILL_FOLDER: ClassVar[str] = "skill"
    SKILL_FILE: ClassVar[str] = "SKILL.md"

    def __init__(self, root: Path, overrides: Optional[OverrideFolder] = None, logger: Optional[Logger] = None) -> None:
        """Create the neutral overrides of a scope, reading nothing.

        Args:
            root (Path): The root of the scope.
            overrides (Optional[OverrideFolder]): The overrides folder, the default one of ``root`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.overrides = overrides if overrides else OverrideFolder(root)
        self.found: Set[str] = set()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _merged(self, path: str, generated: str) -> Optional[str]:
        """Merge the override of a neutral path into a text, and record it.

        Args:
            path (str): The neutral override path.
            generated (str): The text of the neutral source.

        Returns:
            Optional[str]: The merged text, or ``None`` when there is no override.

        Raises:
            SEOverrideInvalid: If the override cannot be read or merged.
        """
        override = self.overrides.read(path)
        if override is None:
            self.logger.debug("No neutral override at %s.", path)
            return None
        merged = self.overrides.merge_override(generated, override)
        self.found.add(path)
        self.logger.info("Applied the neutral override %s.", path)
        return merged

    ############################
    # Publicly Exposed Methods #
    ############################

    def agent_path(self, kind: AgentKind) -> str:
        """Give the override path of an agent.

        Args:
            kind (AgentKind): The kind of agent.

        Returns:
            str: The path relative to the overrides folder.
        """
        return f"{self.AGENT_FOLDER}/{kind.value}.md"

    def skill_path(self, name: str) -> str:
        """Give the override path of a skill.

        Args:
            name (str): The name of the skill.

        Returns:
            str: The path relative to the overrides folder.
        """
        return f"{self.SKILL_FOLDER}/{name}/{self.SKILL_FILE}"

    def agent(self, definition: AgentDefinition) -> AgentDefinition:
        """Apply the override of an agent to its instructions.

        Args:
            definition (AgentDefinition): The definition of the neutral pack.

        Returns:
            AgentDefinition: A copy with the merged instructions, or ``definition`` when it has no override.

        Raises:
            SEOverrideInvalid: If the override cannot be read or merged.
        """
        merged = self._merged(self.agent_path(definition.kind), definition.instructions)
        if merged is None:
            return definition
        self.logger.debug("Changed the instructions of the %s agent.", definition.kind.value)
        return definition.model_copy(update={"instructions": merged})

    def skill(self, name: str, text: str) -> str:
        """Apply the override of a skill to its text.

        Args:
            name (str): The name of the skill.
            text (str): The text of the skill file of the neutral source.

        Returns:
            str: The merged text, or ``text`` when it has no override.

        Raises:
            SEOverrideInvalid: If the override cannot be read or merged, or the name leaves the overrides folder.
        """
        merged = self._merged(self.skill_path(name), text)
        self.logger.debug("Resolved the text of the skill %s.", name)
        return text if merged is None else merged

    def applied(self) -> List[str]:
        """List the neutral overrides applied so far.

        Returns:
            List[str]: The override paths, sorted.
        """
        return sorted(self.found)
