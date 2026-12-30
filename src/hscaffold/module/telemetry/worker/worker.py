from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from threading import Thread
from typing import Optional

# First-party imports
from hscaffold.core.runnable.synchronous import Runnable
from hscaffold.module.telemetry.delivery.factory.factory import TelemetryDeliveryFactory
from hscaffold.module.telemetry.queue.queue import TelemetryQueue


class TelemetryWorker(Runnable):
    """The one runnable that owns the daemon thread delivering the queued telemetry events.

    Attributes:
        queue (TelemetryQueue): The queue to deliver.
        address (str): The address of the collector.
        timeout_s (Optional[float]): The time allowed to the collector, the delivery's default when ``None``.
        event_count (Optional[int]): The number of oldest queued events to deliver, every queued event when ``None``.
        thread (Optional[Thread]): The delivery thread, ``None`` until ``initialize()``.
        logger (Logger): Logger instance.

    Notes:
        - The thread is a daemon, never joined: the command does not wait for the collector.
        - It is the only thread the engine starts (criterion 9 of REQ-T01-10).
    """

    def __init__(
        self,
        queue: TelemetryQueue,
        address: str,
        timeout_s: Optional[float] = None,
        event_count: Optional[int] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the worker without starting any thread.

        Args:
            queue (TelemetryQueue): The queue to deliver.
            address (str): The address of the collector.
            timeout_s (Optional[float]): The time allowed to the collector, the delivery's default when ``None``.
            event_count (Optional[int]): The number of oldest queued events to deliver, every queued event when
                ``None``.
            logger (Optional[Logger]): Logger to use. A default one is created when omitted.
        """
        super().__init__()
        self.queue = queue
        self.address = address
        self.timeout_s = timeout_s
        self.event_count = event_count
        self.thread: Optional[Thread] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _deliver(self) -> None:
        """Deliver the queued events once, in the delivery thread, and never raise.

        Notes:
            - Every ``Exception`` is caught and its type name logged at INFO, since a failed delivery must reach
              neither the output nor the exit code of the command.
        """
        try:
            delivery = TelemetryDeliveryFactory(self.queue, self.address, self.timeout_s, self.event_count).create()
            asyncio.run(delivery.execute())
        except Exception as error:  # noqa: BLE001
            self.logger.info("The delivery thread failed: %s.", type(error).__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def initialize(self) -> None:
        """Build the daemon delivery thread, without starting it."""
        self.thread = Thread(target=self._deliver, daemon=True)

    def run(self) -> None:
        """Start the delivery thread and return at once, never waiting for it.

        Notes:
            - A worker with no thread, or whose thread cannot start, delivers nothing: the events stay queued.
        """
        if self.thread is None:
            self.logger.debug("There is no delivery thread to start.")
            return
        try:
            self.thread.start()
        except RuntimeError as error:
            self.logger.info("The delivery thread could not start: %s.", type(error).__name__)
            return
        self.logger.debug("Started the delivery thread.")

    def close(self) -> None:
        """Release nothing, and never join the delivery thread."""
        self.logger.debug("Leaving the delivery thread to end by itself.")
