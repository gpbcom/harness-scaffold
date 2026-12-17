from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional, Type

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.exception import SERegistryContractError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.registry.enums import RegistryKind


class HostResolver:
    """Finds the Git host adapter of ``git.host`` through the registry (I-T01-03, I-T03-01).

    Attributes:
        registry (Registry): The registry the adapter class is asked of.
        logger (Logger): Logger of the resolver.

    Notes:
        - **The resolver names no host**: the configured value is the registry name.
    """

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the resolver.

        Args:
            registry (Optional[Registry]): The registry to ask, one for the Git host contract when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.registry = registry if registry else Registry(contracts=[GitHostAdapter.CONTRACT])
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def adapter_class(self, config: HarnessConfig) -> Type[GitHostAdapter]:
        """Find the adapter class of the configured host.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            Type[GitHostAdapter]: The registered adapter class.

        Raises:
            SERegistryContractError: When the registered class is no Git host adapter.
        """
        host = config.git.host.value
        found = self.registry.get(RegistryKind.GIT_HOST, host)
        if not (isinstance(found, type) and issubclass(found, GitHostAdapter)):
            self.logger.error("Class registered for host %s is no Git host adapter.", host)
            raise SERegistryContractError(
                f"The class registered for the Git host {host!r} is not a Git host adapter.",
                f"Install a version of the {host!r} adapter that subclasses the Git host adapter.",
            )
        self.logger.debug("Resolved the adapter class of host %s.", host)
        return found

    def adapter(self, config: HarnessConfig, caller: GitCaller = GitCaller.AGENT) -> GitHostAdapter:
        """Build the adapter of the configured host.

        Args:
            config (HarnessConfig): The harness configuration.
            caller (GitCaller): Who calls the adapter.

        Returns:
            GitHostAdapter: The adapter, built on the Git configuration.
        """
        built = self.adapter_class(config)(config.git, caller)
        self.logger.info("Built the adapter of host %s for %s.", built.ID, caller.value)
        return built
