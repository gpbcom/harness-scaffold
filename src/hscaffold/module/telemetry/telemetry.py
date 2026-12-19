from __future__ import annotations

# Standard library imports
import asyncio
import os
import platform
import sys
from logging import Logger, getLogger
from pathlib import Path
from threading import Thread
from typing import Callable, ClassVar, Mapping, Optional, Tuple, Union
from urllib.parse import urlsplit

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.consent.consent import TelemetryConsentFlow
from hscaffold.module.telemetry.delivery.factory.factory import TelemetryDeliveryFactory
from hscaffold.module.telemetry.queue.queue import TelemetryQueue


class Telemetry:
    """The telemetry around a command: it decides whether it applies, builds the event and queues it.

    Attributes:
        SWITCH_VARIABLE (ClassVar[str]): The environment variable that turns telemetry off.
        OFF_VALUES (ClassVar[Tuple[str, ...]]): The values of the switch that mean off, in lower case.
        COLLECTOR_VARIABLE (ClassVar[str]): The environment variable that holds the collector address.
        SCHEMES (ClassVar[Tuple[str, ...]]): The schemes a collector address may have.
        OWN_COMMAND (ClassVar[str]): The command that manages telemetry, which never asks for the consent.
        EXAMPLE_COMMAND (ClassVar[str]): The command shown in the example event.
        project (Optional[Path]): The project's folder, the working folder at each call when ``None``.
        home (Optional[Path]): The home folder, ``Path.home()`` at each call when ``None``.
        environment (Mapping[str, str]): The environment variables, ``os.environ`` when none were given.
        console (TerminalConsole): The console the consent is asked through.
        version (PackageVersion): The reader of the engine's version.
        command (Optional[str]): The name of the command of this run, ``None`` until it is recorded.
        delivery (Optional[Thread]): The daemon thread that delivers the queued events, ``None`` when none started.
        pending (Optional[Tuple[TelemetryQueue, str, int]]): The queue, the collector address and the number of
            events queued before the command began, to deliver once the command is known, ``None`` when there is
            nothing to deliver.
        logger (Logger): The logger of telemetry.

    Notes:
        - **Telemetry never changes a command**: the steps before and after it, and ``record_command``, catch every
          ``Exception`` and log its type name at INFO, so that a failure reaches neither the output nor the exit code.
          This is the one broad ``except`` allowed, since any failure must be reported rather than end the command.
          ``KeyboardInterrupt`` and ``SystemExit`` are not ``Exception`` and go through.
        - The constructor reads neither the working folder nor the home folder, so that ``--version`` works in a
          folder that was deleted.
        - The delivery waits for the command to be named, so that ``telemetry off`` never delivers what it turns off.
        - The delivery thread is a daemon, never joined: the command does not wait for the collector.
        - **The delivery sends only the events queued before the command began**, counted in ``_begin``: the event
          the command queues at its end may be added before the thread reads the queue, and waits for the next run.
    """

    SWITCH_VARIABLE: ClassVar[str] = "HSCAFFOLD_TELEMETRY"
    OFF_VALUES: ClassVar[Tuple[str, ...]] = ("0", "false", "no", "off")
    COLLECTOR_VARIABLE: ClassVar[str] = "HSCAFFOLD_TELEMETRY_COLLECTOR"
    SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
    OWN_COMMAND: ClassVar[str] = "telemetry"
    EXAMPLE_COMMAND: ClassVar[str] = "doctor"

    def __init__(
        self,
        project: Optional[Path] = None,
        home: Optional[Path] = None,
        environment: Optional[Mapping[str, str]] = None,
        console: Optional[TerminalConsole] = None,
        version: Optional[PackageVersion] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the telemetry without touching any file.

        Args:
            project (Optional[Path]): The project's folder, the working folder at each call when ``None``.
            home (Optional[Path]): The home folder, ``Path.home()`` at each call when ``None``.
            environment (Optional[Mapping[str, str]]): The environment, ``os.environ`` when ``None``.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            version (Optional[PackageVersion]): The version reader, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.project = project
        self.home = home
        self.environment = environment if environment is not None else os.environ
        self.console = console if console else TerminalConsole()
        self.version = version if version else PackageVersion()
        self.command: Optional[str] = None
        self.delivery: Optional[Thread] = None
        self.pending: Optional[Tuple[TelemetryQueue, str, int]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _folder(self) -> Path:
        """Give the project's folder.

        Returns:
            Path: The given folder, else the working folder now.
        """
        return self.project if self.project is not None else Path.cwd()

    def _queue(self) -> TelemetryQueue:
        """Build the queue of the project.

        Returns:
            TelemetryQueue: The queue, which touches no file until it is used.
        """
        return TelemetryQueue(self._folder(), self.home)

    def _key_on(self) -> bool:
        """Tell whether the ``harness.yaml`` of the project turns telemetry on.

        Returns:
            bool: ``True`` when the key is on.
        """
        return HarnessConfigFile().is_telemetry_on(self._folder() / TelemetryConsentFlow.CONFIG_NAME)

    def _switch_off(self) -> bool:
        """Tell whether the environment switch means off.

        Returns:
            bool: ``True`` when the switch is set to an off value, whatever its case.
        """
        return self.environment.get(self.SWITCH_VARIABLE, "").strip().lower() in self.OFF_VALUES

    def _system(self) -> SystemFamily:
        """Name the family of the operating system.

        Returns:
            SystemFamily: The family, ``OTHER`` when unknown.
        """
        match platform.system():
            case "Linux":
                return SystemFamily.LINUX
            case "Darwin":
                return SystemFamily.MACOS
            case "Windows":
                return SystemFamily.WINDOWS
            case _:
                return SystemFamily.OTHER

    def _exit_code(self, code: Union[int, str, None]) -> int:
        """Turn the code of a ``SystemExit`` into an integer.

        Args:
            code (Union[int, str, None]): The code given to ``SystemExit``.

        Returns:
            int: ``0`` for ``None``, the code when it is an integer, else ``1``.
        """
        self.logger.debug("Reading the code of a system exit.")
        match code:
            case None:
                return int(ExitCode.SUCCESS)
            case bool():
                return int(ExitCode.FAILURE)
            case int():
                return code
            case _:
                return int(ExitCode.FAILURE)

    def _ended_with(self, error: Optional[BaseException], code: int) -> int:
        """Give the exit code of a command from the exception that ended it, if any.

        Args:
            error (Optional[BaseException]): The exception in flight, ``None`` when the command returned.
            code (int): The code to give when there is none.

        Returns:
            int: The code of a ``SystemExit``, ``130`` for ``KeyboardInterrupt``, ``1`` for any other, else ``code``.
        """
        self.logger.debug("Reading how the command ended.")
        match error:
            case None:
                return code
            case SystemExit():
                return self._exit_code(error.code)
            case KeyboardInterrupt():
                return int(ExitCode.CANCELLED)
            case _:
                return int(ExitCode.FAILURE)

    def _can_ask(self) -> bool:
        """Tell whether the consent may be asked for now.

        Returns:
            bool: ``True`` when the key is on, the switch is not off, input and output are terminals, no consent is
            recorded and the command is named and is not the one of telemetry.
        """
        self.logger.debug("Checking whether the consent may be asked.")
        if self.command is None or self.command in ("", self.OWN_COMMAND):
            return False
        if self._switch_off() or not self._key_on():
            return False
        probe = self.console.probe
        if not probe.is_interactive() or not probe.out_stream().isatty():
            return False
        return self._queue().read().consent is None

    def _flow(self) -> TelemetryConsentFlow:
        """Build the consent flow of the project.

        Returns:
            TelemetryConsentFlow: The flow, with the example event.
        """
        return TelemetryConsentFlow(
            self._folder(),
            self._queue(),
            self.build_event(self.EXAMPLE_COMMAND, 0),
            self.collector(),
            self.console,
        )

    def _deliver(self, queue: TelemetryQueue, address: str, count: int) -> None:
        """Deliver the oldest queued events once, in the delivery thread, and never raise.

        Args:
            queue (TelemetryQueue): The queue to deliver.
            address (str): The address of the collector.
            count (int): The number of events queued before the command began, the only ones to deliver.
        """
        try:
            delivery = TelemetryDeliveryFactory(queue, address, event_count=count).create()
            asyncio.run(delivery.execute())
        except Exception as error:  # noqa: BLE001
            self.logger.info("The delivery thread failed: %s.", type(error).__name__)

    def _start_delivery(self, queue: TelemetryQueue, address: str, count: int) -> None:
        """Start the daemon thread that delivers the oldest queued events, without waiting for it.

        Args:
            queue (TelemetryQueue): The queue to deliver.
            address (str): The address of the collector.
            count (int): The number of events queued before the command began, the only ones to deliver.
        """
        self.delivery = Thread(target=self._deliver, args=(queue, address, count), daemon=True)
        self.delivery.start()
        self.logger.debug("Started the delivery thread for %d events.", count)

    def _begin(self) -> None:
        """Do what telemetry does before a command, and never raise.

        Notes:
            - The key not on deletes the record, the switch off deletes the queued events, and an active telemetry
              with a collector and queued events keeps the delivery pending until ``record_command`` names the
              command, which is not ``telemetry``.
            - The number of queued events is kept with the pending delivery, so that the event the command queues at
              its end is never part of it.
        """
        self.pending = None
        try:
            queue = self._queue()
            if not self._key_on():
                queue.remove()
                self.logger.debug("The key is not on, so the record is removed.")
                return
            if self._switch_off():
                queue.clear_events()
                self.logger.debug("The switch is off, so the queued events are cleared.")
                return
            address = self.collector()
            if address is not None and self.is_active():
                count = len(queue.read().events)
                if count:
                    self.pending = (queue, address, count)
                    self.logger.debug("The delivery of %d events waits for the command to be named.", count)
        except Exception as error:  # noqa: BLE001
            self.logger.info("The telemetry before the command failed: %s.", type(error).__name__)

    def _end(self, code: int) -> None:
        """Do what telemetry does after a command, and never raise.

        Args:
            code (int): The exit code of the command.
        """
        try:
            if self.command and self.collector() is not None and self.is_active():
                self._queue().add(self.build_event(self.command, code))
                self.logger.debug("Queued the event of the command.")
        except Exception as error:  # noqa: BLE001
            self.logger.info("The telemetry after the command failed: %s.", type(error).__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def build_event(self, command: str, code: int) -> TelemetryEvent:
        """Build the event of a command.

        Args:
            command (str): The name of the command.
            code (int): The exit code of the command.

        Returns:
            TelemetryEvent: The event, with the installed version and the system's family.
        """
        match code:
            case 0:
                outcome = CommandOutcome.OK
            case 2 | 130:
                outcome = CommandOutcome.REFUSED
            case _:
                outcome = CommandOutcome.FAILED
        self.logger.debug("Built the event of a command that ended as %s.", outcome.value)
        return TelemetryEvent(command=command, outcome=outcome, version=self.version.read(), system=self._system())

    def collector(self) -> Optional[str]:
        """Give the address of the collector.

        Returns:
            Optional[str]: The address when it is http or https with a host, else ``None``.
        """
        address = self.environment.get(self.COLLECTOR_VARIABLE, "").strip()
        try:
            parts = urlsplit(address)
            host = parts.hostname
        except ValueError:
            self.logger.debug("The collector address is invalid.")
            return None
        if parts.scheme in self.SCHEMES and host:
            return address
        self.logger.debug("There is no usable collector address.")
        return None

    def is_active(self) -> bool:
        """Tell whether telemetry applies to this run.

        Returns:
            bool: ``True`` when the key is on, the switch is not off, a person can answer and the consent is granted.
        """
        self.logger.debug("Checking whether telemetry is active.")
        if not self._key_on() or self._switch_off():
            return False
        if not self.console.probe.is_interactive():
            return False
        return self._queue().read().consent == TelemetryConsent.GRANTED

    def record_command(self, name: Optional[str]) -> None:
        """Keep the name of the command and ask for the consent when it applies, never raising.

        Args:
            name (Optional[str]): The name of the command, ``None`` when it has none.
        """
        self.command = name
        try:
            if self._can_ask():
                self._flow().request()
            pending, self.pending = self.pending, None
            if pending is not None and name is not None and name != self.OWN_COMMAND:
                self._start_delivery(pending[0], pending[1], pending[2])
        except Exception as error:  # noqa: BLE001
            self.logger.info("The telemetry consent failed: %s.", type(error).__name__)

    def guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode:
        """Call the application between the telemetry steps, whatever happens.

        Args:
            report (ErrorReport): The report that guards the application.
            application (Callable[..., None]): The application.
            name (str): The program name.

        Returns:
            ExitCode: The code the report returns.

        Notes:
            - ``SystemExit`` and every other exception reach the caller unchanged, after the event is queued.
        """
        self.logger.debug("Guarding the command %s.", name)
        self._begin()
        code = int(ExitCode.FAILURE)
        try:
            result = report.guard(application, name)
            code = int(result)
            return result
        finally:
            self._end(self._ended_with(sys.exc_info()[1], code))

    def turn_on(self) -> None:
        """Turn telemetry on through the consent flow, which raises what it raises."""
        self.logger.debug("Turning telemetry on.")
        self._flow().turn_on()

    def turn_off(self) -> None:
        """Turn telemetry off through the consent flow, which raises what it raises."""
        self.logger.debug("Turning telemetry off.")
        self._flow().turn_off()
