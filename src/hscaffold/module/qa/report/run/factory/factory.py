from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.module.qa.report.run.run import QaReportRun


class QaReportRunFactory(RunnableFactory[QaReportRun]):
    """Factory that builds the report run of one recorded run.

    Attributes:
        config (HarnessConfig): The validated ``harness.yaml``.
        folder (Path): The run folder.
        ledger_folder (Path): The folder of the bug ledger.
        findings (Sequence[Dict[str, JsonValue]]): The raw findings of the run.
        adapter (Optional[ProjectToolAdapter]): The adapter given to the run, looked up when ``None``.
        dry_run (bool): Whether the run never calls the tool.
        new_items_max (Optional[int]): The most new items to file, the filing's default when ``None``.
        known_ids (Optional[Sequence[str]]): The specification IDs that exist.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        config: HarnessConfig,
        folder: Path,
        ledger_folder: Path,
        findings: Sequence[Dict[str, JsonValue]],
        adapter: Optional[ProjectToolAdapter] = None,
        dry_run: bool = False,
        new_items_max: Optional[int] = None,
        known_ids: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            folder (Path): The run folder.
            ledger_folder (Path): The folder of the bug ledger.
            findings (Sequence[Dict[str, JsonValue]]): The raw findings of the run.
            adapter (Optional[ProjectToolAdapter]): The adapter, looked up from the configuration by default.
            dry_run (bool): Whether the run never calls the tool.
            new_items_max (Optional[int]): The most new items to file, the filing's default when ``None``.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, not checked by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.config = config
        self.folder = folder
        self.ledger_folder = ledger_folder
        self.findings = findings
        self.adapter = adapter
        self.dry_run = dry_run
        self.new_items_max = new_items_max
        self.known_ids = known_ids
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _adapter(self) -> Optional[ProjectToolAdapter]:
        """Give the given adapter, else the configured one, unless the run is dry or no tool is configured.

        Returns:
            Optional[ProjectToolAdapter]: The adapter of the run, if any.
        """
        tool = self.config.project_management.tool
        if self.adapter is not None or self.dry_run or tool is ProjectManagementTool.NONE:
            self.logger.debug("No adapter is looked up.")
            return self.adapter
        self.logger.debug("Looking up the adapter of %s.", tool.value)
        return AdapterLookup().project_tool(self.config)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> QaReportRun:
        """Build a new report run.

        Returns:
            QaReportRun: A new run, not yet initialised.

        Raises:
            SERegistryUnknownNameError: If no adapter has the name of the configured tool.
            SERegistryImportError: If the adapter cannot be imported.
            SERegistryContractError: If the adapter does not meet the contract.
        """
        self.logger.debug("Creating the report run of %s.", self.folder)
        return QaReportRun(
            self.folder,
            self.ledger_folder,
            self.findings,
            adapter=self._adapter(),
            dry_run=self.dry_run,
            new_items_max=self.new_items_max,
            known_ids=self.known_ids,
        )
