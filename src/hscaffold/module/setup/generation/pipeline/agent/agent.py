"""The report of the AI tools that have no settings file for CI."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation


class CiSettingsReport:
    """Report each configured AI tool that has no settings file for CI (REQ-T13-05, REQ-T05-07).

    Attributes:
        OPERATION (ClassVar[str]): The operation of each degradation.
        NO_FILE (ClassVar[str]): The reason, with the tool's name.
        PASSED_TOOLS (ClassVar[str]): What is done instead for a tool with a headless run.
        NO_AGENT (ClassVar[str]): What is done instead for a tool without one.
        lookup (AdapterLookup): Finds the adapters the configuration names.
        logger (Logger): Logger of the report.

    Notes:
        - An adapter has a CI settings file when a file of the CI kind, at the project scope, is written from one of
          its templates: a template carries no kind, its file does.
    """

    OPERATION: ClassVar[str] = "ci-settings"
    NO_FILE: ClassVar[str] = "The AI tool {name} has no settings file for CI."
    PASSED_TOOLS: ClassVar[str] = "The role's tools are passed with the allowed tools of its headless command."
    NO_AGENT: ClassVar[str] = "No agent of this tool is started in CI."

    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None:
        """Create the report.

        Args:
            lookup (Optional[AdapterLookup]): Finds the adapters, a new lookup when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.lookup = lookup if lookup else AdapterLookup()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _has_ci_settings(self, adapter: AiToolAdapter, config: HarnessConfig) -> bool:
        """Say whether a tool has a settings file for CI.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            bool: Whether one of its templates is written to a file of the CI kind.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
            SESkillPackUnreadable: When the skills of the adapter cannot be read.
            SESkillPackInvalid: When a skill is invalid.
        """
        if AiToolScope.PROJECT not in [spec.name for spec in adapter.scopes()]:
            self.logger.debug("%s declares no project scope.", adapter.ID)
            return False
        held = {template.id for template in adapter.templates()}
        files = adapter.files(config, AiToolScope.PROJECT)
        found = any(spec.kind == FileKind.CI and spec.template in held for spec in files)
        self.logger.debug("Looked for the CI settings file of %s.", adapter.ID)
        return found

    def _lack(self, adapter: AiToolAdapter) -> Degradation:
        """Describe the missing CI settings file of one tool.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.

        Returns:
            Degradation: The lack, with what is done instead.
        """
        self.logger.warning("The AI tool %s has no settings file for CI.", adapter.ID)
        headless = AdapterCapability.HEADLESS in adapter.CAPABILITIES
        return Degradation(
            operation=self.OPERATION,
            reason=self.NO_FILE.format(name=adapter.DISPLAY_NAME),
            instead=self.PASSED_TOOLS if headless else self.NO_AGENT,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def lacks(self, config: HarnessConfig) -> List[Degradation]:
        """List the configured AI tools that have no settings file for CI.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[Degradation]: One lack per tool without the file, each tool once, project scope first.

        Raises:
            SESkillCatalogInvalid: When the catalogue of the harness commands is invalid.
            SESkillPackUnreadable: When the skills of an adapter cannot be read.
            SESkillPackInvalid: When a skill is invalid.
        """
        adapters: Dict[str, AiToolAdapter] = {}
        for scope in self.lookup.scopes(config, None):
            for adapter in self.lookup.ai_tools(config, scope, None):
                adapters.setdefault(adapter.ID, adapter)
        found = [self._lack(adapter) for adapter in adapters.values() if not self._has_ci_settings(adapter, config)]
        self.logger.info("Found %d AI tools without a settings file for CI.", len(found))
        return found
