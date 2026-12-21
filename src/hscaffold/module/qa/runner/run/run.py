from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, NoReturn, Optional, Sequence
from urllib.parse import urlsplit

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.qa.runner.enums import IncidentReason, RunStatus
from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.run.record.record import RunRecord
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.canary.canary import Canary
from hscaffold.module.qa.runner.container.factory.factory import RunnerContainerFactory
from hscaffold.module.qa.runner.container.network.factory.factory import RunnerNetworkFactory
from hscaffold.module.qa.runner.container.network.network import RunnerNetwork
from hscaffold.module.qa.runner.container.runtime.runtime import ContainerRuntime
from hscaffold.module.qa.runner.egress.allowlist.allowlist import EgressAllowlist
from hscaffold.module.qa.runner.egress.proxy.factory.factory import EgressProxyFactory
from hscaffold.module.qa.runner.egress.proxy.proxy import EgressProxy
from hscaffold.module.qa.runner.exception import SEQaRunnerIsolationAborted
from hscaffold.module.qa.runner.export.export import SpecExport
from hscaffold.module.qa.runner.run.incident.incident import IsolationIncident
from hscaffold.module.qa.runner.run.key.key import RunKey
from hscaffold.module.qa.runner.run.ledger.ledger import RunLedger


class IsolatedRun(AsyncRunnable):
    """One run of the fleet, isolated from the code, the network and the credentials.

    Attributes:
        SPEC_FOLDER (ClassVar[str]): The name of the specification export, in the run folder.
        RULES_FOLDER (ClassVar[str]): The name of the folder of the deny rules, in the run folder.
        OUTPUT_FOLDER (ClassVar[str]): The name of the output folder, in the run folder.
        RULES_FILE (ClassVar[str]): The name of the deny rules file, in the rules folder.
        run_input (RunInput): The inputs of the run.
        specs (Path): The specification folder.
        code (Path): The code folder, where the canary is planted.
        runs (Path): The runs folder.
        target (str): The public address of the product.
        settings (RunnerSettings): The settings of the runner.
        runtime (Optional[Sequence[str]]): The runtime command prefix, or ``None`` to find one.
        contract (Optional[str]): The URL of the test-environment contract, or ``None`` for a degraded run.
        command (Sequence[str]): The command run in the container.
        allowlist (Optional[Path]): The allowlist file, or ``None`` for the shipped one.
        force (bool): True to run a completed run again.
        record (Optional[RunRecord]): The finished record, or the stored one on a duplicate.
        duplicate (bool): True when nothing was started because the run key is running or completed.
        folder (Optional[Path]): The run folder, ``None`` until the run is claimed.
        runtime_command (List[str]): The runtime command in use.
        network (Optional[RunnerNetwork]): The internal network of the run, ``None`` until created.
        proxy (Optional[EgressProxy]): The egress proxy, on the gateway of the network, ``None`` until started.
        canary (Canary): The canary of the run.
        export (SpecExport): The export of the specifications.
        logger (Logger): The logger of the run.

    Notes:
        - **``close`` removes the canary from the code and the export from the run folder, whatever happened.**
        - **The container runs on an internal network created for the run, with no route out.**
        - ``close`` removes the network.
        - The proxy listens on the gateway of that network, so it is the only way out of the container.
        - A non-zero exit of the container, or any failure after the claim, records ``aborted-env`` with its failure,
          so that a later delivery starts a new attempt.
    """

    SPEC_FOLDER: ClassVar[str] = "spec"
    RULES_FOLDER: ClassVar[str] = "rules"
    OUTPUT_FOLDER: ClassVar[str] = "output"
    RULES_FILE: ClassVar[str] = "deny-rules.json"

    def __init__(
        self,
        run_input: RunInput,
        specs: Path,
        code: Path,
        runs: Path,
        target: str,
        settings: RunnerSettings,
        runtime: Optional[Sequence[str]] = None,
        contract: Optional[str] = None,
        command: Sequence[str] = (),
        allowlist: Optional[Path] = None,
        force: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            run_input (RunInput): The inputs of the run.
            specs (Path): The specification folder.
            code (Path): The code folder.
            runs (Path): The runs folder.
            target (str): The public address of the product, an HTTP or HTTPS URL.
            settings (RunnerSettings): The settings of the runner.
            runtime (Optional[Sequence[str]]): The runtime command prefix, or ``None`` to find one.
            contract (Optional[str]): The URL of the test-environment contract, or ``None`` for a degraded run.
            command (Sequence[str]): The command run in the container.
            allowlist (Optional[Path]): The allowlist file, or ``None`` for the shipped one.
            force (bool): True to run a completed run again.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.run_input = run_input
        self.specs = specs
        self.code = code
        self.runs = runs
        self.target = target
        self.settings = settings
        self.runtime = runtime
        self.contract = contract
        self.command = command
        self.allowlist = allowlist
        self.force = force
        self.record: Optional[RunRecord] = None
        self.duplicate = False
        self.folder: Optional[Path] = None
        self.runtime_command: List[str] = []
        self.network: Optional[RunnerNetwork] = None
        self.proxy: Optional[EgressProxy] = None
        self.canary = Canary()
        self.export = SpecExport(settings.code_extensions)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_entry(self) -> str:
        """Give the ``host:port`` of the product's public address.

        Returns:
            str: The host and the port, 80 or 443 by scheme when the address has none.
        """
        parts = urlsplit(self.target)
        port = parts.port or (443 if parts.scheme == "https" else 80)
        entry = f"{parts.hostname or ''}:{port}"
        self.logger.debug("The target entry is %s.", entry)
        return entry

    def _is_duplicate(self, record: Optional[RunRecord]) -> bool:
        """Tell whether a stored record stops the run.

        Args:
            record (Optional[RunRecord]): The latest record of the run key.

        Returns:
            bool: True when the record is running, or completed without ``force``.
        """
        if record is None:
            return False
        stopped = record.status == RunStatus.RUNNING or (record.status == RunStatus.COMPLETED and not self.force)
        self.logger.debug("The stored run %s stops this run: %s.", record.run_id, stopped)
        return stopped

    def _abort(self, reason: IncidentReason, path: Optional[str]) -> NoReturn:
        """Record an aborted isolation, write its incident file and raise.

        Args:
            reason (IncidentReason): Why the isolation was broken.
            path (Optional[str]): The relative path of the offending file, or ``None``.

        Raises:
            SEQaRunnerIsolationAborted: Always.
        """
        if self.record is not None and self.folder is not None:
            self.record = self.record.model_copy(
                update={"status": RunStatus.ABORTED_ISOLATION, "reason": reason, "incident_file": path}
            )
            RunLedger(self.runs).write(self.record)
            IsolationIncident().write(self.folder, reason, path)
        self.logger.error("Isolation aborted (%s).", reason.value)
        raise SEQaRunnerIsolationAborted(
            f"The isolation of the run was broken: {reason.value}.",
            "Read the isolation incident file of the run folder and run again.",
            reason,
            path,
        )

    def _fail(self, failure: str) -> None:
        """Record the run as aborted for a cause other than isolation.

        Args:
            failure (str): The sentence that says why the run aborted.
        """
        if self.record is None:
            return
        self.record = self.record.model_copy(update={"status": RunStatus.ABORTED_ENV, "failure": failure})
        RunLedger(self.runs).write(self.record)
        self.logger.error("The run %s aborted: %s", self.record.run_id, failure)

    def _prepare(self, folder: Path) -> None:
        """Export the specifications, plant the canary and write the deny rules.

        Args:
            folder (Path): The run folder.

        Raises:
            SEQaRunnerIsolationAborted: If the export is refused or its checksum differs.
        """
        spec = folder / self.SPEC_FOLDER
        try:
            self.export.build(self.specs, spec)
            self.export.verify(spec, self.run_input.spec_checksum)
        except SEQaRunnerIsolationAborted as error:
            self.logger.warning("The export was refused: %s.", error.reason.value)
            self._abort(error.reason, error.path)
        self.canary.plant(self.code)
        rules = folder / self.RULES_FOLDER / self.RULES_FILE
        TextFile().replace_text(rules, json.dumps({"deny-rules": self.settings.deny_rules}, indent=2) + "\n")
        self.logger.debug("Wrote %d deny rules.", len(self.settings.deny_rules))

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Claim the run, export the specifications, plant the canary, create the internal network and start the proxy.

        Raises:
            SEQaRunnerRuntimeMissing: If no container runtime is found, before any file is written.
            SEQaRunnerEgressFailed: If the internal network cannot be created.
            SEQaRunnerIsolationAborted: If the export is refused or its checksum differs.
        """
        ledger = RunLedger(self.runs)
        stored = ledger.latest(RunKey().compute(self.run_input))
        if self._is_duplicate(stored):
            self.duplicate = True
            self.record = stored
            self.logger.info("The run is a duplicate of %s.", stored.run_id if stored else None)
            return
        self.runtime_command = (
            list(self.runtime) if self.runtime is not None else ContainerRuntime(self.settings).find()
        )
        claimed = ledger.claim(self.run_input, degraded=self.contract is None, force=self.force)
        if claimed is None:
            self.duplicate = True
            self.record = ledger.latest(RunKey().compute(self.run_input))
            self.logger.info("The run was claimed by another process.")
            return
        self.record = claimed
        self.folder = ledger.folder(claimed)
        self._prepare(self.folder)
        self.network = RunnerNetworkFactory(
            self.runtime_command, f"{self.settings.network}-{claimed.run_id}", self.settings.credential_variables
        ).create()
        await self.network.initialize()
        allowlist = EgressAllowlist(self.allowlist, extra=[self._target_entry()])
        self.proxy = EgressProxyFactory(allowlist, host=self.network.gateway).create()
        await self.proxy.initialize()
        self.logger.info("Initialised the run %s.", claimed.run_id)

    async def run(self) -> None:
        """Run the command in the container, scan for the canary and record the run.

        Raises:
            SEQaRunnerIsolationAborted: If the canary is found in the run folder.
        """
        if self.duplicate or self.record is None or self.folder is None or self.proxy is None or self.network is None:
            self.logger.debug("Nothing to run.")
            return
        container = RunnerContainerFactory(
            self.runtime_command,
            self.settings,
            self.folder / self.SPEC_FOLDER,
            self.folder / self.RULES_FOLDER,
            self.folder / self.OUTPUT_FOLDER,
            self.proxy.address,
            self.network.name,
            self.command,
        ).create()
        await container.execute()
        found = self.canary.scan([self.folder])
        if found:
            self._abort(IncidentReason.CANARY_FOUND, found[0].relative_to(self.folder).as_posix())
        if container.exit_code != 0:
            self._fail(f"The container ended with the exit code {container.exit_code}.")
            return
        self.record = self.record.model_copy(update={"status": RunStatus.COMPLETED})
        RunLedger(self.runs).write(self.record)
        self.logger.info("Completed the run %s.", self.record.run_id)

    async def close(self) -> None:
        """Stop the proxy, remove the network, the canary and the export, and abort a run left running."""
        if self.proxy is not None:
            await self.proxy.close()
        if self.network is not None:
            await self.network.close()
        self.canary.remove(self.code)
        if self.folder is not None:
            self.export.remove(self.folder / self.SPEC_FOLDER)
        if not self.duplicate and self.record is not None and self.record.status == RunStatus.RUNNING:
            self._fail("The run ended before it was completed.")
        self.logger.debug("Closed the run.")
