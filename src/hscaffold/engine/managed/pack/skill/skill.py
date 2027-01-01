from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# Third-party imports
import yaml

# First-party imports
from hscaffold.engine.managed.pack.pack import PinnedPacks
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class PackSkillRender:
    """The skill files of the pinned skill packs, for one AI tool (REQ-T01-12, REQ-T13-09).

    Attributes:
        TEMPLATE_PREFIX (ClassVar[str]): The first part of the template id of a pack skill.
        packs (PinnedPacks): The pinned packs.
        logger (Logger): The logger of the class.

    Notes:
        - **No content of a skill is ever logged**, only names and counts.
    """

    TEMPLATE_PREFIX: ClassVar[str] = "pack-skill"

    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None:
        """Create the render of the pack skills.

        Args:
            packs (PinnedPacks): The pinned packs.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.packs = packs
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _template(self, pin: PackPin, skill: SkillDefinition) -> str:
        """Give the template id of one pack skill.

        Args:
            pin (PackPin): The pin of the pack.
            skill (SkillDefinition): The skill.

        Returns:
            str: The template id.
        """
        return f"{self.TEMPLATE_PREFIX}/{pin.name}/{skill.name}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]:
        """List the skill files of the packs for a tool at a scope.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.
            scope (AiToolScope): The scope to generate for.

        Returns:
            List[FileSpec]: One file per pinned skill, none for a tool or a scope without skills.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
            SEPackSourceError: When the pinned packs cannot be read.
        """
        kinds = adapter.scope(scope).kinds
        if AdapterCapability.SKILLS not in adapter.CAPABILITIES or FileKind.SKILL not in kinds:
            self.logger.debug("%s takes no pack skill at %s.", adapter.ID, scope.value)
            return []
        specs = [
            FileSpec(
                kind=FileKind.SKILL,
                path=adapter.target_path(FileKind.SKILL, skill.name, scope),
                template=self._template(pin, skill),
                template_version=f"{pin.version}+{pin.hash}",
                repository_only=False,
            )
            for pin, skill in self.packs.skills()
        ]
        self.logger.debug("%d pack skill files for %s.", len(specs), adapter.ID)
        return specs

    def text(self, spec: FileSpec) -> Optional[str]:
        """Give the text of the skill file of a pack skill.

        Args:
            spec (FileSpec): The file.

        Returns:
            Optional[str]: The front matter of name and description then the body, or ``None`` when the file is no
                pinned skill of a pack.

        Raises:
            SEPackSourceError: When the pinned packs cannot be read.
        """
        if spec.template.partition("/")[0] != self.TEMPLATE_PREFIX:
            self.logger.debug("%s is no pack skill.", spec.path)
            return None
        for pin, skill in self.packs.skills():
            if self._template(pin, skill) == spec.template:
                front = {"name": skill.name, "description": skill.description}
                header = yaml.safe_dump(
                    front, sort_keys=False, allow_unicode=True, width=AiToolAdapter.FRONT_MATTER_WIDTH_CHARS
                )
                self.logger.debug("Wrote the pack skill %s.", skill.name)
                body = skill.body.strip("\n")
                return f"---\n{header}---\n\n{body}\n"
        self.logger.warning("No pinned pack holds the skill of %s.", spec.path)
        return None
