from __future__ import annotations

# Standard library imports
import asyncio
import shutil
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.canary.canary import Canary
from hscaffold.module.qa.runner.container.network.factory.factory import RunnerNetworkFactory
from hscaffold.module.qa.runner.container.network.network import RunnerNetwork
from hscaffold.module.qa.runner.container.runtime.runtime import ContainerRuntime
from hscaffold.module.qa.runner.egress.allowlist.allowlist import EgressAllowlist
from hscaffold.module.qa.runner.egress.proxy.factory.factory import EgressProxyFactory
from hscaffold.module.qa.runner.egress.proxy.proxy import EgressProxy
from hscaffold.module.qa.runner.exception import (
    SEQaRunnerEgressFailed,
    SEQaRunnerIsolationAborted,
    SEQaRunnerRuntimeMissing,
)
from hscaffold.module.qa.runner.export.export import SpecExport
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection


class QaDoctor:
    """Check that the isolated runner keeps its promises: egress, canary and container runtime.

    Attributes:
        SPECS (ClassVar[Tuple[str, ...]]): The specification folder, relative to the project.
        DEFAULT_PORT (ClassVar[int]): The port probed when an allowlist entry gives none.
        OK_STATUS (ClassVar[int]): The status of an open tunnel.
        REFUSED_STATUS (ClassVar[int]): The status of a refused destination.
        EXPORT_FOLDER (ClassVar[str]): The name of the export folder in the temporary folder.
        LOOPBACK (ClassVar[str]): The address the proxy listens on when no container runtime is installed.
        NETWORK_SUFFIX (ClassVar[str]): The suffix of the name of the doctor's internal network.
        project (Path): The project folder.
        allowlist (Optional[Path]): The allowlist file, or ``None`` for the shipped one.
        settings (RunnerSettings): The settings of the runner.
        console (TerminalConsole): The console the report is printed through.
        search_path (Optional[str]): The ``PATH``-like string searched for a container runtime.
        runtime (Optional[Sequence[str]]): The runtime command prefix, or ``None`` to find one.
        logger (Logger): The logger of the doctor.

    Notes:
        - **The canary token is never printed or logged.**
        - The canary and the temporary export are removed whatever happens.
        - **With a container runtime, the proxy is probed on the gateway of an internal network, the path of a run.**
        - Without one, the proxy is probed on the loopback address and the runtime line warns.
    """

    SPECS: ClassVar[Tuple[str, ...]] = ("docs", "specs")
    DEFAULT_PORT: ClassVar[int] = 443
    OK_STATUS: ClassVar[int] = 200
    REFUSED_STATUS: ClassVar[int] = 403
    EXPORT_FOLDER: ClassVar[str] = "export"
    LOOPBACK: ClassVar[str] = "127.0.0.1"
    NETWORK_SUFFIX: ClassVar[str] = "doctor"

    def __init__(
        self,
        project: Path,
        allowlist: Optional[Path] = None,
        settings: Optional[RunnerSettings] = None,
        console: Optional[TerminalConsole] = None,
        search_path: Optional[str] = None,
        runtime: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the doctor.

        Args:
            project (Path): The project folder.
            allowlist (Optional[Path]): The allowlist file, or ``None`` for the shipped one.
            settings (Optional[RunnerSettings]): The settings, read from the configuration when ``None``.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            search_path (Optional[str]): A ``PATH``-like string for the container runtime lookup.
            runtime (Optional[Sequence[str]]): The runtime command prefix, or ``None`` to find one.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.project = project
        self.allowlist = allowlist
        self.settings = settings if settings else RunnerSettingsSection().read()
        self.console = console if console else TerminalConsole()
        self.search_path = search_path
        self.runtime = runtime

    ############################
    # Internal Helpers Methods #
    ############################

    def _target(self, entry: str) -> Tuple[str, int]:
        """Split an allowlist entry into a host and a port.

        Args:
            entry (str): The entry, ``host`` or ``host:port``.

        Returns:
            Tuple[str, int]: The host and the port, 443 when the entry gives none.
        """
        host, separator, port = entry.rpartition(":")
        if separator and port.isdigit():
            return host, int(port)
        self.logger.debug("The entry %s names no port, using %d.", entry, self.DEFAULT_PORT)
        return entry, self.DEFAULT_PORT

    def _canary_scan(self, canary: Canary, specs: Path) -> Tuple[LineKind, str]:
        """Export the specifications to a temporary folder and scan it for the canary.

        Args:
            canary (Canary): The planted canary.
            specs (Path): The specification folder.

        Returns:
            Tuple[LineKind, str]: The kind and the text of the line.
        """
        work = Path(tempfile.mkdtemp(prefix="hscaffold-doctor-"))
        export = SpecExport(self.settings.code_extensions)
        target = work / self.EXPORT_FOLDER
        try:
            try:
                export.build(specs, target)
            except SEQaRunnerIsolationAborted as error:
                self.logger.warning("The specification export was refused: %s.", error.reason.value)
                return LineKind.FAILED, f"Canary: the export was refused ({error.reason.value}) at {error.path}."
            hits = canary.scan([target])
            if hits:
                self.logger.warning("The canary is in %d files of the export.", len(hits))
                return LineKind.FAILED, f"Canary: found in {len(hits)} files of the specification export."
            return LineKind.DONE, "Canary: found in no file of the specification export, which holds no code."
        finally:
            export.remove(target)
            shutil.rmtree(work, ignore_errors=True)

    def _canary_check(self) -> bool:
        """Plant a canary, scan the specification export and print the result.

        Returns:
            bool: True when the canary is in no file of the export.
        """
        specs = self.project.joinpath(*self.SPECS)
        if not specs.is_dir():
            self.logger.warning("No specification folder at %s.", specs)
            self.console.line(LineKind.FAILED, f"Canary: no specification folder at {specs}.")
            return False
        canary = Canary()
        canary.plant(self.project)
        try:
            kind, text = self._canary_scan(canary, specs)
        finally:
            canary.remove(self.project)
        self.console.line(kind, text)
        return kind == LineKind.DONE

    def _runtime_check(self) -> Optional[List[str]]:
        """Report the container runtime, without ever changing the outcome.

        Returns:
            Optional[List[str]]: The runtime command prefix, or ``None`` when none is installed.
        """
        if self.runtime is not None:
            self.console.line(LineKind.INFORMATION, f"Runtime: {self.runtime[0]} is in use.")
            return list(self.runtime)
        try:
            found = ContainerRuntime(self.settings, self.search_path).find()
        except SEQaRunnerRuntimeMissing as error:
            self.logger.warning("No container runtime is installed.")
            self.console.line(LineKind.WARNING, f"Runtime: {error.cause} {error.action}")
            return None
        self.console.line(LineKind.INFORMATION, f"Runtime: {found[0]} is installed.")
        return found

    async def _exchange(self, proxy: EgressProxy, host: str, port: int) -> int:
        """Send a ``CONNECT`` through the proxy and read the status of the answer.

        Args:
            proxy (EgressProxy): The listening proxy.
            host (str): The destination host.
            port (int): The destination port.

        Returns:
            int: The status code, or ``0`` when the answer is not an HTTP status line.
        """
        self.logger.debug("Sending a CONNECT to %s:%d through %s.", host, port, proxy.address)
        reader, writer = await asyncio.open_connection(proxy.host, proxy.port)
        try:
            writer.write(f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n\r\n".encode("ascii"))
            await writer.drain()
            line = (await reader.readline()).decode("ascii", errors="replace").split()
        finally:
            writer.close()
        if len(line) > 1 and line[1].isdigit():
            return int(line[1])
        return 0

    async def _probe(self, proxy: EgressProxy, host: str, port: int) -> int:
        """Probe one destination through the proxy, within the probe timeout.

        Args:
            proxy (EgressProxy): The listening proxy.
            host (str): The destination host.
            port (int): The destination port.

        Returns:
            int: The status code, or ``0`` when nothing usable came back in time.
        """
        try:
            status = await asyncio.wait_for(self._exchange(proxy, host, port), self.settings.probe_timeout_s)
        except (TimeoutError, OSError) as error:
            self.logger.warning("The probe of %s:%d failed: %s.", host, port, type(error).__name__)
            return 0
        self.logger.debug("The probe of %s:%d got %d.", host, port, status)
        return status

    async def _allowed_check(self, proxy: EgressProxy, hosts: List[str]) -> bool:
        """Check that the first allowlisted host is reachable and print the result.

        Args:
            proxy (EgressProxy): The listening proxy.
            hosts (List[str]): The allowlist entries.

        Returns:
            bool: True when the proxy answered 200.
        """
        if not hosts:
            self.logger.warning("The allowlist holds no host.")
            self.console.line(LineKind.FAILED, f"Allowed: the allowlist {self.allowlist or 'shipped'} holds no host.")
            return False
        host, port = self._target(hosts[0])
        status = await self._probe(proxy, host, port)
        if status == self.OK_STATUS:
            self.console.line(LineKind.DONE, f"Allowed: {host}:{port} is reachable through the proxy.")
            return True
        self.console.line(LineKind.FAILED, f"Allowed: {host}:{port} answered {status}, not {self.OK_STATUS}.")
        return False

    async def _refused_check(self, proxy: EgressProxy) -> bool:
        """Check that the refused host gets a 403 that is logged, and print the result.

        Args:
            proxy (EgressProxy): The listening proxy.

        Returns:
            bool: True when the proxy answered 403 and recorded the refusal.
        """
        host = self.settings.refused_host
        status = await self._probe(proxy, host, self.DEFAULT_PORT)
        if status == self.REFUSED_STATUS and f"{host}:{self.DEFAULT_PORT}" in proxy.refused:
            self.logger.info("The refusal of %s was logged by the proxy.", host)
            self.console.line(LineKind.DONE, f"Refused: {host} got {status} and the refusal was logged.")
            return True
        self.logger.warning("The refusal of %s was not confirmed, status %d.", host, status)
        self.console.line(LineKind.FAILED, f"Refused: {host} answered {status}, or the refusal was not logged.")
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    async def doctor(self) -> ExitCode:
        """Run the checks and print one line for each.

        Returns:
            ExitCode: ``SUCCESS`` when the three isolation checks pass, else ``FAILURE``.

        Raises:
            SEQaRunnerAllowlistUnreadable: If the allowlist cannot be read.

        Notes:
            - The container runtime line never changes the exit code, but a runtime whose network fails does.
        """
        allowlist = EgressAllowlist(self.allowlist)
        hosts = allowlist.hosts()
        runtime = self._runtime_check()
        network: Optional[RunnerNetwork] = None
        if runtime is not None:
            network = RunnerNetworkFactory(
                runtime, f"{self.settings.network}-{self.NETWORK_SUFFIX}", self.settings.credential_variables
            ).create()
        try:
            if network is not None:
                await network.initialize()
            host = network.gateway if network is not None else self.LOOPBACK
            proxy = EgressProxyFactory(allowlist, host=host).create()
            await proxy.initialize()
            try:
                allowed = await self._allowed_check(proxy, hosts)
                refused = await self._refused_check(proxy)
            finally:
                await proxy.close()
        except SEQaRunnerEgressFailed as error:
            self.logger.warning("The egress path of the doctor failed: %s.", type(error).__name__)
            self.console.line(LineKind.FAILED, f"Egress: {error.cause} {error.action}")
            allowed = refused = False
        finally:
            if network is not None:
                await network.close()
        scanned = self._canary_check()
        passed = allowed and refused and scanned
        self.logger.info("The QA doctor %s.", "passed" if passed else "failed")
        return ExitCode.SUCCESS if passed else ExitCode.FAILURE
