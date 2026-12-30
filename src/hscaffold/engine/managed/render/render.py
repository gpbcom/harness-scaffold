from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.engine.managed.agent.agent import AgentPackResolver
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.override.neutral.neutral import NeutralOverride
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class AdapterFileRender:
    """The text of one file of an AI tool adapter, the same for an upgrade and an init (REQ-T05-15, REQ-T13-13).

    Attributes:
        agents (AgentPackResolver): The agent pack of the project.
        neutral (NeutralOverride): The overrides of the neutral source.
        logger (Logger): The logger of the class.

    Notes:
        - It writes nothing.
        - **No file content is ever logged**, only paths.
    """

    def __init__(
        self,
        scope_root: Path,
        agents: Optional[AgentPackResolver] = None,
        neutral: Optional[NeutralOverride] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the render of a scope, reading nothing.

        Args:
            scope_root (Path): The root of the scope.
            agents (Optional[AgentPackResolver]): The agent pack, the one of ``scope_root`` by default.
            neutral (Optional[NeutralOverride]): The neutral overrides, those of ``scope_root`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.agents = agents if agents else AgentPackResolver(scope_root)
        self.neutral = neutral if neutral else NeutralOverride(scope_root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _definition(self, adapter: AiToolAdapter, spec: FileSpec) -> Optional[AgentDefinition]:
        """Find the agent of the neutral pack that a file is written from.

        Args:
            adapter (AiToolAdapter): The adapter of the file.
            spec (FileSpec): The file.

        Returns:
            Optional[AgentDefinition]: The agent, or ``None`` when the file is written from a template.

        Raises:
            SEAgentPackSectionInvalid: If the shipped section is invalid.
            SEAgentPackBodyMissing: If a shipped kind has no body file.
            SEPackSourceLockError: When a pinned pack's folder is missing or does not match its hash.
            SEAgentPackFileUnreadable: If a pinned pack cannot be read.
            SEAgentPackFileInvalid: If a pinned pack is invalid.
        """
        prefix, _, name = spec.template.partition("/")
        kinds = {kind.value for kind in AgentKind}
        if spec.kind != FileKind.AGENT or prefix != adapter.AGENT_TEMPLATE_PREFIX or name not in kinds:
            self.logger.debug("%s is written from a template.", spec.path)
            return None
        definition = self.pack().agent(AgentKind(name))
        self.logger.debug("Looked up the %s agent for %s.", name, spec.path)
        return definition

    def _templated(
        self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig
    ) -> str:
        """Render the template of a file, with the neutral override of a skill.

        Args:
            adapter (AiToolAdapter): The adapter of the file.
            spec (FileSpec): The file.
            templates (Sequence[Template]): The templates of the adapter.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            str: The rendered text.

        Raises:
            SETemplateNotFound: If no template has the id of the file's template.
            SETemplateVariableMissing: If a placeholder has no value.
            SETemplateVariableInvalid: If a placeholder names a mapping or a list.
            SEOverrideInvalid: If the override of the skill cannot be read or merged.
        """
        text = TemplateRenderer(list(templates)).render(spec.template, config).text
        prefix, _, name = spec.template.partition("/")
        if prefix != adapter.SKILL_TEMPLATE_PREFIX or not name:
            self.logger.debug("%s takes no neutral override.", spec.path)
            return text
        self.logger.debug("Applying the neutral override of the skill %s.", name)
        return self.neutral.skill(name, text)

    ############################
    # Publicly Exposed Methods #
    ############################

    def pack(self) -> AgentPack:
        """Give the agent pack of the project, read once by the resolver.

        Returns:
            AgentPack: The resolved pack.

        Raises:
            SEAgentPackSectionInvalid: If the shipped section is invalid.
            SEAgentPackBodyMissing: If a shipped kind has no body file.
            SEPackSourceLockError: When a pinned pack's folder is missing or does not match its hash.
            SEAgentPackFileUnreadable: If a pinned pack cannot be read.
            SEAgentPackFileInvalid: If a pinned pack is invalid.
        """
        return self.agents.resolve()

    def render(
        self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig
    ) -> str:
        """Render the text of one file of an adapter.

        Args:
            adapter (AiToolAdapter): The adapter of the file.
            spec (FileSpec): The file.
            templates (Sequence[Template]): The templates of the adapter.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            str: The text of the file, finished by the adapter.

        Raises:
            SEAgentPackSectionInvalid: If the shipped section is invalid.
            SEAgentPackBodyMissing: If a shipped kind has no body file.
            SEPackSourceLockError: When a pinned pack's folder is missing or does not match its hash.
            SEAgentPackFileUnreadable: If a pinned pack cannot be read.
            SEAgentPackFileInvalid: If a pinned pack is invalid.
            SEAdapterTierUnknown: When the tool has tiers but no model for the agent's tier.
            SETemplateNotFound: If no template has the id of the file's template.
            SETemplateVariableMissing: If a placeholder has no value.
            SETemplateVariableInvalid: If a placeholder names a mapping or a list.
            SEOverrideInvalid: If a neutral override cannot be read or merged.
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
            SESkillPackUnreadable: When the skills cannot be read.
            SESkillPackInvalid: When a skill is invalid.
        """
        definition = self._definition(adapter, spec)
        if definition is None:
            text = self._templated(adapter, spec, templates, config)
        else:
            text = adapter.render_agent(self.neutral.agent(definition))
        finished = adapter.finish_file(spec, text)
        self.logger.info("Rendered %s.", spec.path)
        return finished
