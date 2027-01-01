from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional
from urllib.parse import urlsplit

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.config.company.exception import SECompanyLevelError
from hscaffold.core.config.exception import SEHarnessFileError, SEHarnessFileMissing
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.registry.exception import SERegistryError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.orchestrator.enums import SandboxRequirement
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy
from hscaffold.model.extension.pack.exception import SELanguagePackError
from hscaffold.model.module.ticket.run.sandbox.exception import SEInvalidSandboxHostCatalogException
from hscaffold.model.module.ticket.run.sandbox.sandbox import SandboxHostCatalog
from hscaffold.module.setup.generation.pack.exception import SEPackSetPackInvalid
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.run.sandbox.exception import SESandboxCatalogUnreadable, SESandboxConfigUnreadable


class SandboxPolicyReader:
    """Reads the sandbox policy of a ticket's agent runs (REQ-T13-15, D61).

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the hosts of each Git host.
        CONFIG_FILE (ClassVar[str]): The configuration file of the project.
        root (Path): The root folder of the project.
        packs (PackSet): The language packs of a configuration.
        app (AppConfigFile): The configuration file of the engine.
        cached (Optional[SandboxHostCatalog]): The catalogue, ``None`` until it is first read.
        logger (Logger): The logger of the reader.
    """

    SECTION: ClassVar[str] = "sandbox"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        root: Path,
        packs: Optional[PackSet] = None,
        app: Optional[AppConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The root folder of the project.
            packs (Optional[PackSet]): The language packs, a default set when ``None``.
            app (Optional[AppConfigFile]): The configuration file of the engine, the shipped one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.packs = packs if packs else PackSet()
        self.app = app if app else AppConfigFile()
        self.cached: Optional[SandboxHostCatalog] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _package_indexes(self, config: HarnessConfig) -> List[str]:
        """List the package indexes of the packs of a configuration.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[str]: The indexes of every pack, empty when the packs cannot be loaded.
        """
        try:
            indexes = [index for pack in self.packs.packs(config) for index in pack.package_indexes()]
        except (SELanguagePackError, SERegistryError, SEPackSetPackInvalid) as error:
            self.logger.warning("The language packs add no host to the sandbox: %s.", type(error).__name__)
            return []
        self.logger.debug("The language packs list %d package indexes.", len(indexes))
        return indexes

    ############################
    # Publicly Exposed Methods #
    ############################

    def catalog(self) -> SandboxHostCatalog:
        """Give the hosts of each Git host, as ``app.yaml`` lists them, read once.

        Returns:
            SandboxHostCatalog: The catalogue.

        Raises:
            SESandboxCatalogUnreadable: If ``app.yaml`` cannot be read, or has no valid ``sandbox`` section.
        """
        if self.cached is not None:
            return self.cached
        try:
            self.cached = SandboxHostCatalog.model_validate(self.app.section(self.SECTION))
        except (
            SEAppConfigUnreadable,
            SEAppConfigSectionMissing,
            SEInvalidSandboxHostCatalogException,
            ValidationError,
        ) as error:
            self.logger.error("Cannot read the sandbox section of app.yaml: %s.", type(error).__name__)
            raise SESandboxCatalogUnreadable(
                f"Cannot read the {self.SECTION!r} section of app.yaml.",
                "Reinstall the engine, or fix that section.",
            ) from error
        self.logger.debug("Read the sandbox catalogue.")
        return self.cached

    def hosts(self, config: HarnessConfig) -> List[str]:
        """List the network hosts an agent run of a project may reach.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[str]: The hosts of the Git host and of its site, and the package indexes, sorted and each once.

        Raises:
            SESandboxCatalogUnreadable: If the ``sandbox`` section of ``app.yaml`` cannot be read.
        """
        hosts = set(self.catalog().hosts_of(config.git.host))
        site = urlsplit(config.git.site).hostname if config.git.site else None
        if site:
            hosts.add(site)
        hosts.update(self._package_indexes(config))
        self.logger.debug("The sandbox allows %d hosts.", len(hosts))
        return sorted(hosts)

    def policy(self, config: HarnessConfig) -> SandboxPolicy:
        """Give the sandbox policy of a configuration.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            SandboxPolicy: The hosts, and whether the project requires the sandbox.

        Raises:
            SESandboxCatalogUnreadable: If the ``sandbox`` section of ``app.yaml`` cannot be read.
        """
        orchestrator = config.orchestrator
        required = orchestrator is not None and orchestrator.sandbox == SandboxRequirement.REQUIRED
        self.logger.debug("The project %s the sandbox.", "requires" if required else "does not require")
        return SandboxPolicy(hosts=self.hosts(config), required=required)

    def read(self) -> SandboxPolicy:
        """Read the sandbox policy of the project.

        Returns:
            SandboxPolicy: The policy of its ``harness.yaml``, the default one when it has none.

        Raises:
            SESandboxConfigUnreadable: If ``harness.yaml`` or its company level cannot be read or is invalid.
            SESandboxCatalogUnreadable: If the ``sandbox`` section of ``app.yaml`` cannot be read.
        """
        try:
            config = HarnessConfigFile().load(self.root / self.CONFIG_FILE)
        except SEHarnessFileMissing:
            self.logger.warning("The project has no %s, so the default sandbox policy applies.", self.CONFIG_FILE)
            return SandboxPolicy()
        except (SEHarnessFileError, SEInvalidHarnessConfigException, SECompanyLevelError) as error:
            self.logger.error("Cannot read %s: %s.", self.CONFIG_FILE, type(error).__name__)
            raise SESandboxConfigUnreadable(str(error), f"Fix {self.CONFIG_FILE}, then run again.") from error
        return self.policy(config)

    def apply(self, request: AgentRequest) -> AgentRequest:
        """Put the sandbox policy of the project on the request of an agent run.

        Args:
            request (AgentRequest): The request.

        Returns:
            AgentRequest: A copy of the request with the policy.

        Raises:
            SESandboxConfigUnreadable: If ``harness.yaml`` or its company level cannot be read or is invalid.
            SESandboxCatalogUnreadable: If the ``sandbox`` section of ``app.yaml`` cannot be read.
        """
        policy = self.read()
        self.logger.debug("Applying the sandbox policy to the run of task %s.", request.task_id)
        return request.model_copy(update={"sandbox": policy})
