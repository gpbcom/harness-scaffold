from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.ai.tool.enums import AiToolId, AiToolScope
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.core.config.module.config import ModulesConfig
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.core.config.project.config import ProjectConfig
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.module.adoption.install.exception import SEInstallError


class AdoptedConfig:
    """The harness.yaml of an adopted project, built from its scan and rendered, never written.

    Attributes:
        registry (Registry): The registry that names the installed language packs and Git host adapters.
        logger (Logger): The logger of the class.

    Notes:
        - **No credential is ever set**, only names of packs, hosts and tools.
    """

    def __init__(self, registry: Registry, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            registry (Registry): The registry of the installed packs and adapters.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.registry = registry
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _languages(self, scan: ScanResult) -> List[LanguageConfig]:
        """Keep the scanned languages that have an installed pack.

        Args:
            scan (ScanResult): The scan of the project.

        Returns:
            List[LanguageConfig]: One entry per such language, in the order of the scan.
        """
        packs = self.registry.names(RegistryKind.LANGUAGE_PACK)
        kept = [LanguageConfig(id=language.id) for language in scan.languages if language.id in packs]
        self.logger.debug("Kept %d of %d scanned languages.", len(kept), len(scan.languages))
        return kept

    def _host(self, scan: ScanResult) -> GitHost:
        """Give the Git host of the scan.

        Args:
            scan (ScanResult): The scan of the project.

        Returns:
            GitHost: The host of the registered adapter found, a plain Git remote otherwise.
        """
        name = scan.host.adapter_id if scan.host else None
        known = {host.value: host for host in GitHost}
        if name is not None and name in known and name in self.registry.names(RegistryKind.GIT_HOST):
            self.logger.debug("The Git host is %s.", name)
            return known[name]
        self.logger.warning("No registered Git host was found, so a plain Git remote is set.")
        return GitHost.PLAIN

    def _tools(self, scan: ScanResult) -> List[AiToolConfig]:
        """Install each scanned AI tool in the project (D24).

        Args:
            scan (ScanResult): The scan of the project.

        Returns:
            List[AiToolConfig]: One entry per tool harness.yaml can name, at project scope.
        """
        known = {tool.value: tool for tool in AiToolId}
        tools = [
            AiToolConfig(id=known[found.id], scope=AiToolScope.PROJECT) for found in scan.ai_tools if found.id in known
        ]
        if len(tools) < len(scan.ai_tools):
            self.logger.warning("Left out %d AI tools harness.yaml cannot name.", len(scan.ai_tools) - len(tools))
        self.logger.debug("Kept %d AI tools.", len(tools))
        return tools

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(self, state: AdoptState) -> HarnessConfig:
        """Build the configuration of the adopted project from its scan.

        Args:
            state (AdoptState): The state of the adoption.

        Returns:
            HarnessConfig: The configuration, without a rules section.

        Raises:
            SEInstallError: When the state holds no scan.
        """
        scan = state.scan
        if scan is None:
            self.logger.error("The adoption holds no scan.")
            raise SEInstallError(
                "The adoption holds no scan of the project.",
                "Run the scan of the adoption before the installation.",
            )
        config = HarnessConfig.model_validate(
            {
                "project": ProjectConfig(name=state.root.name),
                "languages": self._languages(scan),
                "git": GitConfig(host=self._host(scan)),
                "project-management": ProjectManagementConfig(tool=ProjectManagementTool.NONE),
                "ai-tools": self._tools(scan),
                "modules": ModulesConfig(),
                "extends": state.extends,
            }
        )
        self.logger.info("Built the configuration from the scan.")
        return config

    def text(self, config: HarnessConfig) -> str:
        """Render the configuration as the text of harness.yaml.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            str: The YAML text.
        """
        return HarnessConfigFile().dump(config)
