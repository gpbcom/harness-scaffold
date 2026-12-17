from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional, Type, cast

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.registry.enums import RegistryKind


class PmToolLookup:
    """Finds the adapter of ``project-management.tool`` through the registry, naming no tool.

    Attributes:
        registry (Registry): The registry that gives the adapter classes.
        logger (Logger): Logger instance.
    """

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the lookup.

        Args:
            registry (Optional[Registry]): The registry to ask, a new one for the project-management contract when
                ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.registry = registry if registry else Registry(contracts=[ProjectToolAdapter.CONTRACT])
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def adapter(self, config: HarnessConfig, mapping: Optional[ColumnMapping] = None) -> ProjectToolAdapter:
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
