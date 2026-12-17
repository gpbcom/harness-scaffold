from __future__ import annotations

# Standard library imports
import logging
from logging import Filter, Logger, LogRecord, getLogger
from typing import ClassVar, Optional, Set


class SecretMask(Filter):
    """Log filter that masks every registered secret in a log record and in a text.

    Attributes:
        MASK (str): Text that replaces a secret.
        secrets (Set[str]): The registered secrets.
        logger (Logger): Logger of the mask.
    """

    MASK: ClassVar[str] = "***"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the mask with no secret.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.secrets: Set[str] = set()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def register(self, secret: str) -> None:
        """Register a secret to mask.

        Args:
            secret (str): The secret. An empty or whitespace-only string is ignored.

        Notes:
            - **Only the number of characters is logged, never the value.**
        """
        if not secret.strip():
            self.logger.debug("Ignored an empty secret.")
            return
        self.secrets.add(secret)
        self.logger.debug("Registered a secret of %d characters.", len(secret))

    def mask(self, text: str) -> str:
        """Replace every registered secret in a text, the longest first.

        Args:
            text (str): The text to mask.

        Returns:
            str: The text with each secret replaced by ``MASK``.

        Notes:
            - Runs for every event: its outcome is logged nowhere, as a log here would feed its own handler.
        """
        for secret in sorted(self.secrets, key=len, reverse=True):
            text = text.replace(secret, self.MASK)
        return text

    def filter(self, record: LogRecord) -> bool:
        """Mask the message, the exception text and the stack of a record.

        Args:
            record (LogRecord): The record to mask in place.

        Returns:
            bool: Always ``True``, the record is kept.

        Notes:
            - Runs for every event: its outcome is logged nowhere, as a log here would feed its own handler.
        """
        record.msg = self.mask(record.getMessage())
        record.args = ()
        if record.exc_info and not record.exc_text:
            record.exc_text = logging.Formatter().formatException(record.exc_info)
        if record.exc_text:
            record.exc_text = self.mask(record.exc_text)
        if record.stack_info:
            record.stack_info = self.mask(record.stack_info)
        return True
