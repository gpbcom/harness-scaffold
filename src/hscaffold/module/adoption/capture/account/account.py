from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.module.adoption.capture.exception import SEAdoptionCaptureRealAccountError


class CaptureAccountGuard:
    """The guard that refuses to start a capture with any account that is not a test account.

    Attributes:
        TEST_KIND (ClassVar[str]): The declared kind of a test account, ``test``.
        logger (Logger): Logger of the guard.
    """

    TEST_KIND: ClassVar[str] = "test"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def refuse_real(self, accounts: Sequence[Tuple[str, Optional[str]]]) -> None:
        """Refuse every account whose declared kind is not exactly ``test`` (BR-F10-06).

        Args:
            accounts (Sequence[Tuple[str, Optional[str]]]): The ``(name, kind)`` pairs, the kind ``None`` when the
                account declares none.

        Raises:
            SEAdoptionCaptureRealAccountError: When any account is not a test account, naming each one in the order
                given.
        """
        self.logger.debug("Judging %d accounts before a capture.", len(accounts))
        refused: List[str] = [name for name, kind in accounts if kind != self.TEST_KIND]
        if refused:
            self.logger.error("Refused the capture, %d accounts not being test accounts.", len(refused))
            raise SEAdoptionCaptureRealAccountError(
                "\n".join(f"The account {name} is not a test account." for name in refused),
                f"Declare each account named as kind: {self.TEST_KIND} or remove it.",
            )
