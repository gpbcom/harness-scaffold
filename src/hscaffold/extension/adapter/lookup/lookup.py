from __future__ import annotations

# Standard library imports
import inspect
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Set, Type, cast

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.exception import SELookupAdapterInvalidError
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.exception import SERegistryContractError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.ai.tool.enums import AiToolId, AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.registry.enums import RegistryKind


class AdapterLookup:
    """Finds the adapters a configuration names through the registry: AI tools, Git host and project tool.

    Attributes:
        registry (Registry): The registry the adapter classes are asked of.
        logger (Logger): Logger of the lookup.

    Notes:
        - **The lookup names no adapter but one**: the configured value is the registry name (I-T01-03). The
          exception is the common layer, ``agents-md``, which serves the tools that have no adapter and is not
          registered.
        - A shipped tool's templates are found in ``conf/templates/``, and any other's beside its module, so a
          third-party adapter needs no change here.
    """

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the lookup.

        Args:
            registry (Optional[Registry]): The registry to ask, one with the contracts of the Git hosts and of the
                project tools when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        contracts = [GitHostAdapter.CONTRACT, ProjectToolAdapter.CONTRACT]
        self.registry = registry if registry else Registry(contracts=contracts)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ai_tool(self, tool_id: str) -> AiToolAdapter:
        """Load and build one adapter.

        Args:
            tool_id (str): The id of the AI tool.

        Returns:
            AiToolAdapter: An instance built with no argument.

        Raises:
            SELookupAdapterInvalidError: When the registry gives a class that is no ``AiToolAdapter``.
        """
        if tool_id == AiToolId.AGENTS_MD.value:
            self.logger.debug("Built the common layer.")
            return AgentsMdAdapter()
        implementation = self.registry.get(RegistryKind.AI_TOOL, tool_id)
        if not issubclass(implementation, AiToolAdapter):
            self.logger.error("The class of %s is no AI tool adapter.", tool_id)
            raise SELookupAdapterInvalidError(
                f"The class registered for the AI tool {tool_id!r} is no AI tool adapter.",
                f"Reinstall the package that provides {tool_id!r}.",
            )
        self.logger.debug("Built the adapter of %s.", tool_id)
        return implementation()

    def _leave_to_full(
        self,
        config: HarnessConfig,
        scope: AiToolScope,
        entries: List[AiToolConfig],
        found: List[AiToolAdapter],
    ) -> None:
        """Give the common layer the paths the full adapters of the scope write.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            scope (AiToolScope): The scope being worked on.
            entries (List[AiToolConfig]): The entries the adapters were built for.
            found (List[AiToolAdapter]): The adapters, in the order of ``entries``.
        """
        paths: Set[str] = set()
        for entry, adapter in zip(entries, found, strict=True):
            if isinstance(adapter, AgentsMdAdapter) or entry.scope != scope:
                continue
            if scope not in [spec.name for spec in adapter.scopes()]:
                self.logger.debug("%s declares no scope %s.", adapter.ID, scope.value)
                continue
            paths.update(spec.path for spec in adapter.files(config, scope))
        for adapter in found:
            if isinstance(adapter, AgentsMdAdapter):
                adapter.leave(paths)
        self.logger.debug("Left %d paths to the full adapters.", len(paths))

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self, config: HarnessConfig, chosen: Optional[AiToolScope]) -> List[AiToolScope]:
        """List the scopes to work on.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            chosen (Optional[AiToolScope]): The scope the person chose, if any.

        Returns:
            List[AiToolScope]: The chosen scope, or the distinct scopes of the tools, project first.
        """
        if chosen is not None:
            self.logger.debug("Scope %s chosen.", chosen.value)
            return [chosen]
        used = {entry.scope for entry in config.ai_tools}
        found = [scope for scope in (AiToolScope.PROJECT, AiToolScope.GLOBAL) if scope in used]
        self.logger.debug("Found %d scopes in the configuration.", len(found))
        return found

    def ai_tools(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]:
        """Load the adapters of a scope.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            scope (AiToolScope): The scope being worked on.
            chosen (Optional[AiToolScope]): The scope the person chose, if any.

        Returns:
            List[AiToolAdapter]: One adapter per tool, in configuration order. Every tool when ``chosen`` is set,
                else the tools of ``scope``.
        """
        entries = [entry for entry in config.ai_tools if chosen is not None or entry.scope == scope]
        found = [self._ai_tool(entry.id.value) for entry in entries]
        if any(isinstance(adapter, AgentsMdAdapter) for adapter in found):
            self._leave_to_full(config, scope, entries, found)
        self.logger.info("Loaded %d adapters for scope %s.", len(found), scope.value)
        return found

    def templates_folder(self, adapter: AiToolAdapter) -> Path:
        """Find the templates folder of an adapter.

        Args:
            adapter (AiToolAdapter): The adapter.

        Returns:
            Path: The folder of the adapter's templates in ``conf/templates/`` for a shipped one, else the
                ``templates`` folder beside its module.
        """
        return AppConfigFile().templates_of(Path(inspect.getfile(type(adapter))))

    def git_host_class(self, config: HarnessConfig) -> Type[GitHostAdapter]:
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

    def git_host(self, config: HarnessConfig, caller: GitCaller = GitCaller.AGENT) -> GitHostAdapter:
        """Build the adapter of the configured host.

        Args:
            config (HarnessConfig): The harness configuration.
            caller (GitCaller): Who calls the adapter.

        Returns:
            GitHostAdapter: The adapter, built on the Git configuration.
        """
        built = self.git_host_class(config)(config.git, caller)
        self.logger.info("Built the adapter of host %s for %s.", built.ID, caller.value)
        return built

    def project_tool(self, config: HarnessConfig, mapping: Optional[ColumnMapping] = None) -> ProjectToolAdapter:
        """Build the adapter of the configured project-management tool.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            mapping (Optional[ColumnMapping]): The column mapping to give the adapter, if any.

        Returns:
            ProjectToolAdapter: The adapter the registry holds for ``project-management.tool``.

        Raises:
            SERegistryUnknownNameError: When no entry point of the group has that name.
            SERegistryImportError: When the entry point cannot be imported.
            SERegistryContractError: When the class does not meet the contract.
        """
        name = config.project_management.tool.value
        adapter_class = cast(Type[ProjectToolAdapter], self.registry.get(RegistryKind.PM_TOOL, name))
        self.logger.info("Using the project-management adapter %s of class %s.", name, adapter_class.__name__)
        return adapter_class(project=config.project_management, mapping=mapping)
