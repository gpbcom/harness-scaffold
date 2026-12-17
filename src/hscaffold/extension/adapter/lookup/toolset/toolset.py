from __future__ import annotations

# Standard library imports
import inspect
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.lifecycle.exception import SELifecycleAdapterInvalid


class Toolset:
    """The AI tool adapters that ``harness.yaml`` lists, loaded through the registry.

    Attributes:
        TEMPLATES_FOLDER (ClassVar[str]): The folder of an adapter's templates, beside its module.
        registry (Registry): The registry that gives the adapter classes.
        logger (Logger): Logger instance.
    """

    TEMPLATES_FOLDER: ClassVar[str] = "templates"

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the toolset.

        Args:
            registry (Optional[Registry]): The registry to load from, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.registry = registry if registry else Registry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _load(self, tool_id: str) -> AiToolAdapter:
        """Load and build one adapter.

        Args:
            tool_id (str): The id of the AI tool.

        Returns:
            AiToolAdapter: An instance built with no argument.

        Raises:
            SELifecycleAdapterInvalid: When the registry gives a class that is no ``AiToolAdapter``.
        """
        implementation = self.registry.get(RegistryKind.AI_TOOL, tool_id)
        if not issubclass(implementation, AiToolAdapter):
            self.logger.error("The class of %s is no AI tool adapter.", tool_id)
            raise SELifecycleAdapterInvalid(
                f"The class registered for the AI tool {tool_id!r} is no AI tool adapter.",
                f"Reinstall the package that provides {tool_id!r}.",
            )
        self.logger.debug("Built the adapter of %s.", tool_id)
        return implementation()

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

    def adapters(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]:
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
        found = [self._load(entry.id.value) for entry in entries]
        self.logger.info("Loaded %d adapters for scope %s.", len(found), scope.value)
        return found

    def templates_folder(self, adapter: AiToolAdapter) -> Path:
        """Find the templates folder of an adapter.

        Args:
            adapter (AiToolAdapter): The adapter.

        Returns:
            Path: The ``templates`` folder beside the adapter's module.
        """
        return Path(inspect.getfile(type(adapter))).parent / self.TEMPLATES_FOLDER
