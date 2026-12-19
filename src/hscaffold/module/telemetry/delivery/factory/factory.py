from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.telemetry.delivery.delivery import TelemetryDelivery
from hscaffold.module.telemetry.queue.queue import TelemetryQueue


class TelemetryDeliveryFactory(RunnableFactory[TelemetryDelivery]):
    """Factory that builds the delivery of the queued events.

    Attributes:
        queue (TelemetryQueue): The queue to deliver.
        address (str): The address of the collector.
        timeout_s (Optional[float]): The time allowed to the collector, the delivery's default when ``None``.
        event_count (Optional[int]): The number of oldest queued events to deliver, every queued event when ``None``.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        queue: TelemetryQueue,
        address: str,
        timeout_s: Optional[float] = None,
        event_count: Optional[int] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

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
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> TelemetryDelivery:
        """Build a new delivery.

        Returns:
            TelemetryDelivery: A new delivery, not yet initialised.
        """
        self.logger.debug("Creating a telemetry delivery.")
        return TelemetryDelivery(self.queue, self.address, self.timeout_s, self.event_count)
