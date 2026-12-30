from __future__ import annotations

# Standard library imports
from contextvars import ContextVar, Token
from logging import Filter, Logger, LogRecord, getLogger
from types import TracebackType
from typing import ClassVar, Optional, Tuple, Type


class HttpExchangeFilter(Filter):
    """Keep the records of ``httpx`` and ``httpcore`` out of the logs while an exchange is sent.

    Attributes:
        LOGGER_NAMES (ClassVar[Tuple[str, ...]]): The loggers of ``httpx`` and ``httpcore``.
        sending (ClassVar[ContextVar[bool]]): Whether the current task is sending an exchange.
        token (Optional[Token[bool]]): What restores ``sending``, None outside the ``with`` block.
        logger (Logger): Logger instance.

    Notes:
        - **Those libraries log the address and the headers**, which may hold a credential.
        - Only the records of the task that is sending are dropped, so another user of ``httpx`` keeps its own.
    """

    LOGGER_NAMES: ClassVar[Tuple[str, ...]] = (
        "httpx",
        "httpcore.connection",
        "httpcore.http11",
        "httpcore.http2",
        "httpcore.proxy",
        "httpcore.socks",
    )

    sending: ClassVar[ContextVar[bool]] = ContextVar("http_exchange_sending", default=False)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the filter.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.token: Optional[Token[bool]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def __enter__(self) -> HttpExchangeFilter:
        """Start dropping the records of the current task.

        Returns:
            HttpExchangeFilter: The filter.
        """
        for name in self.LOGGER_NAMES:
            getLogger(name).addFilter(self)
        self.token = self.sending.set(True)
        self.logger.debug("Silenced the loggers of the HTTP library.")
        return self

    def __exit__(
        self,
        error_type: Optional[Type[BaseException]],
        error: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        """Stop dropping records.

        Args:
            error_type (Optional[Type[BaseException]]): The type of the error that ends the block, if any.
            error (Optional[BaseException]): That error, if any.
            traceback (Optional[TracebackType]): Its traceback, if any.
        """
        if self.token is not None:
            self.sending.reset(self.token)
            self.token = None
        for name in self.LOGGER_NAMES:
            getLogger(name).removeFilter(self)
        self.logger.debug("Restored the loggers of the HTTP library.")

    def filter(self, record: LogRecord) -> bool:
        """Say whether a record is kept.

        Args:
            record (LogRecord): The record of the library.

        Returns:
            bool: False while the current task is sending.

        Notes:
            - Runs for every event: nothing is logged for it.
        """
        return not self.sending.get()
