from __future__ import annotations

# Standard library imports
from abc import ABC
from logging import Logger, getLogger
from typing import Optional


class BaseRunnable(ABC):  # noqa: B024
    """The base class of ``Runnable`` and ``AsyncRunnable``, which holds their logger.

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - It holds only the constructor, because a sync and an async method cannot override each other under mypy.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Store the logger.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)
