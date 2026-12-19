from __future__ import annotations

# Standard library imports
import json
from http.client import HTTPException
from logging import Logger, getLogger
from typing import ClassVar, Optional
from urllib.request import Request, urlopen

# First-party imports
from hscaffold.core.file.lock.exception import SELockError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.telemetry.queue.queue import TelemetryQueue


class TelemetryDelivery(AsyncRunnable):
    """Post the queued telemetry events to the collector, once.

    Attributes:
        LOCK_NAME (ClassVar[str]): The name of the delivery lock file, in the queue's folder.
        TIMEOUT_S (ClassVar[float]): The default time allowed to the collector, in seconds.
        USER_AGENT (ClassVar[str]): The User-Agent sent, which does not reveal the Python version.
        queue (TelemetryQueue): The queue to deliver.
        address (str): The address of the collector.
        timeout_s (float): The time allowed to the collector, in seconds.
        event_count (Optional[int]): The number of oldest queued events to deliver, every queued event when ``None``.
        delivered_count (int): The number of events delivered by the last run.
        lock (FileLock): The delivery lock.
        logger (Logger): Logger instance.

    Notes:
        - **A failure of the network or of the collector is logged at INFO by its type or status and never raised.**
        - **The address and the body are never logged.**
        - ``urlopen`` is called directly in ``run``, never through an executor, whose threads Python joins at exit.
        - **Only the ``event_count`` oldest events are sent and dropped**, so that an event queued after the delivery
          was decided, such as the one of the command that started it, stays queued for the next run.
    """

    LOCK_NAME: ClassVar[str] = "delivery.lock"
    TIMEOUT_S: ClassVar[float] = 5.0
    USER_AGENT: ClassVar[str] = "hscaffold"

    def __init__(
        self,
        queue: TelemetryQueue,
        address: str,
        timeout_s: Optional[float] = None,
        event_count: Optional[int] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the delivery.

        Args:
            queue (TelemetryQueue): The queue to deliver.
            address (str): The address of the collector.
            timeout_s (Optional[float]): The time allowed to the collector, ``TIMEOUT_S`` when ``None``.
            event_count (Optional[int]): The number of oldest queued events to deliver, every queued event when
                ``None``.
            logger (Optional[Logger]): Logger to use. A default one is created when omitted.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.queue = queue
        self.address = address
        self.timeout_s = timeout_s if timeout_s is not None else type(self).TIMEOUT_S
        self.event_count = event_count
        self.delivered_count = 0
        self.lock = FileLock(queue.folder / type(self).LOCK_NAME)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Try the delivery lock once, without waiting, and without raising."""
        try:
            taken = self.lock.try_acquire()
        except SELockError as error:
            self.logger.info("The delivery lock is unavailable: %s.", type(error).__name__)
            return
        self.logger.debug("The delivery lock is taken: %s.", taken)

    async def run(self) -> None:
        """Post the oldest ``event_count`` queued events once and drop them on a 2xx answer."""
        if not self.lock.held:
            self.logger.debug("Another holder has the delivery lock, nothing is sent.")
            return
        queued = self.queue.read().events
        events = queued if self.event_count is None else queued[: max(self.event_count, 0)]
        self.logger.debug("Delivering %d of %d queued events.", len(events), len(queued))
        if not events:
            self.logger.debug("No event to deliver.")
            return
        body = json.dumps({"events": [event.model_dump(mode="json") for event in events]}).encode("utf-8")
        request = Request(  # noqa: S310
            self.address,
            data=body,
            headers={"Content-Type": "application/json", "User-Agent": type(self).USER_AGENT},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout_s) as response:  # noqa: S310
                status = response.status
        except (OSError, HTTPException) as error:
            self.logger.info("The delivery failed: %s.", type(error).__name__)
            return
        if not 200 <= status < 300:
            self.logger.info("The collector answered the status %d.", status)
            return
        self.queue.drop(len(events))
        self.delivered_count = len(events)
        self.logger.info("Delivered %d events.", len(events))

    async def close(self) -> None:
        """Release the delivery lock, safely after a failed ``initialize``."""
        self.lock.release()
